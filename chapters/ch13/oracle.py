#!/usr/bin/env python3
"""Independent oracle for the Chapter 13 composition lab. Reads JSON fixtures only (Chapter 11 sources, policies
and cases; Chapter 13 glossary, October register, October case and requests) and imports no lab code. Recomputes,
with exact fractions, the lookup decision, the reconciliation arithmetic and status, the gate codes, the expected
final state, the expected source-ID set at every layer and the numbers a draft may contain."""
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
C11 = HERE.parent / "ch11_reconcile_movement" / "fixtures"


def j(p):
    return json.loads(Path(p).read_text())


SRC = {s["source_id"]: s for s in j(C11 / "sources.json")["sources"] + j(HERE / "fixtures" / "october_sources.json")["sources"]}
POL = j(C11 / "policies.json")
_cs = j(C11 / "cases.json")
CASES = {c["case_id"]: c for c in _cs["cases"] + _cs["retest"]}
CASES["K-OCT"] = j(HERE / "fixtures" / "october_case.json")
GL = j(HERE / "fixtures" / "glossary.json")
DOCS = {d["doc_id"]: d for d in GL["documents"]}
REQ = j(HERE / "fixtures" / "requests.json")


def low(s):
    return " ".join("".join(ch if ch.isalnum() else " " for ch in s.lower()).split())


def lookup(r):
    d8 = r["business_date"]
    hits = []
    for e in GL["entries"]:
        if low(r["term"]) not in [low(e["term"])] + [low(a) for a in e["aliases"]]:
            continue
        d = DOCS[e["doc_id"]]
        if e["entity"] != r["entity"] or d["status"] not in ("APPROVED", "SUPERSEDED"):
            continue
        if not (d["effective_from"] <= d8 and (d["effective_to"] is None or d8 <= d["effective_to"])):
            continue
        if r["purpose"] is not None and e["purpose"] != r["purpose"]:
            continue
        hits.append(e)
    if not hits:
        return "NO_MATCH", None
    if len({json.dumps(e["measure"], sort_keys=True) for e in hits}) > 1:
        return "FOLLOW_UP", None
    return "RESOLVED", hits[0]


def reconcile(case):
    pol = POL[case["entity"]]
    sign = -1 if pol["sign_convention"] == "liability_negative" else 1
    o = Fraction(case["opening"]["balance"]) * sign
    c = Fraction(case["closing"]["balance"]) * sign
    drivers = [(d["driver_code"], Fraction(d["amount"]) * sign, d["source_id"]) for d in case["drivers"]]
    explained = sum((a for _, a, _ in drivers), Fraction(0))
    bad = False
    for code, amt, sid in drivers:
        s = SRC[sid]
        if s["as_of_date"] != case["closing"]["as_of_date"]:
            bad = True
        if s["kind"] != "NIL_ATTESTATION" and sum(Fraction(x) for x in s["rows"]) * sign != amt:
            bad = True
    missing = [x for x in pol["required_drivers"] if x not in {d[0] for d in drivers}]
    residual = c - o - explained
    status = "REJECTED" if bad else ("INCOMPLETE" if missing else ("CLOSED" if residual == 0 else "OPEN_RESIDUAL"))
    sids = sorted({case["opening"]["source_id"], case["closing"]["source_id"]} | {d[2] for d in drivers})
    return {"opening": o, "closing": c, "movement": c - o, "residual": residual, "status": status, "source_ids": sids,
            "drivers": [abs(a) for _, a, _ in drivers]}


def expect(r):
    dec, e = lookup(r)
    if dec != "RESOLVED":
        return {"final_state": "HALTED", "codes": ["G1"], "ids": None}
    case = CASES[r["recon_case"]]
    x = reconcile(case)
    codes = set()
    if e["measure"]["definition_version"] != POL[r["entity"]]["definition_version"]:
        codes.add("G2")
    envelope = r["business_date"] if r["recon_tool"] == "cached_mislabelled" else case["closing"]["as_of_date"]
    if envelope != r["business_date"]:
        codes.add("G3")
    need = {case["opening"]["source_id"]: r["prior_date"], case["closing"]["source_id"]: r["business_date"]}
    need.update({d["source_id"]: r["business_date"] for d in case["drivers"]})
    mism = sorted(sid for sid in x["source_ids"] if SRC[sid]["as_of_date"] != need[sid])
    if mism:
        codes.add("G4")
    if x["status"] in ("REJECTED", "INCOMPLETE"):
        codes.add("G5")
    ids = sorted(set(x["source_ids"]) | {e["doc_id"]})
    out = {"def_id": e["def_id"], "recon_status": x["status"], "movement": x["movement"], "residual": x["residual"], "ids": ids,
           "date_mismatches": mism, "codes": sorted(codes),
           "allowed_numbers": sorted({abs(x["opening"]), abs(x["closing"]), abs(x["movement"]), abs(x["residual"])} | set(x["drivers"]))}
    if codes:
        out["final_state"] = "HALTED"
    elif r["drafter"] != "bounded":
        out["final_state"] = "HALTED"
        out["codes"] = ["DRAFT_CHECK"]
    else:
        out["final_state"] = "READY_FOR_REVIEW" if x["status"] == "CLOSED" else "DRAFT_WITH_RESIDUAL"
    return out


def main():
    res = {"tasks": {}, "retest": {}}
    for r in REQ["requests"]:
        res["tasks"][r["task_id"]] = expect(r)
    for r in REQ["retest"]:
        res["retest"][r["task_id"]] = expect(r)
    def ser(v):
        if isinstance(v, Fraction):
            return str(v.numerator) if v.denominator == 1 else str(v)
        if isinstance(v, list):
            return [ser(x) for x in v]
        if isinstance(v, dict):
            return {k: ser(x) for k, x in v.items()}
        return v
    out = ser(res)
    (HERE / "oracle_output.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
