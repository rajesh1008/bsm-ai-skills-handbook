# Examination 2 - Part 2 (after Chapters 6-10): rebuild a small case from its raw inputs

Prerequisites: Chapters 6-10, in particular the evidence card (Chapter 9) and the minimum working records. Time: 120 minutes (plus up to 25 per cent on request, provision AX-2). Permitted aids: the Chapter 9 evidence-card template, a calculator, Python's standard library, your own notes. Not permitted: the assessor key; inferring any value the packet does not supply.

Entity XBG-South (XBG), 2027-01. Opening term-deposit balance 96,000 CU thousands at 31 December 2026. Cutoff (known-at) 2027-02-02T00:00. Control total supplied by the general ledger: closing 97,085.

| row_id | product_label | event | amount | unit | value_date | observed_at | status |
|---|---|---|---|---|---|---|---|
| R01 | Term deposits | placement | 2400 | CU thousands | 2027-01-05 | 2027-01-05T18:00 | posted |
| R02 | Term deposits | maturity | 1800 | CU thousands | 2027-01-11 | 2027-01-11T18:00 | posted |
| R03 | Term deposits | placement | 1250 | CU thousands | 2027-01-18 | 2027-01-18T18:00 | posted |
| R04 | Term deposits | interest_cap | 85 | CU thousands | 2027-01-31 | 2027-02-01T06:00 | posted |
| R05 | Term deposits | maturity | 700 | CU thousands | 2027-01-25 | 2027-01-25T18:00 | posted |
| R06 | Sight deposits | placement | 900 | CU thousands | 2027-01-14 | 2027-01-14T18:00 | posted |
| R07 | Term deposits | placement | 300 | CU thousands | 2027-01-29 | 2027-01-29T18:00 | pending |
| R08 | Term deposits | early_break | 150 | CU thousands | 2027-01-21 | 2027-01-21T18:00 | posted |

Tasks:
1. Write an explicit data contract for these rows: key, allowed labels and perimeter, unit, direction of each event, value date, known-at rule, status and the meaning of a blank.
2. Rebuild the closing balance and the movement by driver; list every row you kept out and why.
3. Reconcile to the control total and explain any residual by named exceptions, or hold.
4. State the disposition, who resolves each exception and one limitation of your result.
5. The examiner will change one field (an ambiguous label, a late observation or a missing unit). Repeat tasks 2-4 on the changed packet.

Diagnostic route for experienced readers: answer DG1-DG3 below; if all three are right, go straight to task 5.

- DG1: Which rows of the base case does the contract keep out of the posted figure, and under which rule?
- DG2: Under V-LATE, what is the as-at closing at the 2 February cutoff and after the re-issued control?
- DG3: Under V-UNIT, what is the disposition and who resolves it?
