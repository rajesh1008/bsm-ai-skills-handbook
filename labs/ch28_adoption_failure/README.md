# Chapter 28 lab: adoption failure (work product PD-MOV-01)

Author: Rajesh Ranjan Mahapatra. All records, teams, analysts, policies and institutions are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/pilot_cases.json (1,540 case records for the PD-25 pilot of SK-MOV-2.4: Domestic Bank DOM-T4 phases P0/P1/P2 with volunteer and non-volunteer groups and EASY/HARD strata; Cross-Border Group XBG-N SIMPLE/MULTI; Digital Cooperative Bank region R-S STANDARD/COMPLEX) and fixtures/pilot_meta.json |
| adoption.py | Five investigations (before/after, selection, task-mix confounding, Simpson's paradox, staggered rollout), evidence analysis, Wilson intervals, two-proportion z, positivity, assumptions AC1-AC6 and diagnoses -> lab_report.json and pilot_diagnosis_work_product.md |
| oracle.py | Independent oracle: reads JSON only, imports no lab code (single tally pass, exact fractions; challenge keys from packets) -> oracle_output.json |
| diagnosis_validator.py | Checks D1-D8 on PD-MOV-01 against the lab report and oracle -> work_product_check.json |
| casemix_challenge.py | Acceptance challenge CH28-A (XBG-S, check case mix before attributing; PM1-PM6, pass 85, PM2 and PM5 mandatory) and blind retest CH28-R (DOM-T5, concurrent policy POL-EXC-02) -> acceptance/ |

Key results: DOM P0 70/400 = 0.175, P1 82/400 = 0.205; HARD share 0.25 -> 0.5; P1 at P0 mix 0.1475. P1 crude tool 0.25 v 0.16; EASY 0.05 v 0.10, HARD 0.30 v 0.40 (reversal); pooled-mix 0.175 v 0.25. Pre-pilot gaps -0.04 / -0.0417. DiD first rollout -0.01 / -0.0583; staggered -0.01 / -0.05. HARD evidence 0.70 v 0.80, DiD -0.10 in both rollouts. XBG MULTI 0.30 v 0.20 (z 1.368, intervals overlap). DCB smallest arm 2, inconclusive. CH28-A marks 100/0/60/80/55; CH28-R marks 100/30/60.

Run:

    python3 labs/ch28_adoption_failure/make_fixtures.py
    python3 labs/ch28_adoption_failure/adoption.py
    python3 labs/ch28_adoption_failure/casemix_challenge.py
    python3 labs/ch28_adoption_failure/oracle.py
    python3 labs/ch28_adoption_failure/diagnosis_validator.py
