#!/usr/bin/env python3
"""Independent oracle for the Chapter 1 lab (the 2 million movement desk decision).

Deliberately written WITHOUT importing the bsm_skills package. It uses Decimal
arithmetic, the standard csv module and its own rule implementation, so that the
typed software skill can be checked against a second, separately written answer.

Usage:  python3 oracle.py            (writes oracle_output.json next to this file)
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAG_DAYS = 5


def read_snapshot(path: Path, line_id: str) -> dict:
    with path.open(newline="", encoding="utf-8") as fh:
        hits = [r for r in csv.DictReader(fh) if r["line_id"] == line_id]
    return {"count": len(hits), "row": hits[0] if hits else None}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()


def judge_case(case_dir: Path, defs: dict) -> dict:
    ev = json.loads((case_dir / "evidence.json").read_text(encoding="utf-8"))
    line = ev["line_id"]
    o_date = date.fromisoformat(ev["opening_date"])
    c_date = date.fromisoformat(ev["closing_date"])
    o = read_snapshot(HERE / "snapshots" / f"snapshot_{o_date.isoformat()}.csv", line)
    c = read_snapshot(HERE / "snapshots" / f"snapshot_{c_date.isoformat()}.csv", line)

    comparability = []
    if o["count"] != 1 or c["count"] != 1 or not c_date > o_date:
        comparability.append("C4")
    orow, crow = o["row"], c["row"]
    if orow and crow:
        if orow["definition_version"] != crow["definition_version"]:
            comparability.append("C1")
        if (orow["currency"], orow["unit"]) != (crow["currency"], crow["unit"]):
            comparability.append("C2")
        if orow["scope"] != crow["scope"]:
            comparability.append("C3")

    opening = Decimal(orow["balance"])
    closing = Decimal(crow["balance"])
    movement = closing - opening

    close_boundary = datetime.combine(c_date + timedelta(days=1), datetime.min.time())
    latest_ok = close_boundary + timedelta(days=LAG_DAYS)

    permitted = defs["lines"][line]["permitted_drivers"]
    seen = [r["driver_code"] for r in ev["evidence"]]
    findings = []
    for code in permitted:
        if seen.count(code) != 1:
            findings.append({"driver_code": code, "rule": "P3"})
    for code in set(seen) - set(permitted):
        findings.append({"driver_code": code, "rule": "P3"})

    drivers = []
    for rec in ev["evidence"]:
        path = case_dir / rec["extract_path"]
        code = rec["driver_code"]
        rules = []
        if sha256_file(path) != rec["sha256"]:
            rules.append("P1")
        with path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        total = sum((Decimal(r["amount_k"]) for r in rows), Decimal(0))
        if total != Decimal(rec["claimed_amount_k"]):
            rules.append("P2")
        if date.fromisoformat(rec["as_of_date"]) != c_date:
            rules.append("F1")
        x_at = datetime.fromisoformat(rec["extracted_at"])
        if x_at < close_boundary:
            rules.append("F2")
        if x_at > latest_ok:
            rules.append("F3")
        if any(not (o_date < date.fromisoformat(r["posting_date"]) <= c_date) for r in rows):
            rules.append("F4")
        for rule in sorted(rules):
            findings.append({"driver_code": code, "rule": rule})
        drivers.append({"driver_code": code, "amount_from_extract": int(total)})

    explained = sum((Decimal(d["amount_from_extract"]) for d in drivers), Decimal(0))
    residual = movement - explained
    findings.sort(key=lambda f: (f["driver_code"], f["rule"]))
    releasable = not comparability and residual == 0 and not findings
    return {
        "case_id": ev["case_id"],
        "line_id": line,
        "opening_balance": int(opening),
        "closing_balance": int(closing),
        "movement": int(movement),
        "drivers": sorted(drivers, key=lambda d: d["driver_code"]),
        "explained": int(explained),
        "residual": int(residual),
        "comparability_failures": sorted(comparability),
        "findings": findings,
        "verdict": "RELEASABLE" if releasable else "NOT_RELEASABLE",
    }


def main() -> None:
    defs = json.loads((HERE / "definitions.json").read_text(encoding="utf-8"))
    cases = sorted(p for p in (HERE / "cases").iterdir() if p.is_dir())
    out = {"oracle": "ch01_two_million_movement/oracle.py", "unit": "CU thousands",
           "cases": {p.name: judge_case(p, defs) for p in cases}}
    (HERE / "oracle_output.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for cid, res in out["cases"].items():
        print(cid, res["movement"], res["explained"], res["residual"], res["verdict"],
              ",".join(f"{f['driver_code']}:{f['rule']}" for f in res["findings"]) or "-")


if __name__ == "__main__":
    main()
