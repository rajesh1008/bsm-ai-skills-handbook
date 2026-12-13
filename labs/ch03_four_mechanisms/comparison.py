#!/usr/bin/env python3
"""Chapter 3 work product: the mechanism comparison.

The task is the one in the chapter's acceptance packet: draft the February 2026 interest commentary for
the Domestic Bank's miniature ledger after the borrower paid only 2.00 of January's 4.00 interest. The
task is decomposed into steps; each step is allocated to exactly one mechanism with a reason, its
failure mode and the check that would detect that failure. Results of calculable steps are computed
from the Chapter 2 ledger (facts.py), never typed in.

Validator codes:
  M1  every step allocated to exactly one known mechanism, with a reason, failure mode and check
  M2  every step whose operation is arithmetic on stated inputs is allocated to the calculator
  M3  every lookup or search step names the entity and an as-of date inside the period
  M4  every language_model step names an independent checker and is not the sole source of any figure
  M5  every agent step lists the decisions it adds (tool choice, inputs, retrieval, stopping)
  M6  every decision or approval step is allocated to a person with a named role

Usage: python3 comparison.py
"""
from __future__ import annotations

import copy
import json
from decimal import Decimal

from facts import facts

MECHANISMS = {"calculator", "lookup", "search", "template", "language_model", "agent", "person"}


def _f() -> dict[str, Decimal]:
    return facts("partial_payment")


def jan_nii() -> Decimal:
    f = facts("partial_payment")
    return f["interest_income:2026-01"] - f["interest_expense:2026-02"]  # deposit expense is the same fixed 2.25 each month


def steps() -> list[dict]:
    f = _f()
    nii_change = f["net_interest_income:2026-02"] - jan_nii()
    return [
        {"id": "S1", "task": "Locate the definition of the interest income account in force at 28 February 2026",
         "operation": "lookup", "entity": "DOM", "as_of": "2026-02-28"},
        {"id": "S2", "task": "Read year-to-date interest income at 28 February and 31 January, and interest receivable at 28 February",
         "operation": "lookup", "entity": "DOM", "as_of": "2026-02-28"},
        {"id": "S3", "task": "Compute February interest income from the two year-to-date readings",
         "operation": "arithmetic", "inputs": ["ytd_interest_income:2026-02-28", "ytd_interest_income:2026-01-31"],
         "result": str(f["interest_income:2026-02"])},
        {"id": "S4", "task": "Compute February deposit interest from the deposit's terms (900 CU at 3.00 per cent, 30/360)",
         "operation": "arithmetic", "inputs": ["900", "0.03", "1/12"], "result": str(f["interest_expense:2026-02"])},
        {"id": "S5", "task": "Compute February net interest income",
         "operation": "arithmetic", "inputs": ["S3", "S4"], "result": str(f["net_interest_income:2026-02"])},
        {"id": "S6", "task": "Compute overdue interest as receivable at 28 February less February interest income",
         "operation": "arithmetic", "inputs": ["interest_receivable:2026-02-28", "S3"],
         "result": str(f["overdue_interest:2026-02-28"])},
        {"id": "S7", "task": "Test whether overdue interest is greater than zero",
         "operation": "arithmetic", "inputs": ["S6", "0"], "result": str(f["overdue_interest:2026-02-28"] > 0)},
        {"id": "S8", "task": "Decide what the overdue amount requires and inform the credit risk owner",
         "operation": "decision"},
        {"id": "S9a", "task": "Compute the change in net interest income from January to February",
         "operation": "arithmetic", "inputs": ["S5", "January NII"], "result": str(nii_change)},
        {"id": "S9b", "task": "Explain the change in words that a non-specialist reader can follow",
         "operation": "interpretation"},
        {"id": "S10", "task": "Render the commentary sentences from the computed and looked-up values",
         "operation": "rendering"},
        {"id": "S11", "task": "Approve the commentary for release", "operation": "approval"},
    ]


