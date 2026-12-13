# Chapter 2 acceptance challenge - learner packet (partial_payment (changed version for reassessment))

Synthetic. Domestic Bank miniature ledger, CU whole units. Income and expense accounts are year to date from 1 January 2026 and are not closed at month end.

A colleague's draft month-end commentary contains this sentence:

> Interest income for February 2026 was 7.00 CU, the closing balance of interest receivable at 28 February.

Tasks: (1) say whether the sentence is right, and why, using a calculation; (2) give the correct figure by two different methods; (3) state the rule you used and where it would stop applying; (4) name anything else in the extract that someone should act on, and who.

```text
J1   2026-01-01  Owners subscribe equity in cash              CASH 100, EQUITY -100
J2   2026-01-01  Customer places a one-year fixed-term deposit CASH 900, DEP_FTD -900
J3   2026-01-01  Bank advances a loan to a customer           LOAN_CUST 800, CASH -800
J4   2026-01-31  Accrue January loan interest                 INT_RECEIVABLE 4.00, INT_INCOME -4.00
J5   2026-01-31  Accrue January deposit interest              INT_EXPENSE 2.25, INT_PAYABLE -2.25
J6   2026-01-31  Pay January deposit interest in cash         INT_PAYABLE 2.25, CASH -2.25
J7   2026-02-01  Receive January loan interest in cash        CASH 2.00, INT_RECEIVABLE -2.00
J8   2026-02-28  Accrue February loan interest (new rate)     INT_RECEIVABLE 5.00, INT_INCOME -5.00
J9   2026-02-28  Accrue February deposit interest             INT_EXPENSE 2.25, INT_PAYABLE -2.25
J10  2026-02-28  Pay February deposit interest in cash        INT_PAYABLE 2.25, CASH -2.25

Balances at 28 February 2026 (debit +, credit -):
  CASH            197.50
  LOAN_CUST       800
  INT_RECEIVABLE  7.00
  DEP_FTD         -900
  EQUITY          -100
  INT_INCOME      -9.00
  INT_EXPENSE     4.50
```
