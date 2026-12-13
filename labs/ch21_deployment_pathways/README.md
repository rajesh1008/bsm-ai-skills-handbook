# Chapter 21 lab: deployment pathways (work product CR-MOV-01)

Author: Rajesh Ranjan Mahapatra. All cases, analysts, thresholds and results are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/plan.json (canary release CR-MOV-01: reconcile_movement 2.1.0 -> 2.2.0 with an FX translation driver; manual checklist CL-MOV-01; stages S0 shadow days 1-4, S1 assisted review days 5-8, S2 bounded autonomy days 9-12 with materiality 250,000 CU; pilot DOM-T2 and comparison DOM-T3; acceptable outcomes; triggers T1-T5; outcome-only plan OO-MOV-01; error-class owners), fixtures/pilot_log.json (96 pilot and 96 comparison cases), fixtures/factorial.json (2x2 training-by-tool, 48 decisions per cell, tool-off probe), fixtures/institutions.json and fixtures/packets.json (CH21-A, CH21-R) |
| canary.py | Shadow disagreement, stage statistics, trigger evaluation for both plans, rolling T2 series, exposure window, error register with owners, pilot v comparison, latency, factorial effects and probe, institutional pathways -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code -> oracle_output.json |
| release_validator.py | Work-product checks W1-W8 -> work_product_check.json and canary_release_work_product.md |
| rollback_challenge.py | Acceptance challenge: roll back one troublesome version without removing the manual process (RB1-RB8, ANS-1..ANS-5; blind retest CH21-R at the Digital Cooperative Bank) -> acceptance/ |

Key results: shadow 2/32 disagreements (P-02-3 candidate right, P-03-6 over-abstention; no stale-rate case). Predeclared plan fires T4 on day 7 (P-07-4, P-07-7 caught); T2 window 2/20 on day 7, first exceeds 0.10 on day 12 (3/20). Outcome-only plan fires T1 on day 10 (P-10-5, 180,000 CU, committed). Exposure days 8-10: 24 cases, 2 critical, 1 committed. Errors E-SKILL 4, E-DATA 1, E-DEF 1, E-USE 1; only E-SKILL rolls back. Days 5-12 manual share pilot 3/64 (0.047) v comparison 21/64 (0.328). Factorial: naive 16, DiD 12, training 6, tool 7, interaction -1 (of 48); tool-off changes G1 +5, G2 +8, G3 -1, G4 +2. DCB detection 0.25/0.438/0.578/0.684, worst-case exposure 108. Challenge marks 100/50/70/60/90; re-review P-09-1, P-09-4, P-09-7, P-10-1, P-10-4, P-10-5, P-10-7. Retest: pin 1.3.2, B-01..B-04 = 16/16/12/8 (52), halt B-05..B-09.

Run:

    python3 labs/ch21_deployment_pathways/make_fixtures.py
    python3 labs/ch21_deployment_pathways/canary.py
    python3 labs/ch21_deployment_pathways/oracle.py > labs/ch21_deployment_pathways/oracle_output.json
    python3 labs/ch21_deployment_pathways/release_validator.py
    python3 labs/ch21_deployment_pathways/rollback_challenge.py
