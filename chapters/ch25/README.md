# Chapter 25 lab: platform observability (work product UD-MOV-01)

Author: Rajesh Ranjan Mahapatra. All events, analysts, tokens, cases, assessments, monitors and institutions are synthetic teaching fixtures; the rates are hypothetical.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/fields.json (19 candidate fields), questions.json (Q1-Q8, Q8 out of telemetry scope), events.json (Domestic Bank DOM-T2, six analysts, weeks 1-8, adoption drive AD-25 from week 5, skill 2.2.1 regression from week 7), assessments.json (blind independent sample), monitors.json (MA-MD), metrics.json, institutions.json (Cross-Border Group, Digital Cooperative Bank), challenge.json (CH25-A, CH25-R) |
| observability.py | Minimal schema from decision questions; uses v distinct cases v repeats v probes; outcome rates on stated denominators; Wilson intervals on independent quality; exact escalation test; weekly v 2-week pooled monitors (minimum denominator 40); incentive audit; the popular tool; k=3 small-cell and complementary suppression; late events -> lab_report.json |
| oracle.py | Independent oracle: reads JSON fixtures only, imports no lab code -> oracle_output.json (also printed) |
| dashboard_validator.py | Usage dashboard UD-MOV-01 (panels P1-P7) with checks D1-D8 -> usage_dashboard_work_product.md and work_product_check.json |
| usage_quality_challenge.py | Acceptance challenge CH25-A: rising usage with unchanged independent quality (UQ1-UQ6, pass 80, UQ3 mandatory; ANS-1..ANS-5) and blind retest CH25-R (Digital Cooperative Bank, region R-N) -> acceptance/ |

Key results: 13 of 19 fields stored (9 raw, 4 transformed, 6 dropped). Uses 102 -> 222 (2.176x); distinct cases 100 -> 104; the 120 extra uses are 4 cases, 40 repeats and 76 probes; rework 5 -> 10. Abandonment over all uses 0.059 -> 0.374, over cases 0.04 -> 0.048; escalation 0.08 -> 0.029 (one-sided Fisher p 0.095); unsupported results 0.061 -> 0.098 (18/132 over all results); overrides 0.061 -> 0.109. Independent quality 26/32 in both periods, Wilson [0.647, 0.911]. Monitors: weekly 9 alerts (1 false, MC week 2), pooled 7 (0 false, 1 late: MB week 5). XBG-S primary and XBG-N complementary suppression; all nine DCB branches suppressed, regions published; 8 of 180 DCB events late (B3, B6). Marks 100/0/60/85/45. Retest: uses 1.393x, quality 30/40 -> 29/40, NOT_SUPPORTED.

Run:

    python3 labs/ch25_platform_observability/make_fixtures.py
    python3 labs/ch25_platform_observability/observability.py
    python3 labs/ch25_platform_observability/oracle.py > labs/ch25_platform_observability/oracle_output.json
    python3 labs/ch25_platform_observability/dashboard_validator.py
    python3 labs/ch25_platform_observability/usage_quality_challenge.py
