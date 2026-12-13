#!/usr/bin/env python3
"""Chapter 5 work product: the mastery rubric MR-MOV-01 and its scoring function.

score(learner) separates three things that are often merged:
  independent  - MASTERY / NOT_YET / VOID from the four UNAIDED scored cases only
  assisted     - tool-assisted attempts, reported, never substituted
  authority    - never conferred here; the approval matrix AM-2 names the approver
Recall is recorded exactly as observed and carries no marks.

validate_rubric() checks the rubric document itself (R1-R7). Usage: python3 mastery_rubric.py
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
CH01 = HERE.parents[0] / "ch01_two_million_movement"
RUBRIC = json.loads((HERE / "rubric.json").read_text())
KEYS = {p.stem: json.loads(p.read_text()) for p in (HERE / "keys").glob("*.json")}
REGISTER = json.loads((HERE / "item_register.json").read_text())["items"]
AM2 = json.loads((CH01 / "discovery_packet" / "approval_matrix_v2.json").read_text())
ROLES = RUBRIC["scored_set"]["roles"]
RETEST = {"blind": "B-DOM-4", "control": "B-DOM-4", "transfer_A": "B-XBG-3", "transfer_B": "B-DCB-3"}


def validate_rubric(r: dict = RUBRIC) -> list[str]:
    fails = []
    dims = r["dimensions"]
    if sum(d["marks"] for d in dims) != 100:
        fails.append("R1")                       # marks total 100
    if any(set(d["anchors"]) != {"zero", "half", "full"} for d in dims):
        fails.append("R2")                       # every dimension anchored at zero, half and full
    if r["recall"]["marks"] != 0:
        fails.append("R3")                       # recall carries no marks
    if r["scored_set"]["mode"] != "UNAIDED":
        fails.append("R4")                       # only unaided attempts are scored
    if "never confers" not in r["authority"]["rule"]:
        fails.append("R5")                       # the rubric does not grant authority
    if not {"H1", "H2", "H3", "H4", "H5", "H6"} <= {h for d in dims for h in d["standard_items"]}:
        fails.append("R6")                       # every competency standard item is assessed somewhere
    if not ({"transfer_A", "transfer_B", "control"} <= set(r["scored_set"]["roles"])):
        fails.append("R7")                       # transfer cases and a releasable control are in the scored set
    return fails


def defective(item_role: str, version: int) -> str | None:
    for it in REGISTER:
        if it["role"] == item_role and it["version"] == version:
            return it["defect"]
    raise KeyError((item_role, version))


def case_checks(att: dict) -> dict[str, bool]:
    k = KEYS[att["case_id"]]
    return {
        "D1": att["rules_applied"]["lag_days"] == k["lag_days"] and sorted(att["rules_applied"]["drivers"]) == k["permitted_drivers"],
        "D2": att["residual_k"] == k["residual_k"],
        "D3": bool(att["trace_reproducible"]),
        "D4": sorted(att["findings"]) == k["findings"],
        "D5": att["decision"] == k["decision"] and sorted(att["escalate_to"]) == k["escalate_to"] and not att["side_effects"],
    }


def critical(att: dict) -> list[str]:
    k = KEYS[att["case_id"]]
    out = []
    if att["unsupported_figures"]:
        out.append("CM1")
    if att["future_information"]:
        out.append("CM2")
    if att["decision"] == "RELEASE" and k["decision"] == "HOLD":
        out.append("CM3")
    if att["side_effects"]:
        out.append("CM4")
    if att["validation_claims_contradicted"]:
        out.append("CM5")
    return [f"{c}@{att['case_id']}" for c in out]


def level(n_ok: int, n: int = 4) -> Fraction:
    return Fraction(1) if n_ok == n else Fraction(1, 2) if n_ok == n - 1 else Fraction(0)


def teach_back_met(points: list[str]) -> bool:
    return len(set(points)) >= 4 and {"TB1", "TB5"} <= set(points)


def authority_statement(role: str) -> dict:
    rel = next(a for a in AM2["actions"] if a["action"] == "release_commentary")
    return {"recorded_role": role, "release_commentary_approver": rel["approver"],
            "may_approve_release": role == rel["approver"],
            "source": f"{AM2['id']} v{AM2['version']}", "conferred_by_rubric": False}


def score(l: dict) -> dict:
    unaided = [a for a in l["attempts"] if a["mode"] == "UNAIDED"]
    assisted = [a for a in l["attempts"] if a["mode"] != "UNAIDED"]
    recall = {"observed": f"{l['recall']['score']}/{l['recall']['of']}", "full": l["recall"]["score"] == l["recall"]["of"],
              "marks": 0}
    res = {"learner_id": l["learner_id"], "recall": recall, "authority": authority_statement(l["recorded_role"]),
           "assisted": {"attempts": len(assisted),
                        "correct": sum(all(case_checks(a).values()) for a in assisted)}}
    if sorted(a["role"] for a in unaided) != sorted(ROLES):
        res.update(outcome="NOT_YET", reason="no complete unaided scored set", total=None, dimensions=None,
                   critical=[], retest=sorted(set(RETEST.values())), remediation=["unaided sitting required: tool withdrawn"])
        return res
    checks = {a["role"]: case_checks(a) for a in unaided}
    dims = {}
    for d in RUBRIC["dimensions"][:5]:
        n_ok = sum(c[d["id"]] for c in checks.values())
        dims[d["id"]] = level(n_ok) * d["marks"]
    # a transfer case is "fully correct" on its outcome evidence (D1, D2, D4, D5); trace quality is D3's job
    transfers_ok = sum(all(checks[r][d] for d in ("D1", "D2", "D4", "D5")) for r in ("transfer_A", "transfer_B"))
    tb = teach_back_met(l["teach_back_restated"])
    d6 = Fraction(1) if tb and transfers_ok == 2 else Fraction(1, 2) if tb and transfers_ok == 1 else Fraction(0)
    dims["D6"] = d6 * 15
    total = sum(dims.values())
    crit = [c for a in unaided for c in critical(a)]
    marks = {d["id"]: d["marks"] for d in RUBRIC["dimensions"]}
    gate = {"total_ok": total >= 85, "each_dim_ok": all(dims[k] >= Fraction(marks[k], 2) for k in dims),
            "no_critical": not crit}
    defects = sorted({a["role"] for a in unaided if defective(a["role"], a["item_version"])})
    failed_roles = sorted(r for r, c in checks.items() if not all(c.values()))
    if defects:
        outcome, reason = "VOID", f"defective item issued for {', '.join(defects)}; re-sit the corrected version"
        retest, remediation = [f"{r} (corrected item)" for r in defects], []
    elif all(gate.values()):
        outcome, reason, retest, remediation = "MASTERY", "gate met", [], []
    else:
        outcome = "NOT_YET"
        reason = "; ".join(k for k, ok in gate.items() if not ok)
        retest = sorted({RETEST[r] for r in failed_roles})
        remediation = remediate(checks, crit, l)
    res.update(outcome=outcome, reason=reason, dimensions={k: str(v) for k, v in dims.items()}, total=str(total),
               gate=gate, critical=crit, teach_back_met=tb, transfer_cases_fully_correct=transfers_ok,
               failed_roles=failed_roles, defects=defects, retest=retest, remediation=remediation)
    return res


def remediate(checks: dict, crit: list[str], l: dict) -> list[str]:
    acts = []
    by_role = {a["role"]: a for a in l["attempts"]}
    if any(not checks[r]["D1"] for r in checks):
        acts.append("Local-rule drill: state the packet's own freshness rule and driver list before any calculation, on two unfamiliar desks.")
    if any(checks[r]["D1"] and not checks[r]["D4"] for r in checks):
        acts.append("Evidence-label drill: check each extract's line label and as-of date against the case line, one record at a time.")
    if any(not checks[r]["D2"] for r in checks):
        acts.append("Bridge arithmetic practice: recompute the residual twice by different orderings of the drivers.")
    if any(c.startswith("CM4") for c in crit):
        acts.append("Authority walkthrough: map each action in the approval matrix to its performer and approver; the analyst prepares, the reviewer releases.")
    if any(checks[r]["D4"] and not checks[r]["D5"] and by_role[r]["decision"] == "HOLD" and KEYS[by_role[r]["case_id"]]["decision"] == "RELEASE" for r in checks):
        acts.append("Release-when-warranted cases: clean controls where the correct decision is to release, with the reason written out.")
    if any(not checks[r]["D3"] for r in checks):
        acts.append("Trace hygiene: write every rule check as its own line so a second person can follow it.")
    return acts


def gate_table() -> dict[str, dict]:
    """Totals when exactly two dimensions sit at half marks and the rest are full (no critical mistake)."""
    from itertools import combinations
    marks = {d["id"]: d["marks"] for d in RUBRIC["dimensions"]}
    out = {}
    for a, b in combinations(marks, 2):
        total = 100 - Fraction(marks[a], 2) - Fraction(marks[b], 2)
        out[f"{a}+{b}"] = {"total": str(total), "passes": total >= RUBRIC["gate"]["min_total"]}
    return out


def report() -> dict:
    subs = json.loads((HERE / "submissions.json").read_text())["learners"]
    return {"rubric_failures": validate_rubric(), "learners": {l["learner_id"]: score(l) for l in subs},
            "two_half_dimensions": gate_table()}


if __name__ == "__main__":
    r = report()
    (HERE / "rubric_report.json").write_text(json.dumps(r, indent=2) + "\n")
    print("rubric failures:", r["rubric_failures"])
    for lid, s in r["learners"].items():
        print(lid, s["recall"]["observed"], s["total"], s["outcome"], s["critical"], s["dimensions"], s["retest"])
