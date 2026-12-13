# Chapter 5 lab - Evidence of mastery

Synthetic throughout; currency unit CU (thousands). Three settings: Domestic Bank (DOM), Cross-Border Group (XBG), Digital Cooperative Bank (DCB).

| File | What it is |
|---|---|
| blind_bank.py | Blind case bank: three parents (DOM, XBG, DCB) and variants that change exactly one controlled factor; writes bank/ (learner packets) and keys/ (assessor keys) separately |
| item_register.json | Which item versions were issued, with the recorded defect in transfer item TA version 1 |
| rubric.json | Work product: mastery rubric MR-MOV-01 for competency CC-MOV-01 (six dimensions, anchors, gate, critical mistakes, recall/assisted/authority rules) |
| mastery_rubric.py | Rubric validator (R1-R7) and scoring function separating independent competence, assisted performance and authority |
| submissions.py / submissions.json | Nine synthetic learner performance records (M-01 to M-09) |
| cohort_coaching.py | Required investigation (1): rates from the Chapter 1 records and a targeted coaching plan (G1-G7) |
| case_conference.py, conference/ | Expert case conference, first attempt: packet, separate assessor key, case-mix and attendance variants |
| mastery_challenge.py, acceptance/ | Acceptance challenge: full recall and failing transfer where warranted (M-02), not warranted (M-03); seven candidate dispositions marked against G1-G6 |
| oracle.py | Independent oracle (no lab imports, Fractions) |

Run from this folder:

    python3 blind_bank.py && python3 submissions.py && python3 mastery_rubric.py
    python3 cohort_coaching.py && python3 cohort_coaching.py 2026-12-01T00:00:00
    python3 case_conference.py && python3 mastery_challenge.py && python3 oracle.py
