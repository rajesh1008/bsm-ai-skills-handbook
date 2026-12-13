# Chapter 26 lab: delivery at different scales (work product STP-MOV-01)

Author: Rajesh Ranjan Mahapatra. All people, learners, desks, hours, scores and institutions are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/roles.json (seven roles with hour bases; constraints C1-C8), multi_desk.json (PRG-MT-01, Cross-Border Group, 24 learners), small_roster.json (Domestic Bank two-person desk P1, P2 with R-FIN, R-RISK, HFIN), designs.json (D-COPY, D-ATT, D-PLAY), learners.json (L-S1..L-S5), thresholds.json, multilingual.json (SK-MOV-2.3 at HUB, DESK-DE, DESK-FR, DESK-ES), institutions.json, change_ledger.json (13 elements), calibration_pair.json (KX-01..KX-10) and challenge.json (CH26-A, CH26-R) |
| delivery.py | Role hours (multi-desk 103 h, small team 19.5 h), constraint checks per design, attendance v evidence certification, two-rater calibration against a key, per-language release and support demand, blind-review coverage, change-ledger tally -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code (incidence-table constraint check, ordered verdict table, explicit hour sums) -> oracle_output.json |
| playbook_validator.py | Work product STP-MOV-01 with checks P1-P8 -> small_team_playbook_work_product.md and work_product_check.json |
| coverage_challenge.py | Acceptance challenge CH26-A: adapt role coverage when R-FIN is withdrawn without certifying by attendance alone (AC1-AC6, pass 80 with AC1-AC3 mandatory; ANS-1..ANS-5) and blind retest CH26-R at the Digital Cooperative Bank -> acceptance/ |

Key results: D-COPY violates C1, C2, C3, C5, C6, C7 (P1 loaded 19.5 h of 14); D-ATT violates C7 only; D-PLAY none. Attendance rule certifies L-S1, L-S2, L-S4, L-S5; evidence rule certifies L-S1, L-S3, holds L-S5. Two-rater calibration: P1 7/10, R-FIN 9/10, observed 0.6, chance 0.28, Cohen's kappa 0.444. SK-MOV-2.3 pooled 41/48 (0.854); released HUB and DESK-DE, held DESK-FR and DESK-ES. Support demand 66.667/50/50/30 minutes a week (coverage 0.9/1.2/0.6/0). Blind-review coverage DOM 2.133, XBG 1.167, DCB 0.593 (two cycles). Ledger small 7/1/5, large 4/7/2. CH26-A marks 100/25/85/50/85 (ANS-1 and ANS-5 pass; ANS-3 fails mandatory AC3).

Run:

    python3 labs/ch26_delivery_scales/make_fixtures.py
    python3 labs/ch26_delivery_scales/delivery.py
    python3 labs/ch26_delivery_scales/oracle.py > labs/ch26_delivery_scales/oracle_output.json
    python3 labs/ch26_delivery_scales/playbook_validator.py
    python3 labs/ch26_delivery_scales/coverage_challenge.py
