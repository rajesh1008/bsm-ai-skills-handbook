# Examination 6 lab: Part 6 (after Chapters 26-30)

Synthetic teaching fixtures only; all amounts in CU. The jurisdictions J1 and J2 and their rules are invented.

    python3 make_inputs.py   # raw_inputs.json (EX6, Digital Cooperative Bank, April 2027) and reassessment_inputs.json (EX6-R, XBG-S, May 2027)
    python3 exam.py          # assessor, reassessment and diagnostic keys; marked scripts X-01 to X-05; packets; near-miss commentary;
                             # manuscript/back-matter/solutions-examination-06.md
    python3 oracle.py        # independent calendar walk (imports no exam code) -> oracle_output.json

What it computes: the tool run and trace diagnosis; the familiar, corrected and naive restated funding movements; a pilot with crude, within-stratum and standardised rates and Wilson intervals; costs at full scale and at one tenth; anchors for the four defence questions; and marking against the gate (total at least 85, at least half marks in every dimension, no critical mistake, all five deliverables).

Tests: tests/test_exam06.py.
