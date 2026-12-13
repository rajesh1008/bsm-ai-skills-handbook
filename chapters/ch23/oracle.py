#!/usr/bin/env python3
"""Independent oracle for Chapter 23. Reads fixtures/*.json only; imports no lab code. Author: Rajesh Ranjan Mahapatra.
Recomputes each route's quarterly cost by walking the case population as three streams (handled-correct,
handled-wrong, abstained) and by summing role ledgers, rather than by the lab's line-item dictionary."""
import json
from fractions import Fraction as Q
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
J = lambda n: json.loads((FX / f"{n}.json").read_text())


def q(x):
    return Q(str(x))


def ledger(route, routes, fixed, rates, volume, amortise=4):
    R, M, X = routes[route], routes["MANUAL"], fixed[route]
    n = q(volume)
    streams = []  # (count, params) for handled and abstained
    a = q(R["abstain"])
    streams.append((n * (1 - a), R))
    streams.append((n * a, M))
    role = {"analyst": Q(0), "reviewer": Q(0), "instructor": Q(0), "engineer": Q(0)}
    good = Q(0)
    leak = Q(0)
    run_cu = n * (1 - a) * q(R["exec_cu"])
    for cnt, P in streams:
        wrong = cnt * (1 - q(P["correct"]))
        caught = wrong * q(P["detect"])
        good += cnt - wrong + caught
        leak += wrong - caught
        role["analyst"] += cnt * q(P["analyst_h"]) + caught * q(P["rework_analyst_h"])
        role["reviewer"] += cnt * q(P["review_h"]) + caught * q(P["rework_review_h"])
    reviewer_case_h = role["reviewer"]
    role["analyst"] += X["learners"] * q(X["learner_h"]) + X["retest_learners"] * q(X["retest_learner_h"])
    role["reviewer"] += q(X["governance_h"])
    role["instructor"] += q(X["instructor_prep_h"]) + q(X["delivery_h"]) + X["retest_learners"] * q(X["retest_instructor_h"]) + q(X["coaching_h"])
    role["engineer"] += q(X["build_engineer_h"]) / amortise + q(X["maintenance_engineer_h"]) + q(X["support_h"])
    total = sum(role[k] * q(rates[k]) for k in role) + run_cu + q(X["platform_cu"])
    fixed_cu = ((X["learners"] * q(X["learner_h"]) + X["retest_learners"] * q(X["retest_learner_h"])) * q(rates["analyst"])
                + q(X["governance_h"]) * q(rates["reviewer"])
                + (q(X["instructor_prep_h"]) + q(X["delivery_h"]) + X["retest_learners"] * q(X["retest_instructor_h"]) + q(X["coaching_h"])) * q(rates["instructor"])
                + (q(X["build_engineer_h"]) / amortise + q(X["maintenance_engineer_h"]) + q(X["support_h"])) * q(rates["engineer"])
                + q(X["platform_cu"]))
    return {"total": total, "good": good, "leak": leak, "role": role, "rev_case_per": reviewer_case_h / n,
            "rev_fixed": q(X["governance_h"]), "fixed": fixed_cu, "var": (total - fixed_cu) / n}


def rnd(x, k=2):
    return float(round(x, k))


def summarise(routes, fixed, rates, volume, cap, names):
    out = {}
    L = {r: ledger(r, routes, fixed, rates, volume) for r in names}
    for r, e in L.items():
        rev = e["rev_fixed"] + e["rev_case_per"] * volume
        be = None
        if r != "MANUAL" and e["var"] < L["MANUAL"]["var"]:
            be = rnd((e["fixed"] - L["MANUAL"]["fixed"]) / (L["MANUAL"]["var"] - e["var"]), 1)
        out[r] = {"total_cost": rnd(e["total"]), "independently_correct": rnd(e["good"]), "escaped": rnd(e["leak"]),
                  "cost_per_correct": rnd(e["total"] / e["good"]), "reviewer_hours": rnd(rev), "within_capacity": rev <= q(cap),
                  "reviewer_threshold_cases": int((q(cap) - e["rev_fixed"]) / e["rev_case_per"]), "break_even_cases": be,
                  "_cpc": e["total"] / e["good"], "_hours": sum(e["role"].values())}
    return out


