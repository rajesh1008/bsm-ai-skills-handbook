#!/usr/bin/env python3
"""Chapter 2 lab: a miniature bank ledger (synthetic setting 1, Domestic Bank).

Accounts: cash, a customer loan, a customer fixed-term deposit, equity, and the interest
accounts used from section 2.2 (interest receivable, interest payable, interest income,
interest expense). Amounts are exact Decimals in CU (not thousands, so that every entry can
be traced by hand). Every journal entry must balance: the sum of debits equals the sum of credits.

Sign convention: an entry is a list of (account, amount) with debits positive and credits
negative. Asset balances are debit balances (positive); liability and equity balances are
credit balances (shown positive on the balance sheet by flipping the sign). Income and expense
accounts are cumulative from 1 January 2026 (year to date); they are never closed in this lab.

Synthetic product terms (section 2.2 onwards; all invented for teaching):
- Loan: 800 CU advanced 1 January 2026 for 24 months; floating rate = reference rate + 3.00
  percentage points, reset on the first day of each month; interest for each month is paid in
  cash on the first day of the following month; principal repaid at maturity.
- Fixed-term deposit: 900 CU placed 1 January 2026 for 12 months at a fixed 3.00 per cent;
  interest for each month is paid in cash on the last day of that month; principal repaid at
  maturity (31 December 2026).
- Reference rate: 3.00 per cent in January 2026. The one rate move: +1.50 percentage points
  effective 1 February 2026 (the move is a parameter; the falling-rate variant uses -1.50).
- Day count: synthetic 30/360, so one month's interest is principal x annual rate / 12.

Usage: python3 ledger.py   (prints the journal, balances, measures and economic values as JSON)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction

ACCOUNTS = {
    "CASH": "asset",
    "LOAN_CUST": "asset",
    "INT_RECEIVABLE": "asset",
    "DEP_FTD": "liability",
    "INT_PAYABLE": "liability",
    "EQUITY": "equity",
    "INT_INCOME": "income",
    "INT_EXPENSE": "expense",
    "CREDIT_LOSS": "expense",
}

CENT = Decimal("0.01")

# Synthetic terms (see module docstring)
LOAN_PRINCIPAL = Decimal(800)
LOAN_MARGIN = Decimal("0.03")
LOAN_TERM_MONTHS = 24
DEP_PRINCIPAL = Decimal(900)
DEP_RATE = Decimal("0.03")
DEP_TERM_MONTHS = 12
REF_RATE_JAN = Decimal("0.03")
RATE_MOVE = Decimal("0.015")


@dataclass(frozen=True)
class Entry:
    entry_id: str
    date: str
    narrative: str
    lines: tuple[tuple[str, Decimal], ...]
    kind: str = ""


@dataclass
class Ledger:
    entries: list[Entry] = field(default_factory=list)
    rate_log: list[dict] = field(default_factory=list)

    def post(self, entry_id: str, date: str, narrative: str, *lines: tuple[str, str | int | Decimal],
             kind: str = "") -> Entry:
        parsed = tuple((acct, Decimal(str(amt))) for acct, amt in lines)
        for acct, _ in parsed:
            if acct not in ACCOUNTS:
                raise ValueError(f"unknown account {acct}")
        if sum(a for _, a in parsed) != 0:
            raise ValueError(f"entry {entry_id} does not balance: {sum(a for _, a in parsed)}")
        if any(e.entry_id == entry_id for e in self.entries):
            raise ValueError(f"duplicate entry id {entry_id}")
        e = Entry(entry_id, date, narrative, parsed, kind)
        self.entries.append(e)
        return e

    def balances(self, up_to: str | None = None) -> dict[str, Decimal]:
        out = {a: Decimal(0) for a in ACCOUNTS}
        for e in self.entries:
            if up_to is None or e.date <= up_to:
                for acct, amt in e.lines:
                    out[acct] += amt
        return out

    def flows(self, start: str, end: str) -> dict[str, Decimal]:
        """Sum of entry lines dated in [start, end] (inclusive): what happened during a period."""
        out = {a: Decimal(0) for a in ACCOUNTS}
        for e in self.entries:
            if start <= e.date <= end:
                for acct, amt in e.lines:
                    out[acct] += amt
        return out

    def balance_sheet(self, up_to: str | None = None) -> dict:
        b = self.balances(up_to)
        profit = -sum(b[a] for a, k in ACCOUNTS.items() if k in ("income", "expense"))  # credit-positive
        assets = {a: b[a] for a, k in ACCOUNTS.items() if k == "asset"}
        liabilities = {a: -b[a] for a, k in ACCOUNTS.items() if k == "liability"}
        equity = {"EQUITY": -b["EQUITY"], "CURRENT_PERIOD_PROFIT": profit}
        ta, tl, te = sum(assets.values()), sum(liabilities.values()), sum(equity.values())
        return {"assets": assets, "liabilities": liabilities, "equity": equity,
                "total_assets": ta, "total_liabilities": tl, "total_equity": te,
                "balances": ta == tl + te}


def month_interest(principal: Decimal, annual_rate: Decimal) -> Decimal:
    """One month's interest under the synthetic 30/360 convention, rounded half-even to 0.01 CU."""
    return (principal * annual_rate / 12).quantize(CENT, rounding=ROUND_HALF_EVEN)


