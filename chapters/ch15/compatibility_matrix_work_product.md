# Work product CM-RT-01: compatibility matrix for reconcile_movement

Author: Rajesh Ranjan Mahapatra. Synthetic teaching data. Contract RT-MOV-01; current version 2.0.0 (whole CU, amount objects).
Each cell is the worst outcome over the December cases U1-U3 when that consumer reads that route exactly as it was built to.

| Consumer | Contracted | R1.0 | R1.1 | R1.2 | R2.0 | R1.0N |
|---|---|---|---|---|---|---|
| DOM-PACK | 1.0 | PASS* | PASS | MISREAD | REJECT | LOSSY |
| DOM-REVIEW | 1.1 | PASS | PASS* | PASS | REJECT | LOSSY |
| XBG-CONSOL | 2.0 | REJECT | REJECT | REJECT | PASS* | REJECT |
| XBG-NORTH | 1.1 | REJECT | PASS* | PASS | REJECT | REJECT |
| DCB-OFFLINE | 1.0 | PASS* | REJECT | REJECT | REJECT | LOSSY |

\* the route the explicit-version router serves to that consumer.

Outcomes: PASS = compatible; REJECT = fails loudly; LOSSY = loses precision; MISREAD = silently wrong.

Routes: R1.0 1.0.0 (translated from 2.0.0); R1.1 1.1.0 (translated from 2.0.0); R1.2 1.2.0 in-place units change; R2.0 2.0.0 native; R1.0N 1.0.0 with a rounding translator.

## Retirement gate, 31 March 2027

Decision: BLOCK.
- R2: DCB-OFFLINE not migrated; owner Digital Cooperative Bank finance lead (U-DCB-02); next window 2027-05-03
- R3: unregistered caller DOM-ADHOC sent 6 major-1 requests, last 2027-03-26

## Checks

- PASS W1 every registered consumer is a row and every route a column
- PASS W2 every cell agrees with the independent oracle
- PASS W3 every consumer's contracted cell passes
- PASS W4 the router serves each consumer only its contracted route; unversioned requests are rejected
- PASS W5 the in-place units change (1.2.0) is withdrawn and its column shows the silent misread
- PASS W6 the failing compatibility test is retained: fails on R1.2, passes on R1.0
- PASS W7 historical replay: pinned 1.0.0 identical and 2.0.0 matches for all six; rc1 drift recorded
- PASS W8 retirement on the planned date is decided by the gate, with every blocker and owner named
