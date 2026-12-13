# Balance-sheet sketch DOM-2026-01-bank

Institution: Domestic Bank (DOM), synthetic. Perspective: bank. Unit: CU, whole units (not thousands).
Period (flows): 2026-01-01 to 2026-01-31. Opening stock as of 2025-12-31; closing stock as of 2026-01-31.

```text
account                 side          opening  flows in period                      closing
CASH                    asset               0  J1 100, J2 900, J3 -800, J6 -2.25     197.75
LOAN_CUST               asset               0  J3 800                                   800
INT_RECEIVABLE          asset               0  J4 4.00                                 4.00
DEP_FTD                 liability           0  J2 900                                   900
INT_PAYABLE             liability           0  J5 2.25, J6 -2.25                       0.00
EQUITY                  equity              0  J1 100                                   100
RETAINED_PROFIT_YTD     equity              0  P&L 1.75                                1.75
```

Measures for the period: cash_interest_received 0; cash_interest_paid 2.25; net_cash_interest -2.25; accrued_interest_income 4.00; accrued_interest_expense 2.25; net_interest_income 1.75.

Limitations:
- Synthetic two-product bank; no fees, credit losses, tax or dividends in the period.
- Economic value is not shown here: it needs a discounting model (section 2.4), not ledger balances.
- Income and expense accounts are year to date; a period's interest is a flow over the period, not a closing balance.
