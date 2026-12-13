#!/usr/bin/env python3
"""Chapter 3 acceptance challenge: identify which part of the task can be solved with a simple calculation.

The packet is the commentary task decomposed in comparison.py (steps S1-S11). A submission names the
set of steps it claims are solvable by a simple calculation and gives the result of each. Assessment:
  set_match     the claimed set equals the key set exactly (over-claiming a decision or under-claiming
                arithmetic both fail)
  results_match every claimed result equals the key result (computed from the ledger)
  PASS requires both. Precision and recall of the claimed set are reported for feedback.

Usage: python3 acceptance.py   (also writes acceptance/assessor_key.json and acceptance/submissions_marked.json)
"""
from __future__ import annotations

import json
from pathlib import Path

from comparison import steps

HERE = Path(__file__).resolve().parent


def key() -> dict[str, str]:
    return {s["id"]: s["result"] for s in steps() if s["operation"] == "arithmetic"}


SUBMISSIONS = {
    "L-21": {"S3": "5.00", "S4": "2.25", "S5": "2.75", "S6": "2.00", "S7": "True", "S9a": "1.00"},
    "L-22": {"S3": "5.00", "S4": "2.25", "S5": "2.75", "S6": "2.00", "S7": "True", "S8": "escalate", "S9a": "1.00"},
    "L-23": {"S3": "5.00", "S5": "2.75", "S6": "2.00"},
    "L-24": {"S3": "5.00", "S4": "2.25", "S5": "2.75", "S6": "3.00", "S7": "True", "S9a": "1.00"},
}
NOTES = {
    "L-21": "Exact set and results.",
    "L-22": "Over-claims S8: the comparison in S7 is arithmetic, the response to an arrear is a decision right.",
    "L-23": "Under-claims: S4 allocated to search, S7 and S9a allocated to a language model.",
    "L-24": "Near miss: exact set, but S6 subtracts January's 4.00 from the receivable instead of February's 5.00.",
}


def assess(sub: dict[str, str]) -> dict:
    k = key()
    claimed, truth = set(sub), set(k)
    tp = len(claimed & truth)
    set_match = claimed == truth
    wrong = sorted(s for s in claimed & truth if sub[s] != k[s])
    return {"set_match": set_match, "results_match": not wrong, "wrong_results": wrong,
            "over_claimed": sorted(claimed - truth), "under_claimed": sorted(truth - claimed),
            "precision": f"{tp / len(claimed):.3f}" if claimed else "0.000", "recall": f"{tp / len(truth):.3f}",
            "verdict": "PASS" if set_match and not wrong else "FAIL"}


def retest_key() -> dict[str, str]:
    """Retest on the paid-in-full ledger: same calculable set, different results."""
    from facts import facts
    f = facts("paid_in_full")
    overdue = f["overdue_interest:2026-02-28"]
    return {"S3": str(f["interest_income:2026-02"]), "S4": str(f["interest_expense:2026-02"]),
            "S5": str(f["net_interest_income:2026-02"]), "S6": str(overdue), "S7": str(overdue > 0),
            "S9a": str(f["net_interest_income:2026-02"] - (f["interest_income:2026-01"] - f["interest_expense:2026-02"])),
            "S6_wrong_subtraction": str(f["interest_receivable:2026-02-28"] - f["interest_income:2026-01"])}


def report() -> dict:
    return {"key": key(), "retest_key": retest_key(), "assessments": {n: {**assess(s), "note": NOTES[n]} for n, s in SUBMISSIONS.items()}}


def main() -> None:
    r = report()
    out = HERE / "acceptance"
    out.mkdir(exist_ok=True)
    (out / "assessor_key.json").write_text(json.dumps({"calculable_steps": r["key"],
        "not_calculable": [s["id"] for s in steps() if s["operation"] != "arithmetic"]}, indent=2) + "\n")
    (out / "submissions_marked.json").write_text(json.dumps(r["assessments"], indent=2) + "\n")
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    main()
