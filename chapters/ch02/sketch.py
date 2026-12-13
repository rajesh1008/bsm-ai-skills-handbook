#!/usr/bin/env python3
"""Chapter 2 work product: the balance-sheet sketch (section 2.7).

A sketch joins two photographs (opening and closing balance sheets, each a stock at a date) with
the film between them (the period's flows), and states unit, sign convention, perspective and the
three interest measures. validate_sketch() returns a list of problem codes; an empty list passes.

  S1 required field missing          S5 a stock is labelled with a period, or a flow with a date
  S2 perspective or unit not stated  S6 change in equity less owners' contributions is not the period profit
  S3 balance-sheet identity fails    S7 measures disagree with the flows (accrued income or cash)
  S4 an account's roll-forward does not tie (opening + flows != closing)

Usage: python3 sketch.py   (writes sketch/ files for February 2026, bank and depositor perspectives)
"""
from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ledger as L  # noqa: E402

REQUIRED = ("sketch_id", "institution", "perspective", "unit", "sign_convention", "period", "opening", "closing",
            "accounts", "measures", "limitations")
SIDE = {"asset": "asset", "liability": "liability", "equity": "equity"}


def _s(x: Decimal) -> str:
    return str(x + Decimal(0))          # normalise -0.00 to 0.00


def _d(x) -> Decimal:
    return Decimal(str(x))


def bank_sketch(lg: L.Ledger, start: str, end: str, opening_as_of: str, sketch_id: str) -> dict:
    ob, cb = lg.balances(opening_as_of), lg.balances(end)
    fl = lg.flows(start, end)
    accounts = []
    for a, kind in L.ACCOUNTS.items():
        sign = 1 if kind in ("asset", "expense") else -1
        if kind in ("income", "expense"):
            continue
        flows = []
        for e in lg.entries:
            if start <= e.date <= end:
                for acct, amt in e.lines:
                    if acct == a:
                        flows.append({"entry": e.entry_id, "date": e.date, "kind": e.kind or "other",
                                      "amount": _s(sign * amt), "period": f"{start}..{end}"})
        accounts.append({"account": a, "side": kind, "opening": {"as_of": opening_as_of, "amount": _s(sign * ob[a])},
                         "flows": flows, "closing": {"as_of": end, "amount": _s(sign * cb[a])}})
    # retained profit is shown as an equity line fed by the period's income and expense
    op = -sum(ob[a] for a, k in L.ACCOUNTS.items() if k in ("income", "expense"))
    cp = -sum(cb[a] for a, k in L.ACCOUNTS.items() if k in ("income", "expense"))
    accounts.append({"account": "RETAINED_PROFIT_YTD", "side": "equity",
                     "opening": {"as_of": opening_as_of, "amount": str(op)},
                     "flows": [{"entry": "P&L", "date": end, "kind": "period_profit", "amount": str(cp - op),
                                "period": f"{start}..{end}"}],
                     "closing": {"as_of": end, "amount": str(cp)}})
    bso, bsc = lg.balance_sheet(opening_as_of), lg.balance_sheet(end)
    m = L.measures(lg, start, end)
    return {
        "sketch_id": sketch_id, "institution": "Domestic Bank (DOM), synthetic", "perspective": "bank",
        "unit": "CU, whole units (not thousands)",
        "sign_convention": "amounts shown positive on their natural side; flows signed as increases (+) or decreases (-) of that side",
        "period": {"start": start, "end": end},
        "opening": {"as_of": opening_as_of, "total_assets": str(bso["total_assets"]),
                    "total_liabilities_and_equity": str(bso["total_liabilities"] + bso["total_equity"])},
        "closing": {"as_of": end, "total_assets": str(bsc["total_assets"]),
                    "total_liabilities_and_equity": str(bsc["total_liabilities"] + bsc["total_equity"])},
        "accounts": accounts,
        "measures": {k: str(v) for k, v in m.items()} | {"period": f"{start}..{end}"},
        "limitations": [
            "Synthetic two-product bank; no fees, credit losses, tax or dividends in the period.",
            "Economic value is not shown here: it needs a discounting model (section 2.4), not ledger balances.",
            "Income and expense accounts are year to date; a period's interest is a flow over the period, not a closing balance."],
    }


def depositor_sketch(lg: L.Ledger, start: str, end: str, opening_as_of: str) -> dict:
    """The same relationship seen by the depositor: the deposit is their asset, the interest their income.
    Partial: only items arising from the deposit are shown."""
    dep_o, dep_c = -lg.balances(opening_as_of)["DEP_FTD"], -lg.balances(end)["DEP_FTD"]
    pay_o, pay_c = -lg.balances(opening_as_of)["INT_PAYABLE"], -lg.balances(end)["INT_PAYABLE"]
    fl = lg.flows(start, end)
    accrued = fl["INT_EXPENSE"]
    paid = L.measures(lg, start, end)["cash_interest_paid"]
    return {
        "sketch_id": "DOM-2026-02-depositor", "institution": "Domestic Bank (DOM) customer, synthetic",
        "perspective": "depositor", "partial": True,
        "partial_reason": "Only the depositor's claim on the bank and the interest it earns are shown.",
        "unit": "CU, whole units (not thousands)",
        "sign_convention": "amounts shown positive on the depositor's own side",
        "period": {"start": start, "end": end},
        "opening": {"as_of": opening_as_of}, "closing": {"as_of": end},
        "accounts": [
            {"account": "DEPOSIT_CLAIM_ON_BANK", "side": "asset", "opening": {"as_of": opening_as_of, "amount": str(dep_o)},
             "flows": [], "closing": {"as_of": end, "amount": str(dep_c)}},
            {"account": "INTEREST_DUE_FROM_BANK", "side": "asset", "opening": {"as_of": opening_as_of, "amount": _s(pay_o)},
             "flows": [{"entry": "accrual", "date": end, "kind": "accrual_income", "amount": str(accrued), "period": f"{start}..{end}"},
                       {"entry": "receipt", "date": end, "kind": "cash_interest_received", "amount": str(-paid), "period": f"{start}..{end}"}],
             "closing": {"as_of": end, "amount": _s(pay_c)}}],
        "measures": {"cash_interest_received": str(paid), "accrued_interest_income": str(accrued),
                     "period": f"{start}..{end}"},
        "limitations": ["Partial sketch of one relationship; the depositor's other assets and liabilities are unknown."],
    }


