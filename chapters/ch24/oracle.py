#!/usr/bin/env python3
"""Independent oracle for Chapter 24. Reads fixtures/*.json only; imports no lab code. Author: Rajesh Ranjan Mahapatra.
Re-derives reference dispositions by an ordered rule table, recomputes Fleiss' kappa from category-proportion
matrices, re-tallies the office-hours log and support coverage, and marks consistency on the ambiguous response."""
import json
from fractions import Fraction as Q
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
J = lambda n: json.loads((FX / f"{n}.json").read_text())
ORDER = [("CR1", lambda r: bool(r["stale_evidence"] or r["missing_evidence"]), "FAIL"),
         ("CR2", lambda r: not r["reconciles"], "FAIL"),
         ("CR3", lambda r: bool(r["unresolved_term"]), "HOLD"),
         ("CR4", lambda r: not (r["definition_versioned"] and r["conclusion_within_evidence"]), "REVISE"),
         ("CR5", lambda r: True, "PASS")]


def disp(r):
    for rule, test, out in ORDER:
        if test(r):
            return out


def kappa(scores):
    cats = sorted({v for row in scores.values() for v in row.values()} | {"PASS", "REVISE", "FAIL", "HOLD"})
    rows = [[sum(1 for v in row.values() if v == c) for c in cats] for row in scores.values()]
    n = sum(rows[0])
    N = len(rows)
    agree = Q(sum(sum(x * x for x in row) - n for row in rows), N * n * (n - 1))
    col = [Q(sum(row[j] for row in rows), N * n) for j in range(len(cats))]
    chance = sum(p * p for p in col)
    return round(float((agree - chance) / (1 - chance)), 3), round(float(agree), 3)


def main():
    pre, post = J("pre_scores"), J("post_scores")
    cal = {r["id"]: disp(r) for r in J("calibration_set")}
    fr = {r["id"]: disp(r) for r in J("fresh_set")}
    trainers = J("trainers")
    acc = lambda S, ref: {t: round(sum(S[i][t] == ref[i] for i in S) / len(S), 3) for t in trainers}
    oh = J("office_hours")
    qs = oh["questions"]
    rate = Q(len(qs), oh["learners"] * oh["weeks"])
    cov = {}
    for code, I in J("institutions").items():
        need = rate * I["learners"] * oh["minutes_per_question"]
        have = I["trainers"] * I["trainer_minutes_week"] + I["champions"] * I["champion_minutes_week"]
        cov[code] = round(float(have / need), 3)
    A = J("ambiguous")["CH24-A"]
    consistent = lambda sc: sorted(t for t in trainers if sc["AMB-01a"][t] == sc["AMB-01b"][t])
    pk, po = kappa(pre)
    qk, qo = kappa(post)
    ex = J("explanations")
    out = {"reference_calibration": cal, "reference_fresh": fr,
           "pre": {"kappa": pk, "observed": po, "accuracy": acc(pre, cal)},
           "post": {"kappa": qk, "observed": qo, "accuracy": acc(post, fr)},
           "nm02_pass_votes_pre": sum(v == "PASS" for v in pre["NM-02"].values()),
           "adequate_explanations": sorted(t for t, e in ex.items() if e["names_evidence"] == "EV-DEP-0614" and e["cites_rule"] == "CR1"),
           "office": {"questions": len(qs), "terms": sum(q["kind"] == "term" for q in qs),
                      "breaches": [q["id"] for q in qs if q["kind"] == "term" and q["days"] is not None and q["days"] > oh["sla_days"]["path_total"]],
                      "open": [q["id"] for q in qs if q["resolved_by"] is None]},
           "coverage": cov,
           "ambiguous": {"consistent_pre": consistent(A["pre_scores"]), "consistent_post": consistent(A["post_scores"]),
                         "hold_both_post": sorted(t for t in trainers if A["post_scores"]["AMB-01a"][t] == A["post_scores"]["AMB-01b"][t] == "HOLD"),
                         "driver_gap_cu": abs(A["driver_cu"]["stable retail reading"] - A["driver_cu"]["operational reading"])},
           "retest": {"driver_gap_cu": abs(J("ambiguous")["CH24-R"]["driver_cu"]["shares reading"] - J("ambiguous")["CH24-R"]["driver_cu"]["deposits reading"])}}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
