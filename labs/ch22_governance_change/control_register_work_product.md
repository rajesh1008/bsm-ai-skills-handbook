# Control register CTRL-GOV-01

Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixture.

## Checks

- G1 every control has an owner and a named evidence item or an explicit NOT_EVIDENCED status: PASS
- G2 every evidence item has a validity window: PASS
- G3 change traced to every dependent artefact type (definitions, lessons, examples, permissions, manifests): PASS
- G4 prior certifications replayed and classified proportionately: PASS
- G5 approval record complete, ordered, separated and before the effective date: PASS
- G6 register status computed at every session date, distinguishing expiry from change: PASS
- G7 every remediation item has an owner, a control and a due date: PASS
- G8 tool use bounded while evidence is invalid (manual fallback named): PASS

## Status by session

- S1 (2027-02-16): C-01 VALID, C-02 VALID, C-08 VALID
- S2 (2027-02-23): C-01 VALID, C-05 VALID, C-08 VALID
- S3 (2027-03-02): C-01 EXPIRED, C-05 INVALIDATED_BY_CHANGE, C-07 INVALIDATED_BY_CHANGE, C-08 EXPIRED
- S4 (2027-03-09): C-01 EXPIRED, C-02 EXPIRED, C-05 INVALIDATED_BY_CHANGE, C-08 EXPIRED
- S5 (2027-03-16): C-01 EXPIRED, C-04 EXPIRED, C-08 EXPIRED

## Remediation

- RM-01 C-01 definitions owner (finance policy): renew attestation for DEF-XBGN-OPD-v3 (due 2027-03-01)
- RM-02 C-08 training lead: re-sign course content for S3-S5 against v4 (due 2027-03-01)
- RM-03 C-05 lead trainer: revise ES-16-03 (operational balance 2650000 -> 2000000) and LS-16-07 (due 2027-03-01)
- RM-04 C-07 skill owner (treasury tooling lead): suspend XBG-N operational deposit classification in SM-RT-XBGN-2.1.0 (abstain to manual checklist CL-XBGN-01) until a v3 manifest is approved (due 2027-03-01)
- RM-05 C-02 skill owner (treasury tooling lead): refresh retriever corpus SM-DR-1.3.0 with DEF-XBGN-OPD-v3 (due 2027-03-08)
- RM-06 C-03 platform entitlements owner: grant relationship_start_date to PERM-XBGN-ANL-03 (due 2027-03-01)
- RM-07 C-04 training lead: recalibrate RV-3 before S5 or second-mark 4 scripts (due 2027-03-15)
- RM-08 C-06 training lead: replay prior certifications and apply R-A..R-D (due 2027-03-31)
