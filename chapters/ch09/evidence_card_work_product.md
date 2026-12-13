# Evidence card EC-DOM-2026-11-01

Claim: Retail fixed-term deposits rose by 2,000 CU thousands in November 2026.

## Metric card

| Field | Value |
|---|---|
| metric_id | MC-FTD-MOV |
| version | 1 |
| name | Fixed-term deposit movement |
| formula | MC-FTD-BAL at period end minus MC-FTD-BAL at the previous calendar month end |
| denominator | none (not a ratio) |
| sign | positive = more owed to customers at period end than at the start |
| population | as MC-FTD-BAL at both ends |
| perimeter | DOM-RETAIL |
| clock | calendar month end to calendar month end; both extracts FINAL |
| owner | Finance - Product Control |
| unit | CU thousands |

## Evidence

| Field | Value |
|---|---|
| value | 2000 |
| unit | CU thousands |
| period_end | 2026-11-30 |
| perimeter | DOM-RETAIL |
| owner | Finance - Product Control |
| prepared_by | analyst A-03 |
| checked_by | reviewer R-01 |
| closing extract | EX-DOM-1130-F: as of 2026-11-30, extracted 2026-12-02T07:00, FINAL, DOM-RETAIL, GL-PACK, liability_positive |
| opening extract | EX-DOM-1031-F: as of 2026-10-31, extracted 2026-11-02T07:00, FINAL, DOM-RETAIL, GL-PACK, liability_positive |

## Lineage

| Step | Inputs | Operation | Detail | Output |
|---|---|---|---|---|
| L1 | EX-DOM-1130-F | sum | FTD lines in EX-DOM-1130-F | 414640 |
| L2 | EX-DOM-1031-F | sum | FTD lines in EX-DOM-1031-F | 412640 |
| L3 | L1, L2 | subtract | closing minus opening | 2000 |

## Checks E1-E8

- E1 pass (metric card exists, version matches and is effective at the period end)
- E2 pass (unit on the card equals the metric card's unit)
- E3 pass (period: closing extract dated at the period end and, for movements, opening extract at the previous month end, on the card's clock)
- E4 pass (perimeter: card and every cited extract cover the metric card's population)
- E5 pass (status: every cited extract is FINAL)
- E6 pass (value recomputes exactly from the cited extracts under the metric formula)
- E7 pass (sign: a source that records liabilities as negatives needs a sign_flip step in the lineage)
- E8 pass (lineage complete, ends at the card value; named owner; checker differs from preparer)
