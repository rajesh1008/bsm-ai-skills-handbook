#!/usr/bin/env python3
"""Independent oracle for the Chapter 2 lab. Computes every figure the chapter quotes from the event
list in words, with integers and Fractions, without importing ledger.py, institutions.py, sketch.py or
challenge.py. Different methods from the lab where possible: the deposit's present value uses the
closed-form annuity formula rather than a term-by-term sum; balances come from running totals of a
plain event list rather than journal lines.

Events (synthetic): owners put in 100 CU; a customer deposits 900 CU for 12 months at 3% fixed,
interest paid monthly in cash at each month end; the bank lends 800 CU for 24 months at the
reference rate + 3 points, reset monthly, interest paid on the 1st of the next month. Reference
rate 3% in January, moved by +1.5 points from 1 February. Months are 1/12 of a year (30/360).
"""
import json
from fractions import Fraction as F

P = F(100)          # percentage point divisor
loan, dep, eq = 800, 900, 100
ref_jan, move, margin, dep_rate = F(3), F(3, 2), F(3), F(3)


def interest(principal, rate_pct):
    return principal * rate_pct / P / 12


def money(x):
    return f"{float(x):.2f}"


li_jan = interest(loan, ref_jan + margin)                 # 4
li_feb = interest(loan, ref_jan + move + margin)          # 5
di = interest(dep, dep_rate)                              # 9/4

# opening (unchanged keys kept for the Session 2 tests)
events = [{"cash": +100, "equity": +100}, {"cash": +900, "deposit": +900}, {"cash": -800, "loan": +800}]
tot = {k: sum(e.get(k, 0) for e in events) for k in ("cash", "loan", "deposit", "equity")}
out = {"cash": tot["cash"], "loan": tot["loan"], "deposit": tot["deposit"], "equity": tot["equity"],
       "total_assets": tot["cash"] + tot["loan"], "total_liabilities_and_equity": tot["deposit"] + tot["equity"]}

# January and February, by running totals
cash_31jan = 200 - di
recv_31jan = li_jan
cash_1feb = cash_31jan + li_jan
cash_28feb = cash_1feb - di
recv_28feb = li_feb
profit_jan = li_jan - di
profit_feb = li_feb - di
equity_31jan = eq + profit_jan
equity_28feb = equity_31jan + profit_feb
out["flows"] = {
    "jan": {"loan_interest": money(li_jan), "deposit_interest": money(di), "nii": money(profit_jan),
            "cash_received": money(0), "cash_paid": money(di)},
    "feb": {"loan_interest": money(li_feb), "deposit_interest": money(di), "nii": money(profit_feb),
            "cash_received": money(li_jan), "cash_paid": money(di)},
    "feb_falling_rate": {"loan_interest": money(interest(loan, ref_jan - move + margin)),
                         "nii": money(interest(loan, ref_jan - move + margin) - di)},
}
out["balances"] = {
    "2026-01-31": {"cash": money(cash_31jan), "receivable": money(recv_31jan), "equity": money(equity_31jan),
                   "total_assets": money(cash_31jan + loan + recv_31jan)},
    "2026-02-01": {"cash": money(cash_1feb), "receivable": money(0), "total_assets": money(cash_1feb + loan)},
    "2026-02-28": {"cash": money(cash_28feb), "receivable": money(recv_28feb), "equity": money(equity_28feb),
                   "total_assets": money(cash_28feb + loan + recv_28feb), "ytd_income": money(li_jan + li_feb),
                   "ytd_expense": money(2 * di)},
}


def annuity_pv(principal, coupon_pct, n, disc_pct):
    i = disc_pct / P / 12
    c = principal * coupon_pct / P / 12
    v = 1 / (1 + i) ** n
    return c * (1 - v) / i + principal * v


ev = {}
for name, r in (("no_move", ref_jan), ("move", ref_jan + move), ("fall", ref_jan - move)):
    dep_pv = annuity_pv(dep, dep_rate, 11, r)
    loan_pv = annuity_pv(loan, r + margin, 23, r + margin)
    ev[name] = {"deposit_pv": money(dep_pv), "loan_pv": money(loan_pv), "eve": money(cash_1feb + loan_pv - dep_pv)}
out["economic_value_1feb"] = ev
out["deposit_last_payment_pv"] = {name: money((dep + di) / (1 + r / P / 12) ** 11)
                                  for name, r in (("no_move", ref_jan), ("move", ref_jan + move))}
out["nii_feb_dec"] = {"no_move": money(11 * (li_jan - di)), "move": money(11 * (li_feb - di))}

# liquidity: cumulative cash at 31 December 2026 with no refinancing
out["cash_31dec_no_refinancing"] = money(cash_1feb + 10 * li_feb - 11 * di - dep)
out["loss_100_equity_28feb"] = money(equity_28feb - 100)

# section 2.6 settings
xbg_jan = F(dep * 3 * 31, 100 * 365)
xbg_feb = F(dep * 3 * 28, 100 * 365)
xbg_q1 = F(dep * 3 * 90, 100 * 365)
dcb_jan = F(dep) * 2 / P / 12
dcb_feb = (F(dep) + F(round(dcb_jan * 100), 100)) * F(7, 2) / P / 12
out["settings"] = {"XBG": {"jan_deposit_interest": money(xbg_jan), "feb_deposit_interest": money(xbg_feb),
                           "q1_payment": money(xbg_q1)},
                   "DCB": {"jan_credited": money(dcb_jan), "feb_credited": money(dcb_feb),
                           "jan_nii": money(interest(loan, 6) - dcb_jan),
                           "deposit_28feb": money(dep + F(round(dcb_jan * 100), 100) + F(round(dcb_feb * 100), 100))}}

# acceptance challenge
out["challenge"] = {"feb_interest": money(li_feb), "ytd_income_28feb": money(li_jan + li_feb),
                    "receivable_28feb_full_payment": money(li_jan + li_feb - li_jan),
                    "receivable_28feb_partial_payment": money(li_jan + li_feb - 2), "overdue_partial": money(li_jan - 2)}

if __name__ == "__main__":
    print(json.dumps(out))
