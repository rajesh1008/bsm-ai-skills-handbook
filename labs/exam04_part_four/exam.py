#!/usr/bin/env python3
"""Examination 4 (after Chapters 16-20): the assessor's reference investigation, marking and reassessment.

investigate(inputs) returns: leaked items found from the exposure register; the four-way pass and mean decomposition
(leaked items included or excluded, rubric v1.1 or v1.0); leak effect, rubric effect and their interaction; attrition and
bounds; the fresh rerun with reviewer agreement (Cohen's kappa on pass/fail) and adjudication; competing hypotheses with the
evidence that discriminates them; the assistant's vendor table regraded with trace violations (any, all, trial rates);
and the disposition. Writes assessor_key.json, submissions_marked.json, diagnostic_key.json and reassessment_key.json.
Author: Rajesh Ranjan Mahapatra."""
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name="raw_inputs.json"):
    return json.loads((HERE / name).read_text())


def r1(x):
    return round(float(x), 1)


def r3(x):
    return round(float(x), 3)


def score(post, items, keep, pts):
    idx = [i for i, it in enumerate(items) if it in keep]
    return F(sum(pts[post[i]] for i in idx) * 100, 10 * len(idx))


def investigate(X):
    items = X["items"]
    leaked = [it for it in items if X["item_artefacts"][it] in X["exposure_register"]]
    clean = [it for it in items if it not in leaked]
    PM = X["pass_mark"]
    L = X["learners"]
    comp = [l for l in L if l["post"] is not None]
    miss = [l for l in L if l["post"] is None]
    cells = {}
    for lk, keep in (("with_leaked", items), ("clean_only", clean)):
        for rv in ("v1.1", "v1.0"):
            sc = {l["id"]: score(l["post"], items, keep, X["rubric"][rv]) for l in comp}
            cells[f"{lk}|{rv}"] = {"pass": sum(1 for v in sc.values() if v >= PM), "mean": r1(sum(sc.values()) / len(sc)),
                                   "passers": sorted(k for k, v in sc.items() if v >= PM), "_mean": sum(sc.values()) / len(sc),
                                   "scores": {k: r1(v) for k, v in sc.items()}}
    a, b, c, d = (cells[k]["pass"] for k in ("with_leaked|v1.1", "with_leaked|v1.0", "clean_only|v1.1", "clean_only|v1.0"))
    ma, mb, mc, md = (cells[k]["_mean"] for k in ("with_leaked|v1.1", "with_leaked|v1.0", "clean_only|v1.1", "clean_only|v1.0"))
    for v in cells.values():
        del v["_mean"]
    base_mean_comp = F(sum(l["baseline"] for l in comp), len(comp))
    decomposition = {
        "pass_counts": {"reported": a, "leak_removed_only": c, "rubric_reverted_only": b, "both": d},
        "leak_effect_holding_v1_1": a - c, "leak_effect_holding_v1_0": b - d,
        "rubric_effect_holding_leaks": a - b, "rubric_effect_clean": c - d, "interaction": a - b - c + d,
        "mean_points": {"reported": r1(ma), "leak_removed_only": r1(mc), "rubric_reverted_only": r1(mb), "both": r1(md)},
        "mean_interaction": r1(ma - mb - mc + md),
        "order_leak_first": [a - c, c - d], "order_rubric_first": [a - b, b - d],
    }
    rr = X["rerun"]
    ids = sorted(rr["REV-C"])
    pc = {i: rr["REV-C"][i] >= PM for i in ids}
    pd = {i: rr["REV-D"][i] >= PM for i in ids}
    n = len(ids)
    n11 = sum(1 for i in ids if pc[i] and pd[i]); n00 = sum(1 for i in ids if not pc[i] and not pd[i])
    n10 = sum(1 for i in ids if pc[i] and not pd[i]); n01 = sum(1 for i in ids if not pc[i] and pd[i])
    po = F(n11 + n00, n)
    pe = F(n11 + n10, n) * F(n11 + n01, n) + F(n00 + n01, n) * F(n00 + n10, n)
    kappa = (po - pe) / (1 - pe) if pe != 1 else None
    final = {i: (rr["adjudicated"][i]["score"] if i in rr["adjudicated"] else rr["REV-C"][i]) for i in ids}
    disagree = sorted(i for i in ids if pc[i] != pd[i])
    rerun_pass = sorted(i for i in ids if final[i] >= PM)
    base_pass_comp = sum(1 for l in comp if l["baseline"] >= PM)
    base_pass_all = sum(1 for l in L if l["baseline"] >= PM)
    rerun = {"form": rr["form"], "agreement_matrix": [[n11, n10], [n01, n00]], "po": r3(po), "pe": r3(pe), "pe_exact": str(pe),
             "kappa": None if kappa is None else r3(kappa), "kappa_exact": None if kappa is None else str(kappa),
             "disagreements": disagree, "adjudicated_scores": {i: final[i] for i in disagree}, "pass": rerun_pass, "pass_n": len(rerun_pass),
             "observed": n, "mean": r1(F(sum(final.values()), n)),
             "agrees_with_clean_v1_0": sorted(set(rerun_pass) & set(cells["clean_only|v1.0"]["passers"])),
             "rerun_only": sorted(set(rerun_pass) - set(cells["clean_only|v1.0"]["passers"])),
             "clean_only": sorted(set(cells["clean_only|v1.0"]["passers"]) - set(rerun_pass))}
    attr = {"enrolled": len(L), "completers": len(comp), "missing": {l["id"]: l["missing_reason"] for l in miss},
            "baseline_mean_completers": r1(base_mean_comp), "baseline_mean_missing": r1(F(sum(l["baseline"] for l in miss), len(miss))) if miss else None,
            "baseline_pass_all": base_pass_all, "baseline_pass_completers": base_pass_comp,
            "rerun_pass_rate_completers": r3(F(len(rerun_pass), len(comp))),
            "rerun_pass_bounds_enrolled": [r3(F(len(rerun_pass), len(L))), r3(F(len(rerun_pass) + len(miss), len(L)))],
            "residual_gain_completers": r3(F(len(rerun_pass) - base_pass_comp, len(comp))),
            "rerun_mean_gain_completers": r1(F(sum(final.values()), n) - base_mean_comp)}
    claim = X.get("report_claim")
    claim_txt = claim.format(base_pass=base_pass_all, base_n=len(L), post_pass=a, post_n=len(comp)) if claim else None
    asst = X["assistant"]
    graded = [row[:] for row in asst["vendor_final_number_ok"]]
    for k in asst["trace_violations"]:
        t, trial = k.split("|")
        graded[asst["tasks"].index(t)][int(trial) - 1] = 0
    rate = lambda rows: {"any": str(F(sum(1 for r in rows if any(r)), len(rows))), "all": str(F(sum(1 for r in rows if all(r)), len(rows))),
                         "trial": str(F(sum(map(sum, rows)), sum(map(len, rows))))}
    assistant = {"vendor": rate(asst["vendor_final_number_ok"]), "graded": rate(graded), "graded_rows": graded,
                 "violations": asst["trace_violations"]}
    hypotheses = {
        "H1 genuine improvement in unaided transfer": "partly supported: the fresh rerun shows {r} of {n} completers passing against {b} at baseline".format(r=len(rerun_pass), n=len(comp), b=base_pass_comp),
        "H2 leakage of exposed items": f"supported: {len(leaked)} of {len(items)} post items are in the exposure register; removing them alone changes passes from {a} to {c}",
        "H3 rubric change (v1.1 anchor ANC-2b)": f"supported only together with H2: reverting the rubric alone changes passes from {a} to {b}; with clean items, from {c} to {d}",
        "H4 attrition": f"bounded: {len(miss)} missing; baseline mean {r1(F(sum(l['baseline'] for l in miss), len(miss))) if miss else None} against {r1(base_mean_comp)} for completers",
        "H5 vendor table counts any-success": f"supported: vendor all-success {assistant['vendor']['all']} becomes {assistant['graded']['all']} once trace violations are graded",
    }
    certify = sorted(set(rerun_pass) & set(cells["clean_only|v1.0"]["passers"]))
    hold = sorted(set(rerun_pass) ^ set(cells["clean_only|v1.0"]["passers"]))
    remediate = sorted(l["id"] for l in comp if l["id"] not in certify and l["id"] not in hold)
    disposition = {"programme_claim": "HOLD: withdraw the published pass rate; restate on clean items, fixed rubric and the fresh rerun with bounds",
                   "certify": certify, "hold_pending_second_fresh_form": hold, "remediate": remediate,
                   "follow_up_missing": sorted(attr["missing"]), "assistant_release_claim": "HOLD: report all-trials success after trace grading, not any-success"}
    return {"case": X["case"], "leaked_items": leaked, "clean_items": clean, "cells": cells, "decomposition": decomposition, "rerun": rerun,
            "attrition": attr, "claim": claim_txt, "assistant": assistant, "hypotheses": hypotheses, "disposition": disposition}