def opening_ledger() -> Ledger:
    """The opening of the miniature bank: three events, each a balanced entry (synthetic)."""
    lg = Ledger()
    lg.post("J1", "2026-01-01", "Owners subscribe equity in cash", ("CASH", 100), ("EQUITY", -100),
            kind="capital_contribution")
    lg.post("J2", "2026-01-01", "Customer places a one-year fixed-term deposit", ("CASH", 900), ("DEP_FTD", -900),
            kind="deposit_placed")
    lg.post("J3", "2026-01-01", "Bank advances a loan to a customer", ("LOAN_CUST", 800), ("CASH", -800),
            kind="loan_advanced")
    return lg


def reference_rate(month: int, move: Decimal = RATE_MOVE) -> Decimal:
    """Reference rate in force for 2026 month `month` (1 = January). One move, effective 1 February."""
    return REF_RATE_JAN if month == 1 else REF_RATE_JAN + move


def two_month_ledger(move: Decimal = RATE_MOVE, loan_receipts: dict[str, Decimal] | None = None) -> Ledger:
    """January and February 2026 for the miniature bank, plus the 1 March receipt of February's loan interest.

    `move` is the single reference-rate move effective 1 February (default +1.50 points).
    `loan_receipts` optionally overrides the cash the borrower actually pays on 1 February and
    1 March (used by the acceptance challenge's partial-payment retest); default: paid in full.
    """
    lg = opening_ledger()
    jan_ref, feb_ref = reference_rate(1, move), reference_rate(2, move)
    lg.rate_log.append({"effective": "2026-01-01", "reference_rate": str(jan_ref),
                        "loan_rate": str(jan_ref + LOAN_MARGIN), "deposit_rate": str(DEP_RATE)})
    lg.rate_log.append({"effective": "2026-02-01", "reference_rate": str(feb_ref),
                        "loan_rate": str(feb_ref + LOAN_MARGIN), "deposit_rate": str(DEP_RATE),
                        "move": str(move)})
    li_jan = month_interest(LOAN_PRINCIPAL, jan_ref + LOAN_MARGIN)
    li_feb = month_interest(LOAN_PRINCIPAL, feb_ref + LOAN_MARGIN)
    di = month_interest(DEP_PRINCIPAL, DEP_RATE)
    rec = {"2026-02-01": li_jan, "2026-03-01": li_feb}
    if loan_receipts:
        rec.update({k: Decimal(str(v)) for k, v in loan_receipts.items()})

    lg.post("J4", "2026-01-31", "Accrue January loan interest", ("INT_RECEIVABLE", li_jan), ("INT_INCOME", -li_jan),
            kind="accrual_income")
    lg.post("J5", "2026-01-31", "Accrue January deposit interest", ("INT_EXPENSE", di), ("INT_PAYABLE", -di),
            kind="accrual_expense")
    lg.post("J6", "2026-01-31", "Pay January deposit interest in cash", ("INT_PAYABLE", di), ("CASH", -di),
            kind="cash_interest_paid")
    lg.post("J7", "2026-02-01", "Receive January loan interest in cash", ("CASH", rec["2026-02-01"]),
            ("INT_RECEIVABLE", -rec["2026-02-01"]), kind="cash_interest_received")
    lg.post("J8", "2026-02-28", "Accrue February loan interest (new rate)", ("INT_RECEIVABLE", li_feb),
            ("INT_INCOME", -li_feb), kind="accrual_income")
    lg.post("J9", "2026-02-28", "Accrue February deposit interest", ("INT_EXPENSE", di), ("INT_PAYABLE", -di),
            kind="accrual_expense")
    lg.post("J10", "2026-02-28", "Pay February deposit interest in cash", ("INT_PAYABLE", di), ("CASH", -di),
            kind="cash_interest_paid")
    lg.post("J11", "2026-03-01", "Receive February loan interest in cash", ("CASH", rec["2026-03-01"]),
            ("INT_RECEIVABLE", -rec["2026-03-01"]), kind="cash_interest_received")
    return lg


