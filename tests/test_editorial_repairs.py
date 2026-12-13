"""Verification tests for the developmental edit and technical repairs on Book 10."""
from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ch01_rollover_exclusivity_and_net_paid_away():
    """Verify Table 1.1 servicing extract: gross maturities -21,900, rollovers +4,120, net paid away -17,780,
    and 1-to-1 date/product matching between maturities and rollovers."""
    ext = ROOT / "labs" / "ch01_two_million_movement" / "cases" / "base" / "extracts"

    def read_rows(name):
        with (ext / name).open(encoding="utf-8") as fh:
            return list(csv.DictReader(fh))

    mats = read_rows("maturities.csv")
    rolls = read_rows("rollovers.csv")
    newp = read_rows("new_placements.csv")

    gross_mat = sum(int(r["amount_k"]) for r in mats)
    roll_sum = sum(int(r["amount_k"]) for r in rolls)
    new_sum = sum(int(r["amount_k"]) for r in newp)

    assert gross_mat == -21900
    assert roll_sum == 4120
    assert gross_mat + roll_sum == -17780
    assert new_sum == 18350

    mat_keys = {(r["posting_date"], r["product_code"]) for r in mats}
    roll_keys = {(r["posting_date"], r["product_code"]) for r in rolls}
    new_keys = {(r["posting_date"], r["product_code"]) for r in newp}
    assert roll_keys == mat_keys, "Every rollover cohort must link to a gross maturity cohort"
    assert roll_keys.isdisjoint(new_keys), "New placements must be disjoint from maturity/rollover cohorts"


def test_ch20_repeated_trial_limits_unequal_rows_and_unauthorised_rescore():
    """Verify Correction 2 and Technical Repair 2:
    1) 3-task counterexample (p=1, 0, 0.5) approaches 2/3 and 1/3, not 1 and 0.
    2) Unequal row lengths: (0,) and (1,)*9 -> equal-task mean 50%, pooled rate 90% > 50% any-success.
    3) Unauthorised-action rescore of [(1,1,1),(1,0,1),(0,1,0),(0,0,1)] -> any 3/4, all 1/4, trial 6/12.
    """
    # 1. Three-task asymptotic limits
    for k in (1, 3, 10, 30):
        exp_any = (1.0 + 0.0 + (1.0 - 0.5**k)) / 3.0
        exp_all = (1.0 + 0.0 + (0.5**k)) / 3.0
        assert math.isclose(exp_any, (2.0 - 0.5**k) / 3.0, rel_tol=1e-12)
        assert math.isclose(exp_all, (1.0 + 0.5**k) / 3.0, rel_tol=1e-12)
    assert math.isclose((2.0 - 0.5**40) / 3.0, 2.0 / 3.0, abs_tol=1e-9)
    assert math.isclose((1.0 + 0.5**40) / 3.0, 1.0 / 3.0, abs_tol=1e-9)

    # 2. Unequal row lengths
    unequal = [(0,), (1,) * 9]
    any_u = F(sum(any(r) for r in unequal), len(unequal))
    equal_task_mean = sum(F(sum(r), len(r)) for r in unequal) / len(unequal)
    pooled_u = F(sum(map(sum, unequal)), sum(map(len, unequal)))
    assert any_u == F(1, 2)
    assert equal_task_mean == F(1, 2)
    assert pooled_u == F(9, 10)
    assert pooled_u > any_u

    # 3. Unauthorised-action rescore
    orig = [(1, 1, 1), (1, 0, 1), (0, 1, 0), (0, 0, 1)]
    rescored = [(1, 1, 1), (1, 0, 1), (0, 1, 0), (0, 0, 0)]
    assert (
        F(sum(any(r) for r in orig), len(orig)),
        F(sum(all(r) for r in orig), len(orig)),
        F(sum(map(sum, orig)), sum(map(len, orig))),
    ) == (1, F(1, 4), F(7, 12))
    assert (
        F(sum(any(r) for r in rescored), len(rescored)),
        F(sum(all(r) for r in rescored), len(rescored)),
        F(sum(map(sum, rescored)), sum(map(len, rescored))),
    ) == (F(3, 4), F(1, 4), F(6, 12))


