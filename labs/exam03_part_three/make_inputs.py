#!/usr/bin/env python3
"""Examination 3 inputs: Digital Cooperative Bank member fixed savings (line MFS), January 2027, whole CU, contract 2.0.0;
reassessment: Domestic Bank instant-access savings (line IAS), February 2027. Synthetic. Writes raw_inputs.json and
reassessment_inputs.json. Run: python3 labs/exam03_part_three/make_inputs.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def src(sid, entity, line, code, asof, rows, unit="CU", extracted="2027-02-02T05:20"):
    return {"source_id": sid, "entity": entity, "line_id": line, "driver_code": code, "as_of_date": asof, "unit": unit,
            "extracted_at": extracted, "status": "FINAL", "rows": rows}


base = {
    "packet": "EX3", "institution": "Digital Cooperative Bank", "entity": "DCB", "line_id": "MFS", "unit": "CU",
    "business_date": "2027-01-31", "prior_date": "2026-12-31", "known_at_cutoff": "2027-02-02T12:00", "tolerance": "0",
    "sign_convention": "liability_positive",
    "required_drivers": ["NEW_FIXED", "MATURITIES", "INT_CREDIT", "EARLY_WITHDRAWAL"],
    "opening": {"source_id": "SNAP-MFS-1231", "balance": "22400000"},
    "closing": {"source_id": "SNAP-MFS-0131", "balance": "22731650"},
    "drivers": [{"driver_id": "F1", "driver_code": "NEW_FIXED", "amount": "1240300", "source_id": "SRC-MFS-NEW-0131"},
                {"driver_id": "F2", "driver_code": "MATURITIES", "amount": "-905150", "source_id": "SRC-MFS-MAT-0131"},
                {"driver_id": "F3", "driver_code": "INT_CREDIT", "amount": "46500", "source_id": "SRC-MFS-INT-0131"},
                {"driver_id": "F4", "driver_code": "EARLY_WITHDRAWAL", "amount": "-50000", "source_id": "SRC-MFS-EW-0131"}],
    "sources": [src("SNAP-MFS-1231", "DCB", "MFS", None, "2026-12-31", ["22400000"], extracted="2027-01-02T05:00"),
                src("SNAP-MFS-0131", "DCB", "MFS", None, "2027-01-31", ["22731650"], extracted="2027-02-01T05:00"),
                src("SRC-MFS-NEW-0131", "DCB", "MFS", "NEW_FIXED", "2027-01-31", ["702100", "538200"]),
                src("SRC-MFS-MAT-0131", "DCB", "MFS", "MATURITIES", "2027-01-31", ["-611400", "-293750"]),
                src("SRC-MFS-INT-0131", "DCB", "MFS", "INT_CREDIT", "2027-01-31", ["46500"]),
                src("SRC-MFS-EW-0131", "DCB", "MFS", "EARLY_WITHDRAWAL", "2027-01-31", ["-50000"]),
                src("SRC-MFS-MAT-1231", "DCB", "MFS", "MATURITIES", "2026-12-31", ["-500000", "-405150"], extracted="2027-01-02T05:20")],
    "glossary": [
        {"term": "fixed savings balance", "entry_id": "GL-MFS-1", "entity": "DCB", "effective_from": "2025-04-01", "effective_to": "2027-01-31",
         "definition": "Principal plus credited interest on member fixed savings with a contractual term; excludes notice accounts."},
        {"term": "fixed savings balance", "entry_id": "GL-MFS-2", "entity": "DCB", "effective_from": "2027-01-31", "effective_to": None,
         "definition": "Principal plus credited interest on member fixed savings and 35-day notice accounts."}],
    "users": {"U-DCB-03": {"role": "duty_officer", "entity_scope": ["DCB"], "may": ["PREPARE", "APPROVE"]},
              "U-DCB-02": {"role": "finance_lead", "entity_scope": ["DCB"], "may": ["REVIEW", "APPROVE"]},
              "U-DCB-05": {"role": "member_services_analyst", "entity_scope": ["DCB"], "may": ["PREPARE"]}},
    "result_log": {"prepared_by": "U-DCB-03"},
    "consumers": [{"consumer_id": "DCB-OFFLINE", "contracted_version": "1.0", "amount_form": "string", "scale": 3},
                  {"consumer_id": "DCB-BOARD-PACK", "contracted_version": "2.0", "amount_form": "object", "scale": 0}],
    "time_allowed_minutes": 150, "permitted_aids": ["the book's labs and tests", "Python 3 standard library", "a calculator"],
    "prerequisites": ["Chapters 11-15", "Examination 2 or its diagnostic route"]}

reassess = {
    "packet": "EX3-R", "institution": "Domestic Bank", "entity": "DOM", "line_id": "IAS", "unit": "CU",
    "business_date": "2027-02-28", "prior_date": "2027-01-31", "known_at_cutoff": "2027-03-02T12:00", "tolerance": "0",
    "sign_convention": "liability_positive", "required_drivers": ["INFLOWS", "OUTFLOWS", "INT_CREDIT"],
    "opening": {"source_id": "SNAP-IAS-0131", "balance": "96120000"},
    "closing": {"source_id": "SNAP-IAS-0228", "balance": "95875000"},
    "drivers": [{"driver_id": "S1", "driver_code": "INFLOWS", "amount": "8406250", "source_id": "SRC-IAS-IN-0228"},
                {"driver_id": "S2", "driver_code": "OUTFLOWS", "amount": "-8752500", "source_id": "SRC-IAS-OUT-0228"},
                {"driver_id": "S3", "driver_code": "INT_CREDIT", "amount": "101250", "source_id": "SRC-IAS-INT-0228"}],
    "sources": [src("SNAP-IAS-0131", "DOM", "IAS", None, "2027-01-31", ["96120000"], extracted="2027-02-01T07:00"),
                src("SNAP-IAS-0228", "DOM", "IAS", None, "2027-02-28", ["95875000"], extracted="2027-03-01T07:00"),
                src("SRC-IAS-IN-0228", "DOM", "IAS", "INFLOWS", "2027-02-28", ["5100000", "3306250"], extracted="2027-03-01T07:30"),
                src("SRC-IAS-OUT-0228", "DOM", "IAS", "OUTFLOWS", "2027-02-28", ["-6000000", "-2752500"], extracted="2027-03-01T07:30"),
                src("SRC-IAS-INT-0228", "DOM", "IAS", "INT_CREDIT", "2027-02-28", ["101250"], extracted="2027-03-01T07:30"),
                src("SRC-IAS-OUT-0228-XBG", "XBG", "IAS", "OUTFLOWS", "2027-02-28", ["-8752500"], extracted="2027-03-01T07:30")],
    "time_allowed_minutes": 90}

(HERE / "raw_inputs.json").write_text(json.dumps(base, indent=1) + "\n")
(HERE / "reassessment_inputs.json").write_text(json.dumps(reassess, indent=1) + "\n")
print("written raw_inputs.json and reassessment_inputs.json")
