# Task observation workpaper - COMPLETED REFERENCE (Chapter 1, base case)

Setting: Domestic Bank (synthetic setting 1). Line DEP_RET_FTD, retail fixed-term deposits, 2026-10-31 to 2026-11-30, CU thousands.
Team name and meaning of "skills": to be confirmed with the process owner (this book assumes both pathways).

| # | Activity | What the analyst did | Inputs | Rule or judgement? | Judgement point |
|---|---|---|---|---|---|
| 1 | Locate definitions | Read DEP_RET_FTD definition v3.2, its exclusions and permitted drivers | definitions.json (v3.2, effective 2026-07-01) | Mostly rule | Which version applies if a new one took effect mid-period |
| 2 | Obtain evidence | Collected both snapshots and six driver extracts with evidence records | snapshots/, cases/base/evidence.json, extracts/ | Rule (F1-F4, P1-P3) | Whether a failed check is real; never waived by the analyst alone |
| 3 | Calculate | Checked C1-C4; movement 414,640 - 412,640 = +2,000; bridge of six drivers, residual 0 | Snapshot rows, extract rows | Rule | None once inputs are accepted |
| 4 | Interpret | Chose the two largest drivers for the draft sentence; noted 860 from reclassification | Bridge | Judgement | Which drivers a pack reader most needs; draft only, reviewer approves |
| 5 | Escalate | In stale cases: withheld commentary, named failing rule and evidence owner | Findings (e.g. NEW_PLACEMENTS F4, owner Retail Deposits Product Control) | Judgement with authority | Whom to tell, urgency, whether the pack is delayed or caveated |

Decision: for DEP_RET_FTD, Domestic Bank, 2026-10-31 to 2026-11-30 - release the draft commentary, hold it, or escalate a fault to an evidence owner.
Evidence a reviewer asks for: definition and version (v3.2); comparability result (C1-C4 passed); bridge with residual (0); six evidence records with source, owner, as-of, extracted-at, sha256; verdict with reasons (base RELEASABLE; three stale cases NOT_RELEASABLE).
Tool may decide under policy: comparability, bridge, rule checks, a draft sentence marked as draft.
Practitioner decides unaided (and must be able to do everything above by hand): waivers, materiality of definition changes, release with known faults, escalation.
Authority: reviewer (second person on the treasury team) approves release; evidence owners correct evidence.
Limitation: one synthetic month and one line; observation of a real analyst may reveal steps this record omits.
