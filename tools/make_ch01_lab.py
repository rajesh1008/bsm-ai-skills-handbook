#!/usr/bin/env python3
"""Deterministic generator for the Chapter 1 lab: the 2 million movement desk decision.

All data are synthetic. Running this script twice produces byte-identical files.
Amounts are integers in CU thousands (so 2,000 means 2.0 million CU).
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "labs" / "ch01_two_million_movement"

OPENING_DATE = "2026-10-31"
CLOSING_DATE = "2026-11-30"
ENTITY = "Domestic Bank"
TARGET_LINE = "DEP_RET_FTD"

SNAPSHOT_LINES = [
    # line_id, line_name, opening, closing
    ("DEP_RET_CUR", "Retail current accounts", 903200, 897450),
    ("DEP_RET_IAS", "Retail instant-access savings", 1286400, 1291950),
    ("DEP_RET_FTD", "Retail fixed-term deposits", 412640, 414640),
    ("LOAN_MTG", "Residential mortgages", 2140300, 2151880),
    ("HQLA_L1", "Level 1 high-quality liquid assets", 618900, 609300),
]

DRIVERS = {
    "NEW_PLACEMENTS": ("New fixed-term placements (excluding renewals)", "DEPOSIT_ORIGINATION", "Retail Deposits Product Control"),
    "MATURITIES": ("Gross contractual maturities removed (including renewals)", "DEPOSIT_SERVICING", "Retail Deposits Product Control"),
    "ROLLOVERS": ("Maturing principal rebooked into a new term (rollovers)", "DEPOSIT_SERVICING", "Retail Deposits Product Control"),
    "INT_CAP": ("Interest capitalised to balances", "INTEREST_ENGINE", "Finance - Interest Accounting"),
    "EARLY_BREAK": ("Early withdrawals (term broken)", "DEPOSIT_SERVICING", "Retail Deposits Product Control"),
    "PRODUCT_MIGRATION": ("Reclassification in from instant-access savings", "PRODUCT_REFERENCE", "Finance - Product Hierarchy"),
}

FRESH_ROWS = {
    "NEW_PLACEMENTS": [("2026-11-04", "FTD12M", 6200), ("2026-11-12", "FTD24M", 5450), ("2026-11-25", "FTD12M", 4180), ("2026-11-29", "FTD6M", 2520)],
    "MATURITIES": [("2026-11-06", "FTD12M", -7300), ("2026-11-15", "FTD24M", -8050), ("2026-11-27", "FTD6M", -6550)],
    "ROLLOVERS": [("2026-11-06", "FTD12M", 1640), ("2026-11-15", "FTD24M", 1480), ("2026-11-27", "FTD6M", 1000)],
    "INT_CAP": [("2026-11-30", "FTD12M", 730), ("2026-11-30", "FTD24M", 450)],
    "EARLY_BREAK": [("2026-11-10", "FTD12M", -260), ("2026-11-21", "FTD24M", -350)],
    "PRODUCT_MIGRATION": [("2026-11-18", "FTD6M", 860)],
}

# October extracts: last month's evidence. Totals coincide with November by design,
# so arithmetic alone cannot detect the problem.
OCTOBER_ROWS = {
    "NEW_PLACEMENTS": [("2026-10-03", "FTD12M", 5900), ("2026-10-14", "FTD24M", 6010), ("2026-10-22", "FTD12M", 3940), ("2026-10-30", "FTD6M", 2500)],
    "INT_CAP": [("2026-10-31", "FTD12M", 720), ("2026-10-31", "FTD24M", 460)],
}

# Early-cut extract: pulled before the period closed, re-cut so its total still matches.
EARLY_CUT_ROWS = {
    "NEW_PLACEMENTS": [("2026-11-04", "FTD12M", 6200), ("2026-11-12", "FTD24M", 5450), ("2026-11-25", "FTD12M", 6700)],
}

FRESH_EXTRACTED_AT = "2026-12-02T08:30:00"

CASES = {
    "base": {
        "title": "Clean case: all evidence is for November and was extracted after close",
        "overrides": {},
    },
    "stale_prior_period": {
        "title": "Stale: two evidence records are last month's extracts and say so",
        "overrides": {
            "NEW_PLACEMENTS": {"rows": "october", "as_of_date": "2026-10-31", "extracted_at": "2026-11-03T07:15:00"},
            "INT_CAP": {"rows": "october", "as_of_date": "2026-10-31", "extracted_at": "2026-11-03T07:15:00"},
        },
    },
    "stale_relabelled": {
        "title": "Stale: labels say November, but the extract content is October's",
        "overrides": {
            "NEW_PLACEMENTS": {"rows": "october", "as_of_date": CLOSING_DATE, "extracted_at": FRESH_EXTRACTED_AT},
        },
    },
    "stale_early_cut": {
        "title": "Stale: extract pulled before the period closed",
        "overrides": {
            "NEW_PLACEMENTS": {"rows": "early_cut", "as_of_date": CLOSING_DATE, "extracted_at": "2026-11-28T18:00:00"},
        },
    },
    # Acceptance-challenge family (Session 2): identical November content, only the
    # capitalised-interest extraction time changes. Read with the discovery packet,
    # whose desk procedure sets a different freshness window from definitions.json F3.
    "late_extract_dec03": {
        "title": "Challenge control: interest extract re-run on 3 December",
        "overrides": {"INT_CAP": {"extracted_at": "2026-12-03T10:00:00"}},
    },
    "late_extract_dec04": {
        "title": "Challenge packet: interest extract re-run on 4 December",
        "overrides": {"INT_CAP": {"extracted_at": "2026-12-04T16:45:00"}},
    },
    "late_extract_dec07": {
        "title": "Challenge retest: interest extract re-run on 7 December",
        "overrides": {"INT_CAP": {"extracted_at": "2026-12-07T09:00:00"}},
    },
}


def csv_bytes(header, rows) -> bytes:
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    return buf.getvalue().encode("utf-8")


def write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def main() -> None:
    header = ["snapshot_date", "entity", "line_id", "line_name", "currency", "unit", "definition_version", "scope", "balance"]
    for date, idx in ((OPENING_DATE, 2), (CLOSING_DATE, 3)):
        rows = [(date, ENTITY, lid, name, "CU", "thousands", "v3.2", "solo", vals[idx - 2])
                for (lid, name, *vals) in SNAPSHOT_LINES]
        write(LAB / "snapshots" / f"snapshot_{date}.csv", csv_bytes(header, rows))

    ex_header = ["posting_date", "driver_code", "product_code", "line_id", "amount_k"]
    pools = {"fresh": FRESH_ROWS, "october": OCTOBER_ROWS, "early_cut": EARLY_CUT_ROWS}
    for case, spec in CASES.items():
        records = []
        for code, (desc, system, owner) in DRIVERS.items():
            ov = spec["overrides"].get(code, {})
            pool = pools[ov.get("rows", "fresh")]
            rows = [(d, code, prod, TARGET_LINE, amt) for (d, prod, amt) in pool[code]]
            data = csv_bytes(ex_header, rows)
            rel = f"extracts/{code.lower()}.csv"
            write(LAB / "cases" / case / rel, data)
            records.append({
                "driver_code": code,
                "description": desc,
                "line_id": TARGET_LINE,
                "claimed_amount_k": sum(r[4] for r in rows),
                "source_system": system,
                "owner": owner,
                "extract_path": rel,
                "sha256": hashlib.sha256(data).hexdigest(),
                "as_of_date": ov.get("as_of_date", CLOSING_DATE),
                "extracted_at": ov.get("extracted_at", FRESH_EXTRACTED_AT),
            })
        doc = {"case_id": case, "title": spec["title"], "line_id": TARGET_LINE,
               "opening_date": OPENING_DATE, "closing_date": CLOSING_DATE, "evidence": records}
        write(LAB / "cases" / case / "evidence.json", (json.dumps(doc, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