PERIODS = {"2026-01": ("2026-01-01", "2026-01-31"), "2026-02": ("2026-02-01", "2026-02-28")}


def measures(lg: Ledger, start: str, end: str) -> dict:
    """Cash interest received/paid and accrued interest income/expense for one period (positive numbers)."""
    cash_rec = sum((amt for e in lg.entries if start <= e.date <= end and e.kind == "cash_interest_received"
                    for a, amt in e.lines if a == "CASH"), Decimal(0))
    cash_paid = -sum((amt for e in lg.entries if start <= e.date <= end and e.kind == "cash_interest_paid"
                      for a, amt in e.lines if a == "CASH"), Decimal(0))
    f = lg.flows(start, end)
    income, expense = -f["INT_INCOME"], f["INT_EXPENSE"]
    return {"cash_interest_received": cash_rec, "cash_interest_paid": cash_paid,
            "net_cash_interest": cash_rec - cash_paid,
            "accrued_interest_income": income, "accrued_interest_expense": expense,
            "net_interest_income": income - expense}


def pv_level(principal: Fraction, coupon_rate: Fraction, months: int, discount_rate: Fraction) -> Fraction:
    """Present value of `months` monthly coupons of principal*coupon_rate/12 plus principal at the end,
    discounted at discount_rate/12 per month (monthly compounding). Summed term by term."""
    d = 1 + discount_rate / 12
    c = principal * coupon_rate / 12
    pv = sum((c / d ** t for t in range(1, months + 1)), Fraction(0))
    return pv + principal / d ** months


def economic_values(move: Decimal = RATE_MOVE) -> dict:
    """Economic value on 1 February 2026, after the rate move and after J7, under the teaching model:
    flat curves; the deposit discounted at the reference rate; the loan's projected coupons and its
    discount rate both equal the reset loan rate (constant margin). Cash is valued at face."""
    lg = two_month_ledger(move)
    b = lg.balances("2026-02-01")
    ref = Fraction(str(reference_rate(2, move)))
    loan_rate = ref + Fraction(str(LOAN_MARGIN))
    loan_pv = pv_level(Fraction(int(LOAN_PRINCIPAL)), loan_rate, LOAN_TERM_MONTHS - 1, loan_rate)
    dep_pv = pv_level(Fraction(int(DEP_PRINCIPAL)), Fraction(str(DEP_RATE)), DEP_TERM_MONTHS - 1, ref)
    cash = Fraction(str(b["CASH"]))
    ev_equity = cash + loan_pv + Fraction(str(b["INT_RECEIVABLE"])) - dep_pv - Fraction(str(-b["INT_PAYABLE"]))
    q = lambda x: Decimal(x.numerator) / Decimal(x.denominator)
    bs = lg.balance_sheet("2026-02-01")
    return {"as_of": "2026-02-01", "reference_rate": str(reference_rate(2, move)),
            "cash": b["CASH"], "loan_economic_value": q(loan_pv).quantize(CENT),
            "deposit_economic_value": q(dep_pv).quantize(CENT),
            "economic_value_of_equity": q(ev_equity).quantize(CENT),
            "book_equity": bs["total_equity"],
            "loan_book_value": b["LOAN_CUST"], "deposit_book_value": -b["DEP_FTD"]}


def deposit_pv_breakdown(move: Decimal = RATE_MOVE) -> dict:
    """The deposit's present value on 1 February split into its last payment (principal plus December's
    interest, 11 months away) and the ten earlier monthly interest payments."""
    d = 1 + Fraction(str(reference_rate(2, move))) / 12
    c = Fraction(str(month_interest(DEP_PRINCIPAL, DEP_RATE)))
    last = (Fraction(int(DEP_PRINCIPAL)) + c) / d ** 11
    earlier = sum((c / d ** t for t in range(1, 11)), Fraction(0))
    q = lambda x: (Decimal(x.numerator) / Decimal(x.denominator)).quantize(CENT)
    return {"last_payment": DEP_PRINCIPAL + month_interest(DEP_PRINCIPAL, DEP_RATE), "pv_last_payment": q(last),
            "pv_ten_earlier_payments": q(earlier), "pv_total": q(last + earlier)}


