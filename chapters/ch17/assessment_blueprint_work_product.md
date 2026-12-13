# Work product: assessment blueprint AB-MOV-01

Skill: explain and release a balance movement. Components: recall, implementation, failure diagnosis, independent transfer
and coaching, with workflow quality reported separately. Reserved families: F6 and F8. Owner: assessment lead for treasury
analytics. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
| B1 five components with weights summing to 100 | PASS |
| B2 every component has at least two items and each item's component matches its slot | PASS |
| B3 every transfer item comes from a reserved family that no exposed artefact uses | PASS |
| B4 the transfer set has zero leaks under L1-L4 | PASS |
| B5 every transfer and diagnosis item carries a hidden perturbation and the transfer set covers all six | PASS |
| B6 workflow quality is scored separately and gates grades A and B | PASS |
| B7 no candidate earns A without at least 80% on unexposed transfer, and memorisers cannot reach B | PASS |
| B8 every Chapter 16 teaching case is in the exposure register | PASS |

## Components (v1, 182 minutes)
| Component | Weight | Items |
|---|---:|---|
| RECALL | 10 | R-01, R-02, R-03, R-04 |
| IMPLEMENTATION | 25 | I-01, I-02, I-03 |
| FAILURE_DIAGNOSIS | 20 | D-01, D-02, D-03 |
| COACHING | 15 | C-01, C-02 |
| TRANSFER | 30 | T-01, T-02, T-08, T-09, T-10, T-11 |

## Transfer candidates: draft v0 and replacements
| Item | Family | Hidden perturbations | Leak rules |
|---|---|---|---|
| T-01 | F6 | interacting_drivers, stale_source | none |
| T-02 | F8 | fx_translation, sign_flip | none |
| T-03 | F1 |  | L2, L3 |
| T-04 | F5 |  | L2, L3 |
| T-05 | F5 | missing_driver | L3 |
| T-06 | F1 | unit_switch | L2, L3 |
| T-07 | F8 | fx_translation, missing_driver | L4 |
| T-08 | F6 | interacting_drivers, unit_switch | none |
| T-09 | F8 | fx_translation, stale_source | none |
| T-10 | F6 | interacting_drivers, sign_flip | none |
| T-11 | F8 | fx_translation, missing_driver | none |

## Candidates
| Candidate | Profile | Ten quizzes | Draft v0, naive rule | Clean v1, generalisation rule |
|---|---|---|---|---|
| A-01 | memoriser | 40/40 | 22.9 (NOT_YET) | 10.0, transfer 0.0%, workflow 2/5 (NOT_YET) |
| A-02 | generaliser | 40/40 | 100.0 (A) | 100.0, transfer 100.0%, workflow 5/5 (A) |
| A-03 | builder, weak diagnosis | 40/40 | 59.6 (C) | 57.5, transfer 50.0%, workflow 4/5 (C) |
| A-04 | context-bound expert | 40/40 | 87.1 (A) | 70.0, transfer 0.0%, workflow 4/5 (C) |
| A-05 | careful diagnostician | 40/40 | 55.0 (C) | 55.0, transfer 0.0%, workflow 5/5 (C) |
| A-06 | able, careless workflow | 40/40 | 100.0 (A) | 100.0, transfer 100.0%, workflow 2/5 (C) |
| A-07 | memoriser with some skill | 40/40 | 39.5 (NOT_YET) | 26.7, transfer 0.0%, workflow 3/5 (NOT_YET) |
| A-08 | strong, one blind spot | 40/40 | 95.7 (A) | 85.0, transfer 50.0%, workflow 5/5 (B) |

Grade A requires a total of at least 85, at least 80% on the unexposed transfer set and four of five workflow checks.
