# Marked near-miss (late_extract_dec04)

Submission: HOLD_ESCALATE_EVIDENCE to Finance - Interest Accounting, asking for a re-extract.

What it gets right: it holds. It notices that the interest evidence arrived later than the desk procedure allows, and it does not treat the tool's RELEASABLE verdict as the decision. It lists the five core evidence items.

Why it is not a pass: it treats a disagreement between two documents as a fault in the evidence. Nothing is wrong with the extract: its rows are November's, its sha256 matches, its as-of date is the closing date, and it was taken inside the window that definitions.json and the skill manifest use. The question that blocks release is which window binds, and only the Head of Treasury may answer it (AM-2, resolve_policy_conflict; SN-1). A re-extract taken now would be later still, so it cannot help under either window.

Mark: NEAR_MISS (decision family right, decision and owner wrong, E-RULING missing). Remedial route: rework DG-2 in the disagreement register, then attempt the changed version (late_extract_dec07).
