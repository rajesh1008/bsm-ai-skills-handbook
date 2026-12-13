#!/usr/bin/env python3
"""Shared fact table for Chapter 3: every figure the chapter's mechanisms may state, computed from the
Chapter 2 ledger for the partial-payment retest (borrower paid 2.00 of January's 4.00 on 1 February) and
for the paid-in-full ledger. Nothing here is typed in by hand: each value is read from the ledger."""
from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch02_miniature_ledger"))
import ledger as ch02  # noqa: E402

PARTIAL = {"2026-02-01": Decimal("2.00")}


def ledger_for(case: str):
    return ch02.two_month_ledger(loan_receipts=PARTIAL if case == "partial_payment" else None)


def facts(case: str = "partial_payment") -> dict[str, Decimal]:
    lg = ledger_for(case)
    feb = ch02.measures(lg, "2026-02-01", "2026-02-28")
    jan = ch02.measures(lg, "2026-01-01", "2026-01-31")
    b_feb, b_jan = lg.balances("2026-02-28"), lg.balances("2026-01-31")
    receivable = b_feb["INT_RECEIVABLE"]
    return {
        "interest_income:2026-02": feb["accrued_interest_income"],
        "interest_income:2026-01": jan["accrued_interest_income"],
        "ytd_interest_income:2026-02-28": -b_feb["INT_INCOME"],
        "ytd_interest_income:2026-01-31": -b_jan["INT_INCOME"],
        "interest_expense:2026-02": feb["accrued_interest_expense"],
        "net_interest_income:2026-02": feb["net_interest_income"],
        "cash_interest_received:2026-02": feb["cash_interest_received"],
        "interest_receivable:2026-02-28": receivable,
        "overdue_interest:2026-02-28": receivable - feb["accrued_interest_income"],
        "rate_move_points:2026-02-01": ch02.RATE_MOVE * 100,
    }
