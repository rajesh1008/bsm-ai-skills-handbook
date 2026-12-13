#!/usr/bin/env python3
"""Independent oracle for Examination 3: reads raw_inputs.json and reassessment_inputs.json only, imports no exam
code, and recomputes every boundary answer with Fraction arithmetic and its own rules. Prints JSON.
Run: python3 labs/exam03_part_three/oracle.py"""
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def close_status(c, driver_sources):
    srcs = {s["source_id"]: s for s in c["sources"]}
    bad = [sid for sid in driver_sources
           if srcs[sid]["as_of_date"] != c["business_date"] or srcs[sid]["entity"] != c["entity"]]
    mv = Fraction(c["closing"]["balance"]) - Fraction(c["opening"]["balance"])
    ex = sum(Fraction(d["amount"]) for d in c["drivers"])
    res = mv - ex
    if bad:
        return "REJECTED", res
    return ("CLOSED" if res == 0 else "OPEN_RESIDUAL"), res


def thousands(q):
    q = q / 1000
    s = f"{float(q):.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def main():
    c = json.loads((HERE / "raw_inputs.json").read_text())
    ids = [d["source_id"] for d in c["drivers"]]
    out = {}
    out["BASE"] = close_status(c, ids)[0]
    p11 = list(ids)
    p11[1] = "SRC-MFS-MAT-1231"
    out["P11"] = close_status(c, p11)[0]
    bd = c["business_date"]
    live = [g["entry_id"] for g in c["glossary"] if g["effective_from"] <= bd and (g["effective_to"] is None or bd <= g["effective_to"])]
    out["P12"] = "FOLLOW_UP" if len(live) > 1 else live[0]
    out["P13"] = "HOLD" if "2026-12-31" != bd else "DRAFTED"
    out["P14"] = "DENY" if c["result_log"]["prepared_by"] == "U-DCB-03" else "ALLOW"
    res15 = Fraction("22732000") - Fraction(c["opening"]["balance"]) - sum(Fraction(d["amount"]) for d in c["drivers"])
    out["P15"] = thousands(res15)
    r = json.loads((HERE / "reassessment_inputs.json").read_text())
    rids = [d["source_id"] for d in r["drivers"]]
    out["R-BASE"] = close_status(r, rids)[0]
    ra1 = list(rids)
    ra1[1] = "SRC-IAS-OUT-0228-XBG"
    out["RA-1"] = close_status(r, ra1)[0]
    res = Fraction("95874875") - Fraction(r["opening"]["balance"]) - sum(Fraction(d["amount"]) for d in r["drivers"])
    out["RA-2"] = thousands(res)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
