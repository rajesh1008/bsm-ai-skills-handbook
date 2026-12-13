# Chapter 19 lab: human learning measurement (work product RE-MOV-01)

Author: Rajesh Ranjan Mahapatra. All participants, scores and results are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/forms.json (B0, A1, T2, T4 with calibration-panel scores and exposure), fixtures/design.json (RE-MOV-01: phases, pass mark 70, minimum delay 21, delayed day 28, behaviours SOP-1..SOP-5, reason codes), fixtures/cohort.json (P-01..P-18), fixtures/pilot.json (PL-01..PL-08, identical repeat and changed task), fixtures/waitlist.json (W-01..W-06) and fixtures/packets.json (CH19-A, CH19-R) |
| measurement.py | Observation records in the brief's schema (54); form difficulty; phase summaries with denominators; relative scores; attrition comparison; completers-only and naive gains; widest and assumption-based bounds; pilot practice effect; waitlist comparison; supervisor observations and cross-tabulation -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; recomputes with exact fractions -> oracle_output.json |
| retention_validator.py | Work-product checks R1-R10 -> work_product_check.json and retention_exercise_work_product.md |
| delayed_task_challenge.py | Acceptance challenge: repeat a changed task after a delay and record missing observations (ANS-1..ANS-5; blind retest CH19-R) -> acceptance/ |

Key results: panel means B0 80.0, A1 78.0, T2 66.0, T4 68.0. Baseline mean 46.7 (2/18 pass); assisted 83.9 (17/18); delayed T2 at day 28 observed 13/18, mean 67.7, 8 pass. Missing P-05 LEFT_INSTITUTION, P-09 ROLE_CHANGE, P-11 ABSENT_ON_DAY, P-12 LEFT_INSTITUTION, P-17 DECLINED; observation also missing for P-15 SUPERVISOR_UNAVAILABLE. Baseline mean of completers 53.1 v 30.0 missing; completer gain 14.6 v naive 21.0. Bounds: mean 48.9-76.7 (assumption-based 57.2-68.3); pass rate 0.444-0.722 (assumption-based 0.444-0.667). Relative completers 0.663 -> 1.026. Pilot: identical repeat 45.0 -> 83.75 (8/8) v changed 55.0 (2/8). Waitlist 45.0 -> 38.3 raw, 0.562 -> 0.581 relative. Observation 12/18, mean 3.5, six at four or more; agreement with delayed pass on 10 of 12. Challenge marks 100 PASS, 80 FAIL, 50 FAIL, 85 FAIL, 85 PASS; retest key T2/T4, day 35, 4/6 observed, 0.75 (0.5-0.833).

Run:

    python3 labs/ch19_learning_measurement/make_fixtures.py
    python3 labs/ch19_learning_measurement/measurement.py
    python3 labs/ch19_learning_measurement/oracle.py > labs/ch19_learning_measurement/oracle_output.json
    python3 labs/ch19_learning_measurement/retention_validator.py
    python3 labs/ch19_learning_measurement/delayed_task_challenge.py
