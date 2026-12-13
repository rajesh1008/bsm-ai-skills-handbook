#!/usr/bin/env python3
"""Operating economics of the movement-explanation task. Author: Rajesh Ranjan Mahapatra.

Separates training cost, tool support (build, maintenance, coaching, support, platform), review, rework and
execution; computes cost per independently correct case for MANUAL, RULES, STAT and LM routes; shows the apparent
time saving of the LM route against its total cost; computes reviewer-capacity thresholds, break-even volumes,
one-at-a-time sensitivity and institution-specific route choices -> lab_report.json."""
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROLES = ("analyst", "reviewer", "instructor", "engineer")


def load(n):
    return json.loads((HERE / "fixtures" / f"{n}.json").read_text())


def fr(x):
    return F(str(x))


def r2(x):
    return float(round(fr(x), 2))


def route_economics(route, routes, fixed, rates, volume, amortise):
    p = {k: (fr(v) if k != "label" else v) for k, v in routes[route].items()}
    m = {k: (fr(v) if k != "label" else v) for k, v in routes["MANUAL"].items()}
    f = {k: fr(v) for k, v in fixed[route].items()}
    V = F(volume)
    handled, abst = V * (1 - p["abstain"]), V * p["abstain"]
    first_correct = handled * p["correct"] + abst * m["correct"]
    err_h, err_a = handled * (1 - p["correct"]), abst * (1 - m["correct"])
    detected = err_h * p["detect"] + err_a * m["detect"]
    escaped = err_h + err_a - detected
    det_h, det_a = err_h * p["detect"], err_a * m["detect"]
    hours = {
        "analyst_work": handled * p["analyst_h"] + abst * m["analyst_h"],
        "review_work": handled * p["review_h"] + abst * m["review_h"],
        "rework_analyst": det_h * p["rework_analyst_h"] + det_a * m["rework_analyst_h"],
        "rework_review": det_h * p["rework_review_h"] + det_a * m["rework_review_h"],
        "training_instructor": f["instructor_prep_h"] + f["delivery_h"] + f["retest_learners"] * f["retest_instructor_h"],
        "training_learner": f["learners"] * f["learner_h"] + f["retest_learners"] * f["retest_learner_h"],
        "build": f["build_engineer_h"] / amortise,
        "maintenance": f["maintenance_engineer_h"],
        "governance": f["governance_h"],
        "coaching": f["coaching_h"],
        "support": f["support_h"],
    }
    role_of = {"analyst_work": "analyst", "rework_analyst": "analyst", "training_learner": "analyst",
               "review_work": "reviewer", "rework_review": "reviewer", "governance": "reviewer",
               "training_instructor": "instructor", "coaching": "instructor",
               "build": "engineer", "maintenance": "engineer", "support": "engineer"}
    cost = {k: v * fr(rates[role_of[k]]) for k, v in hours.items()}
    cost["execution"] = handled * p["exec_cu"]
    cost["platform"] = f["platform_cu"]
    groups = {
        "training": cost["training_instructor"] + cost["training_learner"],
        "tool_support": cost["build"] + cost["maintenance"] + cost["coaching"] + cost["support"] + cost["platform"] + cost["execution"],
        "case_work": cost["analyst_work"] + cost["review_work"],
        "rework": cost["rework_analyst"] + cost["rework_review"],
        "governance": cost["governance"],
    }
    total = sum(cost.values())
    correct = first_correct + detected
    fixed_cost = groups["training"] + cost["build"] + cost["maintenance"] + cost["coaching"] + cost["support"] + cost["platform"] + cost["governance"]
    variable_per_case = (total - fixed_cost) / V
    reviewer_fixed = hours["governance"]
    reviewer_per_case = (hours["review_work"] + hours["rework_review"]) / V
    return {
        "hours": {k: r2(v) for k, v in hours.items()},
        "hours_by_role": {r: r2(sum(v for k, v in hours.items() if role_of[k] == r)) for r in ROLES},
        "total_hours": r2(sum(hours.values())),
        "cost": {k: r2(v) for k, v in cost.items()},
        "groups": {k: r2(v) for k, v in groups.items()},
        "total_cost": r2(total),
        "first_correct": r2(first_correct), "detected": r2(detected), "escaped": r2(escaped),
        "independently_correct": r2(correct),
        "cost_per_attempted": r2(total / V),
        "cost_per_correct": r2(total / correct),
        "fixed_cost": r2(fixed_cost), "variable_per_case": r2(variable_per_case),
        "_exact": {"total": total, "correct": correct, "fixed": fixed_cost, "var": variable_per_case,
                   "rev_fixed": reviewer_fixed, "rev_per_case": reviewer_per_case, "hours": hours},
    }


def strip(e):
    return {k: v for k, v in e.items() if k != "_exact"}


