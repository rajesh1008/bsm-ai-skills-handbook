#!/usr/bin/env python3
"""Write the Chapter 11 fixtures: source register, entity policies and the reconciliation cases K1-K10 and R1.

All data are synthetic teaching fixtures (amounts in CU thousands). The Domestic Bank November rows are the
Chapter 1 extracts; the Cross-Border Group and Digital Cooperative Bank cases are new for this chapter."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def src(sid, entity, line, code, as_of, extracted, status, rows, kind="EXTRACT", unit="CU thousands",
        sign="liability_positive"):
    return {"source_id": sid, "entity": entity, "line_id": line, "driver_code": code, "as_of_date": as_of,
            "extracted_at": extracted, "status": status, "kind": kind, "unit": unit,
            "sign_convention": sign, "rows": [str(r) for r in rows]}


SOURCES = [
    # Domestic Bank, November 2026 (Chapter 1 extracts)
    src("SRC-DOM-NP-1130", "DOM", "DEP_RET_FTD", "NEW_PLACEMENTS", "2026-11-30", "2026-12-02T08:30", "FINAL", [6200, 5450, 4180, 2520]),
    src("SRC-DOM-MAT-1130", "DOM", "DEP_RET_FTD", "MATURITIES", "2026-11-30", "2026-12-02T08:30", "FINAL", [-7300, -8050, -6550]),
    src("SRC-DOM-ROLL-1130", "DOM", "DEP_RET_FTD", "ROLLOVERS", "2026-11-30", "2026-12-02T08:30", "FINAL", [1640, 1480, 1000]),
    src("SRC-DOM-INT-1130", "DOM", "DEP_RET_FTD", "INT_CAP", "2026-11-30", "2026-12-02T08:30", "FINAL", [730, 450]),
    src("SRC-DOM-EB-1130", "DOM", "DEP_RET_FTD", "EARLY_BREAK", "2026-11-30", "2026-12-02T08:30", "FINAL", [-260, -350]),
    src("SRC-DOM-PM-1130", "DOM", "DEP_RET_FTD", "PRODUCT_MIGRATION", "2026-11-30", "2026-12-02T08:30", "FINAL", [860]),
    # Domestic Bank, October 2026 maturities (the wrong source in the exact-tie negative example)
    src("SRC-DOM-MAT-1031", "DOM", "DEP_RET_FTD", "MATURITIES", "2026-10-31", "2026-11-02T08:30", "FINAL", [-7100, -6900, -6400]),
    # Domestic Bank snapshots
    src("SNAP-DOM-1031", "DOM", "DEP_RET_FTD", None, "2026-10-31", "2026-11-02T07:00", "FINAL", [412640], kind="SNAPSHOT"),
    src("SNAP-DOM-1130", "DOM", "DEP_RET_FTD", None, "2026-11-30", "2026-12-02T07:00", "FINAL", [414640], kind="SNAPSHOT"),
    # Cross-Border Group, TD-N on the group clock; source system records liabilities as negatives
    src("SNAP-XBG-1031-G", "XBG", "TD-N", None, "2026-10-31", "2026-11-01T06:00", "FINAL", [-185340], kind="SNAPSHOT", sign="liability_negative"),
    src("SNAP-XBG-1130-G", "XBG", "TD-N", None, "2026-11-30", "2026-12-01T06:00", "FINAL", [-187020], kind="SNAPSHOT", sign="liability_negative"),
    src("SRC-XBG-INF-1130", "XBG", "TD-N", "NEW_PLACEMENTS", "2026-11-30", "2026-12-01T06:30", "FINAL", [-5100, -4300], sign="liability_negative"),
    src("SRC-XBG-OUT-1130", "XBG", "TD-N", "MATURITIES", "2026-11-30", "2026-12-01T06:30", "FINAL", [4900, 3700], sign="liability_negative"),
    src("SRC-XBG-ROLL-1130", "XBG", "TD-N", "ROLLOVERS", "2026-11-30", "2026-12-01T06:30", "FINAL", [-640], sign="liability_negative"),
    src("SRC-XBG-INT-1130", "XBG", "TD-N", "INT_CAP", "2026-11-30", "2026-12-01T06:30", "FINAL", [-240], sign="liability_negative"),
    src("ATT-XBG-EB-1130", "XBG", "TD-N", "EARLY_BREAK", "2026-11-30", "2026-12-01T09:10", "FINAL", [], kind="NIL_ATTESTATION", sign="liability_negative"),
    # Digital Cooperative Bank, member savings, posted rows only
    src("SNAP-DCB-1031", "DCB", "MSAV-P", None, "2026-10-31", "2026-11-01T05:00", "FINAL", [48500], kind="SNAPSHOT"),
    src("SNAP-DCB-1130", "DCB", "MSAV-P", None, "2026-11-30", "2026-12-01T05:00", "FINAL", [48800], kind="SNAPSHOT"),
    src("SRC-DCB-DEP-1130", "DCB", "MSAV-P", "MEMBER_DEPOSITS", "2026-11-30", "2026-12-01T05:20", "FINAL", [1310, 830]),
    src("SRC-DCB-WDR-1130", "DCB", "MSAV-P", "MEMBER_WITHDRAWALS", "2026-11-30", "2026-12-01T05:20", "FINAL", [-1120, -840]),
    src("SRC-DCB-DIV-1130", "DCB", "MSAV-P", "DIVIDEND_CREDIT", "2026-11-30", "2026-12-01T05:20", "FINAL", [120]),
]

POLICIES = {
    "DOM": {"entity_name": "Domestic Bank", "line_id": "DEP_RET_FTD", "unit": "CU thousands", "definition_version": "v3.2",
            "scope": "solo", "sign_convention": "liability_positive", "tolerance": "0", "known_at_cutoff": "2026-12-03T12:00",
            "permitted_drivers": ["NEW_PLACEMENTS", "MATURITIES", "ROLLOVERS", "INT_CAP", "EARLY_BREAK", "PRODUCT_MIGRATION"],
            "required_drivers": ["NEW_PLACEMENTS", "MATURITIES", "ROLLOVERS", "INT_CAP", "EARLY_BREAK"],
            "missing_input_policy": "ABSTAIN", "decision_right": "Treasury reviewer releases; trainer-analyst prepares and a second person checks"},
    "XBG": {"entity_name": "Cross-Border Group", "line_id": "TD-N", "unit": "CU thousands", "definition_version": "G-2.1",
            "scope": "group-clock", "sign_convention": "liability_negative", "tolerance": "0", "known_at_cutoff": "2026-12-02T18:00",
            "permitted_drivers": ["NEW_PLACEMENTS", "MATURITIES", "ROLLOVERS", "INT_CAP", "EARLY_BREAK"],
            "required_drivers": ["NEW_PLACEMENTS", "MATURITIES", "ROLLOVERS", "INT_CAP", "EARLY_BREAK"],
            "missing_input_policy": "ABSTAIN_UNLESS_NIL_ATTESTED", "decision_right": "Group Finance consolidation reviewer releases; local treasury owns the driver sources"},
    "DCB": {"entity_name": "Digital Cooperative Bank", "line_id": "MSAV-P", "unit": "CU thousands", "definition_version": "M-1.4",
            "scope": "solo", "sign_convention": "liability_positive", "tolerance": "0", "known_at_cutoff": "2026-12-01T12:00",
            "permitted_drivers": ["MEMBER_DEPOSITS", "MEMBER_WITHDRAWALS", "DIVIDEND_CREDIT"],
            "required_drivers": ["MEMBER_DEPOSITS", "MEMBER_WITHDRAWALS"],
            "missing_input_policy": "ABSTAIN", "decision_right": "Duty officer releases offline; finance lead reviews the next working day"},
}


def drv(i, code, amt, sid, unit="CU thousands"):
    return {"driver_id": i, "driver_code": code, "amount": amt, "unit": unit, "source_id": sid}


DOM_BASE = [drv("D1", "NEW_PLACEMENTS", "18350", "SRC-DOM-NP-1130"), drv("D2", "MATURITIES", "-21900", "SRC-DOM-MAT-1130"),
            drv("D3", "ROLLOVERS", "4120", "SRC-DOM-ROLL-1130"), drv("D4", "INT_CAP", "1180", "SRC-DOM-INT-1130"),
            drv("D5", "EARLY_BREAK", "-610", "SRC-DOM-EB-1130"), drv("D6", "PRODUCT_MIGRATION", "860", "SRC-DOM-PM-1130")]


def dom(case_id, title, drivers, closing="SNAP-DOM-1130", closing_version="v3.2"):
    return {"case_id": case_id, "title": title, "entity": "DOM", "line_id": "DEP_RET_FTD",
            "opening": {"source_id": "SNAP-DOM-1031", "as_of_date": "2026-10-31", "balance": "412640", "unit": "CU thousands", "definition_version": "v3.2"},
            "closing": {"source_id": closing, "as_of_date": "2026-11-30", "balance": "414640", "unit": "CU thousands", "definition_version": closing_version},
            "drivers": drivers}


def replace(drivers, idx, **kw):
    out = [dict(d) for d in drivers]
    out[idx].update(kw)
    return out


CASES = [
    dom("K1", "Clean close: six drivers, all sources November and final", DOM_BASE),
    dom("K2", "Proposed drivers fail to close: product migration not proposed", DOM_BASE[:5]),
    dom("K3", "Exact tie with one wrong source: maturities cite the October extract", replace(DOM_BASE, 1, source_id="SRC-DOM-MAT-1031")),
    dom("K4", "Unit mismatch: interest capitalised supplied in CU, not CU thousands", replace(DOM_BASE, 3, amount="1180000", unit="CU")),
    dom("K5", "Binary float amount supplied for interest capitalised", replace(DOM_BASE, 3, amount=1180.0)),
    dom("K6", "Required driver missing: maturities not supplied", [d for d in DOM_BASE if d["driver_code"] != "MATURITIES"]),
    dom("K7", "Duplicate driver ID", replace(DOM_BASE, 5, driver_id="D5")),
    dom("K8", "Driver not permitted for the line", DOM_BASE + [drv("D7", "FX_REVALUATION", "0", "SRC-DOM-PM-1130")]),
    dom("K9", "Snapshots not comparable: closing under definition v3.3", DOM_BASE, closing_version="v3.3"),
    {"case_id": "K10", "title": "Cross-Border Group on the group clock with a nil-attested driver", "entity": "XBG", "line_id": "TD-N",
     "opening": {"source_id": "SNAP-XBG-1031-G", "as_of_date": "2026-10-31", "balance": "-185340", "unit": "CU thousands", "definition_version": "G-2.1"},
     "closing": {"source_id": "SNAP-XBG-1130-G", "as_of_date": "2026-11-30", "balance": "-187020", "unit": "CU thousands", "definition_version": "G-2.1"},
     "drivers": [drv("X1", "NEW_PLACEMENTS", "-9400", "SRC-XBG-INF-1130"), drv("X2", "MATURITIES", "8600", "SRC-XBG-OUT-1130"),
                 drv("X3", "ROLLOVERS", "-640", "SRC-XBG-ROLL-1130"), drv("X4", "INT_CAP", "-240", "SRC-XBG-INT-1130"),
                 drv("X5", "EARLY_BREAK", "0", "ATT-XBG-EB-1130")]},
    {"case_id": "K11", "title": "Digital Cooperative Bank member savings, posted rows, clean close", "entity": "DCB", "line_id": "MSAV-P",
     "opening": {"source_id": "SNAP-DCB-1031", "as_of_date": "2026-10-31", "balance": "48500", "unit": "CU thousands", "definition_version": "M-1.4"},
     "closing": {"source_id": "SNAP-DCB-1130", "as_of_date": "2026-11-30", "balance": "48800", "unit": "CU thousands", "definition_version": "M-1.4"},
     "drivers": [drv("M1", "MEMBER_DEPOSITS", "2140", "SRC-DCB-DEP-1130"), drv("M2", "MEMBER_WITHDRAWALS", "-1960", "SRC-DCB-WDR-1130"),
                 drv("M3", "DIVIDEND_CREDIT", "120", "SRC-DCB-DIV-1130")]},
]
RETEST = dict(CASES[-1], case_id="R1", title="Blind retest: member savings, dividend credit not proposed", drivers=CASES[-1]["drivers"][:2])


def main():
    (HERE / "fixtures").mkdir(exist_ok=True)
    (HERE / "fixtures" / "sources.json").write_text(json.dumps({"sources": SOURCES}, indent=1))
    (HERE / "fixtures" / "policies.json").write_text(json.dumps(POLICIES, indent=1))
    (HERE / "fixtures" / "cases.json").write_text(json.dumps({"cases": CASES, "retest": [RETEST]}, indent=1))
    print("fixtures written:", len(SOURCES), "sources,", len(CASES), "cases, 1 retest")


if __name__ == "__main__":
    main()
