# Chapter 15 lab: versioning reconcile_movement (work product CM-RT-01)

Author: Rajesh Ranjan Mahapatra. All data are synthetic teaching fixtures.

The contract RT-MOV-01 moves from decimal strings in CU thousands (1.0.0, 1.1.0) to amount objects in whole CU (2.0.0).
The arithmetic is the Chapter 11 engine, pinned and unchanged; only the contract changes.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/: archive.json (H1-H6, stored 1.0.0 responses), december.json (U1 DOM, U2 XBG, U3 DCB in whole CU), versions.json, consumers.json (five consumers), traffic.json, retest.json |
| versioning.py | Exact migration and the rejected rc1 (float, truncating); encoders for 1.0.0, 1.1.0, 1.2.0 (withdrawn in-place change), 2.0.0, 2.1.0 and a rounding translator; five consumer readers; compatibility matrix; historical replay; explicit-version router and the default-to-latest anti-pattern; legacy rounded view; retirement gate and drill; writes lab_report.json |
| oracle.py | Independent oracle: reads fixtures JSON only, imports no lab code, Fraction arithmetic; predicts the matrix from declared reader and route behaviour (saved as oracle_output.json) |
| investigation4_test.py | Required investigation (4): DOM-PACK's compatibility test. Fails against R1.2, passes against R1.0 |
| matrix_validator.py | Work product CM-RT-01 checks W1-W8 -> compatibility_matrix_work_product.md, work_product_check.json |
| contract_challenge.py | Acceptance challenge: keep old clients behind an explicit versioned contract (ANS-1 to ANS-5; blind retest R15) -> acceptance/ |

Run from the repository root:

    python3 labs/ch15_versioning/make_fixtures.py
    python3 labs/ch15_versioning/versioning.py
    python3 labs/ch15_versioning/oracle.py > labs/ch15_versioning/oracle_output.json
    python3 labs/ch15_versioning/investigation4_test.py --route R1.2   # exits 1: the failing compatibility test
    python3 labs/ch15_versioning/matrix_validator.py
    python3 labs/ch15_versioning/contract_challenge.py
