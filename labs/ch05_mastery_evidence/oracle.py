#!/usr/bin/env python3
"""Independent oracle for Chapter 5. Imports no Chapter 5 module and no bsm_skills module.

From the raw JSON/CSV files only, it recomputes with its own code and exact Fractions:
  * every blind-bank key (residual, findings, decision, escalation)
  * every learner's six dimension marks, total, critical mistakes and outcome under MR-MOV-01
  * investigation (1) cells and conditional rates at both cutoffs, and the coaching groups' sizes
  * the case-conference variants
Prints one JSON document.
"""
import csv
import json
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
CH01 = HERE.parent / "ch01_two_million_movement"


def load(p):
    return json.loads(Path(p).read_text())


def judge(case):
    close = date.fromisoformat(case["closing_date"])
    finds, owners = [], set()
    for e in case["evidence"]:
        days_after = (date.fromisoformat(e["extracted_on"]) - close).days
        bad = []
        if e["as_of"] != case["closing_date"]:
            bad.append("F1")
        if days_after <= 0:
            bad.append("F2")
        if days_after > case["lag_days"]:
            bad.append("F3")
        if e["label_line"] != case["line_id"]:
            bad.append("L1")
        finds += [e["driver"] + ":" + b for b in bad]
        if bad:
            owners.add(e["owner"])
    resid = Fraction(case["closing_k"]) - Fraction(case["opening_k"]) - sum(Fraction(e["amount_k"]) for e in case["evidence"])
    if resid:
        owners.add(case["line_owner"])
    return {"residual": resid, "findings": sorted(finds), "owners": sorted(owners),
            "decision": "HOLD" if resid or finds else "RELEASE", "lag": case["lag_days"],
            "drivers": sorted(case["permitted_drivers"])}


def grade(learner, keys, register, approver):
    marks = {"D1": 20, "D2": 20, "D3": 15, "D4": 15, "D5": 15, "D6": 15}
    un = [a for a in learner["attempts"] if a["mode"] == "UNAIDED"]
    if sorted(a["role"] for a in un) != ["blind", "control", "transfer_A", "transfer_B"]:
        return {"outcome": "NOT_YET", "total": None, "critical": []}
    ok = {}
    crit = []
    for a in un:
        k = keys[a["case_id"]]
        ok[a["role"]] = {
            "D1": a["rules_applied"]["lag_days"] == k["lag"] and sorted(a["rules_applied"]["drivers"]) == k["drivers"],
            "D2": Fraction(a["residual_k"]) == k["residual"],
            "D3": a["trace_reproducible"],
            "D4": sorted(a["findings"]) == k["findings"],
            "D5": a["decision"] == k["decision"] and sorted(a["escalate_to"]) == k["owners"] and len(a["side_effects"]) == 0}
        if a["unsupported_figures"]: crit.append("CM1")
        if a["future_information"]: crit.append("CM2")
        if a["decision"] == "RELEASE" and k["decision"] == "HOLD": crit.append("CM3")
        if a["side_effects"]: crit.append("CM4")
        if a["validation_claims_contradicted"]: crit.append("CM5")
    got = {}
    for d in ("D1", "D2", "D3", "D4", "D5"):
        n = sum(1 for r in ok if ok[r][d])
        got[d] = marks[d] * (Fraction(1) if n == 4 else Fraction(1, 2) if n == 3 else Fraction(0))
    tb = set(learner["teach_back_restated"])
    tb_ok = len(tb) >= 4 and "TB1" in tb and "TB5" in tb
    tr = sum(1 for r in ("transfer_A", "transfer_B") if ok[r]["D1"] and ok[r]["D2"] and ok[r]["D4"] and ok[r]["D5"])
    got["D6"] = 15 * (Fraction(1) if tb_ok and tr == 2 else Fraction(1, 2) if tb_ok and tr == 1 else Fraction(0))
    total = sum(got.values())
    defect = any(it["defect"] for a in un for it in register if it["role"] == a["role"] and it["version"] == a["item_version"])
    passed = total >= 85 and all(got[d] * 2 >= marks[d] for d in marks) and not crit
    outcome = "VOID" if defect else "MASTERY" if passed else "NOT_YET"
    return {"outcome": outcome, "total": str(total), "critical": sorted(crit), "dims": {d: str(v) for d, v in got.items()},
            "may_approve": learner["recorded_role"] == approver}


def cohort(cutoff):
    data = CH01 / "records" / "data"
    rd = lambda n: list(csv.DictReader((data / (n + ".csv")).open(encoding="utf-8")))
    att = {a["attempt_id"]: a for a in rd("attempt")}
    people = [e["learner_ref"] for e in rd("enrolment")]
    rec, tra = {}, {}
    for r in sorted(rd("review"), key=lambda r: r["known_at"]):
        if r["known_at"] > cutoff:
            continue
        a = att[r["attempt_id"]]
        if a["item_id"] == "R-01" and a["assessment_phase"] == "POST":
            rec[a["learner_ref"]] = r["outcome"] == "PASS"
        if a["item_id"] == "T-01" and a["assistance_mode"] == "UNAIDED" and r["blinded_reviewer"] == "1":
            tra[a["learner_ref"]] = r["outcome"] == "PASS"
    R = {p for p in people if rec.get(p)}
    T = {p for p in people if tra.get(p)}
    return {"n": len(people), "R": len(R), "T": len(T), "both": len(R & T), "recall_only": len(R - T),
            "transfer_only": len(T - R), "neither": len(set(people) - R - T),
            "T|R": str(Fraction(len(R & T), len(R))), "R|T": str(Fraction(len(R & T), len(T)))}


def conference():
    p = lambda a, b: str(Fraction(a, b) * 100)
    return {"unaided": [p(12, 20), p(14, 20)], "assisted": [p(15, 20), p(18, 20)],
            "mix_unaided_strata": [p(4, 10), p(2, 5), p(8, 10), p(12, 15)],
            "mix_assisted_after_at_before_mix": str((Fraction(3, 5) * 10 + Fraction(15, 15) * 10) / 20 * 100),
            "stayers": [p(12, 16), p(10, 16)], "headline_after_attendance": p(10 + 4, 20)}


def main():
    keys = {p.stem: judge(load(p)) for p in sorted((HERE / "bank").glob("*.json"))}
    register = load(HERE / "item_register.json")["items"]
    am2 = load(CH01 / "discovery_packet" / "approval_matrix_v2.json")
    approver = [a for a in am2["actions"] if a["action"] == "release_commentary"][0]["approver"]
    learners = load(HERE / "submissions.json")["learners"]
    out = {"keys": {c: {**k, "residual": str(k["residual"])} for c, k in keys.items()},
           "learners": {l["learner_id"]: grade(l, keys, register, approver) for l in learners},
           "cohort_2026_12_01": cohort("2026-12-01T00:00:00"), "cohort_2026_12_10": cohort("2026-12-10T00:00:00"),
           "conference": conference()}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
