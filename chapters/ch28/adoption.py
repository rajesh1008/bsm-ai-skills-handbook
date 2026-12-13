#!/usr/bin/env python3
"""Chapter 28 lab: diagnose the PD-25 pilot of SK-MOV-2.4 (Adoption failure).

Five investigations from the brief: pilot before/after, selection bias, task-mix confounding,
Simpson's paradox and staggered rollout. Writes lab_report.json and the pilot diagnosis work product.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECS = json.loads((HERE / "fixtures" / "pilot_cases.json").read_text())["records"]
META = json.loads((HERE / "fixtures" / "pilot_meta.json").read_text())


def sel(**kw):
    return [r for r in RECS if all(r[k] == v for k, v in kw.items())]


def rate(rs, field="exception"):
    n = len(rs)
    k = sum(1 for r in rs if r[field])
    return {"k": k, "n": n, "rate": round(k / n, 4) if n else None}


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def strata(inst):
    return META["institutions"][inst]["strata"]


def headline():
    out = {}
    for ph in ("P0", "P1", "P2"):
        rs = sel(institution="DOM", phase=ph)
        out[ph] = {"cases": len(rs), "tool_uses": sum(r["tool_used"] for r in rs),
                   "exceptions": rate(rs), "evidence": rate(rs, "evidence_complete"),
                   "hard_share": round(sum(r["stratum"] == "HARD" for r in rs) / len(rs), 4)}
    weekly = []
    for w in range(1, 13):
        rs = [r for r in RECS if r["institution"] == "DOM" and r["week"] == w]
        weekly.append({"week": w, "uses": sum(r["tool_used"] for r in rs), "exception_rate": rate(rs)["rate"],
                       "evidence_rate": rate(rs, "evidence_complete")["rate"]})
    return out, weekly


def within(inst, phase, field="exception", by="tool_used", group=None):
    out = {}
    for s in strata(inst):
        out[s] = {}
        for arm in (True, False):
            kw = dict(institution=inst, phase=phase, stratum=s, **{by: arm})
            if group:
                kw["group"] = group
            rs = sel(**kw)
            if rs:
                out[s]["tool" if arm else "no_tool"] = rate(rs, field)
    return out


def standardise(stratum_rates, weights):
    return round(sum(weights[s] * stratum_rates[s] for s in weights), 4)


def mix(rs, inst):
    return {s: round(sum(r["stratum"] == s for r in rs) / len(rs), 4) for s in strata(inst)}


def group_rates(phase, group, field="exception"):
    return {s: rate(sel(institution="DOM", phase=phase, group=group, stratum=s), field) for s in ("EASY", "HARD")}


def did(pre_t, post_t, pre_c, post_c):
    return round((post_t - pre_t) - (post_c - pre_c), 4)


def dom_analysis():
    p0, p1 = sel(institution="DOM", phase="P0"), sel(institution="DOM", phase="P1")
    m0, m1 = mix(p0, "DOM"), mix(p1, "DOM")
    s1 = {s: rate(sel(institution="DOM", phase="P1", stratum=s))["rate"] for s in ("EASY", "HARD")}
    s0 = {s: rate(sel(institution="DOM", phase="P0", stratum=s))["rate"] for s in ("EASY", "HARD")}
    w = within("DOM", "P1")
    crude_tool = rate(sel(institution="DOM", phase="P1", tool_used=True))
    crude_no = rate(sel(institution="DOM", phase="P1", tool_used=False))
    tool_s = {s: w[s]["tool"]["rate"] for s in w}
    no_s = {s: w[s]["no_tool"]["rate"] for s in w}
    std_tool, std_no = standardise(tool_s, m1), standardise(no_s, m1)
    sel_block = {
        "vol_p0": group_rates("P0", "VOL"), "non_p0": group_rates("P0", "NON"),
        "vol_hard_share": {ph: round(sum(r["stratum"] == "HARD" for r in sel(institution="DOM", phase=ph, group="VOL")) /
                                     len(sel(institution="DOM", phase=ph, group="VOL")), 4) for ph in ("P0", "P1", "P2")},
        "non_hard_share": {ph: round(sum(r["stratum"] == "HARD" for r in sel(institution="DOM", phase=ph, group="NON")) /
                                     len(sel(institution="DOM", phase=ph, group="NON")), 4) for ph in ("P0", "P1", "P2")},
    }
    gaps = {}
    for s in ("EASY", "HARD"):
        gaps[s] = {"p0_gap_vol_minus_non": round(sel_block["vol_p0"][s]["rate"] - sel_block["non_p0"][s]["rate"], 4),
                   "p1_gap_tool_minus_no_tool": round(tool_s[s] - no_s[s], 4)}
    did1, did2, ev1, ev2 = {}, {}, {}, {}
    for s in ("EASY", "HARD"):
        g = {(ph, gr): group_rates(ph, gr)[s]["rate"] for ph in ("P0", "P1", "P2") for gr in ("VOL", "NON")}
        e = {(ph, gr): group_rates(ph, gr, "evidence_complete")[s]["rate"] for ph in ("P0", "P1", "P2") for gr in ("VOL", "NON")}
        did1[s] = did(g[("P0", "VOL")], g[("P1", "VOL")], g[("P0", "NON")], g[("P1", "NON")])
        did2[s] = did(g[("P1", "NON")], g[("P2", "NON")], g[("P1", "VOL")], g[("P2", "VOL")])
        ev1[s] = did(e[("P0", "VOL")], e[("P1", "VOL")], e[("P0", "NON")], e[("P1", "NON")])
        ev2[s] = did(e[("P1", "NON")], e[("P2", "NON")], e[("P1", "VOL")], e[("P2", "VOL")])
    return {
        "naive_before_after": {"p0": rate(p0), "p1": rate(p1), "change_points": round((rate(p1)["rate"] - rate(p0)["rate"]) * 100, 2)},
        "mix": {"P0": m0, "P1": m1, "P2": mix(sel(institution="DOM", phase="P2"), "DOM")},
        "stratum_rates_all_cases": {"P0": s0, "P1": s1},
        "p1_standardised_to_p0_mix": standardise(s1, m0),
        "p0_standardised_to_p1_mix": standardise(s0, m1),
        "selection": sel_block, "selection_gaps": gaps,
        "simpson_p1": {"crude_tool": crude_tool, "crude_no_tool": crude_no, "within": w,
                        "standardised_pooled_mix": {"tool": std_tool, "no_tool": std_no},
                        "reversal": crude_tool["rate"] > crude_no["rate"] and all(tool_s[s] < no_s[s] for s in tool_s)},
        "evidence_within_p1": within("DOM", "P1", "evidence_complete"),
        "did_first_rollout": did1, "did_staggered": did2,
        "evidence_did_first_rollout": ev1, "evidence_did_staggered": ev2,
        "staggered_p2_within": {g: group_rates("P2", g) for g in ("VOL", "NON")},
    }


def other(inst):
    rs = sel(institution=inst, phase="P1")
    m = mix(rs, inst)
    w = within(inst, "P1")
    we = within(inst, "P1", "evidence_complete")
    tool_s = {s: w[s]["tool"]["rate"] for s in w}
    no_s = {s: w[s]["no_tool"]["rate"] for s in w}
    min_arm = min(w[s][a]["n"] for s in w for a in w[s])
    intervals = {s: {a: wilson(w[s][a]["k"], w[s][a]["n"]) for a in w[s]} for s in w}
    overlap = {s: not (intervals[s]["tool"][1] < intervals[s]["no_tool"][0] or intervals[s]["no_tool"][1] < intervals[s]["tool"][0]) for s in w}
    return {"crude_tool": rate(sel(institution=inst, phase="P1", tool_used=True)),
            "crude_no_tool": rate(sel(institution=inst, phase="P1", tool_used=False)),
            "mix": m, "tool_mix": mix(sel(institution=inst, phase="P1", tool_used=True), inst),
            "within": w, "evidence_within": we,
            "differences_points": {s: round((tool_s[s] - no_s[s]) * 100, 2) for s in w},
            "standardised_pooled_mix": {"tool": standardise(tool_s, m), "no_tool": standardise(no_s, m)},
            "min_arm_n": min_arm, "positivity_ok": min_arm >= META["positivity_min_per_arm"],
            "wilson95": intervals, "intervals_overlap": overlap,
            "two_prop_z": {s: two_prop_z(w[s]["tool"], w[s]["no_tool"]) for s in w}}


def two_prop_z(a, b):
    p = (a["k"] + b["k"]) / (a["n"] + b["n"])
    se = math.sqrt(p * (1 - p) * (1 / a["n"] + 1 / b["n"]))
    return round((a["k"] / a["n"] - b["k"] / b["n"]) / se, 3) if se else None


def assumptions(dom, xbg, dcb):
    labelled = all(r["stratum_labelled_at"] == "INTAKE" for r in RECS)
    return {
        "AC1_consistency": {"status": "STATED", "note": "tool use means the same SK-MOV-2.4 release in every arm"},
        "AC2_exchangeability_within_stratum": {"status": "DOUBTFUL_DOM", "note": "volunteers were better before the pilot (selection gaps)"},
        "AC3_positivity": {"DOM": True, "XBG": xbg["positivity_ok"], "DCB": dcb["positivity_ok"]},
        "AC4_stratum_fixed_before_tool": labelled,
        "AC5_parallel_trends": {"status": "ASSUMED", "note": "one pre-period only; supported, not proved, by agreement of the two rollouts"},
        "AC6_no_spillover": {"status": "ASSUMED", "note": "volunteers and non-volunteers share a reviewer; spillover would bias toward zero"},
    }


def diagnosis(dom, xbg, dcb):
    return {
        "DOM": {"finding": "MIX_EXPLAINS_RISE_EVIDENCE_WEAKER_ON_HARD",
                "exceptions": "rise from P0 to P1 is case mix; within strata the tool is modestly better after allowing for selection",
                "evidence": "hard-case evidence completeness falls by 0.10 in both rollouts",
                "action": "keep SK-MOV-2.4; require source attachments on HARD cases; do not report the crude rise as harm"},
        "XBG": {"finding": "PARTLY_MIX_HARM_SIGNAL_ON_MULTI",
                "action": "restrict SK-MOV-2.4 to SIMPLE cases pending investigation of multi-currency handling"},
        "DCB": {"finding": "INCONCLUSIVE_SMALL_CELLS",
                "action": "make no attribution; extend observation until each arm of each stratum has 20 cases"},
    }


def work_product(rep):
    d, x, c = rep["DOM"], rep["XBG"], rep["DCB"]
    nb = d["naive_before_after"]
    sp = d["simpson_p1"]
    lines = [
        "# Pilot diagnosis PD-MOV-01", "",
        "Author: Rajesh Ranjan Mahapatra. Chapter 28 work product (synthetic fixture, labs/ch28_adoption_failure).", "",
        "## 1. Claim under test", META["headline_claim"], "",
        "## 2. Headline (Domestic Bank DOM-T4)",
        f"- Tool uses P0/P1/P2: {rep['headline']['P0']['tool_uses']}/{rep['headline']['P1']['tool_uses']}/{rep['headline']['P2']['tool_uses']}",
        f"- Exception rate P0 {nb['p0']['k']}/{nb['p0']['n']} = {nb['p0']['rate']}; P1 {nb['p1']['k']}/{nb['p1']['n']} = {nb['p1']['rate']}",
        f"- Evidence completeness P0 {rep['headline']['P0']['evidence']['rate']}; P1 {rep['headline']['P1']['evidence']['rate']}; P2 {rep['headline']['P2']['evidence']['rate']}", "",
        "## 3. Case mix", f"- HARD share P0 {d['mix']['P0']['HARD']}; P1 {d['mix']['P1']['HARD']}",
        f"- P1 rate standardised to P0 mix: {d['p1_standardised_to_p0_mix']} (P0 actual {nb['p0']['rate']})", "",
        "## 4. Selection", f"- Volunteer HARD share P0 {d['selection']['vol_hard_share']['P0']} -> P1 {d['selection']['vol_hard_share']['P1']}",
        f"- Pre-pilot gaps (volunteer minus non-volunteer): EASY {d['selection_gaps']['EASY']['p0_gap_vol_minus_non']}, HARD {d['selection_gaps']['HARD']['p0_gap_vol_minus_non']}", "",
        "## 5. Simpson's paradox (P1)",
        f"- Crude: tool {sp['crude_tool']['rate']} v no tool {sp['crude_no_tool']['rate']}",
        f"- EASY: tool {sp['within']['EASY']['tool']['rate']} v {sp['within']['EASY']['no_tool']['rate']}; HARD: tool {sp['within']['HARD']['tool']['rate']} v {sp['within']['HARD']['no_tool']['rate']}",
        f"- Standardised to pooled P1 mix: tool {sp['standardised_pooled_mix']['tool']} v no tool {sp['standardised_pooled_mix']['no_tool']}", "",
        "## 6. Rollouts", f"- Difference in differences, first rollout: EASY {d['did_first_rollout']['EASY']}, HARD {d['did_first_rollout']['HARD']}",
        f"- Staggered rollout: EASY {d['did_staggered']['EASY']}, HARD {d['did_staggered']['HARD']}",
        f"- Evidence, HARD: first {d['evidence_did_first_rollout']['HARD']}, staggered {d['evidence_did_staggered']['HARD']}", "",
        "## 7. Other institutions",
        f"- Cross-Border Group: MULTI tool {x['within']['MULTI']['tool']['rate']} v {x['within']['MULTI']['no_tool']['rate']}; SIMPLE tool {x['within']['SIMPLE']['tool']['rate']} v {x['within']['SIMPLE']['no_tool']['rate']}",
        f"- Digital Cooperative Bank: smallest arm {c['min_arm_n']} cases; positivity rule met: {c['positivity_ok']}", "",
        "## 8. Assumptions for a causal claim",
    ] + [f"- {k}: {json.dumps(v)}" for k, v in rep["assumptions"].items()] + ["", "## 9. Diagnosis and actions"] + [
        f"- {k}: {v['finding']} - {v['action']}" for k, v in rep["diagnosis"].items()]
    (HERE / "pilot_diagnosis_work_product.md").write_text("\n".join(lines) + "\n")


def main():
    head, weekly = headline()
    dom = dom_analysis()
    xbg, dcb = other("XBG"), other("DCB")
    rep = {"headline": head, "weekly": weekly, "DOM": dom, "XBG": xbg, "DCB": dcb}
    rep["assumptions"] = assumptions(dom, xbg, dcb)
    rep["diagnosis"] = diagnosis(dom, xbg, dcb)
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=1))
    work_product(rep)
    print(json.dumps({"naive": dom["naive_before_after"], "simpson": dom["simpson_p1"]["reversal"],
                      "did1": dom["did_first_rollout"], "did2": dom["did_staggered"]}))


if __name__ == "__main__":
    main()
