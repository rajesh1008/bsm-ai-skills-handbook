#!/usr/bin/env python3
"""Examination 1 (after Chapters 1-5): explain the desk decision to a new joiner using a hand trace.

One branch's fixed-term deposit sub-ledger at the Domestic Bank, February 2027, CU thousands. The learner
traces seven dated events to a closing balance, draws the bridge from the bank's side, writes a glossary in
their own words, names the owner(s) and states one limitation. The examiner then changes ONE of:
  V-DATE   the date of event E7 (1 March -> 28 February)
  V-SIGN   the direction of the product migration E5 (out of the line -> into it)
  V-PARTY  the party: redo the trace for customer C1 (holder of D1) from the customer's own balance sheet
Writes assessor_key.json (separate from learner_packet.md) and marks synthetic submissions.
Usage: python3 exam.py
"""
from __future__ import annotations

import copy
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
PERIOD = (date(2027, 1, 31), date(2027, 2, 28))
OPENING = {"D1": 500, "D2": 400, "D3": 300}
OWNERS = {"NEW_PLACEMENTS": "Retail Deposits Product Control", "MATURITIES": "Retail Deposits Product Control",
          "ROLLOVERS": "Retail Deposits Product Control", "EARLY_BREAK": "Retail Deposits Product Control",
          "PRODUCT_MIGRATION": "Finance - Product Hierarchy", "INT_CAP": "Finance - Interest Accounting"}
APPROVER = "Treasury reviewer"
EVENTS = [
    {"id": "E1", "date": "2027-02-03", "driver": "NEW_PLACEMENTS", "deposit": "D4", "customer": "C4", "amount": 250,
     "text": "Customer C4 places 250 for 12 months (new deposit D4)."},
    {"id": "E2", "date": "2027-02-14", "driver": "MATURITIES", "deposit": "D2", "customer": "C2", "amount": -400,
     "text": "Deposit D2 (customer C2) reaches its maturity date; 400 is repaid."},
    {"id": "E3", "date": "2027-02-14", "driver": "ROLLOVERS", "deposit": "D6", "customer": "C2", "amount": 150,
     "text": "On the same day C2 reinvests 150 of the repaid amount in a new 6-month term (deposit D6)."},
    {"id": "E4", "date": "2027-02-20", "driver": "EARLY_BREAK", "deposit": "D3", "customer": "C3", "amount": -300,
     "text": "Customer C3 breaks deposit D3 before its term ends and withdraws 300."},
    {"id": "E5", "date": "2027-02-25", "driver": "PRODUCT_MIGRATION", "deposit": "D1", "customer": "C1", "amount": -50,
     "text": "50 of deposit D1 (customer C1) is moved, at C1's request, into C1's instant-access savings account at the bank."},
    {"id": "E6", "date": "2027-02-28", "driver": "INT_CAP", "deposit": "D1+D4", "customer": "C1,C4", "amount": 6,
     "text": "Month-end interest of 6 is capitalised: 4 to D1 (C1) and 2 to D4 (C4)."},
    {"id": "E7", "date": "2027-03-01", "driver": "NEW_PLACEMENTS", "deposit": "D5", "customer": "C5", "amount": 80,
     "text": "Customer C5 places 80 for 3 months (new deposit D5)."},
]
EVIDENCE = {"as_of": "2027-02-28", "extracted_on": "2027-03-02", "lag_days": 5}


def in_period(e: dict) -> bool:
    return PERIOD[0] < date.fromisoformat(e["date"]) <= PERIOD[1]


def variant(name: str) -> list[dict]:
    ev = copy.deepcopy(EVENTS)
    if name == "V-DATE":
        ev[6]["date"] = "2027-02-28"
    elif name == "V-SIGN":
        ev[4]["amount"] = 50
        ev[4]["text"] = "50 is moved, at C1's request, from C1's instant-access savings account into deposit D1."
    elif name not in ("BASE", "V-PARTY"):
        raise ValueError(name)
    return ev


def bank_trace(events: list[dict]) -> dict:
    bal = sum(OPENING.values())
    steps, drivers = [], {d: 0 for d in OWNERS}
    for e in sorted(events, key=lambda e: (e["date"], e["id"])):
        if not in_period(e):
            steps.append({"event": e["id"], "included": False, "balance": bal})
            continue
        bal += e["amount"]
        drivers[e["driver"]] += e["amount"]
        steps.append({"event": e["id"], "included": True, "amount": e["amount"], "balance": bal})
    opening = sum(OPENING.values())
    movement = bal - opening
    residual = movement - sum(drivers.values())
    return {"side": "liability", "opening": opening, "closing": bal, "movement": movement, "drivers": drivers,
            "residual": residual, "steps": steps, "decision": "RELEASE" if residual == 0 else "HOLD",
            "approver": APPROVER, "evidence_owners": sorted(set(OWNERS[d] for d, v in drivers.items() if v))}


