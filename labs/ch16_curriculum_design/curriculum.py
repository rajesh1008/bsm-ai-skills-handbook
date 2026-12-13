#!/usr/bin/env python3
"""Chapter 16 lab: curriculum design for the movement-explanation skill (instructor guide IG-MOV-01).

Computes, from fixtures/ only:
  * the worked example WE-DOM-01 with every decision visible, and its arithmetic;
  * the five guided-repair cases under a fading-hint schedule (planted defect, residual before and after repair, decision);
  * blind diagnosis BD-1 and the independent variants IV-XBG-01 and IV-DCB-01;
  * each learner's decisions at every stage (hints restore hint-dependent decisions; unfamiliar surfaces break
    context-bound ones), stage pass counts and the scaffolding gap;
  * remediation routes, with the sign-error route keyed to SIGN-P, SIGN-O and SIGN-D;
  * a cumulative retrieval schedule with expanding delays for each institution, flagging stretched, merged or unscheduled slots;
  * the time budget for each institution and the smallest number of case-defence panels that fits;
  * the acceptance plan CH16-A and the blind retest CH16-R.
Writes lab_report.json. Run: python3 labs/ch16_curriculum_design/curriculum.py"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FEATURE = {"D2": "side", "D3": "unit"}


def load():
    return {n: json.loads((FX / f"{n}.json").read_text()) for n in ("curriculum", "cohort", "settings", "plans")}


def total(drivers):
    return sum(d["amount"] for d in drivers)


def worked_example(c):
    we = c["worked_example"]
    mv, s = we["closing"] - we["opening"], total(we["drivers"])
    shown = [st["decision"] for st in we["steps"]]
    return {"case_id": we["case_id"], "movement": mv, "explained": s, "residual": mv - s, "closes": mv == s,
            "decisions_shown": shown, "all_visible": shown == [d["id"] for d in c["decisions"]] and all(st["rejected"] and st["why"] and st["evidence"] for st in we["steps"]),
            "decision": "RELEASE" if mv == s and all(d["as_of"] == we["business_date"] for d in we["drivers"]) else "HOLD"}


def planted_drivers(case):
    p = case["planted"]
    out = []
    for d in case["drivers"]:
        if d["driver"] == p.get("driver") and p["type"] == "MISSING_DRIVER":
            continue
        if d["driver"] == p.get("driver") and p["type"] in ("SIGN", "UNIT", "DOUBLE_NEGATION"):
            out.append(dict(d, amount=p["shown_amount"]))
        else:
            out.append(d)
    return out


def guided_repair(c):
    bdate = c["worked_example"]["business_date"]
    rows, prev = [], None
    for g in c["guided_repair"]:
        mv = g["closing"] - g["opening"]
        ps, cs = total(planted_drivers(g)), total(g["drivers"])
        stale = [d["source_id"] for d in g["drivers"] if d["as_of"] != bdate]
        rows.append({"case_id": g["case_id"], "hints": g["hints"], "hint_count": len(g["hints"]),
                     "removed": sorted(set(prev) - set(g["hints"])) if prev is not None else [], "planted": g["planted"]["type"],
                     "planted_decision": g["planted"]["decision"], "movement": mv, "explained_as_shown": ps, "residual_as_shown": mv - ps,
                     "explained_repaired": cs, "residual_repaired": mv - cs, "stale_sources": stale,
                     "decision": "HOLD" if stale else ("RELEASE" if mv == cs else "HOLD")})
        prev = g["hints"]
    return rows


def blind_diagnosis(c):
    b = c["blind_diagnosis"]
    s = total(b["drivers"])
    return {"case_id": b["case_id"], "movement_as_shown": b["closing_shown"] - b["opening"], "explained": s,
            "residual_as_shown": b["closing_shown"] - b["opening"] - s, "movement_true": b["closing_true"] - b["opening"],
            "residual_true": b["closing_true"] - b["opening"] - s, "defect_decision": b["planted"]["decision"]}


def variants(c):
    out = {}
    for v in c["independent_variants"]:
        mv, s = v["closing"] - v["opening"], total(v["drivers"])
        out[v["case_id"]] = {"movement": mv, "explained": s, "residual": mv - s, "changes": v["changes"], "hints": v["hints"]}
    return out


def correct(learner, hints, changes, decisions):
    got = []
    for d in decisions:
        if d in hints:
            ok = d in learner["mastered"] or d in learner["hint_dependent"]
        else:
            ok = d in learner["mastered"] and not (d in learner["context_bound"] and FEATURE.get(d) in changes)
        if ok:
            got.append(d)
    return got


def passes(got, rule):
    return len(got) >= rule["min_correct"] and all(d in got for d in rule["critical"])


def stages(c, coh):
    decs = [d["id"] for d in c["decisions"]]
    rule = c["pass_rule"]
    plan = [(g["case_id"], g["hints"], []) for g in c["guided_repair"]] + [("IV-XBG-01", [], c["independent_variants"][0]["changes"])]
    table = {}
    for sid, hints, changes in plan:
        per = {}
        for L in coh["learners"]:
            got = correct(L, hints, changes, decs)
            per[L["id"]] = {"correct": len(got), "missed": [d for d in decs if d not in got], "pass": passes(got, rule)}
        n = len(per)
        table[sid] = {"hints": hints, "learners": per, "pass_count": sum(p["pass"] for p in per.values()),
                      "mean_pct": round(100 * sum(p["correct"] for p in per.values()) / (7 * n), 1)}
    bd = {L["id"]: "D1" in L["mastered"] for L in coh["learners"]}
    table["BD-1"] = {"hints": [], "found_defect": [k for k, v in bd.items() if v], "missed_defect": [k for k, v in bd.items() if not v]}
    return table


def remediation(c, coh, st):
    rem = c["remediation"]
    out = {}
    for L in coh["learners"]:
        r = st["IV-XBG-01"]["learners"][L["id"]]
        if r["pass"]:
            continue
        routes = []
        if "D2" in r["missed"]:
            code = L["sign_code"]
            routes.append({"route": "SIGN", "code": code, "contrast": rem["sign"]["contrast"][code],
                           "steps": [s["step"] for s in rem["sign"]["steps"]], "minutes": sum(s["minutes"] for s in rem["sign"]["steps"])})
        for d in r["missed"]:
            if d != "D2":
                routes.append({"route": d, "activity": rem["other"][d]})
        out[L["id"]] = {"missed": r["missed"], "routes": routes}
    return out


def schedule(c, s):
    days, rows = s["session_days"], []
    for m, t in sorted(s["teach_day"].items()):
        for dl in c["retrieval"]["delays"]:
            slot = next((d for d in days if d >= t + dl), None)
            if slot is None:
                rows.append({"module": m, "taught": t, "target": dl, "slot": None, "actual": None, "status": "UNSCHEDULED"})
                continue
            act = slot - t
            rows.append({"module": m, "taught": t, "target": dl, "slot": slot, "actual": act,
                         "status": "OK" if act <= math.ceil(dl * c["retrieval"]["stretch_factor"]) else "STRETCHED"})
    for r in rows:
        if r["status"] == "STRETCHED" and any(o is not r and o["module"] == r["module"] and o["slot"] == r["slot"] for o in rows):
            r["status"] = "MERGED"
    quizzes = {}
    for r in rows:
        if r["status"] == "MERGED":
            continue
        if r["slot"] is not None:
            quizzes.setdefault(r["slot"], []).append(r["module"])
    return {"rows": rows, "quizzes": {str(k): sorted(v) for k, v in sorted(quizzes.items())},
            "counts": {k: sum(r["status"] == k for r in rows) for k in ("OK", "STRETCHED", "MERGED", "UNSCHEDULED")}}


def budget(c, s, sched, panels=None):
    m = c["stage_minutes"]
    p = panels or s["panels"]
    parts = {"teaching": m["teach_module"] * len(c["modules"]), "worked_example": m["worked_example"],
             "guided_repair": m["guided_repair_each"] * len(c["guided_repair"]) + (m["paper_surcharge_per_repair"] * len(c["guided_repair"]) if "paper" in s["mode"] else 0),
             "blind_diagnosis": m["blind_diagnosis"], "independent_variant": m["independent_variant"],
             "retrieval": m["retrieval_per_module"] * (sched["counts"]["OK"] + sched["counts"]["STRETCHED"]),
             "case_defence": math.ceil(s["learners"] / p) * m["case_defence_per_learner"]}
    need, avail = sum(parts.values()), s["minutes_per_session"] * len(s["session_days"])
    return {"panels": p, "parts": parts, "needed": need, "available": avail, "slack": avail - need, "fits": need <= avail}


def evaluate_plan(c, coh, plan):
    decs = [d["id"] for d in c["decisions"]]
    rule = c["pass_rule"]
    iv = c["independent_variants"][0]
    changes = [] if plan["surface"] == "FAMILIAR" else next(v for v in c["independent_variants"] if v["case_id"] == plan["test_case"])["changes"]
    under_plan = [L["id"] for L in coh["learners"] if passes(correct(L, plan["hints"], changes, decs), rule)]
    independent = [L["id"] for L in coh["learners"] if passes(correct(L, [], iv["changes"], decs), rule)]
    scaffolds = [f"HINT:{h}" for h in plan["hints"]] + (["FAMILIAR_SURFACE"] if plan["surface"] == "FAMILIAR" else [])
    return {"packet": plan["packet"], "scaffolds": scaffolds, "certified_under_plan": under_plan, "certified_independent": independent,
            "wrongly_certified": [x for x in under_plan if x not in independent],
            "verdict": "REJECT_PLAN" if scaffolds else "ACCEPT_PLAN", "required_test": "IV-XBG-01 with zero hints"}


def run_all():
    D = load()
    c, coh = D["curriculum"], D["cohort"]
    st = stages(c, coh)
    settings = {}
    for s in D["settings"]["settings"]:
        sc = schedule(c, s)
        b = budget(c, s, sc)
        need_p = next(p for p in range(1, s["learners"] + 1) if budget(c, s, sc, p)["fits"])
        settings[s["id"]] = {"name": s["name"], "schedule": sc, "budget": b, "min_panels_to_fit": need_p,
                             "budget_adjusted": budget(c, s, sc, max(need_p, s["panels"]))}
    return {"worked_example": worked_example(c), "guided_repair": guided_repair(c), "blind_diagnosis": blind_diagnosis(c),
            "variants": variants(c), "stages": st, "remediation": remediation(c, coh, st), "settings": settings,
            "acceptance": evaluate_plan(c, coh, D["plans"]["acceptance"]), "retest": evaluate_plan(c, coh, D["plans"]["retest"])}


def main():
    out = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1))
    st = out["stages"]
    print(json.dumps({k: (v.get("pass_count"), v.get("mean_pct")) for k, v in st.items() if k != "BD-1"}))
    print(json.dumps({"acceptance": out["acceptance"], "retest": out["retest"]}))
    print(json.dumps({k: (v["budget"]["needed"], v["budget"]["available"], v["min_panels_to_fit"], v["schedule"]["counts"]) for k, v in out["settings"].items()}))


if __name__ == "__main__":
    main()
