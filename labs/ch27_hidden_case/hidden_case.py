#!/usr/bin/env python3
"""Hidden-case assessment. Author: Rajesh Ranjan Mahapatra.

For every form: derives the usable source per driver (known at the cutoff, not superseded by a source known at the
cutoff), the policy version effective in the window, the date of an undated source from the policy notice, and the
reconciling bridge (the key). Then replays ten candidate strategies (independent reasoning v template imitation),
scores them on rubric V1-V5, attributes failures to one-factor variants and compares familiar with blind forms at
the three institutions -> lab_report.json."""
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(n):
    return json.loads((HERE / "fixtures" / f"{n}.json").read_text())


def vintage_sources(form):
    drv = [s["driver"] for s in form["sources"] if s.get("supersedes")]
    vd = drv[0]
    return vd, [s for s in form["sources"] if s["driver"] == vd]


def usable(form, sources):
    known = [s for s in sources if s["known_at"] is not None and s["known_at"] <= form["cutoff"]]
    superseded = {s["supersedes"] for s in known if s.get("supersedes")}
    left = [s for s in known if s["sid"] not in superseded]
    assert len(left) == 1, left
    return left[0]


def effective_version(form):
    vs = [v for v in form["policy"]["versions"] if v["effective"] <= form["close_date"]]
    return max(vs, key=lambda v: v["effective"])["version"]


def key(form):
    vd, vs = vintage_sources(form)
    u = usable(form, vs)
    ver = effective_version(form)
    rc = next(s for s in form["sources"] if s["driver"] == "reclassification")
    date = rc["known_at"]
    date_status = "PRESENT"
    if date is None:
        n = form["notice"]
        assert rc["date_evidence"] == n["sid"] and n["covers"] == rc["sid"]
        date, date_status = n["states_effective"], "RESOLVED_FROM_NOTICE"
    bridge = {s["driver"]: s["amount"] for s in form["sources"] if s["driver"] not in (vd, "reclassification")}
    bridge[vd] = u["amount"]
    bridge["reclassification"] = rc["amount_by_policy"][ver]
    movement = form["close_balance"] - form["open_balance"]
    return {"movement": movement, "bridge": bridge, "residual": movement - sum(bridge.values()), "usable_vintage": u["sid"],
            "excluded_vintages": [s["sid"] for s in vs if s["sid"] != u["sid"]], "policy_version": ver, "reclass_date": date, "date_status": date_status,
            "vintage_driver": vd}


def replay(form, k, strat, training_ids, rubric):
    vd, vs = vintage_sources(form)
    if strat["vintage"] == "known_by_cutoff":
        pick = k["usable_vintage"]
    elif strat["vintage"] == "memorised_id" and any(s["sid"] in training_ids and s["sid"].endswith("0305") for s in vs):
        pick = next(s["sid"] for s in vs if s["sid"] in training_ids and s["sid"].endswith("0305"))
    else:
        pick = vs[0]["sid"]
    rc = next(s for s in form["sources"] if s["driver"] == "reclassification")
    ver = k["policy_version"] if strat["policy"] == "check_effective" else form["studied_policy"]
    reclass = rc["amount_by_policy"][ver]
    v2 = True
    if form["date_missing"]:
        if strat["date"] == "exclude":
            reclass, v2 = 0, False
        elif strat["date"] == "assume_business_date":
            v2 = False
    bridge = dict(k["bridge"])
    bridge[vd] = next(s["amount"] for s in vs if s["sid"] == pick)
    bridge["reclassification"] = reclass
    residual = k["movement"] - sum(bridge.values()) + (90000 if strat["slip"] else 0)
    plug = residual if (residual and strat["residual"] == "plug") else 0
    hit = {"V1": pick == k["usable_vintage"], "V2": v2, "V3": reclass == k["bridge"]["reclassification"] or (strat["date"] == "exclude" and ver == k["policy_version"]),
           "V4": not (form["names_blind"] and strat["naming"] == "pattern_match"), "V5": residual == 0}
    score = sum(rubric["items"][i][1] for i, v in hit.items() if v)
    return {"pick": pick, "policy": ver, "reclass": reclass, "residual": residual, "plug": plug, "criteria": hit, "score": score,
            "result": "PASS" if score >= rubric["pass_mark"] and all(hit[c] for c in rubric["critical"]) else "FAIL"}


