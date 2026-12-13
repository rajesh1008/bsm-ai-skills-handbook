#!/usr/bin/env python3
"""Independent oracle for Chapter 3: figures from the loan and deposit terms in words, using Fractions,
without importing mechanisms.py, facts.py or any Chapter 2 module.

Loan 800 CU: January at 3.00 + 3.00 = 6.00 per cent; February at 4.50 + 3.00 = 7.50 per cent; 30/360.
Deposit 900 CU at 3.00 per cent. Partial-payment retest: 2.00 of January's interest received on 1 February."""
import json
from fractions import Fraction as F


def money(x: F) -> str:
    return f"{float(x):.2f}"


jan_int = F(800) * F(6, 100) / 12
feb_int = F(800) * F(75, 1000) / 12
dep_int = F(900) * F(3, 100) / 12
paid_feb1 = F(2)
receivable = jan_int - paid_feb1 + feb_int
out = {
    "feb_interest": money(feb_int),
    "ytd_end": money(jan_int + feb_int),
    "jan_interest": money(jan_int),
    "deposit_interest_month": money(dep_int),
    "feb_nii": money(feb_int - dep_int),
    "jan_nii": money(jan_int - dep_int),
    "nii_change": money(feb_int - jan_int),
    "rate_effect": money(F(800) * F(15, 1000) / 12),
    "partial_receivable": money(receivable),
    "partial_overdue": money(receivable - feb_int),
}
if __name__ == "__main__":
    print(json.dumps(out))
