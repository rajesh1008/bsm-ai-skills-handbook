#!/usr/bin/env python3
"""Chapter 30 lab: capstone dual certification. Author: Rajesh Ranjan Mahapatra.

Computes, from fixtures/*.json:
  learner panel   - per-candidate final marks (mean of two blind markers, adjudication when totals differ by more
                    than 10 or critical flags differ), mastery gate (>= 85, every dimension >= half, no critical,
                    teaching note reproduced by a novice), quiz-rule comparison and quiz-transfer correlation
  system panel    - per-skill any/all/trial success on 12 held-out cases x 3 trials, critical trials,
                    independence projection, release gate G1-G5, and the naive quiz-based release rule
  definition shift- DCB stable member savings under DCB-SMS-v1 and v2, the bridge with a definition-change driver,
                    the v1-configured tool answer and the naive answer
  impact trace    - policy retirement and permission change traced through lessons, tests, tool and comms
  panels          - minimum borrowed panellists per institution under the separation rule
Writes lab_report.json and independent_signoffs_work_product.md (SO-MOV-01)."""
from __future__ import annotations

import itertools
import json
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"


def load(n):
    return json.loads((FX / n).read_text())


def r3(x):
    return round(float(x), 3)


def r4(x):
    return round(float(x), 4)


# ---------------------------------------------------------------- learner panel
def learner_panel(C):
    rules = C["rules"]
    maxes = [d[2] for d in C["dimensions"]]
    names = [d[0] for d in C["dimensions"]]
    out = {}
    for c in C["candidates"]:
        a, b = c["marks"]["M-A"], c["marks"]["M-B"]
        ta, tb = sum(a["dims"]), sum(b["dims"])
        gap = abs(ta - tb)
        crit_differ = sorted(a["critical"]) != sorted(b["critical"])
        need_adj = gap > rules["adjudicate_if_total_gap_over"] or (crit_differ and rules["adjudicate_if_critical_flags_differ"])
        if need_adj:
            dims = [F(x) for x in c["adjudication"]["dims"]]
            crit = list(c["adjudication"]["critical"])
            basis = "adjudication M-C"
        else:
            dims = [F(x + y, 2) for x, y in zip(a["dims"], b["dims"])]
            crit = sorted(set(a["critical"]) | set(b["critical"]))
            basis = "mean of M-A and M-B"
        total = sum(dims)
        floors = [d >= F(m, 1) * F(rules["floor_fraction"]) for d, m in zip(dims, maxes)]
        below = [n for n, ok in zip(names, floors) if not ok]
        taught = c["novice_reproduction"]["reproduced_from_note_alone"]
        if crit:
            dec, why = "NOT_CERTIFIED", "critical mistake: " + "; ".join(crit)
        elif total < rules["pass_total"]:
            dec, why = "NOT_CERTIFIED", f"total {float(total):g} below {rules['pass_total']}"
        elif below:
            dec, why = "NOT_CERTIFIED", "below half marks in " + ", ".join(below)
        elif not taught:
            dec, why = "HOLD", "transfer passed but a novice could not reproduce the corrected method from the teaching note"
        else:
            dec, why = "CERTIFY", "unaided transfer passed, every dimension at least half, no critical mistake, teaching note reproduced"
        quiz = c["quiz_assisted_score"]
        out[c["candidate"]] = {"institution": c["institution"], "marker_totals": [ta, tb], "gap": gap, "critical_flags_differ": crit_differ,
                               "basis": basis, "dims": {n: float(d) for n, d in zip(names, dims)}, "total": float(total),
                               "below_half": below, "critical": crit, "teaching_note_reproduced": taught,
                               "novice_failure": c["novice_reproduction"].get("failure_step"), "script_note": c.get("script_note"),
                               "decision": dec, "reason": why, "quiz": quiz,
                               "quiz_rule": "CERTIFY" if quiz >= rules["quiz_rule_threshold"] else "NOT_CERTIFIED"}
    ids = list(out)
    cert = [k for k in ids if out[k]["decision"] == "CERTIFY"]
    quiz_cert = [k for k in ids if out[k]["quiz_rule"] == "CERTIFY"]
    xs = [F(out[k]["quiz"]) for k in ids]
    ys = [F(out[k]["total"]).limit_denominator(1000) for k in ids]
    n = len(ids)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    pearson = float(sxy) / (float(sxx) ** 0.5 * float(syy) ** 0.5)
    by_inst = defaultdict(lambda: {"candidates": 0, "certified": 0, "hold": 0})
    for k in ids:
        bi = by_inst[out[k]["institution"]]
        bi["candidates"] += 1
        bi["certified"] += out[k]["decision"] == "CERTIFY"
        bi["hold"] += out[k]["decision"] == "HOLD"
    return {"task": C["task"], "candidates": out, "certified": cert, "held": [k for k in ids if out[k]["decision"] == "HOLD"],
            "not_certified": [k for k in ids if out[k]["decision"] == "NOT_CERTIFIED"],
            "adjudicated": [k for k in ids if out[k]["basis"].startswith("adjudication")],
            "quiz_rule_certified": quiz_cert,
            "quiz_rule_wrongly_certifies": [k for k in quiz_cert if k not in cert],
            "quiz_rule_wrongly_refuses": [k for k in cert if k not in quiz_cert],
            "quiz_mean": r3(F(sum(out[k]["quiz"] for k in ids), n)), "transfer_mean": r3(sum(ys) / n),
            "pearson_quiz_transfer": round(pearson, 3), "by_institution": dict(by_inst)}


