#!/usr/bin/env python3
"""Independent oracle for the Chapter 16 lab. Reads fixtures JSON only and imports no lab code.

Recomputes with its own logic: bridge arithmetic for the worked example, the guided repairs (as shown and repaired),
blind diagnosis and both variants; every learner's outcome at every stage; the remediation routes; each institution's
retrieval slots and time budget; and the keys for CH16-A and CH16-R.
Run: python3 labs/ch16_curriculum_design/oracle.py > labs/ch16_curriculum_design/oracle_output.json"""
import json
from fractions import Fraction
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
cur = json.loads((FX / "curriculum.json").read_text())
coh = json.loads((FX / "cohort.json").read_text())["learners"]
sett = json.loads((FX / "settings.json").read_text())["settings"]
plans = json.loads((FX / "plans.json").read_text())

ALL = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]
SURFACE_OF = {"D2": "side", "D3": "unit"}
RULE = cur["pass_rule"]


def bridge(opening, closing, amounts):
    mv = closing - opening
    ex = 0
    for a in amounts:
        ex += a
    return mv, ex, mv - ex


def shown_amounts(case):
    p = case["planted"]
    amts = []
    for d in case["drivers"]:
        if d["driver"] != p.get("driver"):
            amts.append(d["amount"])
        elif p["type"] == "MISSING_DRIVER":
            pass
        elif p["type"] == "STALE":
            amts.append(d["amount"])
        else:
            amts.append(p["shown_amount"])
    return amts


def can_do(L, d, hinted, changed):
    m, h, cb = set(L["mastered"]), set(L["hint_dependent"]), set(L["context_bound"])
    if hinted:
        return d in m | h
    if d not in m:
        return False
    return not (d in cb and SURFACE_OF.get(d) in changed)


def outcome(L, hints, changed):
    ok = {d for d in ALL if can_do(L, d, d in hints, changed)}
    return len(ok), ALL and sorted(set(ALL) - ok), (len(ok) >= RULE["min_correct"] and set(RULE["critical"]) <= ok)


out = {}
we = cur["worked_example"]
out["worked_example"] = dict(zip(("movement", "explained", "residual"), bridge(we["opening"], we["closing"], [d["amount"] for d in we["drivers"]])))
out["guided_repair"] = {}
for g in cur["guided_repair"]:
    mv, ex_s, res_s = bridge(g["opening"], g["closing"], shown_amounts(g))
    _, ex_r, res_r = bridge(g["opening"], g["closing"], [d["amount"] for d in g["drivers"]])
    stale = any(d["as_of"] != we["business_date"] for d in g["drivers"])
    out["guided_repair"][g["case_id"]] = {"movement": mv, "residual_as_shown": res_s, "residual_repaired": res_r,
                                          "decision": "HOLD" if stale or res_r else "RELEASE", "hint_count": len(g["hints"])}
b = cur["blind_diagnosis"]
_, ex, r_shown = bridge(b["opening"], b["closing_shown"], [d["amount"] for d in b["drivers"]])
_, _, r_true = bridge(b["opening"], b["closing_true"], [d["amount"] for d in b["drivers"]])
out["blind_diagnosis"] = {"residual_as_shown": r_shown, "residual_true": r_true}
out["variants"] = {v["case_id"]: dict(zip(("movement", "explained", "residual"), bridge(v["opening"], v["closing"], [d["amount"] for d in v["drivers"]])))
                   for v in cur["independent_variants"]}

iv_changes = set(cur["independent_variants"][0]["changes"])
stage_spec = [(g["case_id"], set(g["hints"]), set()) for g in cur["guided_repair"]] + [("IV-XBG-01", set(), iv_changes)]
out["stages"] = {}
for sid, hints, ch in stage_spec:
    res = {L["id"]: outcome(L, hints, ch) for L in coh}
    out["stages"][sid] = {"pass": sorted(k for k, v in res.items() if v[2]),
                          "mean_pct": float(round(Fraction(sum(v[0] for v in res.values()) * 100, 7 * len(coh)), 1))}

rem = {}
for L in coh:
    n, missed, ok = outcome(L, set(), iv_changes)
    if not ok:
        rem[L["id"]] = {"missed": missed, "sign_code": L["sign_code"] if "D2" in missed else None}
out["remediation"] = rem
out["sign_route_minutes"] = sum(s["minutes"] for s in cur["remediation"]["sign"]["steps"])

M = cur["stage_minutes"]
out["settings"] = {}
for s in sett:
    slots, status = {}, {"OK": 0, "STRETCHED": 0, "MERGED": 0, "UNSCHEDULED": 0}
    for mod, t in s["teach_day"].items():
        chosen = []
        for dl in cur["retrieval"]["delays"]:
            later = [d for d in s["session_days"] if d - t >= dl]
            chosen.append((dl, later[0] if later else None))
        for dl, slot in chosen:
            if slot is None:
                status["UNSCHEDULED"] += 1
                continue
            limit = -(-dl * 3 // 2)
            if slot - t <= limit:
                status["OK"] += 1
                slots.setdefault(slot, set()).add(mod)
            elif sum(1 for _, s2 in chosen if s2 == slot) > 1:
                status["MERGED"] += 1
            else:
                status["STRETCHED"] += 1
                slots.setdefault(slot, set()).add(mod)
    distinct = sum(len(v) for v in slots.values())
    nrep = len(cur["guided_repair"])

    def need(panels):
        return (M["teach_module"] * len(cur["modules"]) + M["worked_example"] + M["guided_repair_each"] * nrep
                + (M["paper_surcharge_per_repair"] * nrep if "paper" in s["mode"] else 0) + M["blind_diagnosis"] + M["independent_variant"]
                + M["retrieval_per_module"] * distinct + -(-s["learners"] // panels) * M["case_defence_per_learner"])
    avail = s["minutes_per_session"] * len(s["session_days"])
    p = 1
    while need(p) > avail:
        p += 1
    out["settings"][s["id"]] = {"status": status, "needed": need(s["panels"]), "available": avail, "min_panels": p, "adjusted_slack": avail - need(max(p, s["panels"])),
                                "quiz_days": sorted(slots)}


def key(plan):
    if plan["surface"] == "FAMILIAR":
        ch = set()
    else:
        ch = set(next(v["changes"] for v in cur["independent_variants"] if v["case_id"] == plan["test_case"]))
    under = sorted(L["id"] for L in coh if outcome(L, set(plan["hints"]), ch)[2])
    indep = sorted(L["id"] for L in coh if outcome(L, set(), iv_changes)[2])
    return {"certified_under_plan": under, "certified_independent": indep, "wrongly_certified": sorted(set(under) - set(indep)),
            "scaffolds": sorted(["HINT:" + h for h in plan["hints"]] + (["FAMILIAR_SURFACE"] if plan["surface"] == "FAMILIAR" else []))}


out["acceptance"] = key(plans["acceptance"])
out["retest"] = key(plans["retest"])
print(json.dumps(out, indent=1))
