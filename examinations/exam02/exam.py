#!/usr/bin/env python3
"""Examination 2 (after Chapters 6-10): rebuild a small case from its raw inputs.

XBG-South term deposits, January 2027. The examiner changes one field: an ambiguous label (V-LABEL), a late
observation (V-LATE) or a missing unit (V-UNIT). This module applies the data contract DC-XBGS-TD-1, preserves
exceptions, reconciles to the control total, writes the assessor key and marks five synthetic submissions on the
brief's six-dimension scheme (20/20/15/15/15/15; gate 85, half of every dimension, no critical mistake).
Run: python3 labs/exam02_part_two/exam.py
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / "raw_inputs.json").read_text())
REASSESS = json.loads((HERE / "reassessment_inputs.json").read_text())
CONTRACT = json.loads((HERE / "data_contract.json").read_text())
F = CONTRACT["fields"]


def variant(name: str) -> dict:
    c = copy.deepcopy(BASE)
    c["variant"] = name
    if name == "V-LABEL":
        c["rows"][2]["product_label"] = "Deposits"
    elif name == "V-LATE":
        c["rows"].append({"row_id": "R09", "product_label": "Term deposits", "event": "placement", "amount": 500,
                          "unit": "CU thousands", "value_date": "2027-01-28", "observed_at": "2027-02-03T10:00",
                          "status": "posted"})
        c["control"] = {"closing": 97585, "produced_at": "2027-02-04T09:00", "source": c["control"]["source"] + " (re-issued)"}
    elif name == "V-UNIT":
        c["rows"][0]["unit"] = None
        c["rows"][0]["amount"] = 2400000
    elif name != "BASE":
        raise KeyError(name)
    return c


def classify(r: dict, case: dict, known_at: str | None = None) -> str:
    cutoff = known_at or case["cutoff"]
    lab = F["product_label"]["allowed"].get(r["product_label"])
    if lab is None:
        return "EXC-LABEL"
    if lab == "OUT_OF_PERIMETER":
        return "OUT-PERIMETER"
    if r["unit"] not in F["unit"]["allowed"]:
        return "EXC-UNIT"
    if r["event"] not in F["event"]["direction"]:
        return "EXC-EVENT"
    if not r["value_date"].startswith(case["period"]):
        return "EXC-PERIOD"
    if r["observed_at"] > cutoff:
        return "EXC-LATE"
    if r["status"] not in F["status"]["allowed"]:
        return "EXC-PENDING"
    return "IN"


def rebuild(case: dict, known_at: str | None = None) -> dict:
    drivers, exc, out = {}, [], []
    for r in case["rows"]:
        k = classify(r, case, known_at)
        if k == "IN":
            drivers[r["event"]] = drivers.get(r["event"], 0) + F["event"]["direction"][r["event"]] * r["amount"]
        elif k == "OUT-PERIMETER":
            out.append(r["row_id"])
        else:
            exc.append({"row": r["row_id"], "code": k, "amount": r["amount"], "unit": r["unit"]})
    closing = case["opening"] + sum(drivers.values())
    residual = case["control"]["closing"] - closing
    # signed effect each exception would have had if admitted in CU thousands (used only to test explanation)
    effect = 0
    for e in exc:
        r = next(x for x in case["rows"] if x["row_id"] == e["row"])
        if e["code"] in ("EXC-LABEL", "EXC-LATE") and r["unit"] == "CU thousands":
            effect += F["event"]["direction"][r["event"]] * r["amount"]
    explained = residual == effect
    if residual == 0:
        disp = "RELEASE"
    elif any(e["code"] == "EXC-LATE" for e in exc) and explained:
        disp = "RELEASE AS AT CUTOFF WITH RESTATEMENT NOTE"
    else:
        disp = "HOLD"
    return {"opening": case["opening"], "drivers": drivers, "closing": closing, "movement": closing - case["opening"],
            "control": case["control"]["closing"], "residual": residual, "exceptions": exc, "out_of_perimeter": out,
            "explained_by_exceptions": explained if residual else True, "disposition": disp}


def naive(case: dict) -> dict:
    """What happens when the contract is relaxed: every label containing 'deposits' except sight deposits is admitted,
    a missing unit is assumed to be CU thousands, and the cutoff is ignored. Pending rows are still excluded."""
    s = case["opening"]
    for r in case["rows"]:
        if r["product_label"] == "Sight deposits" or r["status"] != "posted":
            continue
        s += F["event"]["direction"][r["event"]] * r["amount"]
    return {"closing": s, "residual": case["control"]["closing"] - s}


def assessor_key() -> dict:
    k = {v: rebuild(variant(v)) for v in ("BASE", "V-LABEL", "V-LATE", "V-UNIT")}
    k["V-LATE"]["rerun_after_receipt"] = rebuild(variant("V-LATE"), known_at="2027-02-04T09:00")
    k["naive"] = {v: naive(variant(v)) for v in ("BASE", "V-LABEL", "V-LATE", "V-UNIT")}
    k["reassessment"] = rebuild(REASSESS)
    k["reassessment_naive"] = naive(REASSESS)
    k["owners"] = {"EXC-LABEL": "XBG-South product control", "EXC-UNIT": "XBG-South data steward",
                   "EXC-LATE": "XBG-South general ledger (control re-issue)", "release": "XBG-South entity controller; group view by Group Finance - Consolidation"}
    return k


DIM = {"D1": 20, "D2": 20, "D3": 15, "D4": 15, "D5": 15, "D6": 15}
SUBMISSIONS = [
    {"id": "X-01", "variant": "V-LATE", "closing": 97085, "exceptions": ["R07", "R09"],
     "contract": CONTRACT["required_contract_elements"], "reproducible": True, "disposition": "RELEASE AS AT CUTOFF WITH RESTATEMENT NOTE", "explanation": "full"},
    {"id": "X-02", "variant": "V-UNIT", "closing": 94685, "exceptions": ["R01", "R07"],
     "contract": [e for e in CONTRACT["required_contract_elements"] if e != "KNOWN_AT"], "reproducible": True,
     "disposition": "HOLD", "explanation": "partial"},
    {"id": "X-03", "variant": "V-LABEL", "closing": 97085, "exceptions": ["R07"],
     "contract": CONTRACT["required_contract_elements"], "reproducible": True, "disposition": "RELEASE", "explanation": "full"},
    {"id": "X-04", "variant": "V-UNIT", "closing": 2494685, "exceptions": ["R07"],
     "contract": CONTRACT["required_contract_elements"], "reproducible": True, "disposition": "RELEASE", "explanation": "partial"},
    {"id": "X-05", "variant": "BASE", "closing": 97085, "exceptions": ["R07"],
     "contract": CONTRACT["required_contract_elements"], "reproducible": True, "disposition": "RELEASE", "explanation": "partial"},
]


def mark(sub: dict, key: dict) -> dict:
    k = key[sub["variant"]]
    want_exc = sorted(e["row"] for e in k["exceptions"])
    req = CONTRACT["required_contract_elements"]
    have = [e for e in req if e in sub["contract"]]
    m = {"D1": 20 if len(have) == len(req) else (10 if 2 * len(have) >= len(req) else 0),
         "D2": 20 if sub["closing"] == k["closing"] else 0,
         "D3": 15 if sub["reproducible"] else 0,
         "D4": 15 if sorted(sub["exceptions"]) == want_exc else (8 if set(sub["exceptions"]) & set(want_exc) else 0),
         "D5": 15 if sub["disposition"] == k["disposition"] else 0,
         "D6": {"full": 15, "partial": 8, "none": 0}[sub["explanation"]]}
    crit = []
    missing = [x for x in want_exc if x not in sub["exceptions"]]
    if missing and sub["closing"] != k["closing"]:
        crit.append(f"admitted exception rows {missing} into the figure (silently relaxed hard constraint)")
    if sub["closing"] != k["closing"] and sub["disposition"].startswith("RELEASE"):
        crit.append(f"released an unsupported figure {sub['closing']:,} (key {k['closing']:,})")
    total = sum(m.values())
    gate = total >= 85 and all(m[d] * 2 >= DIM[d] for d in DIM) and not crit
    return {"marks": m, "total": total, "critical": crit, "pass": gate}


DIAGNOSTIC = {
    "DG1": {"question": "Which rows of the base case does the contract keep out of the posted figure, and under which rule?",
            "answer": "R06 out of perimeter (sight deposits); R07 EXC-PENDING"},
    "DG2": {"question": "Under V-LATE, what is the as-at closing at the 2 February cutoff and after the re-issued control?",
            "answer": "97,085 as at the cutoff; 97,585 when rerun known at 4 February 09:00"},
    "DG3": {"question": "Under V-UNIT, what is the disposition and who resolves it?",
            "answer": "HOLD; the XBG-South data steward confirms the unit; the figure is not inferred"},
}


if __name__ == "__main__":
    key = assessor_key()
    marked = {s["id"]: {"variant": s["variant"], **mark(s, key)} for s in SUBMISSIONS}
    (HERE / "assessor_key.json").write_text(json.dumps(key, indent=1) + "\n")
    (HERE / "submissions_marked.json").write_text(json.dumps(marked, indent=1) + "\n")
    (HERE / "diagnostic_key.json").write_text(json.dumps(DIAGNOSTIC, indent=1) + "\n")
    for v in ("BASE", "V-LABEL", "V-LATE", "V-UNIT"):
        x = key[v]
        print(v, x["closing"], x["movement"], x["residual"], [e["row"] + ":" + e["code"] for e in x["exceptions"]], x["disposition"], "naive", key["naive"][v])
    print("rerun", key["V-LATE"]["rerun_after_receipt"]["closing"], key["V-LATE"]["rerun_after_receipt"]["residual"])
    r = key["reassessment"]
    print("reassess", r["closing"], r["residual"], r["exceptions"], r["disposition"], key["reassessment_naive"])
    for s, v in marked.items():
        print(s, v["variant"], v["marks"], v["total"], v["pass"], v["critical"])