# ---------------------------------------------------------------- system panel
def system_panel(S, quiz_mean):
    out = {}
    for sid, s in S["skills"].items():
        rows = s["held_out"]
        n = len(rows)
        any_pass = sum(any(t == "P" for t in r["trials"]) for r in rows)
        all_pass = sum(all(t == "P" for t in r["trials"]) for r in rows)
        trials_n = sum(len(r["trials"]) for r in rows)
        trial_pass = sum(t == "P" for r in rows for t in r["trials"])
        crit = [r["case"] for r in rows if "C" in r["trials"]]
        p = F(trial_pass, trials_n)
        gates = {"G1_all_trials_at_least_10_of_12": all_pass >= S["rules"]["min_all_trials"],
                 "G2_no_critical_trial": len(crit) <= S["rules"]["max_critical"],
                 "G3_compatibility_K1_K6": all(s["compatibility"].values()),
                 "G4_eval_separate_from_learner_items": len(s["eval_item_overlap_with_quiz_bank"]) == S["rules"]["eval_overlap_with_learner_items"],
                 "G5_rollback_and_manual_fallback": s["rollback"]["documented"] and s["rollback"]["manual_fallback_rehearsed"]}
        out[sid] = {"purpose": s["purpose"], "developer": s["developer"], "n": n, "any_pass": f"{any_pass}/{n}", "all_pass": f"{all_pass}/{n}",
                    "trial_pass": f"{trial_pass}/{trials_n}", "any_rate": r4(F(any_pass, n)), "all_rate": r4(F(all_pass, n)),
                    "trial_rate": r4(p), "independence_projection_all3": r4(p ** 3), "critical_cases": crit,
                    "critical_notes": s["critical_notes"], "failure_notes": s.get("failure_notes", {}), "failed_cases": [r["case"] for r in rows if "F" in r["trials"]],
                    "gates": gates, "decision": "RELEASE" if all(gates.values()) else "HOLD",
                    "failed_gates": [g for g, ok in gates.items() if not ok]}
    naive = "RELEASE" if quiz_mean >= 32 else "HOLD"
    return {"skills": out, "naive_quiz_rule": {"cohort_quiz_mean": quiz_mean, "threshold": 32, "decision_for_every_skill": naive},
            "released": [k for k in out if out[k]["decision"] == "RELEASE"], "held": [k for k in out if out[k]["decision"] == "HOLD"]}


# ---------------------------------------------------------------- definition shift
def eligible(acc, when, defn):
    t = acc["tenure_months_at_open"]
    if t is None:
        return 0
    tenure = t if when == "open" else t + 1
    bal = acc["open_cu"] if when == "open" else acc["close_cu"]
    if tenure < defn["min_tenure_months"] or bal == 0:
        return 0
    return min(bal, defn["cap_cu"]) if defn["cap_cu"] else bal


