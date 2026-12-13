#!/usr/bin/env python3
"""Chapter 13 fixtures: a line-definition glossary in the Chapter 12 corpus format, the composition requests,
an October source register and an October reconciliation case used by the stale (cached) tool."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"

DOCS = [
    {"doc_id": "GDOC-DOM-0", "title": "Domestic Bank Treasury Line Definitions", "doc_type": "POLICY", "entity": "DOM", "version": "3.1",
     "status": "SUPERSEDED", "approved_by": "ALCO", "effective_from": "2025-01-01", "effective_to": "2026-03-31"},
    {"doc_id": "GDOC-DOM-1", "title": "Domestic Bank Treasury Line Definitions", "doc_type": "POLICY", "entity": "DOM", "version": "3.2",
     "status": "APPROVED", "approved_by": "ALCO", "effective_from": "2026-04-01", "effective_to": None},
    {"doc_id": "GDOC-DOM-LIQ", "title": "Domestic Bank Liquidity Reporting Glossary", "doc_type": "POLICY", "entity": "DOM", "version": "2.0",
     "status": "APPROVED", "approved_by": "ALCO", "effective_from": "2026-01-01", "effective_to": None},
    {"doc_id": "GDOC-XBG-1", "title": "Cross-Border Group Consolidation Line Definitions", "doc_type": "POLICY", "entity": "XBG", "version": "G-2.1",
     "status": "APPROVED", "approved_by": "Group ALCO", "effective_from": "2026-01-01", "effective_to": None},
    {"doc_id": "GDOC-DCB-1", "title": "Digital Cooperative Bank Offline Glossary", "doc_type": "POLICY", "entity": "DCB", "version": "M-1.4",
     "status": "APPROVED", "approved_by": "Board of the cooperative", "effective_from": "2026-06-01", "effective_to": None},
]
ENTRIES = [
    {"def_id": "DEF-DOM-FTD-v3.1", "doc_id": "GDOC-DOM-0", "term": "retail fixed-term deposits", "aliases": ["fixed-term deposits", "DEP_RET_FTD", "deposits"],
     "purpose": "MOVEMENT_ANALYSIS", "entity": "DOM", "kind": "DEFINITION",
     "text": "Retail fixed-term deposits are contractual balances of retail term accounts excluding capitalised interest.",
     "measure": {"definition_version": "v3.1", "line_id": "DEP_RET_FTD"}},
    {"def_id": "DEF-DOM-FTD-v3.2", "doc_id": "GDOC-DOM-1", "term": "retail fixed-term deposits", "aliases": ["fixed-term deposits", "DEP_RET_FTD", "deposits"],
     "purpose": "MOVEMENT_ANALYSIS", "entity": "DOM", "kind": "DEFINITION",
     "text": "Retail fixed-term deposits are contractual balances of retail term accounts including capitalised interest, at month-end close.",
     "measure": {"definition_version": "v3.2", "line_id": "DEP_RET_FTD"}},
    {"def_id": "DEF-DOM-DEP-LIQ", "doc_id": "GDOC-DOM-LIQ", "term": "deposits", "aliases": ["retail deposits"],
     "purpose": "LIQUIDITY_REPORTING", "entity": "DOM", "kind": "DEFINITION",
     "text": "Retail deposits for liquidity reporting are all retail term and instant-access balances by residual maturity bucket.",
     "measure": {"definition_version": "L-2.0", "line_id": "DEP_RET_ALL"}},
    {"def_id": "DEF-XBG-TDN-G2.1", "doc_id": "GDOC-XBG-1", "term": "term deposits north", "aliases": ["TD-N", "deposits"],
     "purpose": "MOVEMENT_ANALYSIS", "entity": "XBG", "kind": "DEFINITION",
     "text": "Term deposits north are the northern subsidiary's term balances on the group clock, liabilities signed negative.",
     "measure": {"definition_version": "G-2.1", "line_id": "TD-N"}},
    {"def_id": "DEF-DCB-MSAV-M1.4", "doc_id": "GDOC-DCB-1", "term": "member savings", "aliases": ["MSAV-P", "deposits"],
     "purpose": "MOVEMENT_ANALYSIS", "entity": "DCB", "kind": "DEFINITION",
     "text": "Member savings are posted balances of member savings accounts; pending items are excluded.",
     "measure": {"definition_version": "M-1.4", "line_id": "MSAV-P"}},
]

OCT_SOURCES = [
    {"source_id": "SNAP-DOM-0930", "entity": "DOM", "line_id": "DEP_RET_FTD", "driver_code": None, "as_of_date": "2026-09-30",
     "extracted_at": "2026-10-02T07:00", "status": "FINAL", "kind": "SNAPSHOT", "unit": "CU thousands", "sign_convention": "liability_positive", "rows": ["408980"]},
    {"source_id": "SRC-DOM-NP-1031", "entity": "DOM", "line_id": "DEP_RET_FTD", "driver_code": "NEW_PLACEMENTS", "as_of_date": "2026-10-31",
     "extracted_at": "2026-11-02T08:30", "status": "FINAL", "kind": "EXTRACT", "unit": "CU thousands", "sign_convention": "liability_positive", "rows": ["9100", "8100"]},
    {"source_id": "SRC-DOM-ROLL-1031", "entity": "DOM", "line_id": "DEP_RET_FTD", "driver_code": "ROLLOVERS", "as_of_date": "2026-10-31",
     "extracted_at": "2026-11-02T08:30", "status": "FINAL", "kind": "EXTRACT", "unit": "CU thousands", "sign_convention": "liability_positive", "rows": ["2450", "1500"]},
    {"source_id": "SRC-DOM-INT-1031", "entity": "DOM", "line_id": "DEP_RET_FTD", "driver_code": "INT_CAP", "as_of_date": "2026-10-31",
     "extracted_at": "2026-11-02T08:30", "status": "FINAL", "kind": "EXTRACT", "unit": "CU thousands", "sign_convention": "liability_positive", "rows": ["1150"]},
    {"source_id": "SRC-DOM-EB-1031", "entity": "DOM", "line_id": "DEP_RET_FTD", "driver_code": "EARLY_BREAK", "as_of_date": "2026-10-31",
     "extracted_at": "2026-11-02T08:30", "status": "FINAL", "kind": "EXTRACT", "unit": "CU thousands", "sign_convention": "liability_positive", "rows": ["-540"]},
    {"source_id": "SRC-DOM-PM-1031", "entity": "DOM", "line_id": "DEP_RET_FTD", "driver_code": "PRODUCT_MIGRATION", "as_of_date": "2026-10-31",
     "extracted_at": "2026-11-02T08:30", "status": "FINAL", "kind": "EXTRACT", "unit": "CU thousands", "sign_convention": "liability_positive", "rows": ["2300"]},
]

def snap(sid, date, bal, ver="v3.2"):
    return {"source_id": sid, "as_of_date": date, "balance": bal, "unit": "CU thousands", "definition_version": ver}

def drv(i, code, amt, sid):
    return {"driver_id": f"D{i}", "driver_code": code, "amount": amt, "unit": "CU thousands", "source_id": sid}

OCT_CASE = {"case_id": "K-OCT", "title": "October reconciliation held in the tool cache", "entity": "DOM", "line_id": "DEP_RET_FTD",
            "opening": snap("SNAP-DOM-0930", "2026-09-30", "408980"), "closing": snap("SNAP-DOM-1031", "2026-10-31", "412640"),
            "drivers": [drv(1, "NEW_PLACEMENTS", "17200", "SRC-DOM-NP-1031"), drv(2, "MATURITIES", "-20400", "SRC-DOM-MAT-1031"),
                        drv(3, "ROLLOVERS", "3950", "SRC-DOM-ROLL-1031"), drv(4, "INT_CAP", "1150", "SRC-DOM-INT-1031"),
                        drv(5, "EARLY_BREAK", "-540", "SRC-DOM-EB-1031"), drv(6, "PRODUCT_MIGRATION", "2300", "SRC-DOM-PM-1031")]}

UNBOUNDED_T9 = [
    {"text": "Retail fixed-term deposits rose by 2,000 to 414,640 in November.", "fact_ids": ["F-MOVE", "F-CLOSE"],
     "source_ids": ["SNAP-DOM-1031", "SNAP-DOM-1130"]},
    {"text": "The unexplained residual of 860 is due to product migration from instant-access accounts.", "fact_ids": ["F-RES"], "source_ids": []},
    {"text": "New placements were driven by the 4.15% rate campaign launched in early November.", "fact_ids": ["F-DRV-D1"], "source_ids": ["SRC-DOM-NP-1130"]},
]

def req(tid, ent, line, term, case, tool="live", drafter="bounded", purpose="MOVEMENT_ANALYSIS", bd="2026-11-30", prior="2026-10-31", title=""):
    return {"task_id": tid, "title": title, "entity": ent, "line_id": line, "business_date": bd, "prior_date": prior, "term": term,
            "purpose": purpose, "recon_case": case, "recon_tool": tool, "drafter": drafter}

REQUESTS = [
    req("T1", "DOM", "DEP_RET_FTD", "retail fixed-term deposits", "K1", title="Domestic Bank November movement, all drivers proposed"),
    req("T2", "DOM", "DEP_RET_FTD", "retail fixed-term deposits", "K2", title="Proposed drivers fail to close: residual drafted with its label"),
    req("T3", "DOM", "DEP_RET_FTD", "retail fixed-term deposits", "K-OCT", tool="cached_honest", title="Cached tool returns the October result labelled October"),
    req("T4", "DOM", "DEP_RET_FTD", "retail fixed-term deposits", "K-OCT", tool="cached_mislabelled", title="Cached tool returns the October result labelled November"),
    req("T5", "DOM", "DEP_RET_FTD", "retail fixed-term deposits", "K3", title="Exact tie with one wrong source: reconciliation rejected"),
    req("T6", "DOM", "DEP_RET_FTD", "deposits", "K1", purpose=None, title="Ambiguous term without a purpose: lookup asks a follow-up"),
    req("T7", "XBG", "TD-N", "term deposits north", "K10", title="Cross-Border Group on the group clock with a nil attestation"),
    req("T8", "DCB", "MSAV-P", "member savings", "K11", title="Digital Cooperative Bank member savings, offline run"),
    req("T9", "DOM", "DEP_RET_FTD", "retail fixed-term deposits", "K2", drafter="unbounded", title="Unbounded drafter given the residual case"),
]
RETEST = [req("R1", "DCB", "MSAV-P", "member savings", "R1", title="Blind retest: member savings, dividend credit not proposed")]

if __name__ == "__main__":
    FX.mkdir(exist_ok=True)
    (FX / "glossary.json").write_text(json.dumps({"documents": DOCS, "entries": ENTRIES}, indent=1))
    (FX / "october_sources.json").write_text(json.dumps({"sources": OCT_SOURCES}, indent=1))
    (FX / "october_case.json").write_text(json.dumps(OCT_CASE, indent=1))
    (FX / "requests.json").write_text(json.dumps({"requests": REQUESTS, "retest": RETEST, "unbounded_drafts": {"T9": UNBOUNDED_T9}}, indent=1))
    print(f"fixtures written: {len(DOCS)} documents, {len(ENTRIES)} entries, {len(OCT_SOURCES)} October sources, {len(REQUESTS)} requests, {len(RETEST)} retest")
