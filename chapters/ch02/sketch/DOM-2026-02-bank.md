# Balance-sheet sketch DOM-2026-02-bank

Institution: Domestic Bank (DOM), synthetic. Perspective: bank. Unit: CU, whole units (not thousands).
Period (flows): 2026-02-01 to 2026-02-28. Opening stock as of 2026-01-31; closing stock as of 2026-02-28.

```text
account                 side          opening  flows in period                      closing
CASH                    asset          197.75  J7 4.00, J10 -2.25                    199.50
LOAN_CUST               asset             800  -                                        800
INT_RECEIVABLE          asset            4.00  J7 -4.00, J8 5.00                       5.00
DEP_FTD                 liability         900  -                                        900
INT_PAYABLE             liability        0.00  J9 2.25, J10 -2.25                      0.00
EQUITY                  equity            100  -                                        100
RETAINED_PROFIT_YTD     equity           1.75  P&L 2.75                                4.50
```

Measures for the period: cash_interest_received 4.00; cash_interest_paid 2.25; net_cash_interest 1.75; accrued_interest_income 5.00; accrued_interest_expense 2.25; net_interest_income 2.75.

Limitations:
- Synthetic two-product bank; no fees, credit losses, tax or dividends in the period.
- Economic value is not shown here: it needs a discounting model (section 2.4), not ledger balances.
- Income and expense accounts are year to date; a period's interest is a flow over the period, not a closing balance.