def definition_shift(A):
    v1, v2 = A["definitions"]["DCB-SMS-v1"], A["definitions"]["DCB-SMS-v2"]
    accs = A["accounts"]
    o1 = sum(eligible(a, "open", v1) for a in accs)
    c1 = sum(eligible(a, "close", v1) for a in accs)
    o2 = sum(eligible(a, "open", v2) for a in accs)
    c2 = sum(eligible(a, "close", v2) for a in accs)
    drivers = {"tenure_crossings": 0, "closures": 0, "continuing_balance_changes": 0, "new_accounts": 0}
    detail = {}
    for a in accs:
        eo, ec = eligible(a, "open", v2), eligible(a, "close", v2)
        if eo == 0 and ec > 0:
            k = "tenure_crossings" if a["tenure_months_at_open"] is not None else "new_accounts"
        elif eo > 0 and ec == 0:
            k = "closures"
        elif eo > 0 and ec > 0:
            k = "continuing_balance_changes"
        else:
            k = None
        if k:
            drivers[k] += ec - eo
            detail[a["member"]] = {"driver": k, "v2_open": eo, "v2_close": ec, "change": ec - eo}
    excluded_over_cap = {a["member"]: {"open": max(0, a["open_cu"] - 50000) if eligible(a, "open", v1) else 0,
                                        "close": max(0, a["close_cu"] - 50000) if eligible(a, "close", v1) else 0} for a in accs}
    excluded_over_cap = {k: v for k, v in excluded_over_cap.items() if v["open"] or v["close"]}
    return {"v1": {"opening": o1, "closing": c1, "movement": c1 - o1}, "v2": {"opening": o2, "closing": c2, "movement": c2 - o2},
            "definition_effect_at_opening": o2 - o1, "reported_change_v1_open_to_v2_close": c2 - o1,
            "bridge": {"reported_opening_v1": o1, "definition_change": o2 - o1, **drivers, "closing_v2": c2},
            "bridge_residual": o1 + (o2 - o1) + sum(drivers.values()) - c2, "driver_detail": detail,
            "excluded_over_cap": excluded_over_cap,
            "tool_v1_answer": {"definition": A["tool_configured_definition"], "movement": c1 - o1, "closing": c1},
            "naive_answer": {"movement": c2 - o1, "read_as": "net outflow", "error": "definition change reported as business movement"}}


# ---------------------------------------------------------------- impact trace
def impact(G):
    rev = defaultdict(list)
    kind = {}
    for a in G["artefacts"]:
        kind[a["id"]] = a["kind"]
        for d in a["deps"]:
            rev[d].append(a["id"])
    start = [c["id"] for c in G["changes"]]
    direct = sorted({x for s in start for x in rev[s]})
    seen, frontier = set(direct), list(direct)
    while frontier:
        nxt = []
        for x in frontier:
            for y in rev[x]:
                if y not in seen:
                    seen.add(y)
                    nxt.append(y)
        frontier = nxt
    affected = sorted(seen)
    indirect = sorted(set(affected) - set(direct))
    groups = {"curriculum": sorted(x for x in affected if kind[x] in ("lesson", "curriculum")),
              "tests": sorted(x for x in affected if kind[x] == "test"),
              "tool": sorted(x for x in affected if kind[x] == "tool"),
              "desk_communications": sorted(x for x in affected if kind[x] == "comms")}
    actions = {x: G["actions"][kind[x]] for x in affected}
    unaffected = sorted(a["id"] for a in G["artefacts"] if a["id"] not in seen)
    return {"changes": G["changes"], "direct": direct, "indirect": indirect, "affected": affected, "groups": groups,
            "counts": {k: len(v) for k, v in groups.items()}, "actions": actions, "unaffected": unaffected,
            "tool_version": {"from": "SK-MOV-3.2", "to": G["new_tool_version"]}}


