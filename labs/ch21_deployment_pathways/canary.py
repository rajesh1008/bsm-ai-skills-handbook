#!/usr/bin/env python3
"""Canary release CR-MOV-01 for reconcile_movement 2.2.0. Author: Rajesh Ranjan Mahapatra.

Replays the synthetic twelve-day pilot log against the predeclared triggers T1-T5 and against an outcome-only plan,
maps every error to an owner and a rollback decision, compares pilot and comparison groups, separates training and
tool effects in a 2x2 design with a tool-off probe, and states the three institutional pathways -> lab_report.json."""
import json
import math
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    return {n: json.loads((HERE / "fixtures" / f"{n}.json").read_text()) for n in ("plan", "pilot_log", "factorial", "institutions", "packets")}


def r3(x):
    return round(float(x), 3)


def p95(values):
    v = sorted(values)
    return v[math.ceil(0.95 * len(v)) - 1]


def disposition(case, plan):
    """Final disposition of a tool-in-use case: COMMITTED (tool output accepted unreviewed), CAUGHT, or CORRECT."""
    if case["tool_outcome"] != "ERROR":
        return "OK"
    if case["stage"] == "S1":
        return "CAUGHT"
    return "COMMITTED" if case["amount_cu"] < plan["materiality_cu"] else "CAUGHT"


def shadow(plan, log):
    s0 = [c for c in log["pilot"] if c["stage"] == "S0"]
    dis = []
    for c in s0:
        tool_dec = "ESCALATE" if c["tool_outcome"] in ("ABSTAIN_CORRECT", "OVER_ABSTAIN") else c["tool_outcome"]
        man = c["manual_outcome"]
        if tool_dec != man:
            dis.append({"case_id": c["case_id"], "tool": c["tool_outcome"], "manual": man, "right": "tool" if c["tool_outcome"] == "CORRECT" else "manual"})
    return {"n": len(s0), "disagreements": dis, "rate": r3(F(len(dis), len(s0))), "rate_fraction": f"{len(dis)}/{len(s0)}",
            "fx_cases": sum(c["fx_items"] for c in s0), "stale_fx_cases": sum(c["fx_stale"] for c in s0)}


def stage_stats(plan, log):
    out = {}
    for st in ("S1", "S2"):
        cs = [c for c in log["pilot"] if c["stage"] == st]
        d = [disposition(c, plan) for c in cs]
        ab = sum(c["tool_outcome"] in ("ABSTAIN_CORRECT", "OVER_ABSTAIN") for c in cs)
        wrong = sum(x == "COMMITTED" for x in d)
        out[st] = {"n": len(cs), "tool_correct": sum(c["tool_outcome"] == "CORRECT" for c in cs),
                   "errors": sum(c["tool_outcome"] == "ERROR" for c in cs), "caught": d.count("CAUGHT"), "committed": wrong,
                   "critical": sum(c["critical"] for c in cs), "abstain": ab, "over_abstain": sum(c["tool_outcome"] == "OVER_ABSTAIN" for c in cs),
                   "abstention_rate": r3(F(ab, len(cs))), "final_correct": len(cs) - wrong, "final_correct_rate": r3(F(len(cs) - wrong, len(cs))),
                   "unreviewed_commits": sum(1 for c in cs if st == "S2" and c["amount_cu"] < plan["materiality_cu"] and c["tool_outcome"] in ("CORRECT", "ERROR"))}
    return out


