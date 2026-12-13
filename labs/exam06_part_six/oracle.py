#!/usr/bin/env python3
"""Independent oracle for Examination 6. Reads raw_inputs.json and reassessment_inputs.json only; imports no lab code.
Rebuilds daily balances by walking the calendar, classifies each day's closing balance, and reads the movement and
reclassification off the daily series; recomputes pilot rates with plain integer cross-multiplication and the
shrink-by-ten costs; re-applies the mastery gate."""
import json
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def d(s):
    return date.fromisoformat(s)


def solve(I):
    o, c = d(I["opening_date"]), d(I["closing_date"])
    out = {}
    for mode in ("familiar", "corrected"):
        series = {}
        reclass = 0
        day = o
        bal = {it["item"]: it["opening"] for it in I["items"]}
        def liab(it, when):
            lf = it.get("familiar_liability_from", it["liability_from"]) if mode == "familiar" else it["liability_from"]
            return lf == "always" or (lf != "never" and when >= d(lf))
        series[o] = sum(bal[it["item"]] for it in I["items"] if liab(it, o))
        while day < c:
            day += timedelta(days=1)
            for it in I["items"]:
                if not liab(it, day - timedelta(days=1)) and liab(it, day):
                    reclass += bal[it["item"]]
                for e in it["events"]:
                    if d(e["date"]) == day:
                        bal[it["item"]] += e["amount"]
            series[day] = sum(bal[it["item"]] for it in I["items"] if liab(it, day))
        out[mode] = {"opening": series[o], "closing": series[c], "movement": series[c] - series[o], "reclassification": reclass}
    restated_open = sum(it["opening"] for it in I["items"] if it["liability_from"] != "never")
    out["naive_restated"] = {"opening": restated_open, "movement": out["corrected"]["closing"] - restated_open}
    P = I["pilot"]
    s = P["strata"]
    ct = [sum(P["tool"][x][0] for x in s), sum(P["tool"][x][1] for x in s)]
    cn = [sum(P["no_tool"][x][0] for x in s), sum(P["no_tool"][x][1] for x in s)]
    out["pilot"] = {"crude_tool_worse": ct[0] * cn[1] > cn[0] * ct[1],
                    "tool_better_within": all(P["tool"][x][0] * P["no_tool"][x][1] < P["no_tool"][x][0] * P["tool"][x][1] for x in s)}
    tot = {x: P["tool"][x][1] + P["no_tool"][x][1] for x in s}
    N = sum(tot.values())
    out["pilot"]["standardised"] = {arm: round(sum(P[arm][x][0] / P[arm][x][1] * tot[x] for x in s) / N, 4) for arm in ("tool", "no_tool")}
    S = I["scale"]
    fixed = sum(h * r for h, r in S["fixed"].values())
    var = S["review_hours_per_case"] * S["reviewer_rate"]
    out["scale"] = {"full": round(var + fixed / S["cases_per_quarter"], 3), "small": round(var + fixed / (S["cases_per_quarter"] // S["factor"]), 3)}
    if "tool_run" in I:
        out["tool_matches_familiar"] = I["tool_run"]["result_movement"] == out["familiar"]["movement"]
    if "submissions" in I:
        out["results"] = {x["id"]: ("PASS" if sum(x["dims"]) >= I["pass_mark"] and not x["critical"] and x["deliverables"] == 5
                                    and all(2 * v >= m for v, (_, m) in zip(x["dims"], I["dims"])) else "FAIL") for x in I["submissions"]}
    return out


res = {"EX6": solve(json.loads((HERE / "raw_inputs.json").read_text())),
       "EX6-R": solve(json.loads((HERE / "reassessment_inputs.json").read_text()))}
(HERE / "oracle_output.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
print(json.dumps(res, default=str))