ALLOCATION = {
    "S1": {"mechanism": "lookup", "reason": "A dated, owned definition is a stored fact; it must not be paraphrased.",
           "failure_mode": "Undated lookup returns the July v2 definition.", "check": "Lookup returns v1 for as-of 2026-02-28."},
    "S2": {"mechanism": "lookup", "reason": "Balances are stored in the ledger; reading them is retrieval, not reasoning.",
           "failure_mode": "Wrong account (receivable for income) or wrong date.", "check": "Trace shows INT_INCOME at 2026-02-28 and 2026-01-31."},
    "S3": {"mechanism": "calculator", "reason": "Subtraction of two stated readings.",
           "failure_mode": "Inputs swapped for a closing balance.", "check": "Equals the sum of February accrual entries."},
    "S4": {"mechanism": "calculator", "reason": "Principal times rate over twelve under 30/360.",
           "failure_mode": "Annual rate used without dividing by twelve.", "check": "Equals the J9 accrual entry."},
    "S5": {"mechanism": "calculator", "reason": "Subtraction of two computed figures.",
           "failure_mode": "Cash paid used instead of accrued expense.", "check": "Equals oracle NII."},
    "S6": {"mechanism": "calculator", "reason": "Subtraction of February interest from the receivable.",
           "failure_mode": "January interest subtracted instead of February's.", "check": "Equals January interest less cash received on 1 February."},
    "S7": {"mechanism": "calculator", "reason": "A comparison with zero is arithmetic.",
           "failure_mode": "Comparison against the wrong figure.", "check": "Boolean equals oracle."},
    "S8": {"mechanism": "person", "role": "Credit risk owner (informed by the analyst)",
           "reason": "Deciding the response to an arrear is a decision right, not a computation.",
           "failure_mode": "Analyst silently treats the arrear as timing.", "check": "Escalation record names the owner and date."},
    "S9a": {"mechanism": "calculator", "reason": "Difference of two NII figures.",
            "failure_mode": "January NII taken from cash rather than accruals.", "check": "Equals 800 CU times the 1.50 point move over twelve."},
    "S9b": {"mechanism": "language_model", "checker": "drafts.check_draft (position rule) plus analyst review",
            "reason": "Wording for a non-specialist is open-ended; a draft can save time if every number is checked.",
            "failure_mode": "Fluent sentence carrying a wrong or unsupported figure.", "check": "Zero CONTRADICTED, zero UNVERIFIABLE, analyst signs."},
    "S10": {"mechanism": "template", "reason": "A template can state only values it was given.",
            "failure_mode": "Missing slot rendered as blank.", "check": "Template refuses missing slots."},
    "S11": {"mechanism": "person", "role": "Finance reporting approver",
            "reason": "Release is an authority, not a capability.", "failure_mode": "Self-approval by the preparer.",
            "check": "Approver differs from preparer."},
}


def build(allocation: dict | None = None) -> list[dict]:
    alloc = allocation or ALLOCATION
    return [{**s, **alloc.get(s["id"], {})} for s in steps()]


def validate(rows: list[dict]) -> dict:
    fails: dict[str, list[str]] = {f"M{i}": [] for i in range(1, 7)}
    for r in rows:
        if r.get("mechanism") not in MECHANISMS or not all(r.get(k) for k in ("reason", "failure_mode", "check")):
            fails["M1"].append(r["id"])
        if r["operation"] == "arithmetic" and r.get("mechanism") != "calculator":
            fails["M2"].append(r["id"])
        if r.get("mechanism") in ("lookup", "search") and not (r.get("entity") and "2026-02-01" <= r.get("as_of", "") <= "2026-02-28"):
            fails["M3"].append(r["id"])
        if r.get("mechanism") == "language_model" and (not r.get("checker") or r["operation"] == "arithmetic"):
            fails["M4"].append(r["id"])
        if r.get("mechanism") == "agent" and not set(r.get("decisions", [])) >= {"tool choice", "inputs", "retrieval", "stopping"}:
            fails["M5"].append(r["id"])
        if r["operation"] in ("decision", "approval") and not (r.get("mechanism") == "person" and r.get("role")):
            fails["M6"].append(r["id"])
    return {"valid": not any(fails.values()), "failures": {k: v for k, v in fails.items() if v}}


def flawed_variants() -> dict[str, dict]:
    """Three plausible but flawed comparisons, each tripping a different code."""
    v1 = copy.deepcopy(ALLOCATION)
    v1["S3"] = {"mechanism": "language_model", "checker": "", "reason": "The model can read the ledger and answer.",
                "failure_mode": "Wrong figure.", "check": "Read it."}
    v2 = copy.deepcopy(ALLOCATION)
    v2["S8"] = {"mechanism": "agent", "decisions": ["tool choice", "inputs"], "reason": "Agent can escalate automatically.",
                "failure_mode": "Missed escalation.", "check": "Trace review."}
    v3 = copy.deepcopy(ALLOCATION)
    v3["S9b"] = {**v3["S9b"], "checker": ""}
    rows3 = build(v3)
    for r in rows3:
        if r["id"] == "S1":
            r["as_of"] = "2026-07-31"
    return {"V1_model_computes_interest": validate(build(v1)),
            "V2_agent_owns_escalation": validate(build(v2)),
            "V3_unchecked_draft_and_undated_lookup": validate(rows3)}


def report() -> dict:
    rows = build()
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["mechanism"]] = counts.get(r["mechanism"], 0) + 1
    return {"rows": rows, "validation": validate(rows), "mechanism_counts": counts,
            "jan_nii": str(jan_nii()), "flawed": flawed_variants()}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
