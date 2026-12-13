# Examination 3 learner packet (Chapters 11-15)

Institution: Digital Cooperative Bank (DCB), line MFS, business date 2027-01-31, unit CU.
Time allowed: 150 minutes (a teaching standard). Permitted aids: the book's labs and tests, Python 3 standard library, a calculator.
Prerequisites: Chapters 11-15, Examination 2 or its diagnostic route.

## Inputs

- Opening 22,400,000 (SNAP-MFS-1231); closing 22,731,650 (SNAP-MFS-0131).
- Driver F1 NEW_FIXED 1,240,300 (SRC-MFS-NEW-0131)
- Driver F2 MATURITIES -905,150 (SRC-MFS-MAT-0131)
- Driver F3 INT_CREDIT 46,500 (SRC-MFS-INT-0131)
- Driver F4 EARLY_WITHDRAWAL -50,000 (SRC-MFS-EW-0131)
- Source register, glossary entries GL-MFS-1 and GL-MFS-2, user table and consumer list: raw_inputs.json.

## Tasks

1. Implement the controlled mechanism for the base case and show that it closes.
2. Write an independent oracle that does not import your implementation.
3. The examiner will change the case five times. For each change, run your mechanism and the simple alternative, and state which you would ship and why.
4. Write an error analysis: for each change, the observable symptom, the cause, and the evidence that separates the right answer from the plausible wrong one.

The answers are not in this packet. The assessor key is held separately.
