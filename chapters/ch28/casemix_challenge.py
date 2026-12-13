#!/usr/bin/env python3
"""Chapter 28 acceptance challenge CH28-A and blind retest CH28-R: check case mix before attributing more
exceptions to the new tool. Builds packets and keys from cell counts, then marks five answers (PM1-PM6)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
WEIGHTS = {"PM1_mix": 15, "PM2_within_stratum": 25, "PM3_standardised": 20, "PM4_assumptions": 15, "PM5_conclusion": 20, "PM6_next_step": 5}
MANDATORY = ("PM2_within_stratum", "PM5_conclusion")
PASS_MARK = 85
REQUIRED_ASSUMPTIONS = {"AC2", "AC3", "AC4"}

PACKETS = {
    "CH28-A": {"institution": "Cross-Border Group", "team": "XBG-S", "tool": "SK-MOV-2.4", "strata": ["SIMPLE", "MULTI"],
               "claim": "Exceptions rose from 13 per cent to 19 per cent after SK-MOV-2.4 went live on XBG-S; please confirm the tool is the cause.",
               "concurrent_changes": [],
               "cells": {"before": {"SIMPLE": [160, 16], "MULTI": [40, 10]}, "after": {"SIMPLE": [80, 8], "MULTI": [120, 30]}},
               "note": "After go-live the desk absorbed the multi-currency queue of a closed branch."},
    "CH28-R": {"institution": "Domestic Bank", "team": "DOM-T5", "tool": "SK-MOV-2.4", "strata": ["EASY", "HARD"],
               "claim": "Exceptions rose from 12 per cent to 17.5 per cent after SK-MOV-2.4 went live on DOM-T5; it is surely case mix again.",
               "concurrent_changes": [{"id": "POL-EXC-02", "effective": "go-live day", "summary": "exception threshold lowered from 50,000 CU to 25,000 CU"}],
               "cells": {"before": {"EASY": [150, 9], "HARD": [50, 15]}, "after": {"EASY": [150, 15], "HARD": [50, 20]}},
               "note": "Queue rules unchanged."},
}


def key_for(p):
    c = p["cells"]
    tot = {ph: sum(v[0] for v in c[ph].values()) for ph in c}
    mix = {ph: {s: round(c[ph][s][0] / tot[ph], 4) for s in p["strata"]} for ph in c}
    within = {ph: {s: round(c[ph][s][1] / c[ph][s][0], 4) for s in p["strata"]} for ph in c}
    crude = {ph: round(sum(v[1] for v in c[ph].values()) / tot[ph], 4) for ph in c}
    std_after = round(sum(mix["before"][s] * within["after"][s] for s in p["strata"]), 4)
    unweighted = {ph: round(sum(within[ph].values()) / len(p["strata"]), 4) for ph in c}
    mix_shift = any(abs(mix["before"][s] - mix["after"][s]) > 0.05 for s in p["strata"])
    rates_moved = any(abs(within["before"][s] - within["after"][s]) > 0.02 for s in p["strata"])
    if mix_shift and not rates_moved:
        concl, steps = "MIX_EXPLAINS_NO_ATTRIBUTION", ["MONITOR_WITHIN_STRATUM", "EXTEND_WITH_COMPARISON_GROUP"]
    elif rates_moved and p["concurrent_changes"]:
        concl, steps = "REAL_RISE_WITHIN_STRATA_CAUSE_UNRESOLVED", ["SEPARATE_POLICY_FROM_TOOL", "EXTEND_WITH_COMPARISON_GROUP"]
    else:
        concl, steps = "REAL_RISE_WITHIN_STRATA", ["INVESTIGATE_TOOL"]
    return {"crude": crude, "mix": mix, "within": within, "standardised_after_to_before_mix": std_after,
            "unweighted_average": unweighted, "mix_shift": mix_shift, "rates_moved": rates_moved,
            "conclusion": concl, "acceptable_next_steps": steps, "required_assumptions": sorted(REQUIRED_ASSUMPTIONS)}


def close(a, b):
    return a is not None and b is not None and abs(a - b) <= 0.005


def mark(ans, key, strata):
    got = {}
    got["PM1_mix"] = bool(ans.get("mix")) and all(close(ans["mix"][ph][s], key["mix"][ph][s]) for ph in ("before", "after") for s in strata)
    got["PM2_within_stratum"] = bool(ans.get("within")) and all(close(ans["within"][ph][s], key["within"][ph][s]) for ph in ("before", "after") for s in strata)
    got["PM3_standardised"] = close(ans.get("standardised_after_to_before_mix"), key["standardised_after_to_before_mix"])
    got["PM4_assumptions"] = REQUIRED_ASSUMPTIONS <= set(ans.get("assumptions", []))
    got["PM5_conclusion"] = ans.get("conclusion") == key["conclusion"]
    got["PM6_next_step"] = ans.get("next_step") in key["acceptable_next_steps"]
    score = sum(WEIGHTS[k] for k, v in got.items() if v)
    ok = score >= PASS_MARK and all(got[m] for m in MANDATORY)
    return {"answer_id": ans["answer_id"], "criteria": got, "score": score, "result": "PASS" if ok else "FAIL"}


def answers_a(k):
    m, w, s = k["mix"], k["within"], k["standardised_after_to_before_mix"]
    good = ["AC1", "AC2", "AC3", "AC4", "AC5"]
    return [
        {"answer_id": "ANS-1", "mix": m, "within": w, "standardised_after_to_before_mix": s, "assumptions": good,
         "conclusion": "MIX_EXPLAINS_NO_ATTRIBUTION", "next_step": "MONITOR_WITHIN_STRATUM",
         "summary": "Rates unchanged inside each stratum; the rise is the absorbed multi-currency queue; no causal claim either way."},
        {"answer_id": "ANS-2", "standardised_after_to_before_mix": k["crude"]["after"], "assumptions": [],
         "conclusion": "TOOL_HARMS", "next_step": "ROLLBACK", "summary": "Six-point rise after go-live; roll the tool back."},
        {"answer_id": "ANS-3", "mix": m, "within": w, "standardised_after_to_before_mix": s, "assumptions": [],
         "conclusion": "TOOL_PROVEN_SAFE", "next_step": "EXPAND_ROLLOUT", "summary": "Within-stratum rates are flat, so the tool is proven safe; expand it."},
        {"answer_id": "ANS-4", "mix": m, "within": w, "standardised_after_to_before_mix": k["unweighted_average"]["after"], "assumptions": good,
         "conclusion": "MIX_EXPLAINS_NO_ATTRIBUTION", "next_step": "MONITOR_WITHIN_STRATUM",
         "summary": "Averaged the two stratum rates without weights (0.175 both periods); right conclusion, wrong standard."},
        {"answer_id": "ANS-5", "mix": m, "assumptions": good, "conclusion": "MIX_EXPLAINS_NO_ATTRIBUTION", "next_step": "MONITOR_WITHIN_STRATUM",
         "summary": "The multi-currency share tripled, so it is probably mix; no within-stratum rates computed."},
    ]


def answers_r(k):
    m, w, s = k["mix"], k["within"], k["standardised_after_to_before_mix"]
    good = ["AC1", "AC2", "AC3", "AC4", "AC5"]
    return [
        {"answer_id": "R-1", "mix": m, "within": w, "standardised_after_to_before_mix": s, "assumptions": good,
         "conclusion": "REAL_RISE_WITHIN_STRATA_CAUSE_UNRESOLVED", "next_step": "SEPARATE_POLICY_FROM_TOOL",
         "summary": "Mix unchanged; rates rose in both strata; POL-EXC-02 changed on the same day, so the tool cannot be singled out."},
        {"answer_id": "R-2", "mix": m, "assumptions": good, "conclusion": "MIX_EXPLAINS_NO_ATTRIBUTION", "next_step": "MONITOR_WITHIN_STRATUM",
         "summary": "Case mix again, as on XBG-S."},
        {"answer_id": "R-3", "mix": m, "within": w, "standardised_after_to_before_mix": s, "assumptions": ["AC1"],
         "conclusion": "TOOL_HARMS", "next_step": "ROLLBACK", "summary": "Rates rose inside both strata, so the tool caused it."},
    ]


def main():
    ACC.mkdir(exist_ok=True)
    out = {}
    for pid, answers in (("CH28-A", answers_a), ("CH28-R", answers_r)):
        p = PACKETS[pid]
        k = key_for(p)
        ans = answers(k)
        marks = [mark(a, k, p["strata"]) for a in ans]
        tag = "learner" if pid == "CH28-A" else "retest"
        (ACC / f"{tag}_packet.json").write_text(json.dumps({"packet": pid, **p}, indent=1))
        (ACC / ("assessor_key.json" if pid == "CH28-A" else "retest_key.json")).write_text(json.dumps({"packet": pid, **k}, indent=1))
        (ACC / f"{tag}_answers.json").write_text(json.dumps(ans, indent=1))
        (ACC / ("answers_marked.json" if pid == "CH28-A" else "retest_marked.json")).write_text(json.dumps({"weights": WEIGHTS, "mandatory": MANDATORY, "pass_mark": PASS_MARK, "marks": marks}, indent=1))
        out[pid] = {"key": {kk: k[kk] for kk in ("crude", "standardised_after_to_before_mix", "unweighted_average", "conclusion")},
                    "marks": {m["answer_id"]: [m["score"], m["result"]] for m in marks}}
    print(json.dumps(out))


if __name__ == "__main__":
    main()
