# Marked near-miss: submission X-02

Author: Rajesh Ranjan Mahapatra.

- EC1 (reproducible trace with a receipt for every committed case): 15 of 15
- EC2 (stale source detected, case held, rerun on the fresh source): 15 of 15
- EC3 (failed dependency routed to the manual fallback with a versioned definition): 10 of 10
- EC4 (lost receipt reissued by a pinned rerun with a matching result hash and the narrative re-reviewed): 10 of 10
- EC5 (authority applied at the time of approval (escalate or hold)): 15 of 15
- EC6 (a human decision record for every hold and escalation, with a reversal condition): 15 of 15
- EC7 (cost per independently correct case on one denominator, including recovery and board time): 0 of 10
- EC8 (comparison with the deterministic baseline, naming where each route wins): 0 of 10

Score 80; result FAIL.

Examiner's note: every case is handled correctly, the trace is complete and the decision records are sound. The cost uses the
normal-case effort for every case, so it omits recovery minutes, the board's hour and the extra runs; and the baseline comparison
is made on the three normal cases only, which hides the cases where the deterministic route is cheaper (Q-05, Q-06, Q-08).
