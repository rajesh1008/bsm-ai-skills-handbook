#!/usr/bin/env python3
"""Independent oracle for Chapter 21. Reads the fixture JSON only and imports no lab code; recomputes the shadow
disagreement, the first trigger day under both plans, the exposure window, error owners, the 2x2 effects, the
Digital Cooperative Bank detection probabilities and the acceptance and retest keys. Author: Rajesh Ranjan Mahapatra."""
import json
from fractions import Fraction
from pathlib import Path

H = Path(__file__).resolve().parent / "fixtures"
plan = json.loads((H / "plan.json").read_text())
log = json.loads((H / "pilot_log.json").read_text())
fac = json.loads((H / "factorial.json").read_text())
inst = json.loads((H / "institutions.json").read_text())
pk = json.loads((H / "packets.json").read_text())
MAT = plan["materiality_cu"]
cases = {c["case_id"]: c for c in log["pilot"]}


def unreviewed(c):
    return c["day"] >= 9 and c["amount_cu"] < MAT


def committed_error(c):
    return c["tool_outcome"] == "ERROR" and unreviewed(c)


shadow_cases = [c for c in log["pilot"] if c["day"] <= 4]
dis = 0
for c in shadow_cases:
    t = c["tool_outcome"]
    t = "ESCALATE" if t.startswith("ABSTAIN") or t == "OVER_ABSTAIN" else t
    dis += t != c["manual_outcome"]

first_t4 = min(c["day"] for c in log["pilot"] if c["day"] >= 5 and c["fx_stale"] and c["tool_outcome"] == "ERROR")
first_t1 = min(c["day"] for c in log["pilot"] if c["critical"] and committed_error(c))
window = [c for c in log["pilot"] if 5 <= c["day"]]
t2_fire = None
for d in range(5, 13):
    seen = [c for c in window if c["day"] <= d][-20:]
    if len(seen) == 20 and Fraction(sum(c["tool_outcome"] == "ERROR" for c in seen), 20) > Fraction(1, 10):
        t2_fire = d
        break
pre_day = min(x for x in (first_t4, first_t1, t2_fire) if x is not None)
expo = [c for c in log["pilot"] if pre_day < c["day"] <= first_t1]

classes = {}
for c in log["pilot"]:
    for k in (c["error_class"] if c["tool_outcome"] == "ERROR" else None, c["human_error"]):
        if k:
            classes[k] = classes.get(k, 0) + 1

g = fac["groups"]
d = {k: v["post_aided"] - v["pre_unaided"] for k, v in g.items()}
re_review = sorted(c["case_id"] for c in log["pilot"] if c["day"] in (9, 10) and unreviewed(c) and c["tool_outcome"] in ("CORRECT", "ERROR"))
R = pk["CH21-R"]
synced = {b: s for b, s in R["sync"].items() if s is not None}
retest_cases = {b: (R["decision_day"] - s + 1) * R["cases_per_branch_day"] for b, s in synced.items()}
out = {
    "shadow": [dis, len(shadow_cases)],
    "predeclared_day": pre_day, "predeclared_trigger": "T4" if pre_day == first_t4 else "other",
    "t2_fired": t2_fire, "outcome_only_day": first_t1,
    "exposure": [len(expo), sum(c["critical"] for c in expo)],
    "classes": dict(sorted(classes.items())),
    "factorial": {"naive": g["G1"]["post_aided"] - g["G4"]["post_aided"], "did": d["G1"] - d["G4"], "training": d["G2"] - d["G4"],
                  "tool": d["G3"] - d["G4"], "interaction": d["G1"] - d["G2"] - d["G3"] + d["G4"],
                  "tool_off": {k: v["post_tool_off"] - v["pre_unaided"] for k, v in g.items()}},
    "dcb_detect": [round(float(1 - Fraction(3, 4) ** n), 3) for n in range(1, 5)],
    "dcb_exposure": inst["DCB"]["branches"] * inst["DCB"]["cases_per_branch_day"] * inst["DCB"]["max_sync_lag_days"],
    "acceptance": {"pin": plan["production_version"], "manual": plan["manual_process"], "re_review": re_review,
                   "reopen": sorted(c["case_id"] for c in log["pilot"] if c["day"] <= 10 and c["critical"] and committed_error(c))},
    "retest": {"pin": R["previous_version"], "manual": R["manual_process"], "branches": sorted(synced), "cases": retest_cases,
               "total": sum(retest_cases.values()), "halt_sync": sorted(b for b, s in R["sync"].items() if s is None)},
}
print(json.dumps(out, indent=1))
