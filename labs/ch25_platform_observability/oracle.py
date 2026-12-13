#!/usr/bin/env python3
"""Independent oracle for Chapter 25. Reads fixtures/*.json only; imports no lab code. Author: Rajesh Ranjan Mahapatra.
Recounts uses, distinct cases, repeats and probes by sorting events per case reference, re-derives the stored schema from
the decision questions, recomputes the blind-sample proportions and score intervals by solving the quadratic directly,
recomputes the escalation test by summing hypergeometric terms with exact fractions, replays the monitors, and
re-derives small-cell suppression and late events."""
import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
J = lambda n: json.loads((FX / f"{n}.json").read_text())


def score_interval(k, n, z2=Q(38416, 10000)):
    # solve (p - phat)^2 = z^2 p (1 - p) / n for p
    ph = Q(k, n)
    a = 1 + z2 / n
    b = -(2 * ph + z2 / n)
    c = ph * ph
    disc = float(b * b - 4 * a * c) ** 0.5
    return [round((float(-b) - disc) / (2 * float(a)), 3), round((float(-b) + disc) / (2 * float(a)), 3)]


def choose(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(1, k + 1):
        r = r * (n - k + i) // i
    return r


def main():
    ev, smp, mon = J("events"), J("assessments"), J("monitors")
    by_week = defaultdict(list)
    for e in sorted(ev, key=lambda e: e["use_id"]):
        by_week[e["week"]].append(e)
    W = {}
    for w, es in sorted(by_week.items()):
        firsts = {}
        cnt = Counter(e["case_ref"] for e in es if e["case_ref"])
        for e in es:
            if e["case_ref"] and e["case_ref"] not in firsts:
                firsts[e["case_ref"]] = e
        f = list(firsts.values())
        res = [e for e in f if e["outcome"] == "RESULT"]
        W[w] = {"uses": len(es), "cases": len(f), "repeats": sum(v - 1 for v in cnt.values()), "probes": sum(1 for e in es if not e["case_ref"]),
                "res": len(res), "esc": sum(e["outcome"] == "ESCALATE" for e in f), "cab": sum(e["outcome"] == "ABANDON" for e in f),
                "uns": sum(e["unsupported_claims"] > 0 for e in res), "ovr": sum(bool(e["override"]) for e in res)}
    per = {}
    for name, lo, hi in (("before", 1, 4), ("after", 5, 8)):
        t = Counter()
        for w in range(lo, hi + 1):
            t.update(W[w])
        s = [a for a in smp if lo <= a["week"] <= hi]
        k = sum(a["grade"] == "CORRECT" for a in s)
        per[name] = {**dict(t), "quality": f"{k}/{len(s)}", "interval": score_interval(k, len(s)), "critical": sum(a["grade"] == "CRITICAL" for a in s)}
    b, a = per["before"], per["after"]
    # one-sided hypergeometric tail for the escalation fall
    N, n1, K = b["cases"] + a["cases"], b["cases"], b["esc"] + a["esc"]
    p = sum(Q(choose(K, x) * choose(N - K, n1 - x), choose(N, n1)) for x in range(b["esc"], K + 1))
    # monitors
    keymap = {"case_abandon_rate": ("cab", "cases"), "escalation_rate": ("esc", "cases"), "unsupported_rate": ("uns", "res"), "override_rate": ("ovr", "res")}
    fires = {}
    for mid in ("MA", "MB", "MC", "MD"):
        m = mon[mid]
        nk, dk = keymap[m["metric"]]
        th = Q(m["threshold"])
        test = (lambda x: x > th) if m["direction"] == "above" else (lambda x: x < th)
        raw = [w for w in W if test(Q(W[w][nk], W[w][dk]))]
        pooled = []
        for w in W:
            if w - 1 not in W:
                continue
            kk, nn = W[w][nk] + W[w - 1][nk], W[w][dk] + W[w - 1][dk]
            if nn >= mon["pooled"]["min_denominator"] and test(Q(kk, nn)):
                pooled.append(w)
        fires[mid] = {"raw": raw, "pooled": pooled}
    # schema
    need = set()
    for q in J("questions"):
        if q.get("telemetry_scope", True):
            need.update(q["needs"])
    stored = sorted(f["name"] for f in J("fields") if (f["transform"] or f["name"]) in need)
    dropped = sorted(f["name"] for f in J("fields") if (f["transform"] or f["name"]) not in need)
    # institutions
    I = J("institutions")
    k = I["k_min"]
    xs = sorted(u for u, v in I["XBG"]["units"].items() if v["tokens"] < k)
    d = I["DCB"]
    late = sum(d["cases_per_branch_day"] for v in d["branches"].values() for day in range(1, d["working_days"] + 1) if day + v["lag"] > d["close_day"])
    reg = defaultdict(int)
    for v in d["branches"].values():
        reg[v["region"]] += v["tokens"]
    out = {"periods": per, "escalation_p": round(float(p), 3), "monitors": fires, "stored_fields": stored, "dropped_fields": dropped,
           "uses_ratio": round(a["uses"] / b["uses"], 3), "rework": [b["ovr"], a["ovr"]], "cases_ratio": round(a["cases"] / b["cases"], 3),
           "xbg_primary": xs, "dcb_branches_suppressed": sum(v["tokens"] < k for v in d["branches"].values()),
           "dcb_regions": dict(sorted(reg.items())), "dcb_late": f"{late}/{len(d['branches']) * d['cases_per_branch_day'] * d['working_days']}"}
    (FX.parent / "oracle_output.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
