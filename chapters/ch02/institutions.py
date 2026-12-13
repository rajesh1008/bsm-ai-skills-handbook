#!/usr/bin/env python3
"""Section 2.6: the same miniature ledger under three synthetic institutional settings.

Each setting changes one or two contractual or definitional inputs; everything is invented for
teaching. The neutral terms and local labels are crosswalked in crosswalk.json.

- DOM  Domestic Bank: the base ledger of ledger.py (30/360; deposit interest paid monthly in cash).
- XBG  Cross-Border Group, local subsidiary: the deposit accrues on actual/365 and pays interest
       quarterly; the quarterly payment is computed on the whole quarter's days (synthetic local rule
       XBG-DEF-7 v2), so a rounding true-up can arise against the sum of monthly accruals.
- DCB  Digital Cooperative Bank: the member savings deposit pays a variable rate (reference rate
       minus 1.00 point) and credits (capitalises) interest to the deposit each month end; the loan
       is fixed at 6.00 per cent.

Usage: python3 institutions.py   (prints the January and February results for all three settings)
"""
from __future__ import annotations

import json
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger as L  # noqa: E402

CENT = Decimal("0.01")
DAYS = {1: 31, 2: 28, 3: 31}


def r2(x: Decimal) -> Decimal:
    return x.quantize(CENT, rounding=ROUND_HALF_EVEN)


def dom() -> dict:
    lg = L.two_month_ledger()
    m = {p: L.measures(lg, *se) for p, se in L.PERIODS.items()}
    return {"setting": "DOM", "deposit_closing_2026-02-28": -lg.balances("2026-02-28")["DEP_FTD"],
            "jan": m["2026-01"], "feb": m["2026-02"]}


def xbg() -> dict:
    """Cross-Border Group subsidiary: actual/365 deposit accrual, quarterly cash payment."""
    rate, p = L.DEP_RATE, L.DEP_PRINCIPAL
    monthly = {mth: r2(p * rate * DAYS[mth] / 365) for mth in (1, 2, 3)}
    quarter_payment = r2(p * rate * sum(DAYS.values()) / 365)
    true_up = quarter_payment - sum(monthly.values())
    loan = {1: L.month_interest(L.LOAN_PRINCIPAL, L.reference_rate(1) + L.LOAN_MARGIN),
            2: L.month_interest(L.LOAN_PRINCIPAL, L.reference_rate(2) + L.LOAN_MARGIN)}
    dom_rule = L.month_interest(p, rate)
    return {"setting": "XBG",
            "jan": {"accrued_interest_income": loan[1], "accrued_interest_expense": monthly[1],
                    "net_interest_income": loan[1] - monthly[1], "cash_interest_paid": Decimal(0),
                    "cash_interest_received": Decimal(0)},
            "feb": {"accrued_interest_income": loan[2], "accrued_interest_expense": monthly[2],
                    "net_interest_income": loan[2] - monthly[2], "cash_interest_paid": Decimal(0),
                    "cash_interest_received": loan[1]},
            "monthly_deposit_accruals_q1": {str(k): v for k, v in monthly.items()},
            "q1_payment_31_march": quarter_payment, "march_true_up": true_up,
            "jan_expense_if_domestic_rule_applied": dom_rule,
            "jan_misstatement_if_domestic_rule_applied": dom_rule - monthly[1]}


def dcb() -> dict:
    """Digital Cooperative Bank: variable member savings rate (reference - 1.00), interest capitalised."""
    loan_rate = Decimal("0.06")
    loan_m = L.month_interest(L.LOAN_PRINCIPAL, loan_rate)
    bal = L.DEP_PRINCIPAL
    out = {"setting": "DCB"}
    received = {"jan": Decimal(0), "feb": loan_m}       # loan interest paid on the 1st of the next month
    for key, mth in (("jan", 1), ("feb", 2)):
        dep_rate = L.reference_rate(mth) - Decimal("0.01")
        credited = L.month_interest(bal, dep_rate)
        opening = bal
        bal = bal + credited
        out[key] = {"deposit_rate": dep_rate, "deposit_opening": opening, "interest_credited": credited,
                    "deposit_closing": bal, "accrued_interest_income": loan_m,
                    "accrued_interest_expense": credited, "net_interest_income": loan_m - credited,
                    "cash_interest_paid": Decimal(0), "cash_interest_received": received[key]}
    out["deposit_closing_2026-02-28"] = bal
    out["deposit_change_jan_feb"] = bal - L.DEP_PRINCIPAL
    return out


def all_settings() -> dict:
    return {"DOM": dom(), "XBG": xbg(), "DCB": dcb()}


if __name__ == "__main__":
    print(json.dumps(L._jsonable(all_settings()), indent=2))
