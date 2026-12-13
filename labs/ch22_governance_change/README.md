# Chapter 22 lab: governance and change (work product CTRL-GOV-01)

Author: Rajesh Ranjan Mahapatra. All policies, artefacts, learners, approvers and dates are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/policy_change.json (POL-LIQ-04 v3 -> v4, XBG-N, minimum relationship 12 -> 24 months, effective 2027-03-01), fixtures/artefacts.json (20 artefacts with dependencies and keyword flags; example answers ES-16-03, ES-19-01), fixtures/certifications.json (CERT-01..CERT-12, levels R-A..R-D), fixtures/approval.json (draft and corrected AR-POL-LIQ-04-v4), fixtures/register.json (CTRL-GOV-01, C-01..C-08), fixtures/course.json (cohort XC-3, S1-S5), fixtures/institutions.json and fixtures/packets.json (CH22-A, CH22-R) |
| governance.py | Dependency trace v keyword search, example replay, certification levels and hours, approval findings, register status by session (EXPIRED v INVALIDATED_BY_CHANGE), assessment-day snapshot, remediation plan RM-01..RM-08, retest key -> lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code -> oracle_output.json |
| register_validator.py | Work-product checks G1-G8 -> work_product_check.json and control_register_work_product.md |
| remediation_challenge.py | Acceptance challenge: assign remediation when evidence expires mid-course (GR1-GR8, ANS-1..ANS-5; blind retest CH22-R) -> acceptance/ |

Key results: 9 affected artefacts (2 indirect); keyword search 7 hits, 3 true, 4 false, 6 missed. ES-16-03 2,650,000 -> 2,000,000 CU (DP-07); ES-19-01 1,350,000 unchanged. Levels R-A 5, R-B 3, R-C 2, R-D 2 = 13.5 hours v 48 (all full) and 36 (XBG full). Draft approval: SEPARATION, MISSING training lead, LATE second line; corrected record clean. S1, S2 clean; S3, S4, S5 not; snapshot on 2027-03-16 zero of eight valid. Delta learners XC3-01..XC3-05; RV-3 scripts 4. Marks 100/40/75/75/90. Retest: M1 stands, M2 delta, M3 and M4 held; savings learners M-01, M-02, M-03, M-06; package rule wrong for 6 days before expiry.

Run:

    python3 labs/ch22_governance_change/make_fixtures.py
    python3 labs/ch22_governance_change/governance.py
    python3 labs/ch22_governance_change/oracle.py > labs/ch22_governance_change/oracle_output.json
    python3 labs/ch22_governance_change/register_validator.py
    python3 labs/ch22_governance_change/remediation_challenge.py
