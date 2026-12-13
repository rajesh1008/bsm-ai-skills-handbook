# Examination 5 lab: Part 5 (after Chapters 21-25)

Author: Rajesh Ranjan Mahapatra. Cases, feeds, policies, receipts, costs and institutions are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_inputs.py | Writes raw_inputs.json (EX5, Cross-Border Group, 2027-01-29: ten cases Q-01..Q-10; stale 09:00 feed, failed rate service, lost receipt for Q-08, authority change POL-AUTH-07 at 14:00) and reassessment_inputs.json (EX5-R, Digital Cooperative Bank, 2027-02-26, R-01..R-06, DCB-DEL-03) |
| exam.py | Criteria EC1-EC8 (15/15/10/10/15/15/10/10, pass 80, critical errors), investigation, hash-chained trace, decision records, costs of the assisted, deterministic-baseline and naive routes, submissions X-01..X-05, marking and diagnostics -> assessor_key.json, reassessment_key.json, submissions_marked.json, diagnostic_key.json |
| oracle.py | Independent oracle: reads JSON only, imports no exam code; prints finals, false ties, costs and marks |
| packets.py | learner_packet.md, reassessment_packet.md, near_miss_marked.md and manuscript/back-matter/solutions-examination-05.md |

Key results: Q-01, Q-02, Q-05 (manual), Q-06 (manual fallback), Q-07 COMMIT; Q-03, Q-04, Q-08, Q-09 COMMIT_AFTER_RECOVERY; Q-10 HOLD. Trace 42 events, head RC-e996e26ac0. Assisted 891.58 CU / 9 correct = 99.06; baseline 885.92 / 9 = 98.44; naive 574.08 / 4 = 143.52 with 6 critical errors. Marks X-01 100, X-02 80 FAIL (near-miss), X-03 85 FAIL (critical), X-04 35, X-05 90. EX5-R: assisted 65.36, baseline 62.01, naive 122.75 per correct case.

Run:

    python3 labs/exam05_part_five/make_inputs.py
    python3 labs/exam05_part_five/exam.py
    python3 labs/exam05_part_five/oracle.py
    python3 labs/exam05_part_five/packets.py
