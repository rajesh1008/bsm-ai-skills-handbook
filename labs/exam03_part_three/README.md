# Examination 3 (Chapters 11-15): implement the mechanism and assess an alternative

Digital Cooperative Bank member fixed savings (MFS), January 2027, whole CU, contract 2.0.0. The examiner moves the case to
five boundaries (P11-P15, one per chapter) where the simple approach or default fails. 150 minutes (a teaching standard).
Reassessment: Domestic Bank instant-access savings (IAS), February 2027.

    python3 labs/exam03_part_three/make_inputs.py   # raw_inputs.json, reassessment_inputs.json
    python3 labs/exam03_part_three/exam.py          # assessor_key.json, submissions_marked.json, diagnostic_key.json, reassessment_key.json
    python3 labs/exam03_part_three/oracle.py        # independent recomputation (imports no exam code)
    python3 labs/exam03_part_three/packets.py       # learner and reassessment packets, marked near-miss, back-matter solutions

Key: P11 REJECTED (simple CLOSED); P12 FOLLOW_UP (simple GL-MFS-2); P13 HOLD (simple DRAFTED); P14 DENY (simple ALLOW);
P15 0.35 thousand (simple 0). Marks X-01 100 PASS, X-02 82 FAIL (near-miss), X-03 90 FAIL (critical), X-04 83 FAIL
(critical), X-05 93 PASS. Reassessment: RA-1 REJECTED (simple CLOSED); RA-2 -0.125 thousand (simple 0). Tests: tests/test_exam03.py.
