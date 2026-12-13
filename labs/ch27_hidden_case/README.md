# Chapter 27 lab: hidden-case assessment (work product BX-MOV-01)

Author: Rajesh Ranjan Mahapatra. All balances, sources, identifiers, policies, candidates and institutions are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/forms.json (FF-DOM, V-NAME, V-DATE, V-POLICY, V-VINTAGE, BX-DOM, BX-XBG, BX-DCB), training_identifiers.json (register of identifiers learners have seen), rubric.json (V1-V5, pass 80, V1 critical), candidates.json (C-01..C-10 habit strategies), challenge.json (CH27-A packet and ANS-1..ANS-5) and retest.json (CH27-R, newest vintage known after the cutoff) |
| hidden_case.py | Keys every form (usable source = known by cutoff and not superseded; effective policy version; undated source dated from the notice; reconciling bridge), replays the ten strategies, scores V1-V5, classifies template imitators, one-factor failure map, familiar v blind comparison and institutional blind forms -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code (supersession chain walked from the newest source known at the cutoff; own scoring table) -> oracle_output.json |
| exam_validator.py | Work product BX-MOV-01 with checks X1-X8 -> blind_exam_work_product.md and work_product_check.json |
| stale_challenge.py | Acceptance challenge CH27-A: recover a stale source with no memorised identifier (SR1-SR6, pass 80 with SR2 critical; residuals recomputed) and blind retest CH27-R -> acceptance/ |

Key results: FF-DOM movement 2,900,000 CU, all ten candidates pass, means 96 (imitators) v 96 (reasoners). BX-DOM movement 3,400,000 CU (new 2,150,000; maturities -900,000; FX 700,000 from src-19c3 not stale src-66b3 400,000; reclassification 1,450,000 under v5 effective 2027-03-01 v 950,000 under v4); three pass (C-01, C-02, C-03); means 20 v 75; Pearson familiar v blind -0.18. Variant passes 9/9/6/7. Template plugs: DOM 800,000; XBG 100,000 (offsetting errors); DCB 165,000. CH27-A marks 100/0/70/50/40 (only ANS-1 passes). CH27-R usable src-7152 95,000; trap src-9866 120,000 known 2027-03-10 after cutoff 2027-03-08, residual -25,000.

Run:

    python3 labs/ch27_hidden_case/make_fixtures.py
    python3 labs/ch27_hidden_case/hidden_case.py
    python3 labs/ch27_hidden_case/oracle.py > labs/ch27_hidden_case/oracle_output.json
    python3 labs/ch27_hidden_case/exam_validator.py
    python3 labs/ch27_hidden_case/stale_challenge.py
