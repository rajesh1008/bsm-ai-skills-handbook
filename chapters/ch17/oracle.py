#!/usr/bin/env python3
"""Independent oracle for the Chapter 17 lab. Reads fixtures JSON only and imports no lab code.

Recomputes with its own logic: leak rules L1-L4 for every item, item arithmetic, every candidate's component scores with
exact fractions, the four grade grids, the quiz totals, and the excluded set and coverage for CH17-A and CH17-R.
Run: python3 labs/ch17_evaluation_sets/oracle.py > labs/ch17_evaluation_sets/oracle_output.json"""
import json
from fractions import Fraction
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"


def rd(n):
    return json.loads((FX / n).read_text())


fam = rd("families.json")
art = rd("exposure.json")["artefacts"]
bank = {i["id"]: i for i in rd("items.json")["items"]}
bp = rd("blueprint.json")
cands = rd("candidates.json")["candidates"]
pk = rd("packets.json")
RES = {f["id"] for f in fam["families"] if f["reserved"]}
SEEN_FAMS = {a["family"] for a in art}
SCALE = {"CU thousands": 1000, "CU": 1}


def tokens(s):
    out, cur = set(), ""
    for ch in s.lower() + " ":
        if ch.isalnum():
            cur += ch
        elif cur:
            out.add(cur)
            cur = ""
    return out


def jac(a, b):
    A, B = tokens(a), tokens(b)
    return Fraction(len(A & B), len(A | B))


def rules_for(it):
    r = set()
    ids = {a["id"] for a in art}
    if it["case_ref"] in ids:
        r.add("L1")
    if it["amounts"]:
        key = sorted(x * SCALE[it["unit"]] for x in it["amounts"])
        for a in art:
            if a["amounts"] and sorted(x * SCALE[a["unit"]] for x in a["amounts"]) == key:
                r.add("L2")
    if it["family"] in SEEN_FAMS:
        r.add("L3")
    if any(jac(it["text"], a["text"]) >= Fraction(3, 5) for a in art):
        r.add("L4")
    return sorted(r)


R = {k: rules_for(v) for k, v in bank.items()}


def right(c, it):
    r = R[it["id"]]
    if c["memorises"] and ("L1" in r or "L2" in r):
        return True
    return it["component"] in c["abilities"] and (it["family"] not in RES or c["reach"] == "all") and set(it["hidden"]).issubset(c["handles"])


def result(c, transfer):
    parts = dict(bp["fixed"])
    parts["TRANSFER"] = transfer
    tot = Fraction(0)
    tp = None
    for comp, ids in parts.items():
        k = sum(1 for x in ids if right(c, bank[x]))
        tot += Fraction(bp["weights"][comp] * k, len(ids))
        if comp == "TRANSFER":
            tp = Fraction(100 * k, len(ids))
    return tot, tp, len(c["workflow"])


def g(tot, tp, wf, rule):
    for step in rule:
        if tot >= step["total"] and tp >= step.get("transfer_pct", 0) and wf >= step.get("workflow", 0):
            return step["grade"]
    return "NOT_YET"


out = {"rules": R, "residuals": {}}
for k, it in bank.items():
    if len(it["amounts"]) >= 3:
        out["residuals"][k] = (it["amounts"][1] - it["amounts"][0]) - sum(it["amounts"][2:])
out["grid"] = {}
out["totals"] = {}
for v in ("v0", "v1"):
    for c in cands:
        tot, tp, wf = result(c, bp[f"transfer_{v}"])
        out["totals"][f"{v}|{c['id']}"] = [float(round(tot, 1)), float(round(tp, 1))]
        for rn in ("naive", "generalisation"):
            out["grid"].setdefault(f"{v}|{rn}", {})[c["id"]] = g(tot, tp, wf, bp["grade_rules"][rn])
qfam = {"F1": "IMPLEMENTATION", "F2": "RECALL", "F3": "RECALL", "F4": "RECALL"}
out["quiz"] = {c["id"]: sum(1 for a in art if a["id"][0] == "Q" and (c["memorises"] or qfam[a["family"]] in c["abilities"])) for c in cands}


def check(prop):
    ex = {x: R[x] for x in prop if R[x]}
    kept = [x for x in prop if not R[x]]
    pool = sorted(x for x, it in bank.items() if it["component"] == "TRANSFER" and it["family"] in RES and not R[x] and x not in prop)
    cov = set().union(*[set(bank[x]["hidden"]) for x in kept]) if kept else set()
    missing = sorted(set(bp["required_perturbations"]) - cov)
    return {"excluded": ex, "kept": kept, "missing_after_exclusion": missing, "pool": pool,
            "pool_can_complete": not (set(missing) - set().union(*[set(bank[x]["hidden"]) for x in pool]))}


out["acceptance"] = check(pk["acceptance"]["proposed_transfer"])
out["retest"] = check(pk["retest"]["proposed_transfer"])
print(json.dumps(out, indent=1))
