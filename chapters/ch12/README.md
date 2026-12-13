# Chapter 12 lab: definition retriever (work product DR-EXP-01)

Author: Rajesh Ranjan Mahapatra. All documents, definitions, facilities and figures are synthetic teaching fixtures (CU thousands).

| File | Purpose |
|---|---|
| make_corpus.py | Writes corpus/documents.json (DOC-1 current policy, DOC-2 superseded version, DOC-3 similarly named foreign policy, DOC-4 numerical report, DOC-5 contradictory note; 6 entries), corpus/setting_dcb.json (cooperative glossary) and corpus/queries.json (Q1-Q9, facilities F-01 to F-03, packet CH12-A, retest CH12-R) |
| retriever.py | Lexical lookup -> metadata filters (kind, authority, entity, effective dates) -> scope tier -> Jaccard similarity inside the best tier only -> RESOLVED / FOLLOW_UP / NO_MATCH; warnings for unapproved same-entity definitions; conflicts() across entities; similarity-only baseline naive(); writes lab_report.json |
| oracle.py | Independent oracle: reads corpus JSON only, imports no lab code, exact fractions |
| retriever_validator.py | Work-product checks W1-W8 -> work_product_check.json and definition_retriever_work_product.md |
| conflict_challenge.py | Acceptance challenge: flag two conflicting definitions both effective in different entities (ANS-1 to ANS-5) -> acceptance/ |

No embeddings or language models are used; the chapter makes no performance claim for them.

Key results: Q1 DEF-DOM-EXP-v4, Q2 DEF-DOM-EXP-v3, Q3 FOLLOW_UP, Q5/Q6 NO_MATCH, Q7 v4 with a warning for NOTE-DOM-17, Q8 DEF-DOM-LEV-v4; the baseline is acceptable on 2 of 9 queries. F-01 exposure: 9,000 / 6,000 / 8,800 / 10,000 / 5,000. Packet CONFLICT DEF-DOM-EXP-v4 vs DEF-XBGN-EXP-v2 (9,000 vs 10,000); retest DEF-DOM-EXP-v3 vs DEF-XBGN-EXP-v2 for F-02 (6,600 vs 9,000). Marks: 100, 0, 30, 50, 50.