def analyse(routes, fixed, rates, desk, names):
    res = {r: route_economics(r, routes, fixed, rates, desk["volume"], desk["amortise_quarters"]) for r in names}
    cap = fr(desk["reviewer_capacity_h"])
    for r, e in res.items():
        x = e["_exact"]
        e["reviewer_hours"] = r2(x["rev_fixed"] + x["rev_per_case"] * desk["volume"])
        e["reviewer_threshold_cases"] = int((cap - x["rev_fixed"]) / x["rev_per_case"])
        e["within_capacity"] = x["rev_fixed"] + x["rev_per_case"] * desk["volume"] <= cap
    man = res["MANUAL"]["_exact"]
    for r, e in res.items():
        if r == "MANUAL":
            continue
        x = e["_exact"]
        if x["var"] < man["var"]:
            e["break_even_cases"] = float(round((x["fixed"] - man["fixed"]) / (man["var"] - x["var"]), 1))
        else:
            e["break_even_cases"] = None
    return res


def main():
    rates, routes, fixed, desk = load("rates"), load("routes"), load("fixed"), load("desk")
    sens, insts, packets = load("sensitivity"), load("institutions"), load("packets")
    res = analyse(routes, fixed, rates, desk, list(routes))
    man, lm = res["MANUAL"], res["LM"]
    gross = (fr(routes["MANUAL"]["analyst_h"]) - fr(routes["LM"]["analyst_h"])) * desk["volume"]
    mh, lh = man["_exact"]["hours"], lm["_exact"]["hours"]
    deltas = {k: r2(mh[k] - lh[k]) for k in mh}
    apparent = {"gross_analyst_hours_saved": r2(gross), "net_hours_saved_all_roles": r2(sum(mh.values()) - sum(lh.values())),
                "net_without_coaching_support": r2(sum(mh.values()) - sum(lh.values()) + lh["coaching"] + lh["support"]),
                "delta_by_line": deltas,
                "total_cost_change": r2(lm["_exact"]["total"] - man["_exact"]["total"]),
                "cost_per_correct_change": r2(lm["_exact"]["total"] / lm["_exact"]["correct"] - man["_exact"]["total"] / man["_exact"]["correct"])}
    # sensitivity on LM, one at a time
    s_out = []
    for c in sens["cases"]:
        r2s, f2s = json.loads(json.dumps(routes)), json.loads(json.dumps(fixed))
        if c["field"] in r2s[sens["route"]]:
            r2s[sens["route"]][c["field"]] = c["value"]
        else:
            f2s[sens["route"]][c["field"]] = c["value"]
        e = route_economics(sens["route"], r2s, f2s, rates, desk["volume"], desk["amortise_quarters"])
        s_out.append({"id": c["id"], "field": c["field"], "value": c["value"], "cost_per_correct": e["cost_per_correct"],
                      "beats_manual": e["_exact"]["total"] / e["_exact"]["correct"] < man["_exact"]["total"] / man["_exact"]["correct"],
                      "independently_correct": e["independently_correct"], "total_cost": e["total_cost"], "escaped": e["escaped"],
                      "reviewer_hours": r2(e["_exact"]["rev_fixed"] + e["_exact"]["rev_per_case"] * desk["volume"])})
    # institutions
    inst_out = {}
    for code, I in insts.items():
        fx = json.loads(json.dumps(fixed))
        for r, ov in I["overrides"].items():
            fx[r].update(ov)
        rt = json.loads(json.dumps(routes))
        for r, ov in I.get("route_overrides", {}).items():
            rt[r].update(ov)
        d2 = {"volume": I["volume"], "amortise_quarters": desk["amortise_quarters"], "reviewer_capacity_h": I["reviewer_capacity_h"]}
        rr = analyse(rt, fx, I["rates"], d2, I["routes"])
        feasible = [r for r in I["routes"] if rr[r]["within_capacity"]]
        best = min(feasible, key=lambda r: rr[r]["_exact"]["total"] / rr[r]["_exact"]["correct"]) if feasible else None
        cheapest_any = min(I["routes"], key=lambda r: rr[r]["_exact"]["total"] / rr[r]["_exact"]["correct"])
        inst_out[code] = {"name": I["name"], "volume": I["volume"], "decision_owner": I["decision_owner"],
                          "routes": {r: {"cost_per_correct": rr[r]["cost_per_correct"], "total_cost": rr[r]["total_cost"],
                                         "independently_correct": rr[r]["independently_correct"], "escaped": rr[r]["escaped"],
                                         "reviewer_hours": rr[r]["reviewer_hours"], "within_capacity": rr[r]["within_capacity"],
                                         "reviewer_threshold_cases": rr[r]["reviewer_threshold_cases"],
                                         "break_even_cases": rr[r].get("break_even_cases")} for r in I["routes"]},
                          "best_feasible": best, "cheapest_ignoring_capacity": cheapest_any}
    report = {"desk": desk, "routes": {r: strip(e) for r, e in res.items()}, "apparent_saving": apparent,
              "sensitivity": s_out, "institutions": inst_out}
    (HERE / "lab_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({r: {k: e[k] for k in ("total_cost", "independently_correct", "cost_per_correct", "escaped", "reviewer_hours",
                                            "reviewer_threshold_cases", "break_even_cases") if k in e} for r, e in report["routes"].items()}, indent=1))
    print(json.dumps(apparent, indent=1))
    print(json.dumps(s_out, indent=1))
    print(json.dumps({k: {"best": v["best_feasible"], "cheapest": v["cheapest_ignoring_capacity"], "routes": v["routes"]} for k, v in inst_out.items()}, indent=1))


if __name__ == "__main__":
    main()
