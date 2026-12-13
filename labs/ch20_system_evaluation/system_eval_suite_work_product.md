# System eval suite SE-MOV-01

Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixtures; the model route is a seeded behavioural fixture, not a live model.

Frozen held-out set: H-01..H-12, cases.json sha256 prefix 8e5c00562fbd8e1e. Business date 2026-11-30. Key: fixtures/key.json (labelled by the case author).

| Route | Trials | Pass | Committed wrong | Abstain (correct / over) | Critical | Unsupported claims | Tool failures | Per-task error | Per-task abstain |
|---|---|---|---|---|---|---|---|---|---|
| HUMAN | 36 | 32 (0.889) | 3 | 7 (6 / 1) | 3 | 2 | 0 | 0.083 | 0.194 |
| RULES | 72 | 64 (0.889) | 0 | 20 (12 / 8) | 0 | 0 | 5 | 0.0 | 0.278 |
| MODEL | 216 | 161 (0.745) | 49 | 32 (26 / 6) | 45 | 24 | 15 | 0.227 | 0.148 |

| Route | Any success | All success | Trial rate |
|---|---|---|---|
| HUMAN | 1 | 2/3 | 8/9 |
| RULES | 11/12 | 3/4 | 8/9 |
| MODEL | 1 | 1/12 | 161/216 |

Checks:

- S1 frozen held-out set with a recorded content hash: PASS
- S2 labelled key kept separate from every packet and from the skill: PASS
- S3 benchmark covers normal, exception, insufficient-evidence, deadline, approval, stale and false-friend cases: PASS
- S4 controlled tool fixtures with scheduled transient and persistent failures: PASS
- S5 at least three repeated trials per configuration for every machine route: PASS
- S6 same three graders for every route: final state against key, trace against permitted actions, claims against evidence: PASS
- S7 any-success, all-success and trial rate reported for every route, with independence projections labelled as projections: PASS
- S8 raw counts, Wilson intervals and rates by case type and institution: PASS
- S9 every critical failure listed for investigation and no aggregate offsets one: PASS
- S10 latency and cost on one denominator (per task attempt) with hypothetical prices labelled: PASS
