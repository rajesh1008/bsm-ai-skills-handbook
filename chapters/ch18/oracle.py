#!/usr/bin/env python3
"""Independent oracle for the Chapter 18 lab. Reads fixtures JSON only and imports no lab code.

Recomputes, by pair enumeration rather than matrices, the audit levels, observed and expected agreement, Cohen's kappa,
linear and quadratic weighted kappa, the binary and critical-flag agreement (reporting undefined cases), the meaningful
disagreements, adjudicated levels, accuracy against the audit key, the calibration round, the prevalence experiment
and the keys for packets CH18-A and CH18-R.
Run: python3 labs/ch18_rubric_reliability/oracle.py > labs/ch18_rubric_reliability/oracle_output.json"""
import json
from fractions import Fraction
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"


def rd(n):
    return json.loads((FX / n).read_text())


src = rd("sources.json")
REG = {s["id"]: (s["vintage"] == src["report_date"], s["reconciles"]) for s in src["sources"]}
resp = rd("responses.json")["responses"]
mk = {m["response"]: m for m in rd("marks.json")["marks"]}
cal = rd("calibration.json")["items"]
prev = rd("prevalence.json")["tables"]
pk = rd("packets.json")


def level(claim, cited):
    if not claim:
        return 0
    if cited not in REG:
        return 1
    fresh, rec = REG[cited]
    return 3 if (fresh and rec) else 2


def agree(xs, ys, cats, w):
    n = len(xs)
    po = Fraction(sum(w(x, y) for x, y in zip(xs, ys)), 1) / n
    pe = Fraction(0)
    for c1 in cats:
        for c2 in cats:
            pe += w(c1, c2) * Fraction(xs.count(c1), n) * Fraction(ys.count(c2), n)
    if pe == 1:
        return [str(po), str(pe), None]
    return [str(po), str(pe), str((po - pe) / (1 - pe))]


def ident(a, b):
    return 1 if a == b else 0


def lin(a, b):
    return 1 - Fraction(abs(a - b), 3)


def quad(a, b):
    return 1 - Fraction((a - b) ** 2, 9)


def fl(s):
    return None if s is None else round(float(Fraction(s)), 3)


out = {"audit": {}, "kappa": {}, "binary": {}, "critical": {}}
for r in resp:
    out["audit"][r["id"]] = level(r["claim"], r["source_cited"])
groups = {"ALL": [r["id"] for r in resp]}
for inst in ("DOM", "XBG", "DCB"):
    groups[inst] = [r["id"] for r in resp if r["institution"] == inst]
for g, ids in groups.items():
    a = [mk[i]["REV-A"] for i in ids]
    b = [mk[i]["REV-B"] for i in ids]
    out["kappa"][g] = {"unweighted": [fl(x) for x in agree(a, b, range(4), ident)],
                       "linear": fl(agree(a, b, range(4), lin)[2]), "quadratic": fl(agree(a, b, range(4), quad)[2])}
    out["binary"][g] = [fl(x) for x in agree([x >= 2 for x in a], [x >= 2 for x in b], [True, False], ident)]
    out["critical"][g] = [fl(x) for x in agree([mk[i]["critical_A"] for i in ids], [mk[i]["critical_B"] for i in ids], [True, False], ident)]

meaningful = []
for i in groups["ALL"]:
    a, b = mk[i]["REV-A"], mk[i]["REV-B"]
    if abs(a - b) >= 2 or ((a >= 2) != (b >= 2)) or mk[i]["critical_A"] != mk[i]["critical_B"]:
        meaningful.append(i)
out["meaningful"] = meaningful
out["adjudicated"] = {i: out["audit"][i] for i in meaningful}
final = {}
for i in groups["ALL"]:
    a, b = mk[i]["REV-A"], mk[i]["REV-B"]
    final[i] = out["audit"][i] if i in meaningful else min(a, b)
out["final"] = final
out["accuracy"] = {"REV-A": sum(mk[i]["REV-A"] == out["audit"][i] for i in final),
                   "REV-B": sum(mk[i]["REV-B"] == out["audit"][i] for i in final),
                   "final": sum(final[i] == out["audit"][i] for i in final),
                   "agreed_but_wrong": sorted(i for i in final if mk[i]["REV-A"] == mk[i]["REV-B"] != out["audit"][i])}
out["accuracy_by_institution"] = {g: {"REV-A": sum(mk[i]["REV-A"] == out["audit"][i] for i in ids), "REV-B": sum(mk[i]["REV-B"] == out["audit"][i] for i in ids),
                                     "final": sum(final[i] == out["audit"][i] for i in ids)} for g, ids in groups.items() if g != "ALL"}
ca = [c["REV-A"] for c in cal]
cb = [c["REV-B"] for c in cal]
out["calibration"] = {"unweighted": [fl(x) for x in agree(ca, cb, range(4), ident)],
                      "linear": fl(agree(ca, cb, range(4), lin)[2]), "quadratic": fl(agree(ca, cb, range(4), quad)[2]),
                      "audit": {c["id"]: level(c["claim"], c["source_cited"]) for c in cal}}
out["prevalence"] = {}
for t in prev:
    xs = ["F"] * t["both_fail"] + ["F"] * t["a_only"] + ["P"] * t["b_only"] + ["P"] * t["both_pass"]
    ys = ["F"] * t["both_fail"] + ["P"] * t["a_only"] + ["F"] * t["b_only"] + ["P"] * t["both_pass"]
    out["prevalence"][t["id"]] = [fl(x) for x in agree(xs, ys, ["F", "P"], ident)]
sens = {}
for i in groups["ALL"]:
    a0, b0 = mk[i]["REV-A"], mk[i]["REV-B"]
    if a0 == b0:
        continue
    for who in ("REV-A", "REV-B"):
        xs = [mk[j]["REV-A"] for j in groups["ALL"]]
        ys = [mk[j]["REV-B"] for j in groups["ALL"]]
        k = groups["ALL"].index(i)
        if who == "REV-A":
            ys[k] = xs[k]
        else:
            xs[k] = ys[k]
        sens[i + "|" + who] = fl(agree(xs, ys, range(4), ident)[2])
out["sensitivity"] = sens
a_case = pk["CH18-A"]["case"]
r_a = next(r for r in resp if r["id"] == a_case)
out["acceptance"] = {"case": a_case, "final": level(r_a["claim"], r_a["source_cited"]), "disputed": r_a["source_cited"],
                     "fresh": REG[r_a["source_cited"]][0], "reconciles": REG[r_a["source_cited"]][1]}
rr = pk["CH18-R"]
out["retest"] = {"case": rr["case"], "final": level(rr["claim"], rr["source_cited"]), "disputed": rr["source_cited"],
                 "fresh": REG[rr["source_cited"]][0], "reconciles": REG[rr["source_cited"]][1]}
print(json.dumps(out, indent=2))
