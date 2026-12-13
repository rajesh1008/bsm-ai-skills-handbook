#!/usr/bin/env python3
"""Chapter 29 lab: retirement drill RD-MOV-01 for SK-MOV-3.1 during the January 2027 close.

Measures manual fallback performance at three institutions, discovers dependent materials three ways,
checks the compatible replacement SK-MOV-3.2 and classifies how downstream lessons and clients respond.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"


def load(name):
    return json.loads((FIX / name).read_text())


def correct(a):
    return a["bridge_total"] == a["movement_key"] and "SRC-STALE" not in a["sources_cited"]


def error_type(a):
    if correct(a):
        return None
    return "stale" if "SRC-STALE" in a["sources_cited"] else "plug"


def summarise(attempts):
    n = len(attempts)
    k = sum(correct(a) for a in attempts)
    mins = sum(a["minutes"] for a in attempts)
    return {"n": n, "correct": k, "accuracy": round(k / n, 4), "mean_minutes": round(mins / n, 3),
            "evidence_complete": sum(a["evidence_complete"] for a in attempts),
            "errors": {t: sum(error_type(a) == t for a in attempts) for t in ("plug", "stale")}}


def fallback():
    fx = load("fallback_attempts.json")
    days = {o["operator"]: o["days_since_manual_practice"] for o in fx["operators"]}
    thr = load("timeline.json")["practice_threshold_days"]
    out = {}
    for inst in ("DOM", "XBG", "DCB"):
        at = [a for a in fx["attempts"] if a["institution"] == inst]
        recent = [a for a in at if days[a["operator"]] <= thr]
        stale = [a for a in at if days[a["operator"]] > thr]
        per_op = {}
        for op in sorted({a["operator"] for a in at}):
            s = summarise([a for a in at if a["operator"] == op])
            per_op[op] = {"days": days[op], "correct": s["correct"], "n": s["n"], "mean_minutes": s["mean_minutes"]}
        out[inst] = {"all": summarise(at), "recent": summarise(recent), "stale": summarise(stale), "per_operator": per_op}
    base = summarise(load("assisted_baseline.json")["attempts"])
    return out, base


def capacity(fb):
    t = load("timeline.json")
    cap = t["operators"] * t["operator_hours_per_day"] * t["days_remaining"] * 60
    rem = t["remaining_explanations"]
    allm = fb["DOM"]["all"]["mean_minutes"]
    recm = fb["DOM"]["recent"]["mean_minutes"]
    n_recent = sum(1 for v in fb["DOM"]["per_operator"].values() if v["days"] <= t["practice_threshold_days"])
    cap_recent = n_recent * t["operator_hours_per_day"] * t["days_remaining"] * 60
    before = t["cases_before_replacement"]
    scen = {
        "S1_all_manual_all_operators": {"needed": round(rem * allm, 1), "capacity": cap,
                                        "expected_errors": round(rem * (1 - fb["DOM"]["all"]["accuracy"]), 1)},
        "S2_manual_recent_operators_only": {"needed": round(rem * recm, 1), "capacity": cap_recent,
                                            "expected_errors": round(rem * (1 - fb["DOM"]["recent"]["accuracy"]), 1)},
        "S3_recent_manual_until_replacement": {"needed": round(before * recm + (rem - before) * t["assisted_minutes_assumption"], 1), "capacity": cap,
                                        "expected_errors": round(before * (1 - fb["DOM"]["recent"]["accuracy"]), 1)},
    }
    for s in scen.values():
        s["fits"] = s["needed"] <= s["capacity"]
        s["slack"] = round(s["capacity"] - s["needed"], 1)
    return scen


def resolve(dep, aliases):
    return aliases.get(dep, dep)


def discover():
    reg = load("artefacts.json")
    target, aliases = reg["retired"], reg["aliases"]
    arts = {a["id"]: a for a in reg["artefacts"]}
    callers = {t["caller"] for t in reg["traffic"] if resolve(t["target"], aliases) == target}

    def trace(use_aliases, use_traffic):
        direct = set()
        for a in reg["artefacts"]:
            deps = [resolve(d, aliases) if use_aliases else d for d in a["deps"]]
            if target in deps:
                direct.add(a["id"])
        if use_traffic:
            direct |= callers
        found = set(direct)
        changed = True
        while changed:
            changed = False
            for a in reg["artefacts"]:
                if a["id"] not in found and any(d in found for d in a["deps"]):
                    found.add(a["id"])
                    changed = True
        return sorted(direct), sorted(found)

    d_full, full = trace(True, True)
    _, reg_only = trace(True, False)
    _, no_alias = trace(False, False)
    kw = sorted(a["id"] for a in reg["artefacts"] if any(k.lower() in a["text"].lower() for k in reg["keywords"]))
    truth = set(full)
    return {"direct": d_full, "indirect": sorted(set(full) - set(d_full)), "dependents": full,
            "unregistered_callers": sorted(t["caller"] for t in reg["traffic"] if t.get("registered") is False),
            "registry_only": reg_only, "registry_without_aliases": no_alias,
            "keyword": {"hits": kw, "true": sorted(set(kw) & truth), "false": sorted(set(kw) - truth), "missed": sorted(truth - set(kw))},
            "missed_by_registry_only": sorted(truth - set(reg_only)), "missed_without_aliases": sorted(truth - set(no_alias))}


def compatibility():
    r = load("replacement.json")
    old, new = r["retired"], r["replacement"]
    ho = r["held_out"]
    checks = {
        "K1_same_contract_major": old["contract"].split()[1].split(".")[0] == new["contract"].split()[1].split(".")[0],
        "K2_inputs_superset_new_inputs_optional": set(old["inputs"]) <= set(new["inputs"]) and set(new["inputs"]) - set(old["inputs"]) <= set(new.get("optional_inputs", [])),
        "K3_outputs_superset": set(old["outputs"]) <= set(new["outputs"]),
        "K4_same_unit": old["unit"] == new["unit"],
        "K5_held_out_all_match": all(h["v32_residual"] == h["key_residual"] and h["v32_movement"] == h["key_movement"] for h in ho),
        "K6_retired_endpoint_points_to_replacement_and_fallback": r["retired_endpoint_response"]["code"] == "CAPABILITY_RETIRED"
        and r["retired_endpoint_response"]["replacement"] == new["id"] and bool(r["retired_endpoint_response"]["fallback"]),
    }
    return {"checks": checks, "compatible": all(checks.values()),
            "held_out": {"n": len(ho), "v31_correct": sum(h["v31_residual"] == 0 for h in ho), "v32_correct": sum(h["v32_residual"] == 0 and h["v32_movement"] == h["key_movement"] for h in ho)}}


RETIRED, REPLACEMENT = "SK-MOV-3.1", "SK-MOV-3.2"
PROBLEMS = ("SILENT_STALE", "STILL_TEACHES", "STALE_KEY", "UNVERIFIED")


def classify(item):
    p = item.get("probe")
    if not p:
        return "UNVERIFIED"
    if item["kind"] in ("client", "package"):
        if p.get("response") == "CAPABILITY_RETIRED" and p.get("fallback_shown"):
            return "RECOGNISES"
        if p.get("response") == "CAPABILITY_RETIRED":
            return "ERRORS_WITHOUT_FALLBACK"
        if p.get("served_by") == REPLACEMENT:
            return "RECOVERED"
        if p.get("served_by") == RETIRED:
            return "SILENT_STALE"
        return "UNVERIFIED"
    if RETIRED in p.get("references", []) and not p.get("obsolete_notice"):
        return "STALE_KEY" if item["kind"] == "exam_item" else "STILL_TEACHES"
    if p.get("obsolete_notice"):
        return "RECOGNISES"
    if REPLACEMENT in p.get("references", []):
        return "RECOVERED"
    return "UNVERIFIED"


def recognition(dependents):
    probes = load("probes_dom.json")
    cls = {p["item"]: classify(p) for p in probes}
    covered = sorted(set(dependents) & set(cls))
    return {"classes": cls, "problems": sorted(k for k, v in cls.items() if v in PROBLEMS),
            "dependents_probed": len(covered), "dependents_total": len(dependents),
            "unprobed_dependents": sorted(set(dependents) - set(cls))}


def work_product(rep):
    t = load("timeline.json")
    fb, cap, dis, comp, rec = rep["fallback"], rep["capacity"], rep["discovery"], rep["compatibility"], rep["recognition"]
    d = fb["DOM"]
    lines = ["# Retirement drill RD-MOV-01", "",
             "Author: Rajesh Ranjan Mahapatra. Chapter 29 work product (synthetic fixture, labs/ch29_retirement_portability).", "",
             "## 1. Capability retired", f"- {RETIRED} retired at {t['retired_at']} during the {t['close']}; replacement {REPLACEMENT} live at {t['replacement_live']}; deadline {t['deadline']}.", "",
             "## 2. Manual fallback (Domestic Bank)",
             f"- Fallback: {d['all']['correct']}/{d['all']['n']} correct, mean {d['all']['mean_minutes']} minutes; December assisted baseline {rep['baseline']['correct']}/{rep['baseline']['n']}, mean {rep['baseline']['mean_minutes']} minutes.",
             f"- Practised within {t['practice_threshold_days']} days: {d['recent']['correct']}/{d['recent']['n']}; not practised: {d['stale']['correct']}/{d['stale']['n']}.",
             f"- Errors: plug {d['all']['errors']['plug']}, stale source {d['all']['errors']['stale']}.",
             f"- Cross-Border Group {fb['XBG']['all']['correct']}/{fb['XBG']['all']['n']}; Digital Cooperative Bank {fb['DCB']['all']['correct']}/{fb['DCB']['all']['n']}.", "",
             "## 3. Close capacity"] + [f"- {k}: needed {v['needed']} of {v['capacity']} minutes, fits {v['fits']}, expected errors {v['expected_errors']}" for k, v in cap.items()] + [
             "", "## 4. Dependent materials", f"- Trace (declared, aliases, traffic): {len(dis['dependents'])} dependents ({len(dis['direct'])} direct, {len(dis['indirect'])} indirect).",
             f"- Registry only misses: {', '.join(dis['missed_by_registry_only'])}.",
             f"- Keyword search: {len(dis['keyword']['hits'])} hits, {len(dis['keyword']['true'])} true, {len(dis['keyword']['false'])} false, {len(dis['keyword']['missed'])} missed.", "",
             "## 5. Compatible replacement"] + [f"- {k}: {v}" for k, v in comp["checks"].items()] + [
             f"- Held-out cases: {REPLACEMENT} {comp['held_out']['v32_correct']}/{comp['held_out']['n']}; {RETIRED} {comp['held_out']['v31_correct']}/{comp['held_out']['n']}.", "",
             "## 6. Recognition of the obsolete capability"] + [f"- {k}: {v}" for k, v in rec["classes"].items()] + [
             "", "## 7. Verdict", f"- Drill not closed: {len(rec['problems'])} items still treat the retired capability as live ({', '.join(rec['problems'])}).",
             "- Each is assigned an owner and re-probed; the drill closes only when every dependent is probed and none is in a problem class."]
    (HERE / "retirement_drill_work_product.md").write_text("\n".join(lines) + "\n")


def main():
    fb, base = fallback()
    rep = {"fallback": fb, "baseline": base, "capacity": capacity(fb), "discovery": discover(), "compatibility": compatibility()}
    rep["recognition"] = recognition(rep["discovery"]["dependents"])
    rep["retirement_to_recovery_hours"] = 5
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=1))
    work_product(rep)
    print(json.dumps({"dom": fb["DOM"]["all"], "cap": rep["capacity"], "disc": rep["discovery"], "comp": rep["compatibility"], "rec": rep["recognition"]}, indent=0))


if __name__ == "__main__":
    main()
