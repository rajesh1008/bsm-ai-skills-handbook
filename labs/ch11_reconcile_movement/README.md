# Chapter 11 lab: reconcile_movement (work product RT-MOV-01)

Author: Rajesh Ranjan Mahapatra. All data are synthetic teaching fixtures; amounts in CU thousands.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/sources.json (21 register entries), policies.json (DOM, XBG, DCB) and cases.json (K1-K11, retest R1) |
| reconcile.py | The tool: typed Amount (decimal strings only), unit and sign handling, driver identity checks D0-D3, source checks S0-S9, comparability C1-C2, missing-input policy, labelled residual, result_id; writes lab_report.json (incl. float_demo and diagnostics) |
| oracle.py | Independent oracle: reads fixtures JSON only, imports no lab code, uses Fraction; writes decisions to stdout (saved as oracle_output.json) |
| tool_validator.py | Work-product checks W1-W8 -> work_product_check.json and reconciliation_tool_work_product.md |
| residual_challenge.py | Acceptance challenge: produce the residual when the proposed drivers fail to close (K2; blind retest R1; ANS-1 to ANS-5) -> acceptance/ |

Statuses: CLOSED (releasable), OPEN_RESIDUAL, INCOMPLETE, REJECTED. The residual is always labelled UNEXPLAINED_RESIDUAL and never attributed.

Run from the repository root:

    python3 labs/ch11_reconcile_movement/make_fixtures.py
    python3 labs/ch11_reconcile_movement/reconcile.py
    python3 labs/ch11_reconcile_movement/oracle.py > labs/ch11_reconcile_movement/oracle_output.json
    python3 labs/ch11_reconcile_movement/tool_validator.py
    python3 labs/ch11_reconcile_movement/residual_challenge.py

Key results: K1/K10/K11 CLOSED; K2 OPEN_RESIDUAL 860; K3 (exact tie, October maturities source) REJECTED S3+S9; K6 INCOMPLETE (MATURITIES); R1 OPEN_RESIDUAL 120. Challenge marks: ANS-1 100, ANS-2 0, ANS-3 60, ANS-4 35, ANS-5 40.
