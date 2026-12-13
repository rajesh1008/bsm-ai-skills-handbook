#!/usr/bin/env python3
"""Independent oracle for Chapter 11.

Reads fixtures/*.json only and imports no lab code. Uses exact fractions and its own rule table to derive each
case's status, residual and the codes of failed checks, so that reconcile.py can be compared against it."""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
J = lambda n: json.loads((HERE / "fixtures" / n).read_text())
SRC = {s["source_id"]: s for s in J("sources.json")["sources"]}
POL = J("policies.json")
CS = J("cases.json")


def frac(x):
    if type(x) is not str:
        return None
    try:
        return Fraction(x)
    except (ValueError, ZeroDivisionError):
        return None


def judge(c):
    p = POL[c["entity"]]
    sign = -1 if p["sign_convention"] == "liability_negative" else 1
    codes = set()
    bal = {}
    for side in ("opening", "closing"):
        s = c[side]
        v = frac(s["balance"])
        if v is None:
            codes.add("T1"); continue
        if s["unit"] != p["unit"]:
            codes.add("U1")
        if s["definition_version"] != p["definition_version"]:
            codes.add("C1")
        r = SRC.get(s["source_id"])
        if r is None:
            codes.add("S1")
        else:
            if r["as_of_date"] != s["as_of_date"]:
                codes.add("S3")
            if Fraction(sum(Fraction(x) for x in r["rows"])) != v:
                codes.add("S9")
        bal[side] = sign * v
    ids = [d.get("driver_id") for d in c["drivers"]]
    if len(ids) != len(set(ids)):
        codes.add("D1")
    explained = Fraction(0)
    present = set()
    for d in c["drivers"]:
        if d["driver_code"] not in p["permitted_drivers"]:
            codes.add("D2")
        present.add(d["driver_code"])
        v = frac(d["amount"])
        if v is None:
            codes.add("T1"); continue
        if d["unit"] != p["unit"]:
            codes.add("U1")
        r = SRC.get(d.get("source_id"))
        if r is None:
            codes.add("S1")
        else:
            if r["as_of_date"] != c["closing"]["as_of_date"]:
                codes.add("S3")
            if r["status"] != "FINAL":
                codes.add("S4")
            if r["extracted_at"] > p["known_at_cutoff"]:
                codes.add("S5")
            if r["driver_code"] != d["driver_code"]:
                codes.add("S7")
            if r["kind"] == "NIL_ATTESTATION":
                if v != 0:
                    codes.add("S9")
            elif sum(Fraction(x) for x in r["rows"]) != v:
                codes.add("S9")
        explained += sign * v
    missing = sorted(set(p["required_drivers"]) - present)
    out = {"codes": sorted(codes), "missing": missing}
    if len(bal) == 2:
        mv = bal["closing"] - bal["opening"]
        out.update(movement=int(mv), explained=int(explained), residual=int(mv - explained))
    if codes:
        out["status"] = "REJECTED"
    elif missing:
        out["status"] = "INCOMPLETE"
    elif abs(out["residual"]) <= Fraction(p["tolerance"]):
        out["status"] = "CLOSED"
    else:
        out["status"] = "OPEN_RESIDUAL"
    return out


def main():
    res = {"cases": {c["case_id"]: judge(c) for c in CS["cases"]},
           "retest": {c["case_id"]: judge(c) for c in CS["retest"]}}
    json.dump(res, sys.stdout, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
