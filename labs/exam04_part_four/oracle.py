#!/usr/bin/env python3
"""Independent oracle for Examination 4. Reads raw_inputs.json and reassessment_inputs.json only and imports no
examination code. Recomputes, by a different route (per-learner point totals in integers, a pair-enumeration kappa),
the leaked items, the four pass counts and the interaction, the rerun agreement and pass list, the attrition bounds,
the regraded assistant rates and the certification list.
Run: python3 labs/exam04_part_four/oracle.py"""
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def solve(name):
    X = json.loads((HERE / name).read_text())
    leaked = [i for i in X["items"] if X["item_artefacts"][i] in set(X["exposure_register"])]
    pos = {it: n for n, it in enumerate(X["items"])}
    done = [l for l in X["learners"] if l["post"]]

    def passes(drop_leaks, version):
        val = X["rubric"][version]
        use = [it for it in X["items"] if not (drop_leaks and it in leaked)]
        out = []
        for l in done:
            pts = sum(val[l["post"][pos[it]]] for it in use)
            if pts * 100 >= X["pass_mark"] * 10 * len(use):
                out.append(l["id"])
        return out
    grid = {(dl, v): passes(dl, v) for dl, v in product((False, True), ("v1.1", "v1.0"))}
    n = {k: len(v) for k, v in grid.items()}
    inter = n[(False, "v1.1")] - n[(False, "v1.0")] - n[(True, "v1.1")] + n[(True, "v1.0")]
    R = X["rerun"]
    who = sorted(R["REV-C"])
    pairs = [(R["REV-C"][i] >= X["pass_mark"], R["REV-D"][i] >= X["pass_mark"]) for i in who]
    agree = Fraction(sum(1 for a, b in pairs if a == b), len(pairs))
    chance = Fraction(0)
    for cat in (True, False):
        chance += Fraction(sum(1 for a, _ in pairs if a == cat), len(pairs)) * Fraction(sum(1 for _, b in pairs if b == cat), len(pairs))
    kappa = (agree - chance) / (1 - chance)
    final = {i: R["adjudicated"].get(i, {"score": R["REV-C"][i]})["score"] for i in who}
    rerun_pass = sorted(i for i in who if final[i] >= X["pass_mark"])
    enrolled, missing = len(X["learners"]), len(X["learners"]) - len(done)
    A = X["assistant"]
    rows = [list(r) for r in A["vendor_final_number_ok"]]
    for k in A["trace_violations"]:
        t, j = k.split("|")
        rows[A["tasks"].index(t)][int(j) - 1] = 0
    return {"leaked": leaked,
            "pass_counts": [n[(False, "v1.1")], n[(True, "v1.1")], n[(False, "v1.0")], n[(True, "v1.0")]], "interaction": inter,
            "kappa": str(kappa), "rerun_pass": rerun_pass,
            "bounds": [round(len(rerun_pass) / enrolled, 3), round((len(rerun_pass) + missing) / enrolled, 3)],
            "assistant_graded": [str(Fraction(sum(1 for r in rows if 1 in r), len(rows))), str(Fraction(sum(1 for r in rows if 0 not in r), len(rows))),
                                 str(Fraction(sum(map(sum, rows)), 3 * len(rows)))],
            "certify": sorted(set(rerun_pass) & set(grid[(True, "v1.0")]))}


if __name__ == "__main__":
    print(json.dumps({"EX4": solve("raw_inputs.json"), "EX4-R": solve("reassessment_inputs.json")}, indent=1))