def clean(d):
    return {r: {k: v for k, v in e.items() if not k.startswith("_")} for r, e in d.items()}


def main():
    rates, routes, fixed, desk = J("rates"), J("routes"), J("fixed"), J("desk")
    S = summarise(routes, fixed, rates, desk["volume"], desk["reviewer_capacity_h"], list(routes))
    gross = (q(routes["MANUAL"]["analyst_h"]) - q(routes["LM"]["analyst_h"])) * desk["volume"]
    net = S["MANUAL"]["_hours"] - S["LM"]["_hours"]
    lmfx = fixed["LM"]
    net_wo = net + q(lmfx["coaching_h"]) + q(lmfx["support_h"])
    sens = {}
    for c in J("sensitivity")["cases"]:
        rt, fx = json.loads(json.dumps(routes)), json.loads(json.dumps(fixed))
        (rt["LM"] if c["field"] in rt["LM"] else fx["LM"])[c["field"]] = c["value"]
        e = ledger("LM", rt, fx, rates, desk["volume"])
        sens[c["id"]] = {"cost_per_correct": rnd(e["total"] / e["good"]), "beats_manual": e["total"] / e["good"] < S["MANUAL"]["_cpc"]}
    inst = {}
    for code, I in J("institutions").items():
        rt, fx = json.loads(json.dumps(routes)), json.loads(json.dumps(fixed))
        for r, ov in I.get("route_overrides", {}).items():
            rt[r].update(ov)
        for r, ov in I["overrides"].items():
            fx[r].update(ov)
        s = summarise(rt, fx, I["rates"], I["volume"], I["reviewer_capacity_h"], I["routes"])
        ok = sorted((s[r]["_cpc"], r) for r in I["routes"] if s[r]["within_capacity"])
        inst[code] = {"best_feasible": ok[0][1] if ok else None,
                      "cheapest_ignoring_capacity": sorted((s[r]["_cpc"], r) for r in I["routes"])[0][1],
                      "routes": clean(s)}
    I = J("institutions")["DCB"]
    rt, fx = json.loads(json.dumps(routes)), json.loads(json.dumps(fixed))
    for r, ov in I.get("route_overrides", {}).items():
        rt[r].update(ov)
    for r, ov in I["overrides"].items():
        fx[r].update(ov)
    dm, dr = ledger("MANUAL", rt, fx, I["rates"], I["volume"]), ledger("RULES", rt, fx, I["rates"], I["volume"])
    dnet = sum(dm["role"].values()) - sum(dr["role"].values())
    retest = {"claim_hours": rnd((q(rt["MANUAL"]["analyst_h"]) - q(rt["RULES"]["analyst_h"])) * I["volume"]),
              "gross": rnd((q(rt["MANUAL"]["analyst_h"]) - q(rt["RULES"]["analyst_h"])) * I["volume"] * (1 - q(rt["RULES"]["abstain"]))),
              "net": rnd(dnet), "net_without_coaching_support": rnd(dnet + q(fx["RULES"]["coaching_h"]) + q(fx["RULES"]["support_h"]))}
    out = {"retest": retest, "routes": clean(S), "gross_analyst_hours_saved": rnd(gross), "net_hours_saved_all_roles": rnd(net),
           "net_without_coaching_support": rnd(net_wo),
           "total_cost_change": rnd(q(S["LM"]["total_cost"]) - q(S["MANUAL"]["total_cost"])),
           "sensitivity": sens, "flips": [k for k, v in sens.items() if v["beats_manual"]], "institutions": inst}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
