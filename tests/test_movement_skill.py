"""Pathway B tests: the typed movement skill against the independent oracle and the stale cases."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from bsm_skills.artefact import to_dict, to_markdown
from bsm_skills.movement import explain_movement

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "ch01_two_million_movement"
CASES = ["base", "stale_prior_period", "stale_relabelled", "stale_early_cut"]
STALE = CASES[1:]


@pytest.fixture(scope="module")
def oracle():
    subprocess.run([sys.executable, str(LAB / "oracle.py")], check=True, capture_output=True)
    return json.loads((LAB / "oracle_output.json").read_text())["cases"]


@pytest.mark.parametrize("case", CASES)
def test_skill_matches_oracle_exactly(case, oracle):
    assert to_dict(explain_movement(LAB, case)) == oracle[case]


def test_base_case_numbers():
    r = explain_movement(LAB, "base")
    b = r.bridge
    assert (b.opening_balance, b.closing_balance, b.movement, b.explained, b.residual) == (412640, 414640, 2000, 2000, 0)
    assert r.verdict == "RELEASABLE" and r.findings == [] and r.comparability_failures == []


@pytest.mark.parametrize("case", STALE)
def test_stale_cases_reconcile_but_are_rejected(case):
    r = explain_movement(LAB, case)
    assert r.bridge.residual == 0, "the arithmetic is fine; only evidence checks can catch this"
    assert r.verdict == "NOT_RELEASABLE"
    assert any(f.rule.startswith("F") for f in r.findings)
    assert "WITHHELD" in to_markdown(r)


def test_expected_rules_per_stale_case():
    got = {c: sorted({f"{f.driver_code}:{f.rule}" for f in explain_movement(LAB, c).findings}) for c in STALE}
    assert got == {
        "stale_prior_period": ["INT_CAP:F1", "INT_CAP:F2", "INT_CAP:F4",
                               "NEW_PLACEMENTS:F1", "NEW_PLACEMENTS:F2", "NEW_PLACEMENTS:F4"],
        "stale_relabelled": ["NEW_PLACEMENTS:F4"],
        "stale_early_cut": ["NEW_PLACEMENTS:F2"],
    }


def _copy_lab(tmp_path):
    dst = tmp_path / "lab"
    shutil.copytree(LAB, dst)
    return dst


def test_tampered_extract_fails_provenance(tmp_path):
    lab = _copy_lab(tmp_path)
    f = lab / "cases" / "base" / "extracts" / "maturities.csv"
    f.write_text(f.read_text().replace("-7300", "-7301"))
    rules = {x.rule for x in explain_movement(lab, "base").findings}
    assert {"P1", "P2"} <= rules


def test_definition_version_change_breaks_comparability(tmp_path):
    lab = _copy_lab(tmp_path)
    f = lab / "snapshots" / "snapshot_2026-11-30.csv"
    f.write_text(f.read_text().replace("v3.2", "v3.3"))
    r = explain_movement(lab, "base")
    assert r.comparability_failures == ["C1"] and r.verdict == "NOT_RELEASABLE"


def test_missing_driver_is_flagged_and_leaves_residual(tmp_path):
    lab = _copy_lab(tmp_path)
    f = lab / "cases" / "base" / "evidence.json"
    doc = json.loads(f.read_text())
    doc["evidence"] = [e for e in doc["evidence"] if e["driver_code"] != "INT_CAP"]
    f.write_text(json.dumps(doc))
    r = explain_movement(lab, "base")
    assert r.bridge.residual == 1180
    assert ("INT_CAP", "P3") in {(x.driver_code, x.rule) for x in r.findings}


def test_lab_generator_is_deterministic(tmp_path):
    def digest():
        return {str(p.relative_to(LAB)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(LAB.rglob("*")) if p.is_file() and ("cases" in p.parts or "snapshots" in p.parts)}
    before = digest()
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_ch01_lab.py")], check=True)
    assert digest() == before


def test_cli_exit_codes(tmp_path):
    env_py = [sys.executable, "-m", "bsm_skills", "explain", "--lab", str(LAB)]
    ok = subprocess.run(env_py + ["--case", "base", "--out", str(tmp_path / "b")], capture_output=True,
                        env={"PYTHONPATH": str(ROOT / "src")})
    bad = subprocess.run(env_py + ["--case", "stale_relabelled"], capture_output=True,
                         env={"PYTHONPATH": str(ROOT / "src")})
    assert ok.returncode == 0 and bad.returncode == 2
    assert json.loads((tmp_path / "b" / "artefact.json").read_text())["verdict"] == "RELEASABLE"
