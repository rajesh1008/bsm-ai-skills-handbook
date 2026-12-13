# Work product: software registry SR-TRY-01 (snapshot 2026-12-01)

Synthetic teaching artefact. Amounts in CU.

## SK-DEF-01 Definition lookup

- Purpose: Return the governing definition, permitted drivers and freshness rules for a balance-sheet line at a business date.
- Owner: M. Ilunga (P-01), deputy A. Brandt (P-02), from 2026-01-01
- Retirement: 2027-12-31; criteria: the enterprise glossary service reaches parity on every deposit line; the definitions store moves to schema v4

| Version | Status | Inputs | Reads | Writes | External | Side effects | Failure codes | Cost (CU) |
|---|---|---|---|---|---|---|---|---|
| 1.0.0 | superseded | line_code | definitions_store | - | - | none | DEF-404, DEF-503 | 0.002 per call + 40 per month |
| 1.1.0 | active | line_code, as_of | definitions_store | - | - | none | DEF-404, DEF-410, DEF-503 | 0.002 per call + 40 per month |

| Approval | Consumer | Version | Approver | From | Expires |
|---|---|---|---|---|---|
| APR-0101 | SK-REC-01 | 1.1.0 | T. Lindqvist | 2026-07-01 | 2027-06-30 |
| APR-0102 | SK-COM-01 | 1.1.0 | T. Lindqvist | 2026-07-01 | 2027-06-30 |
| APR-0103 | AN-DESK | 1.1.0 | T. Lindqvist | 2026-07-01 | 2028-01-31 |

## SK-REC-01 Movement reconciliation

- Purpose: Bridge one line's opening balance to its closing balance from driver extracts, flag stale or mislabelled evidence and report the residual (contract SC-MOV-01).
- Owner: S. Varga (P-03), deputy J. Moreau (P-04), from 2026-03-01
- Retirement: 2028-06-30; criteria: contract SC-MOV-01 v3 is released and approved; the deposit extracts move to a new feed

| Version | Status | Inputs | Reads | Writes | External | Side effects | Failure codes | Cost (CU) |
|---|---|---|---|---|---|---|---|---|
| 1.1.0 | superseded | opening_snapshot, closing_snapshot, driver_extracts | deposit_extracts_account_level | - | - | none | REC-RES, REC-STALE, REC-SCHEMA, REC-DEP | 0.05 per call + 120 per month |
| 2.0.0 | active | opening_snapshot, closing_snapshot, driver_extracts | deposit_extracts_account_level | receipt_store | - | appends one check receipt per run to receipt_store (append-only) | REC-RES, REC-STALE, REC-SCHEMA, REC-DEP, REC-RCPT | 0.05 per call + 120 per month |

| Approval | Consumer | Version | Approver | From | Expires |
|---|---|---|---|---|---|
| APR-0201 | AN-DESK | 1.1.0 | T. Lindqvist | 2026-05-01 | 2026-11-30 |
| APR-0202 | SK-COM-01 | 1.1.0 | T. Lindqvist | 2026-06-01 | 2026-11-30 |
| APR-0204 | AN-DESK | 2.0.0 | T. Lindqvist | 2026-11-02 | 2027-05-31 |
| APR-0205 | SK-COM-01 | 2.0.0 | T. Lindqvist | 2026-12-01 | 2027-05-31 |

## SK-COM-01 Commentary generator

- Purpose: Draft the month-end commentary for one line from a reconciled bridge, using approved templates; refuse when the bridge has a residual or a freshness flag.
- Owner: K. Osei (P-06), deputy R. Haddad (P-07), from 2026-10-15
- Retirement: 2027-06-30; criteria: template TPL-COM is retired; an approved replacement passes the commentary benchmark

| Version | Status | Inputs | Reads | Writes | External | Side effects | Failure codes | Cost (CU) |
|---|---|---|---|---|---|---|---|---|
| 1.2.0 | active | bridge, template | template_library | pack_drafts_folder | - | writes one draft file per line and month to pack_drafts_folder, replacing an earlier draft of the same line and month | COM-RESIDUAL, COM-STALE, COM-TPL | 0.01 per call + 25 per month |
| 1.3.0 | pending | bridge, receipt, template | template_library, receipt_store | pack_drafts_folder | - | writes one draft file per line and month to pack_drafts_folder, replacing an earlier draft of the same line and month | COM-RESIDUAL, COM-STALE, COM-NORCPT, COM-TPL | 0.01 per call + 25 per month |
| 2.0.0 | proposed | bridge, receipt, evidence_refs | template_library, receipt_store | pack_drafts_folder | hosted language model endpoint | writes one draft file per line and month to pack_drafts_folder, replacing an earlier draft of the same line and month; sends the aggregated bridge and driver labels to an external model endpoint | COM-RESIDUAL, COM-STALE, COM-UNSUPPORTED, COM-EXT | 0.40 per call + 60 per month |

| Approval | Consumer | Version | Approver | From | Expires |
|---|---|---|---|---|---|
| APR-0301 | AN-DESK | 1.2.0 | T. Lindqvist | 2026-06-01 | 2026-11-30 |