def customer_c1(events: list[dict]) -> dict:
    """Customer C1's own balance sheet: the deposits are C1's ASSETS (claims on the bank)."""
    fixed, instant, income = OPENING["D1"], 0, 0
    for e in events:
        if not in_period(e) or "C1" not in e["customer"]:
            continue
        if e["driver"] == "PRODUCT_MIGRATION":
            fixed += e["amount"]
            instant -= e["amount"]
        if e["driver"] == "INT_CAP":
            fixed += 4
            income += 4
    return {"side": "asset", "fixed_term_claim": fixed, "instant_access_claim": instant,
            "total_claim_on_bank": fixed + instant, "interest_income": income,
            "equity_change": income, "bank_ftd_line_change_for_D1": fixed - OPENING["D1"]}


GLOSSARY_TERMS = ["liability", "movement", "driver", "residual", "as-of date", "freshness lag"]
BOOK_GLOSSARY = {
    "liability": "an amount the bank owes to someone else at a date",
    "movement": "closing balance minus opening balance for the same line and definition",
    "driver": "a named cause of change in a line with its own evidence and owner",
    "residual": "the part of the movement that the drivers do not explain",
    "as-of date": "the date whose position an extract describes",
    "freshness lag": "the number of days after close within which evidence must be extracted",
}


def own_words(defn: str, book: str, n: int = 5) -> bool:
    w = lambda s: re.findall(r"[a-z0-9\-]+", s.lower())
    a, b = w(defn), w(book)
    grams = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    return not any(tuple(a[i:i + n]) in grams for i in range(len(a) - n + 1))


LIMITATION_CATEGORIES = {"L-CAUSE": "explains what moved, not why customers behaved as they did",
                         "L-COMPLETE": "extract checks cannot prove the source system captured every event",
                         "L-RULE": "the freshness lag is a local rule and may differ elsewhere",
                         "L-SAMPLE": "one month's trace says nothing about other months"}


REASSESS_PERIOD = (date(2027, 2, 28), date(2027, 3, 31))
REASSESS_OPENING = {"D1": 454, "D4": 252, "D6": 150}
REASSESS_EVENTS = [
    {"id": "R1", "date": "2027-03-01", "driver": "NEW_PLACEMENTS", "amount": 80, "text": "C5 places 80 (D5)."},
    {"id": "R2", "date": "2027-03-10", "driver": "EARLY_BREAK", "amount": -150, "text": "C2 breaks D6 early."},
    {"id": "R3", "date": "2027-03-31", "driver": "INT_CAP", "amount": 5, "text": "Interest of 5 capitalised."},
    {"id": "R4", "date": "2027-04-01", "driver": "NEW_PLACEMENTS", "amount": 60, "text": "C7 places 60 (D7)."},
]


def reassessment_key(sign_flip_r2: bool = False) -> dict:
    """Changed version for reassessment: March 2027, opening = February's closing by deposit."""
    bal = sum(REASSESS_OPENING.values())
    steps = []
    for e in REASSESS_EVENTS:
        amt = -e["amount"] if (sign_flip_r2 and e["id"] == "R2") else e["amount"]
        if REASSESS_PERIOD[0] < date.fromisoformat(e["date"]) <= REASSESS_PERIOD[1]:
            bal += amt
            steps.append({"event": e["id"], "balance": bal})
    return {"opening": sum(REASSESS_OPENING.values()), "closing": bal, "movement": bal - sum(REASSESS_OPENING.values()),
            "steps": steps}


def key() -> dict:
    return {"BASE": bank_trace(variant("BASE")), "V-DATE": bank_trace(variant("V-DATE")),
            "V-SIGN": bank_trace(variant("V-SIGN")), "V-PARTY": customer_c1(variant("V-PARTY")),
            "evidence": EVIDENCE, "approver": APPROVER, "limitation_categories": LIMITATION_CATEGORIES,
            "reassessment": reassessment_key(), "glossary_terms": GLOSSARY_TERMS}