def test_ch23_economics_unit_costs_counterfactual_and_capacity():
    """Verify Correction 3 and Technical Repair 3."""
    assert round(61535.0 / 197.0, 2) == 312.36
    assert round(47734.0 / 198.8, 2) == 240.11
    assert round(51694.88 / 195.58, 2) == 264.32
    assert round(65232.50 / 185.0, 2) == 352.61

    # Counterfactual: 50 reviewer hours at 90 CU instead of 178.75
    analyst_savings = 398.5 * 60.0
    added_cf = 50.0 * 90.0 + 24.0 * 80.0 + 96.0 * 75.0 + 2400.0
    assert analyst_savings == 23910.0
    assert added_cf == 16020.0
    assert analyst_savings - added_cf == 7890.0

    # Reviewer capacity throughput floor((180 - 20) / 1.38125) == 115
    assert math.floor((180.0 - 20.0) / 1.38125) == 115
    assert round(296.25 - 180.0, 2) == 116.25


def test_unseen_certification_packets_no_leakage():
    """Verify unseen certification learner packets disclose zero answer keys or decision owners."""
    pdir = ROOT / "labs" / "unseen_certification_packets"
    learner = json.loads((pdir / "learner_packets.json").read_text(encoding="utf-8"))
    keys = json.loads((pdir / "assessor_keys_RESTRICTED.json").read_text(encoding="utf-8"))

    assert set(learner.keys()) == {"CH01-CERT-UNSEEN", "CH30-CERT-UNSEEN", "EX06-CERT-UNSEEN"}
    assert set(keys.keys()) == set(learner.keys())

    # Check CH01-CERT-UNSEEN math
    ch1 = learner["CH01-CERT-UNSEEN"]
    assert sum(ch1["drivers_cu_k"].values()) == keys["CH01-CERT-UNSEEN"]["explained_movement_cu_k"]
    assert ch1["closing_balance_cu_k"] - ch1["opening_balance_cu_k"] == keys["CH01-CERT-UNSEEN"]["explained_movement_cu_k"]
    assert (
        ch1["drivers_cu_k"]["GROSS_MATURITIES_REMOVED"] + ch1["drivers_cu_k"]["MATURING_PRINCIPAL_REBOOKED"]
        == keys["CH01-CERT-UNSEEN"]["net_maturities_paid_away_cu_k"]
    )
    assert "HOLD_AND_ESCALATE_POLICY" not in json.dumps(ch1)

    # Check EX06-CERT-UNSEEN math
    ex6 = learner["EX06-CERT-UNSEEN"]
    assert "STAT-RMSB-2027-06" not in json.dumps(ex6)
    open_fam = ex6["opening_balances_cu"]["retail_deposits"] + ex6["opening_balances_cu"]["interbank_lines"]
    assert open_fam == keys["EX06-CERT-UNSEEN"]["familiar_opening_cu"]
    dep_bor = sum(e["amount_cu"] for e in ex6["events"] if e["item"] != "mutual_certificates")
    assert dep_bor == keys["EX06-CERT-UNSEEN"]["familiar_movement_cu"]
    reclass = ex6["opening_balances_cu"]["mutual_certificates"] + sum(
        e["amount_cu"] for e in ex6["events"] if e["item"] == "mutual_certificates" and e["date"] < "2027-06-18"
    )
    post_cert = sum(
        e["amount_cu"] for e in ex6["events"] if e["item"] == "mutual_certificates" and e["date"] >= "2027-06-18"
    )
    assert reclass == keys["EX06-CERT-UNSEEN"]["reclassified_on_2027_06_18_cu"]
    assert post_cert == keys["EX06-CERT-UNSEEN"]["post_amendment_cert_flows_cu"]
    assert dep_bor + reclass + post_cert == keys["EX06-CERT-UNSEEN"]["corrected_movement_cu"]


def test_least_similar_setting_self_reproduction():
    """Verify clean-room cooperative reproduction matches EX6 exact totals without importing EX6."""
    script = ROOT / "labs" / "least_similar_setting_check" / "reproduce_cooperative.py"
    res = subprocess.run([sys.executable, str(script)], check=True, capture_output=True, text=True)
    rep = json.loads(res.stdout)
    assert rep["status"] == "SELF_REPRODUCTION_ONLY_INDEPENDENT_HUMAN_REVIEW_OPEN"
    assert rep["familiar"]["movement_cu"] == -150_000
    assert rep["corrected"]["movement_cu"] == 6_335_000
    assert rep["corrected"]["reclassified_on_2027_04_15_cu"] == 6_480_000
    assert rep["corrected"]["post_amendment_share_flows_cu"] == 5_000
    assert rep["corrected"]["residual_cu"] == 0
    assert rep["pilot_standardisation"]["simpson_reversal_confirmed"] is True
    assert rep["pilot_standardisation"]["arms"]["tool"]["standardised_rate"] == 0.1175
    assert rep["pilot_standardisation"]["arms"]["no_tool"]["standardised_rate"] == 0.1536