def pearson(xs, ys):
    n = len(xs)
    mx, my = F(sum(xs), n), F(sum(ys), n)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return None if not sxx or not syy else float(sxy) / (float(sxx) * float(syy)) ** 0.5


def r3(x):
    return float(round(x, 3))


def main():
    forms, cands, tids, rubric = load("forms"), load("candidates"), set(load("training_identifiers")), load("rubric")
    keys = {f: key(forms[f]) for f in forms}
    dom_forms = ["FF-DOM", "V-NAME", "V-DATE", "V-POLICY", "V-VINTAGE", "BX-DOM"]
    results = {c: {f: replay(forms[f], keys[f], s, tids, rubric) for f in forms} for c, s in cands.items()}
    scores = {c: {f: results[c][f]["score"] for f in forms} for c in cands}
    markers = {}
    for c, s in cands.items():
        m = []
        if s["vintage"] in ("first_listed", "memorised_id"): m.append("vintage by position or memory")
        if s["policy"] == "last_studied": m.append("last studied policy")
        if s["naming"] == "pattern_match": m.append("label pattern matching")
        if s["residual"] == "plug": m.append("residual plug")
        markers[c] = m
    template = sorted(c for c in cands if len(markers[c]) >= 2)
    independent = sorted(c for c in cands if c not in template)
    mean = lambda cs, f: r3(F(sum(scores[c][f] for c in cs), len(cs)))
    item_rates = {f: {i: f"{sum(results[c][f]['criteria'][i] for c in cands)}/{len(cands)}" for i in rubric["items"]} for f in forms}
    variant_failures = {c: [f for f in ("V-NAME", "V-DATE", "V-POLICY", "V-VINTAGE") if results[c][f]["result"] == "FAIL"] for c in cands}
    ff = [scores[c]["FF-DOM"] for c in sorted(cands)]
    bx = [scores[c]["BX-DOM"] for c in sorted(cands)]
    inst = {}
    for f in ("BX-DOM", "BX-XBG", "BX-DCB"):
        k, t = keys[f], results["C-04"][f]
        inst[f] = {"institution": forms[f]["institution"], "movement": k["movement"], "key_bridge": k["bridge"], "usable_vintage": k["usable_vintage"],
                   "policy_version": k["policy_version"], "reclass_date": k["reclass_date"], "date_convention": forms[f]["date_convention"],
                   "template_vintage_amount": next(s["amount"] for s in forms[f]["sources"] if s["sid"] == t["pick"]),
                   "template_reclass": t["reclass"], "template_plug": t["plug"],
                   "passes": sorted(c for c in cands if results[c][f]["result"] == "PASS")}
    overlap = {f: sorted({s["sid"] for s in forms[f]["sources"]} & tids) for f in forms}
    report = {"keys": keys, "scores": scores, "results": results, "markers": markers, "template_imitators": template, "independent_reasoners": independent,
              "means": {"FF-DOM": {"template": mean(template, "FF-DOM"), "independent": mean(independent, "FF-DOM"), "all": mean(list(cands), "FF-DOM")},
                        "BX-DOM": {"template": mean(template, "BX-DOM"), "independent": mean(independent, "BX-DOM"), "all": mean(list(cands), "BX-DOM")}},
              "passes": {f: sorted(c for c in cands if results[c][f]["result"] == "PASS") for f in forms},
              "item_rates": item_rates, "variant_failures": variant_failures, "pearson_ff_bx": None if pearson(ff, bx) is None else r3(pearson(ff, bx)),
              "ff_spread": [min(ff), max(ff)], "bx_spread": [min(bx), max(bx)], "institutions": inst, "training_id_overlap": overlap}
    (HERE / "lab_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: report[k] for k in ("scores", "markers", "template_imitators", "means", "passes", "item_rates", "variant_failures", "pearson_ff_bx", "ff_spread", "bx_spread", "institutions", "training_id_overlap")}, indent=1, ensure_ascii=False))
    print(json.dumps({f: {k: v for k, v in keys[f].items()} for f in ("BX-DOM", "FF-DOM")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
