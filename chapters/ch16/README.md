# Chapter 16 lab: curriculum design (work product IG-MOV-01)

Author: Rajesh Ranjan Mahapatra. All learners, cases, timetables and results are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/curriculum.json (decisions D1-D7, worked example WE-DOM-01, guided repairs GR-1..GR-5 with fading hints, blind diagnosis BD-1, independent variants IV-XBG-01 and IV-DCB-01, modules M1-M5, stage minutes, pass rule, retrieval delays, remediation routes), fixtures/cohort.json (L-01..L-12), fixtures/settings.json (Domestic Bank, Cross-Border Group, Digital Cooperative Bank) and fixtures/plans.json (CH16-A, CH16-R) |
| curriculum.py | Bridge arithmetic, fading schedule, learner outcomes at every stage, remediation routing, cumulative retrieval schedule with expanding delays, time budgets and panels, plan evaluation; writes lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; recomputes every figure above -> oracle_output.json |
| guide_validator.py | Work-product checks G1-G8 -> work_product_check.json and instructor_guide_work_product.md |
| scaffolding_challenge.py | Acceptance challenge: remove scaffolding before testing independent performance (ANS-1 to ANS-5; blind retest CH16-R) -> acceptance/ |

Key results: worked example movement 2,750 closes; guided-repair hints 7, 5, 3, 1, 0; residuals as shown -16,240, -379,620, 860, 0 (stale, HOLD), -17,920; BD-1 shows 0 but the true residual is 100. Passing by stage: 12, 12, 12, 8, 7 and 5 of 12 on the independent variant (means 100.0, 96.4, 96.4, 90.5, 86.9, 82.1%). Sign route: L-03 and L-04 SIGN-P, L-07 and L-12 SIGN-O, L-09 SIGN-D, 100 minutes each. Budgets: Domestic Bank 665 of 900 minutes; Cross-Border Group 725 of 660 with one panel, 10 minutes slack with two; cooperative 620 of 840 with five merged retrieval slots. CH16-A certifies 8 against 5 independent (L-04, L-05, L-07 wrongly certified); marks 100, 10, 90, 25, 50; retest CH16-R certifies 9 against 5.
