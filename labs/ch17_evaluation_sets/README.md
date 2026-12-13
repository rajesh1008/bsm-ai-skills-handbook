# Chapter 17 lab: design of evaluation sets (work product AB-MOV-01)

Author: Rajesh Ranjan Mahapatra. All items, candidates and results are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/families.json (F1-F8; F6 and F8 reserved), fixtures/exposure.json (50 artefacts: the Chapter 16 cases, coaching scenario CS-1 and ten four-item quizzes), fixtures/items.json (recall, implementation, failure diagnosis, transfer and coaching items with hidden perturbations), fixtures/blueprint.json (weights, transfer sets v0 and v1, leak rules L1-L4, naive and generalisation grade rules, workflow checks W1-W5), fixtures/candidates.json (A-01..A-08) and fixtures/packets.json (CH17-A, CH17-R) |
| blueprint.py | Item arithmetic, leakage screening, perturbation coverage, candidate responses and scores, the two-by-two grade grid, the ten quizzes, transfer-set review; writes lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; recomputes leak rules, residuals, scores, grids, quizzes and reviews -> oracle_output.json |
| blueprint_validator.py | Work-product checks B1-B8 -> work_product_check.json and assessment_blueprint_work_product.md |
| leakage_challenge.py | Acceptance challenge: keep known examples out of the novel transfer set (ANS-1 to ANS-5; blind retest CH17-R) -> acceptance/ |

Key results: every candidate scores 40 of 40 on the ten quizzes. Draft transfer set v0 leaks five of seven items (T-03 L2 L3, T-04 L2 L3, T-05 L3, T-06 L2 L3, T-07 L4 at Jaccard 0.875); clean set v1 (T-01, T-02, T-08 to T-11) has none and covers all six perturbations. Grade A count: four under v0 with the naive rule, one (A-02) under v1 with the generalisation rule; A-04 falls from 87.1 (A) to 70.0 (C), A-06 from A to C on workflow 2 of 5, A-08 from 95.7 (A) to 85.0 with 50% transfer (B). Marks 100, 64, 60, 80, 72; retest excludes T-12 (L2), T-13 (L1) and T-14 (L4) and adds T-11.
