# Work product: reconciliation tool RT-MOV-01

Tool: labs/ch11_reconcile_movement/reconcile.py, interface reconcile_movement, schema reconcile_movement/1.0.0.
Owner: Treasury reporting (Domestic Bank). Author: Rajesh Ranjan Mahapatra. Amounts in CU thousands.

## Checks
| Check | Result |
|---|---|
| W1 deterministic: two runs give identical result IDs | PASS |
| W2 every non-rejected component carries a registered source ID | PASS |
| W3 residual always labelled and never attributed | PASS |
| W4 only CLOSED is releasable | PASS |
| W5 float amount rejected (K5) | PASS |
| W6 unit mismatch rejected without conversion (K4) | PASS |
| W7 exact tie with one wrong source rejected (K3) | PASS |
| W8 missing required driver abstains (K6) and nil attestation accepted only where policy allows (K10) | PASS |

## Cases
| Case | Status | Movement | Explained | Residual | Findings |
|---|---|---:|---:|---:|---|
| K1 | CLOSED | 2000 | 2000 | 0 | - |
| K2 | OPEN_RESIDUAL | 2000 | 1140 | 860 | - |
| K3 | REJECTED | 2000 | 2000 | 0 | S3, S9 |
| K4 | REJECTED | 2000 | 1180820 | -1178820 | U1, S9 |
| K5 | REJECTED | 2000 | 820 | 1180 | T1 |
| K6 | INCOMPLETE | 2000 | 23900 | -21900 | - |
| K7 | REJECTED | 2000 | 2000 | 0 | D1 |
| K8 | REJECTED | 2000 | 2000 | 0 | D2, S7, S9 |
| K9 | REJECTED | 2000 | 2000 | 0 | C1 |
| K10 | CLOSED | 1680 | 1680 | 0 | - |
| K11 | CLOSED | 300 | 300 | 0 | - |
| R1 | OPEN_RESIDUAL | 300 | 180 | 120 | - |
