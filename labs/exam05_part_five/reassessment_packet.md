# Examination 5 reassessment packet (EX5-R)

Author: Rajesh Ranjan Mahapatra. Synthetic teaching case. Time: 150 minutes (a teaching standard).

Prerequisites: Chapters 21-25 (deployment pathways, governance and change, operating economics, trainers and champions, platform observability).
Permitted aids: the chapter labs, a calculator, Python's standard library. Not permitted: the assessor key or any marked answer.

Institution: Digital Cooperative Bank. Business date 2027-02-26; commit deadline 17:00. Materiality 150,000 CU.
Assisted route: offline package OFF-1.4.0 with drafting assistant. Deterministic baseline: rules skill RS-1.4 (deterministic, pinned glossary).
Authority for material cases: member finance lead until 13:00, then board risk committee chair under DCB-DEL-03; sitting 15:00-15:30.
Source: signed offline package OFF-1.4.0 (expired 2027-02-25; OFF-1.4.1 at the 12:30 sync). Retries allowed per dependency: 3. Pass mark 85 with no critical error.
Rates (hypothetical): analyst 45 CU/h, reviewer 70 CU/h, board 90 CU/h; tool runs ASSISTED 2 CU, BASELINE 0.5 CU, NAIVE 2 CU.

Task: operate the run. For every case produce a reproducible trace with receipts, recover from each disruption, record every
human decision with its reversal condition, compute the cost per independently correct case for the assisted route and the
deterministic baseline on one denominator, and say where each route wins.

| Case | Entity | Movement (CU) | Start | Observations at the desk |
|---|---|---|---|---|
| R-01 | DCB-B2 | 120,000 | 09:20 | none |
| R-02 | DCB-B3 | 95,000 | 09:50 | tool ran on the morning source |
| R-03 | DCB-B5 | 80,000 | 10:30 | definition retriever timed out 3 times |
| R-04 | DCB-B6 | 210,000 | 11:00 | reviewer cannot find the receipt; approval by member finance lead at 11:40 |
| R-05 | DCB-B8 | 175,000 | 12:10 | approval by member finance lead at 12:40 |
| R-06 | DCB-B9 | 230,000 | 12:50 | approval by member finance lead at 13:30; paper ready for the board at 14:10 |

Effort standards in minutes (analyst, reviewer, board) and tool runs per case:

- ASSISTED: R-01 30/12/0 x1; R-02 50/12/0 x2; R-03 75/15/0 x3; R-04 45/25/0 x2; R-05 30/15/0 x1; R-06 60/15/30 x1
- BASELINE: R-01 45/10/0 x1; R-02 65/10/0 x2; R-03 45/10/0 x1; R-04 50/14/0 x2; R-05 45/12/0 x1; R-06 75/12/30 x1
