# Mixed-cohort lesson MCL-MOV-01: One movement, two ways in

Author: Rajesh Ranjan Mahapatra

Performance objective PO-10: Given an unfamiliar institution's month of savings records in its own terms, produce the posted closing balance, the movement and its drivers with correct signs, reconcile to the ledger with duplicates and pending items preserved as exceptions, reject evidence from the wrong period, and name who may release the figure.

Shared assessment AS-DCB-11 on the DCB case, 40 minutes; AS-DCB-11 key, 6 items, pass = all of A1, A2, A5 and at least 5 of 6; marked by a blinded reviewer (did not facilitate either route).

## ROUTE-P Analyst-first, paper (finance-native, 100 minutes)

Entry prerequisites: PG-MOV-01 nodes: percentages, accounting flow (Chapter 7); can read a balance sheet line

| Step | Minutes | Prerequisite | Activity | Exit task |
|---|---|---|---|---|
| P1 | 10 | none | Read the month's story aloud: what a placement, a maturity and capitalised interest do to what the bank owes | Say in one sentence whether the bank owes more or less after each row |
| P2 | 25 | P1 | Hand-trace the six fixture rows on the paper ledger, running balance in the margin | Running balance after every row written down |
| P3 | 15 | P2 | Find the row that appears twice and the row that has not posted; strike neither, move both to the exceptions box | Exceptions box lists N1 (duplicate) and N2 (pending) with reasons |
| P4 | 15 | P2 | Redraw from the depositor's side, then from the bank's; mark each driver + or - in words | Signed driver list from the bank's side |
| P5 | 15 | P3,P4 | Reconcile the traced closing balance to the ledger closing; explain any residual by an exception | Residual 0 with exceptions preserved |
| P6 | 20 | P5 | Fill an evidence card for the movement; check the dates on the cited extracts | Card with period, unit, perimeter, status and lineage; the October-dated card rejected |

## ROUTE-T Engineer-first, failing tests (engineering-native, 95 minutes)

Entry prerequisites: PG-MOV-01 Python screen passed (Chapter 7); can run a script and read a stack trace

| Step | Minutes | Prerequisite | Activity | Exit task |
|---|---|---|---|---|
| T1 | 10 | none | Run the six checks against the stub; read the first failure message aloud | Names which check fails and what it expected |
| T2 | 20 | T1 | Make K1 (duplicate rows) and K2 (posted only) pass; write one sentence on why each row was excluded | K1, K2 pass; two sentences of reasons |
| T3 | 15 | T1 | Before touching K3, draw on paper who owes whom when interest is capitalised; then fix the sign | K3 passes; the drawing shows the bank owing more |
| T4 | 20 | T2,T3 | Make K4 (bridge) and K5 (residual) pass; break the input on purpose and watch the residual move | K4, K5 pass; a perturbed input gives a non-zero residual |
| T5 | 15 | T4 | Make K6 pass: a card dated October cannot support November | K6 passes |
| T6 | 15 | T5 | Write the evidence card by hand, no code, from your passing run | Card with period, unit, perimeter, status and lineage |

## Accessibility

- AX-1: Worksheet and test output as plain, tagged text readable by a screen reader; no meaning carried by colour alone (signs written as plus and minus in words) (applies to P2, P4, T1, T3)
- AX-2: Up to 25 per cent extra time on request for any step and for the assessment, with no change to the items (applies to P1, P2, P3, P4, P5, P6, T1, T2, T3, T4, T5, T6, AS-DCB-11)
- AX-3: Every failing check states expected and actual values in a full sentence (applies to T1, T2, T4, T5)
- AX-4: The DCB crosswalk is a permitted aid in the assessment for both cohorts; the DOM glossary is available in both sessions (applies to P1, T1, AS-DCB-11)
- AX-5: Large-print and reflowable versions of the worksheet and the assessment case (applies to P2, AS-DCB-11)

## Validator M1-M8

Findings on this lesson: none

