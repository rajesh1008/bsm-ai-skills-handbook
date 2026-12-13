#!/usr/bin/env python3
"""Write the Chapter 12 five-document versioned corpus, the setting corpus for the Digital Cooperative Bank,
the queries Q1-Q9, the facilities F-01 to F-03 and the challenge packets. All synthetic teaching fixtures."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

DOCS = [
    {"doc_id": "DOC-1", "title": "Domestic Bank Credit Risk Policy", "doc_type": "POLICY", "entity": "DOM", "version": "4.0",
     "status": "APPROVED", "approved_by": "Board Risk Committee", "effective_from": "2026-07-01", "effective_to": None},
    {"doc_id": "DOC-2", "title": "Domestic Bank Credit Risk Policy", "doc_type": "POLICY", "entity": "DOM", "version": "3.0",
     "status": "SUPERSEDED", "approved_by": "Board Risk Committee", "effective_from": "2025-01-01", "effective_to": "2026-06-30"},
    {"doc_id": "DOC-3", "title": "Cross-Border Group North Credit Exposure Policy", "doc_type": "POLICY", "entity": "XBG-N", "version": "2.0",
     "status": "APPROVED", "approved_by": "XBG-North Risk Committee", "effective_from": "2026-01-01", "effective_to": None},
    {"doc_id": "DOC-4", "title": "Domestic Bank Credit Exposure Report, November 2026", "doc_type": "REPORT", "entity": "DOM", "version": "2026-11",
     "status": "INFORMATIONAL", "approved_by": None, "effective_from": "2026-12-04", "effective_to": None},
    {"doc_id": "DOC-5", "title": "Corporate desk note 17: exposure for desk limits", "doc_type": "NOTE", "entity": "DOM", "version": "1",
     "status": "INFORMATIONAL", "approved_by": None, "effective_from": "2026-09-15", "effective_to": None},
]

E = lambda **k: k
ENTRIES = [
    E(def_id="DEF-DOM-EXP-v4", doc_id="DOC-1", term="credit exposure", aliases=["exposure", "credit exposure amount"],
      purpose="CREDIT_LIMIT", entity="DOM", kind="DEFINITION",
      text="Credit exposure for limit monitoring is the drawn balance plus fifty per cent of the undrawn committed amount, measured before any collateral or guarantee.",
      measure={"undrawn_factor": "0.50", "collateral": "gross"}),
    E(def_id="DEF-DOM-LEV-v4", doc_id="DOC-1", term="large exposure value", aliases=["exposure", "exposure value"],
      purpose="LARGE_EXPOSURE", entity="DOM", kind="DEFINITION",
      text="Exposure value for large exposure reporting is the drawn balance plus fifty per cent of the undrawn committed amount, less eligible collateral.",
      measure={"undrawn_factor": "0.50", "collateral": "net_eligible"}),
    E(def_id="DEF-DOM-EXP-v3", doc_id="DOC-2", term="credit exposure", aliases=["exposure"],
      purpose="CREDIT_LIMIT", entity="DOM", kind="DEFINITION",
      text="Credit exposure for limit monitoring is the drawn balance plus forty per cent of the undrawn committed amount, measured before any collateral, for desk exposure limits.",
      measure={"undrawn_factor": "0.40", "collateral": "gross"}),
    E(def_id="DEF-XBGN-EXP-v2", doc_id="DOC-3", term="credit exposure", aliases=["exposure"],
      purpose="CREDIT_LIMIT", entity="XBG-N", kind="DEFINITION",
      text="Credit exposure for limit monitoring is the drawn balance plus the full undrawn committed amount, measured before collateral.",
      measure={"undrawn_factor": "1.00", "collateral": "gross"}),
    E(def_id="TXT-DOM-RPT-11", doc_id="DOC-4", term="credit exposure", aliases=["exposure"],
      purpose="CREDIT_LIMIT", entity="DOM", kind="REPORT_TEXT",
      text="Credit exposure by sector for limit monitoring: exposure to property 41,200, exposure to retail 18,900, exposure to manufacturing 9,700; desk exposure limits utilised 82 per cent.",
      measure=None),
    E(def_id="NOTE-DOM-17", doc_id="DOC-5", term="credit exposure", aliases=["exposure"],
      purpose="CREDIT_LIMIT", entity="DOM", kind="DEFINITION",
      text="For desk exposure limits, credit exposure means the drawn balance net of collateral; undrawn commitments are ignored for desk limit monitoring.",
      measure={"undrawn_factor": "0.00", "collateral": "net_all"}),
]

SETTING_DOCS = [
    {"doc_id": "DOC-DCB-1", "title": "Digital Cooperative Bank Member Lending Glossary", "doc_type": "POLICY", "entity": "DCB", "version": "1.1",
     "status": "APPROVED", "approved_by": "Credit Committee of the cooperative", "effective_from": "2026-04-01", "effective_to": None},
]
SETTING_ENTRIES = [
    E(def_id="DEF-DCB-MEXP-v1", doc_id="DOC-DCB-1", term="member exposure", aliases=["exposure"], purpose="CREDIT_LIMIT", entity="DCB",
      kind="DEFINITION", text="Member exposure is the drawn balance plus the full undrawn overdraft limit, less member shares pledged to the cooperative.",
      measure={"undrawn_factor": "1.00", "collateral": "net_pledged_shares"}),
]

QUERIES = [
    {"query_id": "Q1", "term": "exposure", "entity": "DOM", "purpose": "CREDIT_LIMIT", "as_of": "2026-11-30", "text": "what is exposure for credit limit monitoring"},
    {"query_id": "Q2", "term": "exposure", "entity": "DOM", "purpose": "CREDIT_LIMIT", "as_of": "2026-03-31", "text": "what is exposure for credit limit monitoring"},
    {"query_id": "Q3", "term": "exposure", "entity": "DOM", "purpose": None, "as_of": "2026-11-30", "text": "definition of exposure"},
    {"query_id": "Q4", "term": "exposure", "entity": "XBG-N", "purpose": "CREDIT_LIMIT", "as_of": "2026-11-30", "text": "credit exposure limit monitoring undrawn"},
    {"query_id": "Q5", "term": "exposure", "entity": "DOM", "purpose": "CREDIT_LIMIT", "as_of": "2024-12-31", "text": "credit exposure for limit monitoring"},
    {"query_id": "Q6", "term": "exposure", "entity": "XBG-S", "purpose": "CREDIT_LIMIT", "as_of": "2026-11-30", "text": "credit exposure for limit monitoring"},
    {"query_id": "Q7", "term": "exposure", "entity": "DOM", "purpose": "CREDIT_LIMIT", "as_of": "2026-11-30", "text": "desk exposure limits net of collateral"},
    {"query_id": "Q8", "term": "exposure", "entity": "DOM", "purpose": "LARGE_EXPOSURE", "as_of": "2026-11-30", "text": "exposure by sector property retail"},
    {"query_id": "Q9", "term": "exposure", "entity": "DCB", "purpose": "CREDIT_LIMIT", "as_of": "2026-11-30", "text": "member exposure overdraft"},
]

FACILITIES = [
    {"facility_id": "F-01", "drawn": "8000", "undrawn": "2000", "eligible_collateral": "3000", "all_collateral": "3000", "pledged_shares": "0"},
    {"facility_id": "F-02", "drawn": "5000", "undrawn": "4000", "eligible_collateral": "1000", "all_collateral": "1000", "pledged_shares": "0"},
    {"facility_id": "F-03", "drawn": "40", "undrawn": "10", "eligible_collateral": "0", "all_collateral": "0", "pledged_shares": "5"},
]

PACKET = {"challenge_id": "CH12-A", "term": "exposure", "purpose": "CREDIT_LIMIT", "as_of": "2026-11-30", "entities": ["DOM", "XBG-N"],
          "facility_id": "F-01", "context": "A combined limit pack for a customer that borrows from both Domestic Bank and Cross-Border Group North."}
RETEST = {"challenge_id": "CH12-R", "term": "exposure", "purpose": "CREDIT_LIMIT", "as_of": "2026-03-31", "entities": ["DOM", "XBG-N"],
          "facility_id": "F-02", "context": "The same pack rebuilt for the first quarter of 2026."}


def main():
    (HERE / "corpus").mkdir(exist_ok=True)
    (HERE / "corpus" / "documents.json").write_text(json.dumps({"documents": DOCS, "entries": ENTRIES}, indent=1))
    (HERE / "corpus" / "setting_dcb.json").write_text(json.dumps({"documents": SETTING_DOCS, "entries": SETTING_ENTRIES}, indent=1))
    (HERE / "corpus" / "queries.json").write_text(json.dumps({"queries": QUERIES, "facilities": FACILITIES,
                                                             "packet": PACKET, "retest": RETEST}, indent=1))
    print("corpus:", len(DOCS), "documents,", len(ENTRIES), "entries; setting:", len(SETTING_ENTRIES), "; queries:", len(QUERIES))


if __name__ == "__main__":
    main()
