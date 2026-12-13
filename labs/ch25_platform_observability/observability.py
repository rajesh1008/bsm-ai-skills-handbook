#!/usr/bin/env python3
"""Chapter 25 (Platform observability): minimal event schema, usage metrics with honest denominators, independent quality,
monitors with weekly and pooled rules, incentive audit, the popular tool, small-cell suppression and late events.
Reads fixtures/*.json and writes lab_report.json. Author: Rajesh Ranjan Mahapatra."""
import json
import math
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
Z = 1.96


def load(name):
    return json.loads((FX / f"{name}.json").read_text())


def r3(x):
    return None if x is None else round(float(x), 3)


def schema(fields, questions):
    needed = set()
    for q in questions:
        if q.get("telemetry_scope", True):
            needed |= set(q["needs"])
    out = {"keep": [], "transform": {}, "drop": [], "out_of_scope": [q["id"] for q in questions if not q.get("telemetry_scope", True)]}
    for f in fields:
        derived = f["transform"] or f["name"]
        if derived in needed and f["transform"]:
            out["transform"][f["name"]] = f["transform"]
        elif derived in needed:
            out["keep"].append(f["name"])
        else:
            out["drop"].append(f["name"])
    out["personal_kept_raw"] = [f["name"] for f in fields if f["name"] in out["keep"] and f["class"] in ("personal", "free_text")]
    out["candidate_fields"] = len(fields)
    out["stored_fields"] = len(out["keep"]) + len(out["transform"])
    return out


def week_metrics(evs):
    seen, first = set(), []
    repeats = probes = 0
    for e in evs:
        if e["case_ref"] is None:
            probes += 1
        elif e["case_ref"] in seen:
            repeats += 1
        else:
            seen.add(e["case_ref"])
            first.append(e)
    oc = lambda o: sum(1 for e in first if e["outcome"] == o)
    res = [e for e in first if e["outcome"] == "RESULT"]
    allres = [e for e in evs if e["outcome"] == "RESULT"]
    return {"uses": len(evs), "distinct_cases": len(first), "repeats": repeats, "probes": probes,
            "result": oc("RESULT"), "abstain": oc("ABSTAIN"), "escalate": oc("ESCALATE"), "case_abandon": oc("ABANDON"),
            "abandon_all": sum(1 for e in evs if e["outcome"] == "ABANDON"),
            "unsupported": sum(1 for e in res if e["unsupported_claims"] > 0), "override": sum(1 for e in res if e["override"]),
            "results_all": len(allres), "unsupported_all": sum(1 for e in allres if e["unsupported_claims"] > 0),
            "tokens": len({e["actor_token"] for e in evs}), "versions": sorted({e["skill_version"] for e in evs})}


RATES = {"case_abandon_rate": ("case_abandon", "distinct_cases"), "escalation_rate": ("escalate", "distinct_cases"),
         "abstain_rate": ("abstain", "distinct_cases"), "unsupported_rate": ("unsupported", "result"),
         "override_rate": ("override", "result"), "abandon_rate_all_uses": ("abandon_all", "uses"),
         "unsupported_rate_all_results": ("unsupported_all", "results_all")}


def add_rates(m):
    for k, (num, den) in RATES.items():
        m[k] = r3(F(m[num], m[den])) if m[den] else None
        m[k + "_exact"] = f"{m[num]}/{m[den]}"
    return m


def wilson(k, n):
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    hw = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return [round(c - hw, 3), round(c + hw, 3)]


def fisher_one_sided(a, n1, b, n2):
    """P(X >= a) for X hypergeometric: first group's count given the margins (a fall in the second group)."""
    total, K = n1 + n2, a + b
    den = math.comb(total, n1)
    return sum(math.comb(K, x) * math.comb(total - K, n1 - x) for x in range(a, min(K, n1) + 1)) / den


