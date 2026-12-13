# Chapter 13 lab: tool composition (work product CT-COMP-01)

Author: Rajesh Ranjan Mahapatra. All documents, sources, balances and drafts are synthetic teaching fixtures (CU thousands).

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/glossary.json (five line-definition documents in the Chapter 12 corpus format), fixtures/october_sources.json (SNAP-DOM-0930 and five October driver extracts), fixtures/october_case.json (K-OCT, 408,980 -> 412,640, +3,660) and fixtures/requests.json (T1-T9, retest R1, scripted unbounded draft for T9) |
| compose.py | Finite-state workflow RECEIVED -> LOOKED_UP -> RECONCILED -> VALIDATED -> DRAFTED -> CHECKED -> READY_FOR_REVIEW / DRAFT_WITH_RESIDUAL (HALTED from RECEIVED, LOOKED_UP, RECONCILED, DRAFTED). Calls the Chapter 12 retriever and the Chapter 11 reconcile_movement unchanged; evidence gate G1-G7; evidence packet; bounded drafter; draft checker N1-N4; ungated runs of T3 and T4; writes lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code, exact fractions; lookup, reconciliation, gate codes, final state, expected source IDs and allowed draft numbers |
| trace_validator.py | Work-product checks W1-W8 -> work_product_check.json and composition_trace_work_product.md |
| source_id_challenge.py | Acceptance challenge: pass the same source IDs through tool and narrative layers (ANS-1 to ANS-5; blind retest T8) -> acceptance/ |

No language model is called. The T9 unbounded drafter is a fixed, scripted stand-in and supports no claim about any model.

Key results: T1 READY_FOR_REVIEW, 9 source IDs at tool, packet and narrative layers; T2 DRAFT_WITH_RESIDUAL (residual 860, 8 IDs); T3 HALTED G3+G4 and T4 HALTED G4 (8 date mismatches each; ungated runs draft +3,660); T5 HALTED G4+G5; T6 HALTED at lookup G1 (FOLLOW_UP, one step); T7 XBG +1,680 with nil attestation (8 IDs); T8 DCB +300 (6 IDs); T9 HALTED at check_draft N1-N4 (5 findings); R1 DCB residual 120 (5 IDs). Marks: 100, 65, 80, 45, 55.
