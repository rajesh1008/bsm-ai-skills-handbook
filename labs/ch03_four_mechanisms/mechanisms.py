#!/usr/bin/env python3
"""Chapter 3 lab skeleton: three deterministic mechanisms for one question from Chapter 2.

Question: "What was the Domestic Bank's interest income for February 2026?" (synthetic ledger of
labs/ch02_miniature_ledger). Three mechanisms that need no language model:

- calculate(): exact arithmetic on two readings of a cumulative account (a calculator).
- lookup():    a dictionary of versioned definitions keyed by term and effective date (search in
               its simplest form). Returns an explicit NOT_FOUND rather than a near match.
- explain():   a fixed template filled only from computed values and looked-up definitions;
               refuses to render if any slot is missing.

A language model and a tool-using agent are discussed in the manuscript; no model is called here
and no claim about model behaviour is made from this lab.

Usage: python3 mechanisms.py
"""
from __future__ import annotations

import json
import string
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch02_miniature_ledger"))
import ledger as ch02  # noqa: E402  (the Chapter 2 ledger is the data source)

# Synthetic, versioned definitions (DOM = Domestic Bank). v2 is a hypothetical future change used to
# show that a lookup must be dated: from 1 July 2026 the income account would be closed monthly.
DEFINITIONS = {
    ("interest income account", "DOM"): [
        {"version": "v1", "effective_from": "2026-01-01", "owner": "Finance interest accounting",
         "text": "Cumulative from 1 January; closed to retained profit at the year end only.",
         "closing_rule": "yearly"},
        {"version": "v2", "effective_from": "2026-07-01", "owner": "Finance interest accounting",
         "text": "Closed to retained profit at each month end; each month starts at zero.",
         "closing_rule": "monthly"},
    ],
    ("period interest", "DOM"): [
        {"version": "v1", "effective_from": "2026-01-01", "owner": "Treasury",
         "text": "Sum of interest accrual entries dated in the period (a flow over the period).",
         "closing_rule": None},
    ],
}

TEMPLATE = string.Template(
    "Interest income for $period was $amount CU. Under definition $version of the interest income account "
    "($rule), it is the year-to-date balance of $ytd_end at $end less the balance of $ytd_before at $before. "
    "Source: $source.")


def calculate(ytd_end: str, ytd_before: str) -> Decimal:
    """Period flow = cumulative reading at period end - cumulative reading the day before it starts."""
    return Decimal(ytd_end) - Decimal(ytd_before)


def lookup(term: str, entity: str, as_of: str) -> dict:
    versions = DEFINITIONS.get((term.strip().lower(), entity))
    if not versions:
        return {"status": "NOT_FOUND", "term": term, "entity": entity}
    live = [v for v in versions if v["effective_from"] <= as_of]
    if not live:
        return {"status": "NOT_EFFECTIVE", "term": term, "entity": entity, "as_of": as_of}
    return {"status": "FOUND", **max(live, key=lambda v: v["effective_from"])}


def explain(**slots: str) -> str:
    missing = [k for k in ("period", "amount", "version", "rule", "ytd_end", "end", "ytd_before", "before", "source")
               if not slots.get(k)]
    if missing:
        raise ValueError(f"template slots missing: {missing}")
    return TEMPLATE.substitute(slots)


def answer_february() -> dict:
    lg = ch02.two_month_ledger()
    ytd_end, ytd_before = -lg.balances("2026-02-28")["INT_INCOME"], -lg.balances("2026-01-31")["INT_INCOME"]
    d = lookup("interest income account", "DOM", "2026-02-28")
    amount = calculate(str(ytd_end), str(ytd_before))
    text = explain(period="February 2026", amount=f"{amount:.2f}", version=d["version"],
                   rule=f"closed {d['closing_rule']}", ytd_end=str(ytd_end), end="28 February 2026",
                   ytd_before=str(ytd_before),
                   before="31 January 2026", source="labs/ch02_miniature_ledger two_month_ledger()")
    return {"amount": str(amount), "definition": d, "explanation": text}


if __name__ == "__main__":
    print(json.dumps(answer_february(), indent=2))
