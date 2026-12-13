# Work product: composition trace CT-COMP-01

Workflow: labs/ch13_composition_trace/compose.py (lookup_definition -> reconcile_movement -> validate_evidence ->
draft_commentary -> check_draft -> route_to_reviewer). Owner: Treasury data office. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
| W1 deterministic: two runs give identical trace IDs | PASS |
| W2 every completed trace carries identical source IDs at tool, packet and narrative layers | PASS |
| W3 wrong business date halts at the gate (T3 G3, T4 G4) while the ungated chain drafts 3,660 | PASS |
| W4 a rejected reconciliation produces no draft (T5) | PASS |
| W5 an ambiguous lookup halts before reconciliation is invoked (T6) | PASS |
| W6 bounded drafts pass the draft check; the unbounded draft fails it (T9) | PASS |
| W7 the residual is drafted with its label and never attributed (T2) | PASS |
| W8 only legal state transitions appear in any trace | PASS |

## Traces
| Task | Final state | Halted at | Codes | IDs tool / packet / narrative |
|---|---|---|---|---|
| T1 | READY_FOR_REVIEW | - | - | 9 / 9 / 9 |
| T2 | DRAFT_WITH_RESIDUAL | - | - | 8 / 8 / 8 |
| T3 | HALTED | validate_evidence | G3, G4 | 9 / 0 / 0 |
| T4 | HALTED | validate_evidence | G4 | 9 / 0 / 0 |
| T5 | HALTED | validate_evidence | G4, G5 | 9 / 0 / 0 |
| T6 | HALTED | lookup_definition | G1 | 0 / 0 / 0 |
| T7 | READY_FOR_REVIEW | - | - | 8 / 8 / 8 |
| T8 | READY_FOR_REVIEW | - | - | 6 / 6 / 6 |
| T9 | HALTED | check_draft | N1, N2, N3, N4 | 8 / 8 / 3 |
| R1 | DRAFT_WITH_RESIDUAL | - | - | 5 / 5 / 5 |

## Trace T1 step by step (trace e69807f215d1)
| Step | Name | Transition | Business date | IDs in | IDs out |
|---|---|---|---|---|---|
| 1 | lookup_definition | RECEIVED -> LOOKED_UP | 2026-11-30 | 0 | 1 |
| 2 | reconcile_movement | LOOKED_UP -> RECONCILED | 2026-11-30 | 1 | 8 |
| 3 | validate_evidence | RECONCILED -> VALIDATED | 2026-11-30 | 9 | 9 |
| 4 | draft_commentary | VALIDATED -> DRAFTED | 2026-11-30 | 9 | 9 |
| 5 | check_draft | DRAFTED -> CHECKED | 2026-11-30 | 9 | 9 |
| 6 | route_to_reviewer | CHECKED -> READY_FOR_REVIEW | 2026-11-30 | 9 | 9 |
