# Chapter 14 lab: skill permissions (work product ET-PERM-01)

Author: Rajesh Ranjan Mahapatra. All identities, datasets, policies and results are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/identities.json (12 users, 3 services), fixtures/datasets.json (10 datasets, 10 source systems, registry of 3 skills), fixtures/policies.json (Domestic Bank, Cross-Border Group, Digital Cooperative Bank), fixtures/requests.json (6 results, E01-E28, compositions C-01 and C-02, acceptance CH14-A = E13, retest R14) and heldout/heldout_case.json |
| entitle.py | Entitlement engine outside any prompt: end user, service and source on every invocation; codes E1-E9; ALLOW / ALLOW_WITH_OBLIGATION / DENY; per-invocation composition checks and a session-start variant; prompt-trusting and service-only baselines; overdue reviews; hash-chained audit log with tamper detection; writes lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; recomputes E01-E28, compositions, acceptance, retest and held-out case |
| entitlement_tests.py | Pre-written expected decisions for E01-E28 and work-product checks W1-W8 -> work_product_check.json and entitlement_tests_work_product.md |
| scope_challenge.py | Acceptance challenge: a registered skill must still enforce the user's entity scope (ANS-1 to ANS-5; blind retest R14) -> acceptance/ |

The held-out case in heldout/ is deliberately not described in the manuscript.

Key results: 11 ALLOW, 2 ALLOW_WITH_OBLIGATION, 15 DENY; codes E1 1, E2 3, E3 4, E4 2, E5 4, E6 1, E7 4, E8 1, E9 1. Invocations: engine allows 6 of 14; prompt-trusting and service-only baselines each allow 11 and are wrong on 5. C-02 stops at call 3 (E3); a session-start check releases it. Audit log 34 entries, chain verifies, tampering with E13 detected at sequence 13. Overdue on 2026-12-03: RES-DCB-1130-X. Marks: 100, 20, 75, 75, 80; retest DENY E3; held-out case passes.