def monitors(weekly, mon):
    out = {}
    win, mind = mon["pooled"]["window_weeks"], mon["pooled"]["min_denominator"]
    for mid in ("MA", "MB", "MC", "MD"):
        m = mon[mid]
        num, den = RATES[m["metric"]]
        th = F(m["threshold"])
        fires = lambda k, n: (F(k, n) > th) if m["direction"] == "above" else (F(k, n) < th)
        raw, pooled, pooled_vals = [], [], {}
        for w in sorted(weekly):
            if fires(weekly[w][num], weekly[w][den]):
                raw.append(w)
            ws = [x for x in range(w - win + 1, w + 1) if x in weekly]
            k, n = sum(weekly[x][num] for x in ws), sum(weekly[x][den] for x in ws)
            if len(ws) < win or n < mind:
                pooled_vals[w] = "INSUFFICIENT"
                continue
            pooled_vals[w] = f"{k}/{n}"
            if fires(k, n):
                pooled.append(w)
        truth = set(mon["truth"]["regression_weeks"]) if mid in ("MC", "MD") else set(mon["truth"]["incentive_weeks"]) if mid == "MB" else set()
        out[mid] = {"raw_fires": raw, "pooled_fires": pooled, "pooled_values": {str(k): v for k, v in pooled_vals.items()},
                    "raw_false": [w for w in raw if w not in truth], "pooled_false": [w for w in pooled if w not in truth],
                    "raw_missed": sorted(truth - set(raw)), "pooled_missed": sorted(truth - set(pooled))}
    # naive abandonment over all uses with the same threshold
    th = F(mon["MA"]["threshold"])
    out["MA_naive_all_uses_fires"] = [w for w in sorted(weekly) if F(weekly[w]["abandon_all"], weekly[w]["uses"]) > th]
    return out


def institutions(I):
    k = I["k_min"]
    x = I["XBG"]["units"]
    primary = [u for u, v in x.items() if v["tokens"] < k]
    secondary = [u for u in x if u not in primary] if primary and len(x) - len(primary) == 1 else []
    xbg = {"primary_suppressed": primary, "secondary_suppressed": secondary,
           "published": {"XBG (entity total)": {"tokens": sum(v["tokens"] for v in x.values()), "uses": sum(v["uses"] for v in x.values())}},
           "recoverable_by_subtraction_if_unit_and_total_published": primary}
    d = I["DCB"]
    br = d["branches"]
    regions = {}
    for b, v in br.items():
        regions.setdefault(v["region"], []).append(b)
    late_by_branch = {}
    for b, v in br.items():
        late_by_branch[b] = sum(d["cases_per_branch_day"] for day in range(1, d["working_days"] + 1) if day + v["lag"] > d["close_day"])
    total = len(br) * d["cases_per_branch_day"] * d["working_days"]
    late = sum(late_by_branch.values())
    dcb = {"branch_suppressed": sorted(b for b, v in br.items() if v["tokens"] < k),
           "regions": {r: {"branches": bs, "tokens": sum(br[b]["tokens"] for b in bs), "published": sum(br[b]["tokens"] for b in bs) >= k}
                       for r, bs in sorted(regions.items())},
           "events_per_week": total, "late_events": late, "late_share": r3(F(late, total)), "late_share_exact": f"{late}/{total}",
           "late_by_branch": {b: n for b, n in late_by_branch.items() if n}, "max_lag_days": max(v["lag"] for v in br.values())}
    dom = {"suppressed": [u for u, v in I["DOM"]["units"].items() if v["tokens"] < k]}
    return {"k_min": k, "DOM": dom, "XBG": xbg, "DCB": dcb}


