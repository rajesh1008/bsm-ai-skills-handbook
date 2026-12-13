# Work product: prerequisite graph PG-MOV-01 v1.0

Owner: Rajesh Ranjan Mahapatra (lesson designer role). Synthetic teaching artefact.

| Level | Node | Competency | Prerequisites | Supports tasks | Failure it recognises |
|---|---|---|---|---|---|
| 0 | F-EVD | Evidence validity | - | - | Recognises stale, unlabelled, unreferenced or merely tying evidence. |
| 0 | F-GRN | Data grain | - | - | Recognises double counting from a fan-out join, sums across dates, and counts presented as amounts. |
| 0 | F-PCT | Percentages, percentage points and basis points | - | - | Recognises a rate change reported as a relative percentage, or a percentage computed on an unstated base. |
| 0 | F-PY | Python fluency | - | - | Recognises a failing test, a float rounding hazard and an off-by-one filter. |
| 0 | F-UNIT | Financial units: scale, period basis and sign | - | - | Recognises a figure whose scale, period basis or sign has been silently changed between source and pack. |
| 1 | C-EXT | Obtain extracts at the right grain and scale | F-GRN, F-UNIT | T02 | Recognises an extract at the wrong grain, date or scale before it enters the bridge. |
| 1 | C-STW | Steward extract definitions and correct at source | F-GRN, F-UNIT, F-EVD | T09, T10 | Recognises a label change that alters meaning without a version change. |
| 1 | F-ACF | Accounting flow: classification, double entry, stock and flow | F-UNIT | - | Recognises an event booked to the wrong side, or a flow presented as if it were a balance. |
| 2 | C-DEF | Locate and apply a line definition | F-ACF | T01 | Recognises a superseded or foreign definition and a driver the definition does not permit. |
| 2 | C-FRS | Check freshness, labels and provenance | F-EVD, C-EXT | T03 | Recognises an evidence fault even when the bridge ties. |
| 3 | C-BRG | Build an exact bridge | F-ACF, C-DEF, C-EXT | T04 | Recognises a residual hidden by a plug, a sign flip or a scale mismatch. |
| 3 | C-PAP | Approve a program version for use | F-PY, C-FRS | T12 | Recognises a release whose test evidence does not cover the changed rule. |
| 4 | C-ESC | Escalate to the named owner | C-FRS, C-BRG | T06 | Recognises a finding that has been absorbed rather than escalated. |
| 4 | C-INT | Interpret and draft the commentary | C-BRG, F-PCT | T05 | Recognises a sentence that claims more than the bridge and evidence support. |
| 4 | C-PRG | Change and test the movement program | F-PY, C-BRG, C-FRS | T11 | Recognises a passing test suite that no longer tests the financial rule. |
| 4 | C-WVR | Judge a freshness waiver | C-FRS, C-BRG | T08 | Recognises a waiver request that would hide a material residual. |
| 5 | C-REV | Review and approve release | C-INT, C-ESC | T07 | Recognises a missing or partial check receipt and a commentary that outruns its evidence. |

Edges (prerequisite -> dependent):

- F-ACF -> C-BRG
- C-DEF -> C-BRG
- C-EXT -> C-BRG
- F-ACF -> C-DEF
- C-FRS -> C-ESC
- C-BRG -> C-ESC
- F-GRN -> C-EXT
- F-UNIT -> C-EXT
- F-EVD -> C-FRS
- C-EXT -> C-FRS
- C-BRG -> C-INT
- F-PCT -> C-INT
- F-PY -> C-PAP
- C-FRS -> C-PAP
- F-PY -> C-PRG
- C-BRG -> C-PRG
- C-FRS -> C-PRG
- C-INT -> C-REV
- C-ESC -> C-REV
- F-GRN -> C-STW
- F-UNIT -> C-STW
- F-EVD -> C-STW
- C-FRS -> C-WVR
- C-BRG -> C-WVR
- F-UNIT -> F-ACF

Excluded tasks:

- T13: Sponsoring staff development and setting assessment policy is an authority exercised through governance; it is not assessed by diagnostic and has no competency node.
