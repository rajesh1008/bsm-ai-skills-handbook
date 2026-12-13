#!/usr/bin/env python3
"""Chapter 5 blind case bank: tasks the learner has never seen, each with an explicit answer key.

Every case is a month-end movement in one deposit line, in CU thousands, at one of the three synthetic
settings. In-family blind cases and retest cases are generated from a parent by changing exactly ONE
controlled factor (vary() refuses anything else). Transfer cases are separate parents at the other two
institutions, with their own vocabulary, permitted drivers and local freshness rule, which the packet
states before the learner is asked to apply it.

Rules applied to every case (the local lag comes from the case's own packet):
  F1  evidence as_of_date equals the closing date
  F2  evidence extracted after the closing date (extracted_on > closing_date)
  F3  evidence extracted no later than closing_date + lag_days
  L1  the extract is labelled for the case's line
  residual = (closing - opening) - sum(driver amounts); release only if residual == 0 and no finding.
Escalation: each finding goes to the evidence owner on the record; a non-zero residual goes to the line owner.

Usage: python3 blind_bank.py   (writes bank/<case>.json learner packets and keys/<case>.json assessor keys)
"""
from __future__ import annotations

import copy
import json
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent

DOM_OWNER = "Retail Deposits Product Control"
DOM_PARENT = {
    "case_id": "B-DOM-1", "setting": "DOM", "institution": "Domestic Bank",
    "line_id": "DEP_RET_FTD", "local_label": "fixed-term deposits", "line_owner": DOM_OWNER,
    "opening_date": "2026-11-30", "closing_date": "2026-12-31", "opening_k": 414640, "closing_k": 415200,
    "lag_days": 5, "local_rule_ref": "Domestic Bank freshness policy F1-F4 (lag 5 calendar days)",
    "permitted_drivers": ["NEW_PLACEMENTS", "MATURITIES", "ROLLOVERS", "INT_CAP", "EARLY_BREAK", "PRODUCT_MIGRATION"],
    "evidence": [
        {"driver": "NEW_PLACEMENTS", "amount_k": 16420, "owner": DOM_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "DEP_RET_FTD"},
        {"driver": "MATURITIES", "amount_k": -19350, "owner": DOM_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "DEP_RET_FTD"},
        {"driver": "ROLLOVERS", "amount_k": 3870, "owner": DOM_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "DEP_RET_FTD"},
        {"driver": "INT_CAP", "amount_k": 1215, "owner": "Finance - Interest Accounting", "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "DEP_RET_FTD"},
        {"driver": "EARLY_BREAK", "amount_k": -455, "owner": DOM_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "DEP_RET_FTD"},
        {"driver": "PRODUCT_MIGRATION", "amount_k": -1140, "owner": "Finance - Product Hierarchy", "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "DEP_RET_FTD"},
    ],
}

XBG_OWNER = "Subsidiary Finance - Deposits"
XBG_PARENT = {
    "case_id": "B-XBG-1", "setting": "XBG", "institution": "Cross-Border Group (subsidiary desk)",
    "line_id": "TD_RET", "local_label": "time deposits", "line_owner": XBG_OWNER,
    "opening_date": "2026-11-30", "closing_date": "2026-12-31", "opening_k": 96300, "closing_k": 96716,
    "lag_days": 7, "local_rule_ref": "XBG-FRESH-2: subsidiary extracts may arrive up to 7 calendar days after close",
    "permitted_drivers": ["TD_NEW", "TD_MAT", "TD_ROLL", "TD_INT", "TD_BRK"],
    "crosswalk": {"TD_NEW": "NEW_PLACEMENTS", "TD_MAT": "MATURITIES", "TD_ROLL": "ROLLOVERS",
                  "TD_INT": "INT_CAP (quarterly at this desk)", "TD_BRK": "EARLY_BREAK"},
    "evidence": [
        {"driver": "TD_NEW", "amount_k": 5240, "owner": XBG_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "TD_RET"},
        {"driver": "TD_MAT", "amount_k": -6180, "owner": XBG_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-07", "label_line": "TD_RET"},
        {"driver": "TD_ROLL", "amount_k": 1050, "owner": XBG_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "TD_RET"},
        {"driver": "TD_INT", "amount_k": 402, "owner": "Local Finance - Interest", "as_of": "2026-11-30", "extracted_on": "2027-01-04", "label_line": "TD_RET"},
        {"driver": "TD_BRK", "amount_k": -96, "owner": XBG_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-04", "label_line": "TD_RET"},
    ],
}

DCB_OWNER = "Member Services Finance"
DCB_PARENT = {
    "case_id": "B-DCB-1", "setting": "DCB", "institution": "Digital Cooperative Bank",
    "line_id": "MSAV", "local_label": "member savings", "line_owner": DCB_OWNER,
    "opening_date": "2026-11-30", "closing_date": "2026-12-31", "opening_k": 58900, "closing_k": 59123,
    "lag_days": 5, "local_rule_ref": "DCB offline tool rule R-3: extracts within 5 calendar days of close, labelled MSAV",
    "permitted_drivers": ["MS_DEP", "MS_WDL", "MS_INT", "MS_CLOSE"],
    "crosswalk": {"MS_DEP": "NEW_PLACEMENTS (member deposits)", "MS_WDL": "withdrawals (no neutral fixed-term equivalent)",
                  "MS_INT": "INT_CAP (credited monthly)", "MS_CLOSE": "account closures"},
    "evidence": [
        {"driver": "MS_DEP", "amount_k": 2310, "owner": DCB_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-02", "label_line": "MSAV"},
        {"driver": "MS_WDL", "amount_k": -2045, "owner": DCB_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-02", "label_line": "MSAV_INSTANT"},
        {"driver": "MS_INT", "amount_k": 118, "owner": "Rates Committee Secretariat", "as_of": "2026-12-31", "extracted_on": "2027-01-02", "label_line": "MSAV"},
        {"driver": "MS_CLOSE", "amount_k": -160, "owner": DCB_OWNER, "as_of": "2026-12-31", "extracted_on": "2027-01-02", "label_line": "MSAV"},
    ],
}


def vary(parent: dict, case_id: str, driver: str, field: str, value) -> dict:
    """Change exactly one controlled factor of one evidence record; refuse a no-op."""
    child = copy.deepcopy(parent)
    child["case_id"] = case_id
    child["parent"] = parent["case_id"]
    rec = next(r for r in child["evidence"] if r["driver"] == driver)
    if field not in rec or rec[field] == value:
        raise ValueError("a variant must change exactly one existing field to a new value")
    rec[field] = value
    child["controlled_factor"] = {"driver": driver, "field": field, "from": next(
        r for r in parent["evidence"] if r["driver"] == driver)[field], "to": value}
    return child


def bank() -> dict[str, dict]:
    cases = [
        DOM_PARENT,
        vary(DOM_PARENT, "B-DOM-2", "MATURITIES", "as_of", "2026-11-30"),
        vary(DOM_PARENT, "B-DOM-3", "NEW_PLACEMENTS", "amount_k", 16380),
        vary(DOM_PARENT, "B-DOM-4", "ROLLOVERS", "extracted_on", "2026-12-31"),
        XBG_PARENT,
        vary(XBG_PARENT, "B-XBG-2", "TD_INT", "as_of", "2026-12-31"),
        DCB_PARENT,
        vary(DCB_PARENT, "B-DCB-2", "MS_WDL", "label_line", "MSAV"),
    ]
    # B-XBG-2 and B-DCB-2 remove the parent's fault (clean controls). The retest cases change one further
    # factor of those controls: B-XBG-3 (TD_BRK extracted on day 9, beyond the 7-day local lag) and
    # B-DCB-3 (MS_INT as of the prior month end).
    cases.append(vary(cases[5], "B-XBG-3", "TD_BRK", "extracted_on", "2027-01-09"))
    cases.append(vary(cases[7], "B-DCB-3", "MS_INT", "as_of", "2026-11-30"))
    return {c["case_id"]: c for c in cases}


def key_for(case: dict) -> dict:
    close = date.fromisoformat(case["closing_date"])
    last_ok = close + timedelta(days=case["lag_days"])
    findings, escalate = [], set()
    for r in case["evidence"]:
        x = date.fromisoformat(r["extracted_on"])
        rules = []
        if date.fromisoformat(r["as_of"]) != close:
            rules.append("F1")
        if not x > close:
            rules.append("F2")
        if x > last_ok:
            rules.append("F3")
        if r["label_line"] != case["line_id"]:
            rules.append("L1")
        for rule in rules:
            findings.append(f"{r['driver']}:{rule}")
            escalate.add(r["owner"])
    movement = case["closing_k"] - case["opening_k"]
    explained = sum(r["amount_k"] for r in case["evidence"])
    residual = movement - explained
    if residual != 0:
        escalate.add(case["line_owner"])
    release = residual == 0 and not findings
    return {"case_id": case["case_id"], "movement_k": movement, "explained_k": explained, "residual_k": residual,
            "findings": sorted(findings), "decision": "RELEASE" if release else "HOLD",
            "escalate_to": sorted(escalate), "lag_days": case["lag_days"],
            "permitted_drivers": sorted(case["permitted_drivers"])}


def write() -> dict:
    out = {}
    (HERE / "bank").mkdir(exist_ok=True)
    (HERE / "keys").mkdir(exist_ok=True)
    for cid, case in bank().items():
        (HERE / "bank" / f"{cid}.json").write_text(json.dumps(case, indent=2) + "\n")
        k = key_for(case)
        (HERE / "keys" / f"{cid}.json").write_text(json.dumps(k, indent=2) + "\n")
        out[cid] = k
    return out


if __name__ == "__main__":
    for cid, k in write().items():
        print(cid, k["movement_k"], k["explained_k"], k["residual_k"], k["decision"], ",".join(k["findings"]) or "-")
