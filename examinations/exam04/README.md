# Examination 4 (Chapters 16-20): investigate a disputed outcome

Author: Rajesh Ranjan Mahapatra. Synthetic teaching case. Cross-Border Group, programme cohort XBG-2026-11, January 2027.
The examiner changes two interacting drivers (four post-test items exposed in course quizzes; post-test marked under rubric
v1.1 with anchor ANC-2b) and supplies incomplete evidence (three learners missing) and conflicting evidence (two reviewers
disagree on the fresh rerun). 180 minutes (a teaching standard). Reassessment EX4-R: Digital Cooperative Bank, February 2027.

    python3 labs/exam04_part_four/make_inputs.py   # raw_inputs.json, reassessment_inputs.json
    python3 labs/exam04_part_four/exam.py          # assessor_key.json, submissions_marked.json, diagnostic_key.json, reassessment_key.json
    python3 labs/exam04_part_four/oracle.py        # independent recomputation (imports no exam code)
    python3 labs/exam04_part_four/packets.py       # learner and reassessment packets, marked near-miss, back-matter solutions

Key: exposed items P3, P5, P7, P9. Passes among 13 completers: reported 11; exposed items removed 8; rubric reverted 11;
both 4; interaction -4. Rerun R-F8-01: kappa 27/40 (0.675) on pass/fail, C-05 and C-09 adjudicated; 5 pass (C-01, C-02,
C-08, C-09, C-12); bounds over 16 enrolled 0.312 to 0.5. Assistant: vendor all-success 1/2, graded 1/4. Certify C-01, C-02,
C-08, C-12; hold C-09; remediate eight; follow up C-04, C-11, C-15. Marks X-01 100 PASS, X-02 84 FAIL (near-miss),
X-03 85 FAIL (critical), X-04 49 FAIL, X-05 89 PASS. Tests: tests/test_exam04.py.
