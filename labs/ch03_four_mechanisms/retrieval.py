#!/usr/bin/env python3
"""Chapter 3 lab: retrieval as a sequence of decisions.

A tiny synthetic library (eight documents) and a transparent ranking rule: the score of a document is
the number of distinct content words it shares with the query (title and text, lower-cased, stop words
removed); ties break on document id. The same query is run twice: once with no filters, and once with
the three filters a controlled process needs (entity, effective date, approval status). All documents are
invented for teaching; D5 is deliberately an unapproved draft carrying a wrong figure.

Usage: python3 retrieval.py
"""
from __future__ import annotations

import json
import re

LIBRARY = [
    {"id": "D1", "entity": "DOM", "status": "approved", "effective_from": "2026-01-01", "effective_to": "2026-06-30",
     "title": "Interest income account definition v1",
     "text": "The interest income account is cumulative from 1 January and is closed to retained profit at the year end only."},
    {"id": "D2", "entity": "DOM", "status": "approved", "effective_from": "2026-07-01", "effective_to": None,
     "title": "Interest income account definition v2",
     "text": "From July the interest income account is closed to retained profit at each month end, so the closing balance of the account equals the interest income for the month."},
    {"id": "D3", "entity": "DOM", "status": "approved", "effective_from": "2026-01-01", "effective_to": None,
     "title": "Period interest definition (Treasury)",
     "text": "Period interest is the sum of interest accrual entries dated in the period, a flow over the period."},
    {"id": "D4", "entity": "DOM", "status": "approved", "effective_from": "2026-01-01", "effective_to": None,
     "title": "Interest receivable definition",
     "text": "Interest receivable is interest accrued but not yet received in cash; its closing balance includes any overdue interest."},
    {"id": "D5", "entity": "DOM", "status": "draft", "effective_from": "2026-03-02", "effective_to": None,
     "title": "February 2026 interest commentary (unapproved draft)",
     "text": "Interest income for February 2026 was 9.00 CU, the closing balance of the interest income account, up from 4.00 CU."},
    {"id": "D6", "entity": "DOM", "status": "approved", "effective_from": "2026-01-01", "effective_to": None,
     "title": "Floating loan product terms",
     "text": "Reference rate plus 3.00 percentage points, reset monthly; interest for each month is paid on the first day of the following month."},
    {"id": "D7", "entity": "XBG", "status": "approved", "effective_from": "2026-01-01", "effective_to": None,
     "title": "Interest income account definition (Cross-Border Group)",
     "text": "The interest income account is cumulative for the quarter, accrued on an actual/365 basis, and closed at each quarter end."},
    {"id": "D8", "entity": "DOM", "status": "approved", "effective_from": "2026-01-01", "effective_to": None,
     "title": "Arrears escalation procedure",
     "text": "Any contractual interest unpaid on its due date is overdue and must be reported to the credit risk owner the same month."},
]

STOP = {"the", "of", "for", "is", "a", "an", "and", "at", "to", "in", "on", "its", "so", "was", "from", "any", "each",
        "only", "by", "be", "must", "same", "this", "that", "it", "up", "but", "not", "yet"}
_TOK = re.compile(r"[a-z0-9]+(?:\.[0-9]+)?")

QUERY = "What was interest income for February 2026, the closing balance of the interest income account?"


def tokens(s: str) -> set[str]:
    return {t for t in _TOK.findall(s.lower()) if t not in STOP}


def score(query: str, doc: dict) -> int:
    return len(tokens(query) & tokens(doc["title"] + " " + doc["text"]))


def retrieve(query: str, k: int = 3, entity: str | None = None, as_of: str | None = None,
             approved_only: bool = False) -> list[dict]:
    pool = []
    for d in LIBRARY:
        if entity and d["entity"] != entity:
            continue
        if as_of and not (d["effective_from"] <= as_of and (d["effective_to"] is None or as_of <= d["effective_to"])):
            continue
        if approved_only and d["status"] != "approved":
            continue
        pool.append(d)
    ranked = sorted(pool, key=lambda d: (-score(query, d), d["id"]))
    return [{"id": d["id"], "score": score(query, d), "title": d["title"], "status": d["status"],
             "entity": d["entity"]} for d in ranked[:k]]


def report() -> dict:
    unfiltered = retrieve(QUERY, k=8)
    filtered = retrieve(QUERY, k=3, entity="DOM", as_of="2026-02-28", approved_only=True)
    date_only = retrieve(QUERY, k=3, entity="DOM", as_of="2026-02-28")
    return {"query": QUERY, "query_terms": sorted(tokens(QUERY)), "unfiltered": unfiltered,
            "filtered_dom_2026_02_28_approved": filtered, "filtered_dom_2026_02_28_any_status": date_only,
            "library_size": len(LIBRARY)}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
