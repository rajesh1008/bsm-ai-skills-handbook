# Balance-sheet sketch DOM-2026-02-depositor

Institution: Domestic Bank (DOM) customer, synthetic. Perspective: depositor. Unit: CU, whole units (not thousands).
Period (flows): 2026-02-01 to 2026-02-28. Opening stock as of 2026-01-31; closing stock as of 2026-02-28.

```text
account                 side          opening  flows in period                      closing
DEPOSIT_CLAIM_ON_BANK   asset             900  -                                        900
INTEREST_DUE_FROM_BANK  asset            0.00  accrual 2.25, receipt -2.25             0.00
```

Measures for the period: cash_interest_received 2.25; accrued_interest_income 2.25.

Limitations:
- Partial sketch of one relationship; the depositor's other assets and liabilities are unknown.
