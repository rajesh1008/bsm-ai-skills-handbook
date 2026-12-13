"""Independent oracle for the Chapter 10 lab. Reads the JSON cases, crosswalk, lesson and cohort and recomputes the
teaching-fixture bridge, the DCB assessment key, route minutes, cohort marks and the exact two-sided Fisher p-value
by enumerating tables with its own factorial arithmetic. Imports nothing from the lab.
Run: python3 labs/ch10_mixed_cohort/oracle.py
"""
import json
import os
from fractions import Fraction

D = os.path.dirname(os.path.abspath(__file__))
fx = json.load(open(os.path.join(D, "cases", "teaching_fixture.json")))
dcb = json.load(open(os.path.join(D, "cases", "dcb_november.json")))
xw = json.load(open(os.path.join(D, "cases", "dcb_crosswalk.json")))
les = json.load(open(os.path.join(D, "lesson.json")))
coh = json.load(open(os.path.join(D, "cohort.json")))

NEUTRAL = {"new placement": +1, "maturity": -1, "early withdrawal": -1, "interest capitalised": +1, "reclassification out": -1}
LOCAL = {t["local"]: t["direction"] for t in xw["terms"] if t["direction"] is not None}


def run(opening, rows, dedupe=True, posted=True):
    seen, bal = set(), opening
    drivers = {}
    for r in rows:
        if dedupe and r["tx"] in seen:
            continue
        seen.add(r["tx"])
        if posted and r["status"] != "posted":
            continue
        s = NEUTRAL.get(r["type"], LOCAL.get(r["type"])) * r["amount"]
        drivers[r["type"]] = drivers.get(r["type"], 0) + s
        bal += s
    return bal, drivers


def fact(n):
    out = 1
    for i in range(2, n + 1):
        out *= i
    return out


def hyper(x, r1, r2, c1):
    return Fraction(fact(r1) * fact(r2) * fact(c1) * fact(r1 + r2 - c1),
                    fact(r1 + r2) * fact(x) * fact(r1 - x) * fact(c1 - x) * fact(r2 - c1 + x))


out = {}
out["fixture_closing"], _ = run(fx["opening"], fx["rows"])
out["dcb_closing"], out["dcb_drivers"] = run(dcb["opening"], dcb["rows"])
out["dcb_movement"] = out["dcb_closing"] - dcb["opening"]
out["dcb_closing_with_pending"], _ = run(dcb["opening"], dcb["rows"], posted=False)
c2, dd = run(dcb["opening"], dcb["rows"], dedupe=False)
out["dcb_movement_with_duplicate"] = c2 - dcb["opening"]
out["dcb_residual_with_duplicate"] = dcb["ledger_closing"] - c2
out["dcb_residual"] = dcb["ledger_closing"] - out["dcb_closing"]
out["route_minutes"] = {r["id"]: sum(s["minutes"] for s in r["steps"]) for r in les["routes"]}
passes = {"ROUTE-P": 0, "ROUTE-T": 0}
n = {"ROUTE-P": 0, "ROUTE-T": 0}
for lid, r in coh["learners"].items():
    ok = [i for i in ("A1", "A2", "A3", "A4", "A5", "A6") if r[i] == "ok"]
    n[r["route"]] += 1
    if len(ok) >= 5 and all(r[i] == "ok" for i in ("A1", "A2", "A5")):
        passes[r["route"]] += 1
out["passes"] = passes
a, b = passes["ROUTE-P"], n["ROUTE-P"] - passes["ROUTE-P"]
c, d = passes["ROUTE-T"], n["ROUTE-T"] - passes["ROUTE-T"]
r1, r2, c1 = a + b, c + d, a + c
pobs = hyper(a, r1, r2, c1)
p = sum(hyper(x, r1, r2, c1) for x in range(max(0, c1 - r2), min(r1, c1) + 1) if hyper(x, r1, r2, c1) <= pobs)
out["fisher_two_sided_p"] = f"{float(p):.3f}"
out["difference_points"] = f"{100 * (a / r1 - c / r2):.1f}"
print(json.dumps(out, indent=1))
