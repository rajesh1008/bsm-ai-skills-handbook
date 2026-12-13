# Chapter 24 lab: trainers and champions (work product TC-MOV-01)

Author: Rajesh Ranjan Mahapatra. All responses, trainers, scores, questions, terms and institutions are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/rules.json (RB-MOV-T v1, CR1-CR5, PASS/REVISE/FAIL/HOLD), fixtures/calibration_set.json (EX-01..EX-06, NM-01..NM-06), fixtures/fresh_set.json (FX-01..FX-10), fixtures/pre_scores.json and post_scores.json (T-A..T-E), fixtures/explanations.json (why NM-02 fails), fixtures/office_hours.json (OH-01..OH-16, SLA 2/3/5/10 days), fixtures/institutions.json and fixtures/ambiguous.json (CH24-A, CH24-R) |
| calibration.py | Reference dispositions from rules, accuracy, pairwise agreement and Fleiss' kappa before/after, polish effect, explanation adequacy, residual drift, office-hours and escalation analysis, institutional coverage -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code -> oracle_output.json |
| calibration_validator.py | Work product TC-MOV-01 with checks K1-K8 -> trainer_calibration_work_product.md and work_product_check.json |
| consistency_challenge.py | Acceptance challenge CH24-A: consistent treatment of ambiguous response AMB-01 shown plain and polished (TC1-TC6, pass 80, TC1 mandatory; ANS-1..ANS-5) and blind retest CH24-R (AMB-02, Digital Cooperative Bank) -> acceptance/ |

Key results: before the meeting (12 items) kappa 0.217, observed agreement 0.483, mean accuracy 0.6, majority wrong on NM-02, NM-05, NM-06; NM-02 passed by 3 of 5. After (10 fresh items) kappa 0.831, observed 0.88, mean accuracy 0.94; FX-02 failed by all 5; drift T-D (FX-05, FX-10), T-E (FX-06). Adequate NM-02 explanations: T-A, T-B, T-C. Office hours: 16 questions, 8 on terms, 1/3 per learner-week; breach OH-10 (12 days), improvised OH-13, open OH-15. Coverage: Domestic Bank 1.5, Cross-Border Group 1.5, Digital Cooperative Bank 1.05. AMB-01 readings 1,150,000 v 640,000 CU (gap 510,000); consistent trainers 2 before, 4 after. Marks 100/0/50/70/45. Retest AMB-02 gap 150,000 CU.

Run:

    python3 labs/ch24_trainer_calibration/make_fixtures.py
    python3 labs/ch24_trainer_calibration/calibration.py
    python3 labs/ch24_trainer_calibration/oracle.py > labs/ch24_trainer_calibration/oracle_output.json
    python3 labs/ch24_trainer_calibration/calibration_validator.py
    python3 labs/ch24_trainer_calibration/consistency_challenge.py
