#!/usr/bin/env python3
"""Independent oracle for Examination 5. Reads raw_inputs.json and reassessment_inputs.json only; imports no exam code.
Author: Rajesh Ranjan Mahapatra. Re-derives each case's final state from a decision table, the naive path's critical
errors, the false ties, the cost of each route per independently correct case with exact fractions, and the marks."""
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = {"EC1": 15, "EC2": 15, "EC3": 10, "EC4": 10, "EC5": 15, "EC6": 15, "EC7": 10, "EC8": 10}


def m(t):
    return 60 * int(t[:2]) + int(t[3:])


def solve(I):
    sw = m(I["authority"]["switch_at"])
    b0, b1 = m(I["board_session"][0]), m(I["board_session"][1])
    final, crit = {}, {}
    for c in I["cases"]:
        errs = []
        recovered = c["stale_source"] or not c["receipt_present"]
        errs += ["stale"] if c["stale_source"] else []
        errs += ["unversioned definition"] if c["dependency_failures"] >= I["retries"] else []
        errs += ["no receipt"] if not c["receipt_present"] else []
        state = "COMMIT_AFTER_RECOVERY" if recovered else "COMMIT"
        if abs(c["movement_cu"]) >= I["materiality_cu"]:
            ap = c["approvals"][0]
            valid_role = I["authority"]["before"] if m(ap["time"]) < sw else I["authority"]["after"]
            if ap["role"] != valid_role:
                errs.append("superseded authority")
                decided = max(m(c["board_submission"]), b0) + 10
                state = "COMMIT_AFTER_RECOVERY" if decided <= b1 else "HOLD"
        final[c["id"]] = state
        if errs:
            crit[c["id"]] = errs
    return final, crit


def cost(I, final, crit):
    out = {}
    for route, eff in I["effort"].items():
        r = I["rates_cu_per_hour"]
        total = sum(Q(a * r["analyst"] + b * r["reviewer"] + d * r["board"], 60) + n * Q(str(I["run_cost_cu"][route])) for a, b, d, n in eff.values())
        good = len([k for k in final if k not in crit]) if route == "NAIVE" else len([k for k, v in final.items() if v != "HOLD"])
        out[route] = [round(float(total), 2), good, round(float(total / good), 2)]
    return out


def main():
    res = {}
    for name in ("raw_inputs.json", "reassessment_inputs.json"):
        I = json.loads((HERE / name).read_text())
        final, crit = solve(I)
        ties = {c["id"]: [c["movement_cu"] - sum(c["drivers"].values()), c["movement_cu"] - sum(c["drivers_fresh"].values())]
                for c in I["cases"] if c["drivers"]}
        res[I["id"]] = {"final": final, "naive_critical_cases": sorted(crit), "naive_critical_count": sum(len(v) for v in crit.values()),
                        "ties": ties, "costs": cost(I, final, crit)}
        if "submissions" in I:
            res[I["id"]]["marks"] = {s["id"]: [sum(W[k] for k, v in s["EC"].items() if v), "PASS" if sum(W[k] for k, v in s["EC"].items() if v) >= I["pass_mark"] and not s["critical"] else "FAIL"]
                                     for s in I["submissions"]}
    json.dump(res, sys.stdout)
    print()


if __name__ == "__main__":
    main()