def triggers(plan, log, active):
    cfg = {t["id"]: t for t in plan["triggers"]}
    fired = []
    s0 = shadow(plan, log)
    if "T3" in active and s0["rate"] > cfg["T3"]["threshold"]:
        fired.append({"day": 4, "trigger": "T3"})
    in_use, high_days = [], 0
    for day in range(5, 13):
        today = [c for c in log["pilot"] if c["day"] == day]
        in_use += today
        hits = []
        if "T1" in active and any(c["critical"] and disposition(c, plan) == "COMMITTED" for c in today):
            hits.append("T1")
        if "T2" in active:
            last = in_use[-cfg["T2"]["window"]:]
            rate = F(sum(c["tool_outcome"] == "ERROR" for c in last), len(last))
            if len(last) == cfg["T2"]["window"] and rate > F(str(cfg["T2"]["threshold"])):
                hits.append("T2")
        if "T4" in active and any(c["fx_stale"] and c["tool_outcome"] == "ERROR" for c in today):
            hits.append("T4")
        if "T5" in active:
            high_days = high_days + 1 if p95([c["latency_s"] for c in today]) > cfg["T5"]["threshold_s"] else 0
            if high_days >= 2:
                hits.append("T5")
        if hits:
            return {"fired_day": day, "triggers": hits}
    return {"fired_day": None, "triggers": []}


def t2_series(plan, log):
    in_use, series = [], {}
    for day in range(5, 13):
        in_use += [c for c in log["pilot"] if c["day"] == day]
        last = in_use[-20:]
        series[day] = f"{sum(c['tool_outcome'] == 'ERROR' for c in last)}/{len(last)}"
    return series


def exposure(plan, log, start_after, end_day):
    cs = [c for c in log["pilot"] if start_after < c["day"] <= end_day]
    return {"days": [start_after + 1, end_day], "cases": len(cs), "errors": sum(c["tool_outcome"] == "ERROR" for c in cs),
            "critical": sum(c["critical"] for c in cs), "committed": [c["case_id"] for c in cs if disposition(c, plan) == "COMMITTED"],
            "stale_fx": [c["case_id"] for c in cs if c["fx_stale"]]}


def error_register(plan, log):
    reg = []
    for c in log["pilot"]:
        if c["tool_outcome"] == "ERROR":
            o = plan["owners"][c["error_class"]]
            reg.append({"case_id": c["case_id"], "class": c["error_class"], "critical": c["critical"], "stage": c["stage"],
                        "disposition": disposition(c, plan), "owner": o["owner"], "action": o["action"], "rollback": o["rollback"],
                        "secondary_owner": plan["owners"]["E-DATA"]["owner"] if c["fx_stale"] else None})
        if c["human_error"]:
            o = plan["owners"][c["human_error"]]
            reg.append({"case_id": c["case_id"], "class": c["human_error"], "critical": False, "stage": c["stage"], "disposition": "CAUGHT",
                        "owner": o["owner"], "action": o["action"], "rollback": o["rollback"], "secondary_owner": None})
    by = {}
    for e in reg:
        by[e["class"]] = by.get(e["class"], 0) + 1
    return {"entries": reg, "by_class": dict(sorted(by.items())), "rollback_classes": sorted({e["class"] for e in reg if e["rollback"]})}


def comparison(plan, log):
    c = log["comparison"]
    manual = sum(x["route"] == "manual" for x in c)
    pilot_s12 = [x for x in log["pilot"] if x["stage"] != "S0"]
    pilot_manual = sum(x["tool_outcome"] in ("ABSTAIN_CORRECT", "OVER_ABSTAIN") for x in pilot_s12)
    comp_s12 = [x for x in c if x["day"] >= 5]
    comp_manual = sum(x["route"] == "manual" for x in comp_s12)
    return {"comparison_n": len(c), "comparison_manual": manual, "comparison_manual_share": r3(F(manual, len(c))),
            "comparison_fx": sum(x["fx_items"] for x in c), "comparison_human_errors": [x["case_id"] for x in c if x["human_error"]],
            "days5_12": {"pilot_kept_with_tool": len(pilot_s12) - pilot_manual, "comparison_kept_with_tool": len(comp_s12) - comp_manual, "pilot_manual": pilot_manual, "pilot_n": len(pilot_s12), "pilot_manual_share": r3(F(pilot_manual, len(pilot_s12))),
                          "comparison_manual": comp_manual, "comparison_n": len(comp_s12), "comparison_manual_share": r3(F(comp_manual, len(comp_s12)))},
            "comparison_p95": p95([x["latency_s"] for x in c])}


