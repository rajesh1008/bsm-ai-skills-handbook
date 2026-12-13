# Chapter 1 manual lesson: the 2 million movement (Pathway A exercise pack)

Audience: a newcomer on day one of a balance sheet management desk. No prior banking or terminal experience assumed. Time: about 90 minutes. Facilitator: any reviewer who has run the typed skill once.

## Module 1 - Read the definition before the numbers (15 min)
1. Open definitions.json. Find DEP_RET_FTD. Write in one sentence what is inside the line and what is outside it.
2. List the four comparability rules (C1-C4). For each, say what would go wrong in the commentary if it failed.

## Module 2 - Compare the two snapshots (15 min)
1. Open snapshots/snapshot_2026-10-31.csv and snapshots/snapshot_2026-11-30.csv.
2. For DEP_RET_FTD, confirm by hand: same definition_version, currency, unit and scope; one row in each file.
3. Compute the movement: closing minus opening. Record it in CU thousands.

## Module 3 - Build the bridge by hand (30 min)
1. For the base case, open each file in cases/base/extracts/. Add up each driver's rows.
2. Write the bridge: opening, each driver in turn, closing. Compute the residual.
3. Check each evidence record against the freshness rules F1-F4 and provenance rules P1-P3 (for P1, the facilitator gives you the sha256 output).

## Module 4 - Stale-evidence diagnostic (30 min)
Work through diagnostic_cards.json (D1-D4). Every card's bridge reconciles to zero. For each, decide RELEASE or REJECT and name the rule that drives the decision. Then compare your decisions with the typed skill's output for the same case.

## Scoring
Use rubric.json. Terminology (terminology_quiz.json) is a floor of 70 per cent, never a pass on its own. Technical correctness requires: every stale card rejected, every clean card released, and the bridge reproduced. Completion, technical correctness, changed work behaviour and operational impact are reported separately.