def mark(sub: dict) -> dict:
    k = key()
    v = sub["variant"]
    exp_bank = k["BASE"]
    checks = {
        "drawing": sub["drawing"]["side"] == "liability" and sub["drawing"]["opening"] == exp_bank["opening"]
                   and sub["drawing"]["closing"] == exp_bank["closing"],
        "glossary": sorted(sub["glossary"]) == sorted(GLOSSARY_TERMS) and all(
            g.get("neighbour") and own_words(g["definition"], BOOK_GLOSSARY[t]) for t, g in sub["glossary"].items()),
        "event_sequence": [s["balance"] for s in sub["sequence"]] == [s["balance"] for s in exp_bank["steps"] if s["included"]],
        "owner": sub["approver"] == APPROVER and sorted(sub["escalation_or_owners"]) == exp_bank["evidence_owners"],
        "limitation": sub["limitation_category"] in LIMITATION_CATEGORIES,
    }
    if v == "V-PARTY":
        c = k["V-PARTY"]
        changed = (sub["changed"]["side"] == "asset" and sub["changed"]["total_claim_on_bank"] == c["total_claim_on_bank"]
                   and sub["changed"]["interest_income"] == c["interest_income"])
    else:
        c = k[v]
        changed = sub["changed"]["closing"] == c["closing"] and sub["changed"]["movement"] == c["movement"]
    checks["changed_version"] = changed
    return {"checks": checks, "failed": [n for n, ok in checks.items() if not ok],
            "outcome": "PROGRESS" if all(checks.values()) else "NOT_YET"}


def submissions() -> dict[str, dict]:
    good_gloss = {
        "liability": {"definition": "money we must pay back to the person who lent or deposited it", "neighbour": "asset"},
        "movement": {"definition": "how far the end-of-month figure is from last month's figure", "neighbour": "flow for the period such as interest"},
        "driver": {"definition": "one reason the figure changed, backed by a file from the team responsible", "neighbour": "a description with no evidence"},
        "residual": {"definition": "what is left over after every reason has been added up", "neighbour": "rounding difference"},
        "as-of date": {"definition": "the day the numbers in a file are meant to describe", "neighbour": "the day the file was produced"},
        "freshness lag": {"definition": "how many days after month end a file may be produced and still be trusted", "neighbour": "the reporting deadline"},
    }
    base = bank_trace(variant("BASE"))
    full = {"variant": "V-DATE", "drawing": {"side": "liability", "opening": 1200, "closing": 856},
            "glossary": good_gloss, "sequence": [{"balance": s["balance"]} for s in base["steps"] if s["included"]],
            "approver": APPROVER, "escalation_or_owners": base["evidence_owners"], "limitation_category": "L-CAUSE",
            "changed": {"closing": 936, "movement": -264}}
    near = copy.deepcopy(full)
    near["variant"] = "V-SIGN"
    near["changed"] = {"closing": 856, "movement": -344}          # kept the old sign: did not re-trace
    party = copy.deepcopy(full)
    party["variant"] = "V-PARTY"
    party["changed"] = {"side": "liability", "total_claim_on_bank": 504, "interest_income": 4}   # bank's side kept
    copied = copy.deepcopy(full)
    copied["glossary"] = copy.deepcopy(good_gloss)
    copied["glossary"]["residual"] = {"definition": "the part of the movement that the drivers do not explain", "neighbour": "rounding"}
    party_ok = copy.deepcopy(full)
    party_ok["variant"] = "V-PARTY"
    party_ok["changed"] = {"side": "asset", "total_claim_on_bank": 504, "interest_income": 4}
    return {"X-01_full_credit": full, "X-02_near_miss_sign_not_retraced": near, "X-03_party_kept_bank_side": party,
            "X-04_glossary_copied": copied, "X-05_party_full_credit": party_ok}


def main() -> None:
    k = key()
    (HERE / "assessor_key.json").write_text(json.dumps(k, indent=2) + "\n")
    marked = {n: mark(s) for n, s in submissions().items()}
    (HERE / "submissions_marked.json").write_text(json.dumps(marked, indent=2) + "\n")
    for n in ("BASE", "V-DATE", "V-SIGN"):
        print(n, k[n]["opening"], k[n]["closing"], k[n]["movement"], k[n]["residual"], [s["balance"] for s in k[n]["steps"] if s["included"]])
    print("V-PARTY", k["V-PARTY"])
    print("REASSESS", k["reassessment"])
    for n, m in marked.items():
        print(n, m["outcome"], m["failed"])


if __name__ == "__main__":
    main()