def factorial(fx):
    g = fx["groups"]
    n = fx["n_per_cell"]
    ch = {k: v["post_aided"] - v["pre_unaided"] for k, v in g.items()}
    off = {k: v["post_tool_off"] - v["pre_unaided"] for k, v in g.items()}
    rates = {k: {"pre": r3(F(v["pre_unaided"], n)), "post_aided": r3(F(v["post_aided"], n)), "post_tool_off": r3(F(v["post_tool_off"], n))} for k, v in g.items()}
    return {"rates": rates, "change": ch, "tool_off_change": off,
            "naive_post_difference": g["G1"]["post_aided"] - g["G4"]["post_aided"],
            "naive_post_difference_rate": r3(F(g["G1"]["post_aided"] - g["G4"]["post_aided"], n)),
            "pilot_vs_comparison_did": ch["G1"] - ch["G4"], "pilot_vs_comparison_did_rate": r3(F(ch["G1"] - ch["G4"], n)),
            "training_effect": ch["G2"] - ch["G4"], "training_effect_rate": r3(F(ch["G2"] - ch["G4"], n)),
            "tool_effect": ch["G3"] - ch["G4"], "tool_effect_rate": r3(F(ch["G3"] - ch["G4"], n)),
            "interaction": ch["G1"] - ch["G2"] - ch["G3"] + ch["G4"],
            "tool_lift_at_post": {k: v["post_aided"] - v["post_tool_off"] for k, v in g.items()},
            "baseline_gap_G1_G4": g["G1"]["pre_unaided"] - g["G4"]["pre_unaided"]}


def institutions(inst):
    dcb = inst["DCB"]
    detect = {d: r3(1 - F(3, 4) ** d) for d in range(1, 5)}
    return {"DOM": inst["DOM"], "XBG": {**inst["XBG"], "desks_unaffected_by_entity_rollback": inst["XBG"]["entities"]["XBG-S"]},
            "DCB": {**dcb, "detection_probability_by_defect_cases": detect,
                    "max_exposure_cases": dcb["branches"] * dcb["cases_per_branch_day"] * dcb["max_sync_lag_days"],
                    "exposure_three_branches": 3 * dcb["cases_per_branch_day"] * dcb["max_sync_lag_days"]}}


def run_all():
    L = load()
    plan, log = L["plan"], L["pilot_log"]
    pre = triggers(plan, log, {"T1", "T2", "T3", "T4", "T5"})
    oo = triggers(plan, log, set(plan["outcome_only_plan"]["triggers"]))
    pilot_lat = {d: p95([c["latency_s"] for c in log["pilot"] if c["day"] == d]) for d in range(1, 13)}
    return {"shadow": shadow(plan, log), "stages": stage_stats(plan, log), "predeclared": pre, "outcome_only": oo,
            "t2_series": t2_series(plan, log), "exposure": exposure(plan, log, pre["fired_day"], oo["fired_day"]),
            "errors": error_register(plan, log), "comparison": comparison(plan, log), "pilot_p95_by_day": pilot_lat,
            "pilot_p95_max": max(pilot_lat.values()), "factorial": factorial(L["factorial"]), "institutions": institutions(L["institutions"])}


if __name__ == "__main__":
    rep = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: rep[k] for k in ("shadow", "stages", "predeclared", "outcome_only", "t2_series", "exposure", "comparison", "pilot_p95_max")}, indent=1))
    print(json.dumps(rep["factorial"], indent=1)); print(rep["errors"]["by_class"], rep["institutions"]["DCB"]["detection_probability_by_defect_cases"], rep["institutions"]["DCB"]["max_exposure_cases"])