def main():
    fields, questions, ev, sample = load("fields"), load("questions"), load("events"), load("assessments")
    mon, metrics, I = load("monitors"), load("metrics"), load("institutions")
    weeks = sorted({e["week"] for e in ev})
    weekly = {w: add_rates(week_metrics([e for e in ev if e["week"] == w])) for w in weeks}
    periods = {}
    for name, ws in (("before", [1, 2, 3, 4]), ("after", [5, 6, 7, 8])):
        agg = {k: sum(weekly[w][k] for w in ws) for k in ("uses", "distinct_cases", "repeats", "probes", "result", "abstain", "escalate",
                                                       "case_abandon", "abandon_all", "unsupported", "override", "results_all", "unsupported_all")}
        add_rates(agg)
        s = [a for a in sample if a["week"] in ws]
        c = sum(a["grade"] == "CORRECT" for a in s)
        agg["sample"] = len(s)
        agg["sample_correct"] = c
        agg["sample_critical"] = sum(a["grade"] == "CRITICAL" for a in s)
        agg["quality"] = r3(F(c, len(s)))
        agg["quality_exact"] = f"{c}/{len(s)}"
        agg["quality_wilson95"] = wilson(c, len(s))
        periods[name] = agg
    b, a = periods["before"], periods["after"]
    ratio = lambda k: r3(F(a[k], b[k]))
    extra = a["uses"] - b["uses"]
    popular = {"uses_ratio": ratio("uses"), "uses_ratio_exact": f"{a['uses']}/{b['uses']}", "rework_ratio": ratio("override"),
               "rework_exact": [b["override"], a["override"]], "distinct_cases_ratio": ratio("distinct_cases"),
               "quality_unchanged": a["quality_exact"] == b["quality_exact"], "extra_uses": extra,
               "extra_from_repeats": a["repeats"] - b["repeats"], "extra_from_probes": a["probes"] - b["probes"],
               "extra_from_cases": a["distinct_cases"] - b["distinct_cases"], "results_all_ratio": ratio("results_all"),
               "distinct_results_change": a["result"] - b["result"]}
    esc_p = fisher_one_sided(b["escalate"], b["distinct_cases"], a["escalate"], a["distinct_cases"])
    audit = []
    for m in metrics:
        audit.append({**m, "distortion_risk": "HIGH" if m["movable_without_better_work"] and m["per_person_on_naive_board"] else
                      "MEDIUM" if m["movable_without_better_work"] else "LOW"})
    pct = lambda x, y: round(float(100 * F(x - y) / F(y)), 1)
    moved = {"uses": pct(a["uses"], b["uses"]), "results_all": pct(a["results_all"], b["results_all"]),
             "distinct_cases": pct(a["distinct_cases"], b["distinct_cases"]),
             "escalation_rate": pct(F(a["escalate"], a["distinct_cases"]), F(b["escalate"], b["distinct_cases"])),
             "independent_quality": pct(F(a["sample_correct"], a["sample"]), F(b["sample_correct"], b["sample"]))}
    naive_fields = ["analyst_name", "timestamp", "prompt_text", "response_text", "screen_seconds"]
    report = {"schema": schema(fields, questions), "weekly": {str(w): v for w, v in weekly.items()}, "periods": periods,
              "popular_tool": popular, "escalation_test": {"before": f"{b['escalate']}/{b['distinct_cases']}", "after": f"{a['escalate']}/{a['distinct_cases']}",
                                                           "fisher_one_sided_p": round(esc_p, 3)},
              "monitors": monitors(weekly, mon), "incentive_audit": audit, "moved_pct": moved,
              "naive_dashboard": {"fields_needed": naive_fields, "dropped_by_minimal_schema": [f for f in naive_fields if f in schema(fields, questions)["drop"]]},
              "institutions": institutions(I), "events": len(ev), "assessed": len(sample),
              "alert_counts": {"weekly": sum(len(v["raw_fires"]) for k, v in monitors(weekly, mon).items() if k in ("MA", "MB", "MC", "MD")),
                               "weekly_false": sum(len(v["raw_false"]) for k, v in monitors(weekly, mon).items() if k in ("MA", "MB", "MC", "MD")),
                               "pooled": sum(len(v["pooled_fires"]) for k, v in monitors(weekly, mon).items() if k in ("MA", "MB", "MC", "MD")),
                               "pooled_false": sum(len(v["pooled_false"]) for k, v in monitors(weekly, mon).items() if k in ("MA", "MB", "MC", "MD")),
                               "pooled_missed": sum(len(v["pooled_missed"]) for k, v in monitors(weekly, mon).items() if k in ("MA", "MB", "MC", "MD")),
                               "naive_abandonment": len(monitors(weekly, mon)["MA_naive_all_uses_fires"])},
              "unsupported_by_version": {v: sum(weekly[w]["unsupported"] for w in weeks if weekly[w]["versions"] == [v]) for v in ("2.2.0", "2.2.1")},
              "interval_limit_case": {"32/32": wilson(32, 32), "26/32": wilson(26, 32)}, "sample_step": {str(w): weekly[w]["result"] // 8 for w in weeks}}
    (HERE / "lab_report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({"periods": {k: {kk: v[kk] for kk in ("uses", "distinct_cases", "repeats", "probes", "result", "escalate", "override",
                     "unsupported", "quality_exact", "quality_wilson95", "abandon_rate_all_uses", "case_abandon_rate", "escalation_rate",
                     "unsupported_rate", "override_rate", "unsupported_rate_all_results")} for k, v in periods.items()},
                      "popular": popular, "esc": report["escalation_test"], "monitors": report["monitors"], "moved": moved,
                      "schema": report["schema"], "inst": report["institutions"]}, indent=0))


if __name__ == "__main__":
    main()