def validate_sketch(s: dict) -> list[str]:
    probs: list[str] = []
    for k in REQUIRED:
        if k not in s:
            probs.append(f"S1:{k}")
    if probs:
        return probs
    if s["perspective"] not in ("bank", "depositor", "borrower", "owner") or not s["unit"]:
        probs.append("S2")
    period = f'{s["period"]["start"]}..{s["period"]["end"]}'
    if not s.get("partial"):
        for side in ("opening", "closing"):
            if _d(s[side]["total_assets"]) != _d(s[side]["total_liabilities_and_equity"]):
                probs.append(f"S3:{side}")
        assets = {side: sum(_d(a[side]["amount"]) for a in s["accounts"] if a["side"] == "asset") for side in ("opening", "closing")}
        for side in ("opening", "closing"):
            if assets[side] != _d(s[side]["total_assets"]):
                probs.append(f"S3:{side}-assets")
    for a in s["accounts"]:
        for side in ("opening", "closing"):
            if "as_of" not in a[side] or "period" in a[side]:
                probs.append(f"S5:{a['account']}:{side}")
        for f in a["flows"]:
            if f.get("period") != period:
                probs.append(f"S5:{a['account']}:flow")
        if _d(a["opening"]["amount"]) + sum(_d(f["amount"]) for f in a["flows"]) != _d(a["closing"]["amount"]):
            probs.append(f"S4:{a['account']}")
    if s["perspective"] == "bank" and not s.get("partial"):
        eq = {side: sum(_d(a[side]["amount"]) for a in s["accounts"] if a["side"] == "equity") for side in ("opening", "closing")}
        capital = sum(_d(f["amount"]) for a in s["accounts"] if a["side"] == "equity" for f in a["flows"]
                      if f["kind"] == "capital_contribution")
        if eq["closing"] - eq["opening"] - capital != _d(s["measures"]["net_interest_income"]):
            probs.append("S6")
        inc = sum(_d(f["amount"]) for a in s["accounts"] if a["account"] == "INT_RECEIVABLE" for f in a["flows"]
                  if f["kind"] == "accrual_income")
        rec = -sum(_d(f["amount"]) for a in s["accounts"] if a["account"] == "INT_RECEIVABLE" for f in a["flows"]
                   if f["kind"] == "cash_interest_received")
        if inc != _d(s["measures"]["accrued_interest_income"]) or rec != _d(s["measures"]["cash_interest_received"]):
            probs.append("S7")
    if s["measures"].get("period") != period:
        probs.append("S5:measures")
    return probs


def render(s: dict) -> str:
    lines = [f"# Balance-sheet sketch {s['sketch_id']}", "",
             f"Institution: {s['institution']}. Perspective: {s['perspective']}. Unit: {s['unit']}.",
             f"Period (flows): {s['period']['start']} to {s['period']['end']}. Opening stock as of {s['opening']['as_of']}; "
             f"closing stock as of {s['closing']['as_of']}.", "", "```text",
             f"{'account':<24}{'side':<11}{'opening':>10}  {'flows in period':<34}{'closing':>10}"]
    for a in s["accounts"]:
        fl = ", ".join(f"{f['entry']} {f['amount']}" for f in a["flows"]) or "-"
        lines.append(f"{a['account']:<24}{a['side']:<11}{a['opening']['amount']:>10}  {fl:<34}{a['closing']['amount']:>10}")
    lines += ["```", "", "Measures for the period: " + "; ".join(f"{k} {v}" for k, v in s["measures"].items() if k != "period") + ".",
              "", "Limitations:"] + [f"- {x}" for x in s["limitations"]]
    return "\n".join(lines) + "\n"


def main() -> None:
    lg = L.two_month_ledger()
    out = HERE / "sketch"
    out.mkdir(exist_ok=True)
    sketches = {"DOM-2026-02-bank": bank_sketch(lg, "2026-02-01", "2026-02-28", "2026-01-31", "DOM-2026-02-bank"),
                "DOM-2026-01-bank": bank_sketch(lg, "2026-01-01", "2026-01-31", "2025-12-31", "DOM-2026-01-bank"),
                "DOM-2026-02-depositor": depositor_sketch(lg, "2026-02-01", "2026-02-28", "2026-01-31")}
    result = {}
    for name, s in sketches.items():
        (out / f"{name}.json").write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
        (out / f"{name}.md").write_text(render(s), encoding="utf-8")
        result[name] = validate_sketch(s)
    print(json.dumps({"validation": result}, indent=2))


if __name__ == "__main__":
    main()
