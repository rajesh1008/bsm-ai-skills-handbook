#!/usr/bin/env python3
"""Independent oracle for Chapter 26. Reads fixtures/*.json only; imports no lab code. Author: Rajesh Ranjan Mahapatra.
Recomputes role hours by an explicit sum, re-derives each design's violations from a person-by-role incidence table,
re-certifies learners by an ordered decision table, recomputes per-language release, pooled evaluation and blind
coverage, and keys the CH26-A and CH26-R challenges."""
import json
from fractions import Fraction as Q
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
J = lambda n: json.loads((FX / f"{n}.json").read_text())


def verdict(l):
    table = [(lambda x: x["assessor"] is None or x["reviewer"] is None, "HOLD"),
             (lambda x: x["critical_error"], "NOT_CERTIFIED"),
             (lambda x: x["assessor"] == x["reviewer"] == "PASS", "CERTIFY"),
             (lambda x: x["assessor"] == x["reviewer"], "NOT_CERTIFIED"),
             (lambda x: x.get("adjudicated") == "PASS", "CERTIFY"),
             (lambda x: x.get("adjudicated") == "FAIL", "NOT_CERTIFIED"),
             (lambda x: True, "HOLD")]
    for test, out in table:
        if test(l):
            return out


def main():
    L = J("learners")
    nd = sum(1 for l in L if l["assessor"] and l["reviewer"] and l["assessor"] != l["reviewer"])
    fmt = J("small_roster")["small_format"]
    hours = {"TRAINER": Q(fmt["sessions"]) * Q(str(fmt["session_hours"])), "ASSESSOR": Q(3, 4) * len(L), "BLIND_REVIEWER": Q(3, 4) * len(L),
             "ADJUDICATOR": Q(1, 2) * nd, "DEFINITION_OWNER": Q(1), "SKILL_OWNER": Q(3), "RELEASE_APPROVER": Q(1)}
    roster = J("small_roster")["people"]
    designs = {}
    for k, d in J("designs").items():
        a = d["assign"]
        persons = {}
        for role, who in a.items():
            persons.setdefault(who, set()).add(role)
        v = set()
        for who, rs in persons.items():
            if {"BLIND_REVIEWER", "TRAINER"} <= rs: v.add("C1")
            if {"BLIND_REVIEWER", "ASSESSOR"} <= rs: v.add("C2")
            if {"RELEASE_APPROVER", "SKILL_OWNER"} <= rs: v.add("C3")
            if "ADJUDICATOR" in rs and rs & {"ASSESSOR", "BLIND_REVIEWER"}: v.add("C6")
            if sum(hours[r] for r in rs) > Q(str(roster[who]["hours"])): v.add("C5")
        if d["certification_rule"] != "evidence": v.add("C7")
        designs[k] = sorted(v)
    m = J("multi_desk")
    multi_total = (m["sessions"] * Q(str(m["session_hours"])) * m["trainers"] + 2 * Q(3, 4) * m["learners"] + Q(1, 2) * Q(m["disagreement_rate"]) * m["learners"]
                   + 5 + Q(1, 4) * m["learners"] * m["sessions"])
    ml = J("multilingual")
    rel = {}
    for code, d in ml["desks"].items():
        ok = d["eval_passes"] >= 10 and d["critical"] == 0 and d["terms_mapped"] == ml["glossary_terms"] and d["fluent_reviewers"] >= 2
        rel[code] = "RELEASE" if ok else "HOLD"
    pooled = Q(sum(d["eval_passes"] for d in ml["desks"].values()), sum(d["eval_cases"] for d in ml["desks"].values()))
    cov = {k: round(float(Q(str(I["independent_reviewer_hours"])) / (Q(3, 4) * I["learners"])), 3) for k, I in J("institutions").items()}
    cp = J("calibration_pair")
    n = len(cp["key"])
    agree = sum(1 for i in range(n) if cp["P1"][i] == cp["R-FIN"][i])
    cats = set(cp["P1"]) | set(cp["R-FIN"])
    chance = sum(Q(cp["P1"].count(c) * cp["R-FIN"].count(c), n * n) for c in cats)
    kap = (Q(agree, n) - chance) / (1 - chance)
    pair = {"agree": agree, "kappa": round(float(kap), 3), "p1_correct": sum(1 for i in range(n) if cp["P1"][i] == cp["key"][i]),
            "rfin_correct": sum(1 for i in range(n) if cp["R-FIN"][i] == cp["key"][i])}
    ch = J("challenge")
    out = {"pair": pair, "small_hours": {k: float(v) for k, v in hours.items()}, "small_total": float(sum(hours.values())), "multi_total": float(multi_total),
           "violations": designs, "evidence": {l["id"]: verdict(l) for l in L},
           "attendance": {l["id"]: ("CERTIFY" if l["attendance"] >= 0.8 and l["recall"] >= 0.8 else "NOT_CERTIFIED") for l in L},
           "release": rel, "pooled": [pooled.numerator, pooled.denominator], "pooled_rate": round(float(pooled), 3), "coverage": cov,
           "challenge": {k: {l["id"]: verdict(l) for l in ch[k]["learners"]} for k in ("CH26-A", "CH26-R")}}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
