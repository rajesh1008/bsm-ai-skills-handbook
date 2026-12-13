# Role map RM-MOV-01 (Domestic Bank, movement job)

Version 1.0. Owner: lesson designer role; approved for use by the Head of Treasury (T13). Evidence: labs/ch06_role_map/evidence.json. Review: whenever AM-2, SM-0.1.0, FS-CHG-3 or a role holder changes.

## Roles

- AN: Treasury analyst
- RV: Treasury reviewer
- DS: Data steward (Retail Deposits Product Control)
- EN: Engineer (movement skill maintainer, Finance Systems)
- PO: Platform owner (Finance Systems)
- EX: Executive (Head of Treasury)

## Map

| Task | Performs | Approves | Consulted | From documents | Open assumptions |
|---|---|---|---|---|---|
| T01 Locate the line definition and governing documents | AN |  |  |  |  |
| T02 Obtain driver extracts and snapshots | AN |  |  |  |  |
| T03 Check evidence freshness, labels and provenance | AN:program |  |  |  | AN-3: AN assumes RV (fallback); RV-2: RV assumes AN (fallback) |
| T04 Compute the movement and build the bridge | AN |  | RV |  |  |
| T05 Interpret and draft the commentary | AN |  |  |  |  |
| T06 Escalate findings and residuals to their owners | AN |  |  |  |  |
| T07 Approve release of the commentary |  | RV |  | AM-2 release_commentary performer: Treasury analyst submits; reviewer approves |  |
| T08 Waive a freshness finding |  | EX |  | AM-2 waive_freshness_finding performer: Head of Treasury |  |
| T09 Maintain extract definitions, labels and as-of conventions | DS |  |  |  |  |
| T10 Correct faulty evidence at source | DS |  |  |  |  |
| T11 Change and test the movement program | EN |  |  |  |  |
| T12 Approve a new version of the movement program for use |  | EX, PO |  | FS-CHG-3 and SN-1: joint approval; change board plus business acceptance |  |
| T13 Sponsor staff development and set assessment policy | EX |  |  |  |  |

## Checks

- M1: pass
- M2: pass
- M3: pass
- M4: FAIL [{"task": "T03", "assumed_by": "AN", "assumes": "RV", "mode": "fallback", "statement": "AN-3"}, {"task": "T03", "assumed_by": "RV", "assumes": "AN", "mode": "fallback", "statement": "RV-2"}]
- M5: pass
- M6: pass

## Gap size

- 2 of 6 month-ends released without any check record (1/3): 2026-07-31, 2026-09-30

## Requirements

- IR-1 (interface, T03 fallback): Every pack submitted for release carries a check receipt listing each freshness and provenance rule in the governing definition set, who or what ran it (program version or named analyst) and its result; the release step refuses a pack without one. Derived from: AN-3, RV-2, review_log.
- TR-1 (training, T03 fallback): Reviewers recognise a missing or partial check receipt and can perform an unaided freshness and label spot check on any one driver (CC-MOV-01 standard item H3, assessed under MR-MOV-01 conditions). Derived from: AN-3, RV-2.

## Setting controls

- DOM: trainer is blind assessor = True. Control: Trainer may not be the blinded assessor of their own trainees: assessment marked by the head of treasury's nominee from another team, or blind exchange with a peer institution.
- XBG: trainer is blind assessor = False. Control: Customer-level extracts stay in the subsidiary: the group sees aggregated drivers only, so T03 must be performed locally and the receipt sent to group.
- DCB: trainer is blind assessor = False. Control: With one part-time reviewer, the offline tool must print the check receipt before the reviewer sees the pack, and an alternate approver is named for absence.