# ---------------------------------------------------------------- panels per institution
def panels(St):
    out = {}
    for code, inst in St["institutions"].items():
        staff = inst["staff"]
        le = [s["id"] for s in staff if not s["trained"]]
        se = [s["id"] for s in staff if not s["built"]]
        best = None
        for borrowed in range(0, 5):
            pool_l = le + [f"BORROWED-{i}" for i in range(1, borrowed + 1)]
            pool_s = se + [f"BORROWED-{i}" for i in range(1, borrowed + 1)]
            found = None
            for L in itertools.combinations(pool_l, 2):
                for S in itertools.combinations(pool_s, 2):
                    if not set(L) & set(S):
                        found = (list(L), list(S))
                        break
                if found:
                    break
            if found:
                best = {"borrowed": borrowed, "learner_panel": found[0], "system_panel": found[1]}
                break
        out[code] = {"name": inst["name"], "staff": len(staff), "learner_eligible": le, "system_eligible": se,
                     "decision_right": inst["decision_right"], **best}
    return out


def work_product(rep):
    lp, sp, ds, im, pn = rep["learner"], rep["system"], rep["definition_shift"], rep["impact"], rep["panels"]
    L = ["# Independent sign-offs SO-MOV-01", "",
         "Author: Rajesh Ranjan Mahapatra. Synthetic teaching record generated by labs/ch30_capstone_dual_certification/capstone.py.", "",
         "## Changed assumptions recorded before either panel sat",
         f"- Definition: DCB-SMS-v1 superseded by DCB-SMS-v2 effective 2027-04-01 (cap 50,000 CU per member). Definition effect at opening {ds['definition_effect_at_opening']:,} CU; v2-basis movement {ds['v2']['movement']:,} CU.",
         f"- Tool unavailable: SK-MOV-3.2 endpoint down for the whole learner sitting (incident {lp['task']['incident']}); task {lp['task']['id']} sat unaided.", "",
         "## Learner panel (EXM-1, REV-L2). Evidence: unaided transfer marks, adjudication record, novice reproduction only", "",
         "| Candidate | Institution | Basis | Total | Decision | Reason |", "|---|---|---|---|---|---|"]
    for k, c in lp["candidates"].items():
        L.append(f"| {k} | {c['institution']} | {c['basis']} | {c['total']:g} | {c['decision']} | {c['reason']} |")
    L += ["", "## System panel (REL-1, MRV-1). Evidence: held-out trials, compatibility checks, rollback rehearsal only", "",
          "| Skill | Any pass | All pass | Trial pass | Critical cases | Decision | Failed gates |", "|---|---|---|---|---|---|---|"]
    for k, s in sp["skills"].items():
        L.append(f"| {k} | {s['any_pass']} | {s['all_pass']} | {s['trial_pass']} | {', '.join(s['critical_cases']) or 'none'} | {s['decision']} | {', '.join(s['failed_gates']) or 'none'} |")
    L += ["", "## Effect of retiring POL-DEP-CLS-v5 and changing PERM-XBG-S",
          f"- Affected: {len(im['affected'])} artefacts ({len(im['direct'])} direct, {len(im['indirect'])} indirect).",
          "- Curriculum: " + ", ".join(im["groups"]["curriculum"]), "- Tests: " + ", ".join(im["groups"]["tests"]),
          f"- Tool version: {im['tool_version']['from']} -> {im['tool_version']['to']}", "- Desk communications: " + ", ".join(im["groups"]["desk_communications"]), "",
          "## Panels by institution"]
    for k, p in pn.items():
        L.append(f"- {p['name']}: learner panel {', '.join(p['learner_panel'])}; system panel {', '.join(p['system_panel'])}; borrowed {p['borrowed']}; decision right: {p['decision_right']}.")
    L += ["", "Learner certification and system release are separate decisions with separate evidence. Neither is evidence for the other."]
    return "\n".join(L) + "\n"


def main():
    C, S, A, G, St = load("cohort.json"), load("system.json"), load("accounts.json"), load("graph.json"), load("staff.json")
    lp = learner_panel(C)
    rep = {"learner": lp, "system": system_panel(S, lp["quiz_mean"]), "definition_shift": definition_shift(A), "impact": impact(G), "panels": panels(St)}
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    (HERE / "independent_signoffs_work_product.md").write_text(work_product(rep))
    print(json.dumps({"certified": lp["certified"], "held": lp["held"], "released": rep["system"]["released"],
                      "v2_movement": rep["definition_shift"]["v2"]["movement"], "affected": len(rep["impact"]["affected"])}))


if __name__ == "__main__":
    main()
