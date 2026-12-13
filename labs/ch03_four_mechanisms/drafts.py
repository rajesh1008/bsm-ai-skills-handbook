#!/usr/bin/env python3
"""Chapter 3 lab: checking generated language against computed facts.

IMPORTANT: the four drafts below were written by hand for teaching. They are NOT outputs of any
language model and no claim about any model's behaviour is made from them. They imitate the kinds of
sentence a fluent drafting mechanism can produce so that the checking method can be demonstrated.

check_draft() splits a draft into sentences, finds every number in each sentence, maps the sentence's
measure words and period words to a key in the fact table (facts.py) and classifies each number:
  SUPPORTED     the number equals the fact for the recognised measure and period
  CONTRADICTED  a measure and period were recognised and the number differs from the fact
  UNVERIFIABLE  no measure/period could be recognised for the number
Two attribution rules are implemented, because the checker is itself a mechanism that can be wrong:
  priority  the first measure in a fixed priority list found anywhere in the clause (naive)
  position  the measure named first in the clause, i.e. the clause's subject (default)
A sentence with no number is listed as NO_NUMERIC_CLAIM: the checker cannot judge it and a person must.

Usage: python3 drafts.py
"""
from __future__ import annotations

import json
import re
from decimal import Decimal

from facts import facts

DRAFTS = {
    "G1_grounded": "Interest income for February 2026 was 5.00 CU. Year-to-date interest income at 28 February was 9.00 CU. "
                   "Interest receivable at 28 February was 7.00 CU, of which 2.00 CU is overdue January interest.",
    "G2_stock_for_flow": "Interest income for February 2026 was 7.00 CU, the closing balance of interest receivable at 28 February.",
    "G3_fluent_mixed": "February interest income rose to 9.00 CU from 4.00 CU in January, reflecting the 1.50 point rate rise "
                       "from 1 February. Net interest income for February was 2.75 CU.",
    "G4_no_numbers": "Net interest income improved materially in February and the borrower remains in good standing.",
}

# (pattern, fact-key prefix); the first matching pattern wins, so more specific measures come first
MEASURES = [
    (r"year-to-date interest income", "ytd_interest_income"),
    (r"net interest income", "net_interest_income"),
    (r"interest receivable", "interest_receivable"),
    (r"overdue", "overdue_interest"),
    (r"rate rise|rate move", "rate_move_points"),
    (r"interest income", "interest_income"),
]
PERIODS = {"interest_income": {"february": "2026-02", "january": "2026-01"},
           "net_interest_income": {"february": "2026-02"},
           "ytd_interest_income": {"28 february": "2026-02-28", "31 january": "2026-01-31"},
           "interest_receivable": {"28 february": "2026-02-28"},
           "overdue_interest": {"28 february": "2026-02-28", "january": "2026-02-28"},
           "rate_move_points": {"1 february": "2026-02-01"}}
_NUM = re.compile(r"(?<![\d.])(\d+\.\d{2})(?![\d])")


def _clauses(sentence: str) -> list[str]:
    """Split a sentence so each number is read with the words nearest to it."""
    return [c for c in re.split(r",\s*of which|\bfrom (?=\d)|,\s*reflecting", sentence) if c.strip()]


def _measure(clause: str, rule: str) -> str | None:
    low = clause.lower()
    if rule == "priority":   # naive: the first pattern in MEASURES that appears anywhere in the clause
        return next((key for pat, key in MEASURES if re.search(pat, low)), None)
    hits = [(m.start(), -len(m.group(0)), key) for pat, key in MEASURES for m in re.finditer(pat, low)]
    return min(hits)[2] if hits else None   # "position": the measure named first (the clause's subject)


def check_draft(text: str, case: str = "partial_payment", rule: str = "position") -> dict:
    f = facts(case)
    results = []
    for sentence in [s.strip() for s in re.split(r"(?<=\.)\s+(?=[A-Z])", text) if s.strip()]:
        nums_in_sentence = _NUM.findall(sentence)
        if not nums_in_sentence:
            results.append({"sentence": sentence, "value": None, "status": "NO_NUMERIC_CLAIM"})
            continue
        context_measure = None
        for clause in _clauses(sentence):
            low = clause.lower()
            measure = _measure(clause, rule) or context_measure
            if measure and measure != "rate_move_points":
                context_measure = measure
            for value in _NUM.findall(clause):
                key = None
                if measure:
                    period = next((p for word, p in PERIODS[measure].items() if word in low), None)
                    if period is None:
                        period = next((p for word, p in PERIODS[measure].items() if word in sentence.lower()), None)
                    key = f"{measure}:{period}" if period else None
                if key is None or key not in f:
                    status = "UNVERIFIABLE"
                else:
                    status = "SUPPORTED" if Decimal(value) == f[key] else "CONTRADICTED"
                results.append({"sentence": sentence, "value": value, "fact_key": key,
                                "fact": str(f[key]) if key in f else None, "status": status})
    counts = {s: sum(r["status"] == s for r in results)
              for s in ("SUPPORTED", "CONTRADICTED", "UNVERIFIABLE", "NO_NUMERIC_CLAIM")}
    return {"claims": results, "counts": counts,
            "verdict": "USABLE_AFTER_REVIEW" if counts["CONTRADICTED"] == 0 and counts["UNVERIFIABLE"] == 0
            and counts["NO_NUMERIC_CLAIM"] == 0 else "REJECT_OR_ESCALATE"}


def report() -> dict:
    return {rule: {name: check_draft(text, rule=rule) for name, text in DRAFTS.items()} for rule in ("priority", "position")}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
