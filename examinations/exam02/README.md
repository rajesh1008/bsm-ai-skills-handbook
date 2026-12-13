# Examination 2 (Chapters 6-10): data contract under change

XBG-South term deposits, January 2027 (CU thousands), data contract DC-XBGS-TD-1, three examiner changes (V-LABEL, V-LATE,
V-UNIT) and a February reassessment packet. 120 minutes (a teaching standard).

    python3 labs/exam02_part_two/exam.py      # assessor_key.json, submissions_marked.json, diagnostic_key.json
    python3 labs/exam02_part_two/oracle.py    # independent recomputation of every variant
    python3 labs/exam02_part_two/packets.py   # learner and reassessment packets, marked near-miss, back-matter solutions

Key results: BASE 97,085 residual 0 RELEASE; V-LABEL 95,835 residual 1,250 HOLD; V-LATE residual 500 at cutoff, 97,585 on
rerun; V-UNIT 94,685 residual 2,400 HOLD; reassessment 96,854 residual -220 HOLD. Marks X-01 100, X-02 83, X-03 58,
X-04 51, X-05 93. Tests: tests/test_exam02.py.
