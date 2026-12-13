# Chapter 23 lab: operating economics (work product EW-MOV-01)

Author: Rajesh Ranjan Mahapatra. All rates, volumes, hours, accuracies and institutions are synthetic teaching fixtures in neutral currency units (CU).

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/rates.json (analyst 60, reviewer 90, instructor 80, engineer 75 CU/h), fixtures/routes.json (MANUAL, RULES, STAT, LM per-case hours, execution, abstention, accuracy, detection, rework), fixtures/fixed.json (training, build, maintenance, governance, coaching, support, platform per quarter), fixtures/desk.json (DOM-T2, 200 cases, 180 reviewer hours, 4-quarter amortisation), fixtures/sensitivity.json (S1-S5 on LM), fixtures/institutions.json (Domestic Bank, Cross-Border Group, Digital Cooperative Bank) and fixtures/packets.json (CH23-A, CH23-R) |
| economics.py | Cost lines by role and group, accuracy chain (first correct, detected, escaped), cost per independently correct case, apparent time saving, reviewer-capacity threshold, break-even v MANUAL, one-at-a-time sensitivity, institutional route choice -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; walks case streams into role ledgers -> oracle_output.json |
| worksheet_validator.py | Work product EW-MOV-01 with checks E1-E8 -> economics_worksheet_work_product.md and work_product_check.json |
| hours_challenge.py | Acceptance challenge CH23-A: include coaching and support when estimating hours saved (EC1-EC6, pass 85; ANS-1..ANS-5) and blind retest CH23-R at the Digital Cooperative Bank -> acceptance/ |

Key results (DOM-T2, one quarter): MANUAL 61,535 CU, 197 independently correct, 312.36 CU each, 3 escapes; RULES 47,734 CU, 198.8, 240.11, 1.2 escapes, break-even 45.0 cases; STAT 51,694.88 CU, 195.58, 264.32, 4.42 escapes, reviewer 174.29 of 180 h; LM 65,232.5 CU, 185, 352.61, 15 escapes, reviewer 296.25 h (threshold 115 cases), break-even 320.4. Apparent saving: 400 gross analyst hours, 99.75 net, 169.75 if coaching and support omitted; total cost +3,697.5 CU. Only S2 (review 0.75 h) flips LM below MANUAL (303.96), still 196.25 reviewer hours. Institutions: Domestic Bank RULES (387.69 v 394.16; break-even 57.9 v volume 60); Cross-Border Group RULES (219.39), LM total below MANUAL but 321.68 v 303.41 per correct case; Digital Cooperative Bank MANUAL cheapest (224.8) but needs 55.08 of 40 reviewer hours, RULES feasible (227.21, 37.2 h). Marks 100/0/45/90/80. Retest: claim 135, true gross 121.5, net 43.7 (59.7 without coaching and support).

Run:

    python3 labs/ch23_operating_economics/make_fixtures.py
    python3 labs/ch23_operating_economics/economics.py
    python3 labs/ch23_operating_economics/oracle.py > labs/ch23_operating_economics/oracle_output.json
    python3 labs/ch23_operating_economics/worksheet_validator.py
    python3 labs/ch23_operating_economics/hours_challenge.py