def nii_horizon(move: Decimal = RATE_MOVE, months: int = 11) -> Decimal:
    """Projected net interest income for February-December 2026 (11 months) if rates stay where they are
    after the move and balances are unchanged (constant balance sheet, a teaching assumption)."""
    feb_ref = reference_rate(2, move)
    return months * (month_interest(LOAN_PRINCIPAL, feb_ref + LOAN_MARGIN) - month_interest(DEP_PRINCIPAL, DEP_RATE))


def cashflow_ladder() -> list[dict]:
    """Contractual cash flows by 2026/2027 month from 1 February 2026 (base rates projected flat; loan
    interest paid the first day of the following month is placed in the month it is received)."""
    rows = []
    li = month_interest(LOAN_PRINCIPAL, reference_rate(2) + LOAN_MARGIN)
    di = month_interest(DEP_PRINCIPAL, DEP_RATE)
    for m in range(2, 25):                          # Feb 2026 ... Dec 2027
        y, mm = 2026 + (m - 1) // 12, (m - 1) % 12 + 1
        inflow = li if m >= 3 else Decimal(0)
        outflow = (di if m <= 12 else Decimal(0)) + (DEP_PRINCIPAL if m == 12 else Decimal(0))
        rows.append({"month": f"{y}-{mm:02d}", "inflow": inflow, "outflow": outflow})
    # the final loan interest and principal fall on 1 January 2028
    rows.append({"month": "2028-01", "inflow": li + LOAN_PRINCIPAL, "outflow": Decimal(0)})
    return rows


def liquidity_position(start_cash: Decimal | None = None) -> list[dict]:
    """Cumulative cash by month from 1 February 2026 if nothing is refinanced: opening cash plus the
    cumulative contractual inflows less outflows of cashflow_ladder()."""
    if start_cash is None:
        start_cash = two_month_ledger().balances("2026-02-01")["CASH"]
    out, running = [], start_cash
    for r in cashflow_ladder():
        running += r["inflow"] - r["outflow"]
        out.append({"month": r["month"], "cumulative_cash": running})
    return out


def loss_scenario(loss: Decimal, as_of: str = "2026-02-28") -> dict:
    """Write down the loan by `loss` CU on `as_of` (a synthetic credit loss, no provisioning model)."""
    lg = two_month_ledger()
    before = lg.balance_sheet(as_of)["total_equity"]
    lg.post("L1", as_of, "Synthetic credit loss: write down loan", ("CREDIT_LOSS", loss), ("LOAN_CUST", -loss),
            kind="loss")
    bs = lg.balance_sheet(as_of)
    return {"equity_before": before, "equity_after": bs["total_equity"], "total_assets_after": bs["total_assets"],
            "deposit": bs["liabilities"]["DEP_FTD"], "balances": bs["balances"]}


def _jsonable(x):
    if isinstance(x, Decimal):
        return str(x)
    if isinstance(x, dict):
        return {k: _jsonable(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_jsonable(v) for v in x]
    return x


def report(move: Decimal = RATE_MOVE) -> dict:
    lg = two_month_ledger(move)
    return {
        "journal": [{"id": e.entry_id, "date": e.date, "narrative": e.narrative, "kind": e.kind,
                     "lines": [[a, str(v)] for a, v in e.lines]} for e in lg.entries],
        "rate_log": lg.rate_log,
        "opening_balance_sheet": _jsonable(opening_ledger().balance_sheet()),
        "balance_sheet_2026-01-31": _jsonable(lg.balance_sheet("2026-01-31")),
        "balance_sheet_2026-02-01": _jsonable(lg.balance_sheet("2026-02-01")),
        "balance_sheet_2026-02-28": _jsonable(lg.balance_sheet("2026-02-28")),
        "measures": {p: _jsonable(measures(lg, *se)) for p, se in PERIODS.items()},
        "economic_values": {"no_move": _jsonable(economic_values(Decimal(0))), "move": _jsonable(economic_values(move))},
        "nii_feb_dec": {"no_move": str(nii_horizon(Decimal(0))), "move": str(nii_horizon(move))},
    }


def main() -> None:
    print(json.dumps(report(), indent=2))


if __name__ == "__main__":
    main()
