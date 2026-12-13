#!/usr/bin/env python3
"""Independent oracle for Chapter 12.

Reads corpus/*.json only and imports no lab code. Decides each query by a written rule table:
an answer must be an approved (or then-effective superseded) definition of the same entity, effective on the
date, whose purpose matches; ties at the best scope with different measures need a follow-up; nothing left
means no match. Exposure figures use exact fractions."""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = json.loads((HERE / "corpus" / "documents.json").read_text())
S = json.loads((HERE / "corpus" / "setting_dcb.json").read_text())
Q = json.loads((HERE / "corpus" / "queries.json").read_text())
DOCS = {d["doc_id"]: d for d in C["documents"] + S["documents"]}
ENTRIES = C["entries"] + S["entries"]


def word(s):
    return "".join(ch for ch in s.lower() if ch.isalnum() or ch == " ").strip()


def admissible(e, entity, as_of):
    d = DOCS[e["doc_id"]]
    in_force = d["effective_from"] <= as_of and (d["effective_to"] is None or d["effective_to"] >= as_of)
    return (e["kind"] == "DEFINITION" and d["doc_type"] != "REPORT" and d["status"] in ("APPROVED", "SUPERSEDED")
            and e["entity"] == entity and in_force)


def decide(term, entity, purpose, as_of):
    t = word(term)
    cand = [e for e in ENTRIES if (word(e["term"]) == t or t in [word(a) for a in e["aliases"]]) and admissible(e, entity, as_of)]
    if purpose is not None:
        cand = [e for e in cand if e["purpose"] == purpose]
    if not cand:
        return {"decision": "NO_MATCH"}
    if len({json.dumps(e["measure"], sort_keys=True) for e in cand}) > 1:
        return {"decision": "FOLLOW_UP", "candidates": sorted(e["def_id"] for e in cand)}
    return {"decision": "RESOLVED", "def_id": sorted(e["def_id"] for e in cand)[0], "measure": cand[0]["measure"]}


def exposure(m, f):
    coll = {"gross": 0, "net_eligible": f["eligible_collateral"], "net_all": f["all_collateral"],
            "net_pledged_shares": f["pledged_shares"]}[m["collateral"]]
    return int(Fraction(f["drawn"]) + Fraction(m["undrawn_factor"]) * Fraction(f["undrawn"]) - Fraction(coll))


def conflict(p):
    fac = next(f for f in Q["facilities"] if f["facility_id"] == p["facility_id"])
    got = {e: decide(p["term"], e, p["purpose"], p["as_of"]) for e in p["entities"]}
    a, b = (got[e] for e in p["entities"])
    differs = a["measure"] != b["measure"]
    return {"status": "CONFLICT" if differs else "NO_CONFLICT", "def_ids": [a["def_id"], b["def_id"]],
            "fields": sorted(k for k in a["measure"] if a["measure"][k] != b["measure"][k]),
            "exposure": [exposure(a["measure"], fac), exposure(b["measure"], fac)]}


def main():
    out = {"queries": {}, "exposure_F01": {}}
    for q in Q["queries"]:
        r = decide(q["term"], q["entity"], q["purpose"], q["as_of"])
        r.pop("measure", None)
        out["queries"][q["query_id"]] = r
    f1 = Q["facilities"][0]
    for e in ENTRIES:
        if e["measure"]:
            out["exposure_F01"][e["def_id"]] = exposure(e["measure"], f1)
    out["packet"] = conflict(Q["packet"])
    out["retest"] = conflict(Q["retest"])
    json.dump(out, sys.stdout, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