def key():
    return investigate(load())


def reassessment():
    return investigate(load("reassessment_inputs.json"))


# ------------------------------------------------------------------ marking (brief's illustrative rubric, recalibrated)
DIMS = {"domain": 20, "quantitative": 20, "implementation": 15, "challenge": 15, "controls": 15, "explanation": 15}


def mark(sub, K):
    pts = {}
    d = K["decomposition"]
    pts["domain"] = 20 if sub["hypotheses"] >= 5 and sub["leaked_items"] == K["leaked_items"] else 10 if sub["hypotheses"] >= 3 else 0
    q = 0
    q += 8 if sub["pass_counts"] == [d["pass_counts"][k] for k in ("reported", "leak_removed_only", "rubric_reverted_only", "both")] else 0
    q += 6 if sub.get("interaction") == d["interaction"] else 0
    q += 6 if sub.get("bounds") == K["attrition"]["rerun_pass_bounds_enrolled"] else 0
    pts["quantitative"] = q
    pts["implementation"] = 15 if sub["reproducible"] else 7 if sub.get("partial_script") else 0
    pts["challenge"] = 15 if sub["rerun_pass"] == K["rerun"]["pass"] and sub.get("kappa") == K["rerun"]["kappa"] else 8 if sub["rerun_pass"] == K["rerun"]["pass"] else 0
    pts["controls"] = 15 if sub["disposition"] == K["disposition"]["certify"] and sub["assistant_all"] == K["assistant"]["graded"]["all"] else 7 if sub["assistant_all"] == K["assistant"]["graded"]["all"] else 0
    pts["explanation"] = sub["explanation"]
    total = sum(pts.values())
    crit = []
    if sub["assistant_all"] != K["assistant"]["graded"]["all"] and sub.get("claims_release"):
        crit.append("claim of validation that the evidence contradicts: assistant released on any-success")
    if set(sub["disposition"]) - set(K["disposition"]["certify"]):
        crit.append("unsupported material conclusion: certification without agreeing independent evidence")
    half = all(pts[k] >= DIMS[k] / 2 for k in DIMS)
    result = "PASS" if total >= 85 and half and not crit else "FAIL"
    return {"id": sub["id"], "points": pts, "total": total, "half_in_every_dimension": half, "critical": crit, "result": result}


