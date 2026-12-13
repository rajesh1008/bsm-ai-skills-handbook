#!/usr/bin/env python3
"""Chapter 2 acceptance challenge (section 2.8): correct a claim that a period's interest is the same
as its closing balance.

assess_claim() takes a claim of the form "interest income for PERIOD is X, being the closing balance
of ACCOUNT" and computes, from the ledger, (a) the period's interest as the sum of accrual entries
dated in the period, (b) the same figure as the difference between the year-to-date income balance at
the period end and at the day before it starts, and (c) the roll-forward of the account the claim
used. Verdicts:
  CLAIM_CORRECT_METHOD_VALID          (not reachable with a closing-balance basis while the income
                                      account is year to date and never closed)
  NUMBER_CORRECT_METHOD_INVALID       claimed figure equals the period's interest by coincidence
  NUMBER_WRONG                        claimed figure differs from the period's interest

Usage: python3 challenge.py   (regenerates acceptance/ files: packets, assessor key, near-miss)
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ledger as L  # noqa: E402

STOCK_ACCOUNTS = {a for a, k in L.ACCOUNTS.items() if k in ("asset", "liability", "equity")}


def day_before(d: str) -> str:
    return (date.fromisoformat(d) - timedelta(days=1)).isoformat()


def period_interest(lg: L.Ledger, start: str, end: str) -> dict:
    by_entries = -sum((amt for e in lg.entries if start <= e.date <= end and e.kind == "accrual_income"
                       for a, amt in e.lines if a == "INT_INCOME"), Decimal(0))
    ytd_end = -lg.balances(end)["INT_INCOME"]
    ytd_before = -lg.balances(day_before(start))["INT_INCOME"]
    return {"sum_of_accruals": by_entries, "ytd_at_end": ytd_end, "ytd_before_start": ytd_before,
            "ytd_difference": ytd_end - ytd_before, "methods_agree": by_entries == ytd_end - ytd_before}


def rollforward(lg: L.Ledger, account: str, start: str, end: str) -> dict:
    sign = -1 if L.ACCOUNTS[account] in ("liability", "equity", "income") else 1
    opening = sign * lg.balances(day_before(start))[account]
    moves = []
    for e in lg.entries:
        if start <= e.date <= end:
            for a, amt in e.lines:
                if a == account:
                    moves.append({"entry": e.entry_id, "date": e.date, "kind": e.kind, "amount": sign * amt})
    closing = sign * lg.balances(end)[account]
    assert opening + sum(m["amount"] for m in moves) == closing
    return {"account": account, "opening": opening, "movements": moves, "closing": closing}


def assess_claim(lg: L.Ledger, start: str, end: str, claimed: Decimal, basis_account: str) -> dict:
    pi = period_interest(lg, start, end)
    rf = rollforward(lg, basis_account, start, end)
    true = pi["sum_of_accruals"]
    number_ok = Decimal(str(claimed)) == true
    # A closing balance is a stock at a date; the period's interest is a flow over the period. The basis is
    # valid only for an income account that starts the period at zero (closed at the previous period end).
    method_valid = basis_account == "INT_INCOME" and rf["opening"] == 0
    verdict = ("CLAIM_CORRECT_METHOD_VALID" if number_ok and method_valid else
               "NUMBER_CORRECT_METHOD_INVALID" if number_ok else "NUMBER_WRONG")
    overdue = Decimal(0)
    if basis_account == "INT_RECEIVABLE":
        received = -sum(m["amount"] for m in rf["movements"] if m["kind"] == "cash_interest_received")
        overdue = rf["opening"] - received if rf["opening"] > received else Decimal(0)
    return {"period": f"{start}..{end}", "claimed": Decimal(str(claimed)), "basis_account": basis_account,
            "basis_is_stock": basis_account in STOCK_ACCOUNTS or basis_account == "INT_INCOME",
            "period_interest": pi, "basis_rollforward": rf, "verdict": verdict,
            "correction": f"Interest income for {start}..{end} is {true}",
            "overdue_interest_at_end": overdue,
            "escalation": ("Overdue loan interest: escalate to the loan's owner (Lending operations) and credit risk"
                           if overdue else None)}


CASES = {
    # learner packet: the year-to-date income balance quoted as the month's interest
    "ytd_balance": {"receipts": None, "claimed": "9.00", "basis": "INT_INCOME",
                    "draft": "Interest income for February 2026 was 9.00 CU, the closing balance of the interest income account at 28 February."},
    # worked control: right number, wrong reason
    "receivable_coincidence": {"receipts": None, "claimed": "5.00", "basis": "INT_RECEIVABLE",
                               "draft": "Interest income for February 2026 was 5.00 CU, the closing balance of interest receivable at 28 February."},
    # changed version for reassessment: the borrower paid only 2.00 of January's 4.00 on 1 February
    "partial_payment": {"receipts": {"2026-02-01": "2.00"}, "claimed": "7.00", "basis": "INT_RECEIVABLE",
                        "draft": "Interest income for February 2026 was 7.00 CU, the closing balance of interest receivable at 28 February."},
}


def run_case(name: str) -> dict:
    c = CASES[name]
    lg = L.two_month_ledger(loan_receipts=c["receipts"])
    out = assess_claim(lg, "2026-02-01", "2026-02-28", Decimal(c["claimed"]), c["basis"])
    out["case"] = name
    out["draft"] = c["draft"]
    out["loan_closing_balance"] = lg.balances("2026-02-28")["LOAN_CUST"]
    return out


def ledger_extract(name: str) -> str:
    c = CASES[name]
    lg = L.two_month_ledger(loan_receipts=c["receipts"])
    rows = [f"{e.entry_id:<4} {e.date}  {e.narrative:<44} " + ", ".join(f"{a} {v}" for a, v in e.lines)
            for e in lg.entries if e.date <= "2026-02-28"]
    tb = lg.balances("2026-02-28")
    return "\n".join(rows) + "\n\nBalances at 28 February 2026 (debit +, credit -):\n" + \
        "\n".join(f"  {a:<16}{v}" for a, v in tb.items() if v != 0)


def main() -> None:
    acc = HERE / "acceptance"
    acc.mkdir(exist_ok=True)
    packet_tpl = ("# Chapter 2 acceptance challenge - learner packet ({case})\n\n"
                  "Synthetic. Domestic Bank miniature ledger, CU whole units. Income and expense accounts are year to date "
                  "from 1 January 2026 and are not closed at month end.\n\n"
                  "A colleague's draft month-end commentary contains this sentence:\n\n> {draft}\n\n"
                  "Tasks: (1) say whether the sentence is right, and why, using a calculation; (2) give the correct figure "
                  "by two different methods; (3) state the rule you used and where it would stop applying; (4) name anything "
                  "else in the extract that someone should act on, and who.\n\n```text\n{extract}\n```\n")
    (acc / "learner_packet_ytd_balance.md").write_text(
        packet_tpl.format(case="ytd_balance", draft=CASES["ytd_balance"]["draft"], extract=ledger_extract("ytd_balance")),
        encoding="utf-8")
    (acc / "retest_partial_payment.md").write_text(
        packet_tpl.format(case="partial_payment (changed version for reassessment)", draft=CASES["partial_payment"]["draft"],
                          extract=ledger_extract("partial_payment")), encoding="utf-8")
    key = {name: L._jsonable(run_case(name)) for name in CASES}
    for name in key:
        key[name]["period_interest"] = L._jsonable(key[name]["period_interest"])
        key[name]["basis_rollforward"]["movements"] = [L._jsonable(m) for m in key[name]["basis_rollforward"]["movements"]]
    key["_invariant"] = ("period interest = sum of accrual entries dated in the period = YTD income at period end - "
                         "YTD income the day before the period starts; any stock account: closing = opening + movements")
    key["_rival_explanation"] = ("'The receivable equals the month's interest because interest is paid monthly' - true only "
                                 "while each payment equals the previous month's accrual and arrives in the next period")
    key["_fact_that_would_change_conclusion"] = ("If the local rule closed the income account to retained profit at each "
                                                 "month end, the income account's closing balance would equal the month's "
                                                 "interest and the ytd_balance claim would be correct by rule, not coincidence")
    (acc / "assessor_key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    near = ("# Marked near-miss (ytd_balance packet)\n\n"
            "Learner answer: \"The sentence is wrong. February's interest was 5.00, which is the closing balance of interest "
            "receivable.\"\n\n"
            "Marking: figure correct (5.00); reasoning fails. The learner replaced one closing balance with another. "
            "The receivable's closing balance equals February's interest only because January's 4.00 was received in full "
            "on 1 February (opening 4.00 + accrued 5.00 - received 4.00 = 5.00). On the partial-payment retest the same "
            "reasoning gives 7.00 against a correct 5.00. Award: not yet competent on this item; remediation: "
            "roll-forward drill (opening + flows = closing) on two accounts, then the retest.\n")
    (acc / "near_miss.md").write_text(near, encoding="utf-8")
    print(json.dumps({n: {"verdict": key[n]["verdict"], "true": key[n]["period_interest"]["sum_of_accruals"],
                          "claimed": key[n]["claimed"], "overdue": key[n]["overdue_interest_at_end"]} for n in CASES}, indent=2))


if __name__ == "__main__":
    main()
