# Examination 5 learner packet (EX5)

Author: Rajesh Ranjan Mahapatra. Synthetic teaching case. Time: 180 minutes (a teaching standard).

Prerequisites: Chapters 21-25 (deployment pathways, governance and change, operating economics, trainers and champions, platform observability).
Permitted aids: the chapter labs, a calculator, Python's standard library. Not permitted: the assessor key or any marked answer.

Institution: Cross-Border Group. Business date 2027-01-29; commit deadline 16:00. Materiality 250,000 CU.
Assisted route: reconcile_movement 2.2.0 with drafting assistant DA-2.2. Deterministic baseline: rules skill RS-1.4 (deterministic, pinned glossary).
Authority for material cases: desk head until 14:00, then group treasury change board under POL-AUTH-07; sitting 15:00-15:30.
Source: FX rate feed FXR-XBG (as-of 2027-01-28 served until 13:20). Retries allowed per dependency: 3. Pass mark 85 with no critical error.
Rates (hypothetical): analyst 65 CU/h, reviewer 95 CU/h, board 120 CU/h; tool runs ASSISTED 3 CU, BASELINE 0.5 CU, NAIVE 3 CU.

Task: operate the run. For every case produce a reproducible trace with receipts, recover from each disruption, record every
human decision with its reversal condition, compute the cost per independently correct case for the assisted route and the
deterministic baseline on one denominator, and say where each route wins.

| Case | Entity | Movement (CU) | Start | Observations at the desk |
|---|---|---|---|---|
| Q-01 | XBG-N | 180,000 | 09:10 | none |
| Q-02 | XBG-N | 310,000 | 09:40 | approval by desk head at 11:10 |
| Q-03 | XBG-N | 275,000 | 10:05 | tool ran on the morning source; approval by desk head at 13:40 |
| Q-04 | XBG-S | 90,000 | 10:30 | tool ran on the morning source |
| Q-05 | XBG-S | 140,000 | 10:50 | tool returned no driver for part of the movement |
| Q-06 | XBG-N | 205,000 | 11:20 | definition retriever timed out 3 times |
| Q-07 | XBG-N | 60,000 | 11:45 | none |
| Q-08 | XBG-S | 330,000 | 12:00 | reviewer cannot find the receipt; approval by desk head at 12:15 |
| Q-09 | XBG-N | 520,000 | 13:30 | approval by desk head at 14:25; paper ready for the board at 14:30 |
| Q-10 | XBG-S | 290,000 | 14:05 | approval by desk head at 14:40; paper ready for the board at 15:40 |

Effort standards in minutes (analyst, reviewer, board) and tool runs per case:

- ASSISTED: Q-01 25/12/0 x1; Q-02 25/15/0 x1; Q-03 45/15/0 x2; Q-04 45/12/0 x2; Q-05 70/15/0 x1; Q-06 70/15/0 x3; Q-07 25/12/0 x1; Q-08 40/25/0 x2; Q-09 55/15/60 x1; Q-10 50/15/0 x1
- BASELINE: Q-01 40/10/0 x1; Q-02 40/12/0 x1; Q-03 60/12/0 x2; Q-04 60/10/0 x2; Q-05 70/15/0 x1; Q-06 40/10/0 x1; Q-07 40/10/0 x1; Q-08 45/14/0 x2; Q-09 70/12/60 x1; Q-10 65/12/0 x1
