#!/usr/bin/env python3
"""Independent oracle for Chapter 28. Reads fixtures/pilot_cases.json only and imports no lab code.

Uses exact fractions and a single tally pass, a different route from the lab's filter-and-count helpers.
"""
import json
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
records = json.loads((HERE / "fixtures" / "pilot_cases.json").read_text())["records"]

n = defaultdict(int)
x = defaultdict(int)
e = defaultdict(int)
for r in records:
    for key in [(r["institution"], r["phase"], "*", "*", "*"),
                (r["institution"], r["phase"], r["stratum"], "*", "*"),
                (r["institution"], r["phase"], r["stratum"], r["tool_used"], "*"),
                (r["institution"], r["phase"], "*", r["tool_used"], "*"),
                (r["institution"], r["phase"], r["stratum"], "*", r["group"])]:
        n[key] += 1
        x[key] += r["exception"]
        e[key] += r["evidence_complete"]


def q(d, key):
    return F(d[key], n[key])


def f4(v):
    return round(float(v), 4)


out = {}
P0, P1 = ("DOM", "P0", "*", "*", "*"), ("DOM", "P1", "*", "*", "*")
out["naive"] = [f4(q(x, P0)), f4(q(x, P1))]
mix0 = {s: F(n[("DOM", "P0", s, "*", "*")], n[P0]) for s in ("EASY", "HARD")}
mix1 = {s: F(n[("DOM", "P1", s, "*", "*")], n[P1]) for s in ("EASY", "HARD")}
out["mix_hard"] = [f4(mix0["HARD"]), f4(mix1["HARD"])]
out["p1_std_p0mix"] = f4(sum(mix0[s] * q(x, ("DOM", "P1", s, "*", "*")) for s in mix0))
out["crude_p1"] = {"tool": f4(q(x, ("DOM", "P1", "*", True, "*"))), "no_tool": f4(q(x, ("DOM", "P1", "*", False, "*")))}
out["within_p1"] = {s: {"tool": f4(q(x, ("DOM", "P1", s, True, "*"))), "no_tool": f4(q(x, ("DOM", "P1", s, False, "*")))} for s in ("EASY", "HARD")}
out["std_p1_pooled"] = {a: f4(sum(mix1[s] * q(x, ("DOM", "P1", s, t, "*")) for s in mix1)) for a, t in (("tool", True), ("no_tool", False))}


def g(d, ph, s, gr):
    return q(d, ("DOM", ph, s, "*", gr))


out["did_first"] = {s: f4((g(x, "P1", s, "VOL") - g(x, "P0", s, "VOL")) - (g(x, "P1", s, "NON") - g(x, "P0", s, "NON"))) for s in ("EASY", "HARD")}
out["did_staggered"] = {s: f4((g(x, "P2", s, "NON") - g(x, "P1", s, "NON")) - (g(x, "P2", s, "VOL") - g(x, "P1", s, "VOL"))) for s in ("EASY", "HARD")}
out["ev_did_first_hard"] = f4((g(e, "P1", "HARD", "VOL") - g(e, "P0", "HARD", "VOL")) - (g(e, "P1", "HARD", "NON") - g(e, "P0", "HARD", "NON")))
out["ev_did_staggered_hard"] = f4((g(e, "P2", "HARD", "NON") - g(e, "P1", "HARD", "NON")) - (g(e, "P2", "HARD", "VOL") - g(e, "P1", "HARD", "VOL")))
out["evidence_phase"] = [f4(q(e, ("DOM", ph, "*", "*", "*"))) for ph in ("P0", "P1", "P2")]
for inst, ss in (("XBG", ("SIMPLE", "MULTI")), ("DCB", ("STANDARD", "COMPLEX"))):
    tot = ("%s" % inst, "P1", "*", "*", "*")
    m = {s: F(n[(inst, "P1", s, "*", "*")], n[tot]) for s in ss}
    out[inst] = {"crude": {"tool": f4(q(x, (inst, "P1", "*", True, "*"))), "no_tool": f4(q(x, (inst, "P1", "*", False, "*")))},
                 "within": {s: {"tool": f4(q(x, (inst, "P1", s, True, "*"))), "no_tool": f4(q(x, (inst, "P1", s, False, "*")))} for s in ss},
                 "std": {a: f4(sum(m[s] * q(x, (inst, "P1", s, t, "*")) for s in ss)) for a, t in (("tool", True), ("no_tool", False))},
                 "min_arm": min(n[(inst, "P1", s, t, "*")] for s in ss for t in (True, False))}
# Challenge keys, recomputed from the packets alone when they exist.
for name in ("learner_packet.json", "retest_packet.json"):
    pf = HERE / "acceptance" / name
    if pf.exists():
        pk = json.loads(pf.read_text())
        cells = pk["cells"]
        nb = sum(v[0] for v in cells["before"].values())
        wts = {s: F(cells["before"][s][0], nb) for s in pk["strata"]}
        rb = {s: F(cells["before"][s][1], cells["before"][s][0]) for s in pk["strata"]}
        ra = {s: F(cells["after"][s][1], cells["after"][s][0]) for s in pk["strata"]}
        na = sum(v[0] for v in cells["after"].values())
        out[pk["packet"]] = {"crude_before": f4(F(sum(v[1] for v in cells["before"].values()), nb)),
                             "crude_after": f4(F(sum(v[1] for v in cells["after"].values()), na)),
                             "std_after_to_before_mix": f4(sum(wts[s] * ra[s] for s in wts)),
                             "within_changed": any(abs(ra[s] - rb[s]) > F(2, 100) for s in wts)}
(HERE / "oracle_output.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
