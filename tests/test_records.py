"""Minimum working records: DDL, parameterised query, independent expected result, failing variant."""
import json
import sqlite3
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from bsm_skills.records import build_db, cohort_rates, run_query

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / "labs" / "ch01_two_million_movement" / "records"
EXP = json.loads((REC / "expected_result.json").read_text())


@pytest.mark.parametrize("case", EXP["cases"], ids=lambda c: f"{c['params']['phase']}@{c['params']['cutoff']}")
def test_query_equals_hand_derived_result(case):
    assert cohort_rates(REC, **case["params"]) == case["expected"]


@pytest.mark.parametrize("case", EXP["cases"], ids=lambda c: f"{c['params']['phase']}@{c['params']['cutoff']}")
def test_independent_python_equals_hand_derived_result(case):
    out = subprocess.run([sys.executable, str(REC / "expected_independent.py"), *case["params"].values()],
                         capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == case["expected"]


def test_records_reproduce_the_starter_counts():
    r = cohort_rates(REC, **EXP["cases"][0]["params"])
    assert (r["cohort_size"], r["recall_pass"], r["transfer_pass"], r["both_pass"]) == (20, 18, 12, 10)
    assert Fraction(r["both_pass"], r["recall_pass"]) == Fraction(5, 9)
    assert Fraction(r["both_pass"], r["transfer_pass"]) == Fraction(5, 6)


def test_naive_query_is_a_failing_variant():
    params = EXP["cases"][0]["params"]
    got = run_query(build_db(REC), REC / "query_naive_failing.sql", params)
    assert got == EXP["naive_failing_variant_post"]
    assert got != EXP["cases"][0]["expected"]


def test_naive_query_ignores_the_cutoff():
    db = build_db(REC)
    a, b = (run_query(db, REC / "query_naive_failing.sql", c["params"]) for c in EXP["cases"][:2])
    assert a == b  # the correct query changes between these cutoffs; the naive one cannot


def test_constraints_reject_impossible_rows():
    db = build_db(REC)
    with pytest.raises(sqlite3.IntegrityError):   # known before it was scored
        db.execute("INSERT INTO review VALUES ('V-X','A-001','RV-A',1,'RB-1.1','PASS',0,"
                   "'2026-11-17T12:00:00','2026-11-16T12:00:00','test')")
    with pytest.raises(sqlite3.IntegrityError):   # outcome outside the domain
        db.execute("INSERT INTO review VALUES ('V-Y','A-001','RV-A',1,'RB-1.1','MAYBE',0,"
                   "'2026-11-17T12:00:00','2026-11-17T12:00:00','test')")
    with pytest.raises(sqlite3.IntegrityError):   # learner not enrolled in the cohort
        db.execute("INSERT INTO attempt VALUES ('A-X','C-DOM-2026-11','P99','R-01',2,'POST','UNAIDED',"
                   "'2026-11-13T15:00:00','test')")


def test_null_critical_error_means_not_assessed():
    db = build_db(REC)
    rows = db.execute("SELECT DISTINCT r.rubric_version, r.critical_error IS NULL FROM review r").fetchall()
    assert set(rows) == {("RB-1.0", 1), ("RB-1.1", 0)}


def test_every_skill_trial_matches_oracle():
    db = build_db(REC)
    assert db.execute("SELECT COUNT(*), SUM(outcome='CORRECT'), SUM(critical_error) FROM skill_trial").fetchone() == (7, 7, 0)


def test_records_generator_is_deterministic():
    before = {p.name: p.read_bytes() for p in (REC / "data").glob("*.csv")}
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_ch01_records.py")], check=True)
    assert {p.name: p.read_bytes() for p in (REC / "data").glob("*.csv")} == before


def test_exit_task_tool_assisted_transfer():
    """Section 1.8 exit task reference answer: one condition changed, a separate figure."""
    sql = (REC / "query_cohort_rates.sql").read_text().replace("'UNAIDED'", "'TOOL_ASSISTED'")
    db = build_db(REC)
    p = EXP["cases"][0]["params"]
    row = dict(zip(["cohort_size", "recall_attempted", "recall_pass", "transfer_attempted", "transfer_pass",
                    "both_pass"], db.execute(sql, p).fetchone()))
    assert row == {"cohort_size": 20, "recall_attempted": 0, "recall_pass": 0,
                   "transfer_attempted": 3, "transfer_pass": 3, "both_pass": 0}