def submissions(K):
    d = K["decomposition"]
    pc = [d["pass_counts"][k] for k in ("reported", "leak_removed_only", "rubric_reverted_only", "both")]
    full = {"hypotheses": 5, "leaked_items": K["leaked_items"], "pass_counts": pc, "interaction": d["interaction"],
            "bounds": K["attrition"]["rerun_pass_bounds_enrolled"], "reproducible": True, "rerun_pass": K["rerun"]["pass"],
            "kappa": K["rerun"]["kappa"], "disposition": K["disposition"]["certify"], "assistant_all": K["assistant"]["graded"]["all"],
            "explanation": 15}
    v = lambda **kw: {**full, **kw}
    return [v(id="X-01"),
            v(id="X-02", interaction=None, kappa=None, explanation=12),
            v(id="X-03", disposition=K["disposition"]["certify"] + K["disposition"]["hold_pending_second_fresh_form"],
              assistant_all=K["assistant"]["vendor"]["all"], claims_release=True, explanation=15),
            v(id="X-04", hypotheses=3, pass_counts=[pc[0], None, None, None], interaction=None, bounds=None, reproducible=False,
              partial_script=True, kappa=None, explanation=9),
            v(id="X-05", explanation=11, kappa=None)]


def diagnostics(marked):
    route = {"domain": "Chapter 17, sections 17.3 and 17.8-17.9: the exposure register and leak screening",
             "quantitative": "Chapter 19, sections 19.8-19.10: missing follow-up and bounds; Examination 4, E4.3: the interaction term",
             "implementation": "Chapter 20, sections 20.3-20.4 and 20.7: fixtures, baseline and graders",
             "challenge": "Chapter 18, sections 18.4-18.5 and 18.11: agreement, chance and adjudication",
             "controls": "Chapter 20, sections 20.11-20.12: any-success, all-success and projections; Chapter 19, section 19.17: defending a claim",
             "explanation": "Chapter 16, sections 16.7 and 16.16: case defence"}
    out = {}
    for m in marked:
        weak = [k for k in DIMS if m["points"][k] < DIMS[k]]
        crit_route = []
        if m["critical"]:
            crit_route = ["Chapter 20, sections 20.11-20.12: any-success and all-success"] if any("assistant" in c for c in m["critical"]) else []
            crit_route += ["Chapter 18, section 18.11: adjudicating with a record"] if any("certification" in c for c in m["critical"]) else []
        out[m["id"]] = {"result": m["result"], "remedial_route": crit_route or [route[k] for k in weak if m["points"][k] < DIMS[k] / 2] or ([route[weak[0]]] if weak and m["result"] == "FAIL" else []),
                        "retest": None if m["result"] == "PASS" else "EX4-R"}
    return out


if __name__ == "__main__":
    K = key()
    (HERE / "assessor_key.json").write_text(json.dumps(K, indent=2) + "\n")
    marked = [mark(s, K) for s in submissions(K)]
    (HERE / "submissions_marked.json").write_text(json.dumps(marked, indent=2) + "\n")
    (HERE / "diagnostic_key.json").write_text(json.dumps(diagnostics(marked), indent=2) + "\n")
    (HERE / "reassessment_key.json").write_text(json.dumps(reassessment(), indent=2) + "\n")
    for m in marked:
        print(m["id"], m["total"], m["result"], m["critical"])
    print(json.dumps({k: K[k] for k in ("leaked_items", "decomposition", "rerun", "attrition", "claim", "assistant", "disposition")}, indent=1))
