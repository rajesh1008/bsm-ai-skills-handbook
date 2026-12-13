# Chapter 18 lab: rubric reliability (work product MS-MOV-01)

Author: Rajesh Ranjan Mahapatra. All responses, marks and results are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/rubric.json (RR-MOV-01 v1.0 and v1.1: levels E0-E3, anchors ANC-0..ANC-3 and ANC-2b, vocabulary table), fixtures/sources.json (nine-source register, reporting date 2026-10-31), fixtures/responses.json (MS-01..MS-24, eight per institution), fixtures/marks.json (blind marks and notes of REV-A and REV-B, marking log), fixtures/calibration.json (CAL-01..CAL-12 under v1.1), fixtures/prevalence.json (P50, P20, P10, P05, P00), fixtures/custody.json (anonymisation key, never in the reviewer packet) and fixtures/packets.json (CH18-A, CH18-R) |
| reliability.py | Audit levels from the register; agreement matrices; observed and expected agreement; Cohen's kappa, linear and quadratic weighted kappa; adequacy collapse with prevalence index, bias index and PABAK; critical-flag agreement (undefined cases reported); disagreement register; adjudications ADJ-01..ADJ-03; accuracy against the audit key; v1.1 calibration; prevalence experiment; sensitivity table -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; recomputes every figure by pair enumeration -> oracle_output.json |
| sample_validator.py | Work-product checks M1-M8 -> work_product_check.json and marked_sample_work_product.md |
| adjudication_challenge.py | Acceptance challenge: document adjudication when two reviewers disagree about evidence quality (ANS-1..ANS-5; blind retest CH18-R) -> acceptance/ |

Key results: exact agreement 18/24, po 0.75, pe 101/288 (0.351), kappa 115/187 (0.615), linear 13/19 (0.684), quadratic 0.755. DOM 6/8 kappa 0.660; XBG 5/8 kappa 0.489; DCB 7/8 kappa 0 (pe 7/8), adequacy and critical-flag kappa undefined at DCB. Adequacy kappa overall 13/19 (0.684), PABAK 0.75; critical-flag kappa 5/8. Prevalence experiment at po 0.9: kappa 0.8, 0.688, 0.444, -0.053, undefined. Meaningful disagreements MS-08, MS-10, MS-12 (final 1, 3, 2). Accuracy against the audit key: REV-A 22/24, REV-B 17/24, final 21/24; MS-23 agreed but wrong. Calibration v1.1: 11/12, kappa 89/101 (0.881). Challenge marks 100 PASS, 70 FAIL, 40 FAIL, 90 FAIL, 90 PASS; retest MS-R1 final level 3.

Run:

    python3 labs/ch18_rubric_reliability/make_fixtures.py
    python3 labs/ch18_rubric_reliability/reliability.py
    python3 labs/ch18_rubric_reliability/oracle.py > labs/ch18_rubric_reliability/oracle_output.json
    python3 labs/ch18_rubric_reliability/sample_validator.py
    python3 labs/ch18_rubric_reliability/adjudication_challenge.py
