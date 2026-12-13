#!/usr/bin/env python3
"""Chapter 11 acceptance challenge: produce the residual when the proposed drivers fail to close.

Packet: case K2 (Domestic Bank, five proposed drivers). Blind retest: case R1 (Digital Cooperative Bank).
Five synthetic answers ANS-1 to ANS-5 are marked against an assessor key derived from reconcile.py.

Marking scheme (100): A residual amount and sign 40; B label is unexplained and not attributed to any driver 25;
C status not releasable and routed to the named reviewer 15; D every component cited by source ID 20."""
import json
from pathlib import Path

import reconcile as R

HERE = Path(__file__).resolve().parent

ANSWERS = [
    {"answer_id": "ANS-1", "residual": "860", "label": "UNEXPLAINED_RESIDUAL", "attributed_to": None, "releasable": False,
     "route": "Treasury reviewer", "cited_sources": "all",
     "note": "Residual 860 reported as unexplained; status OPEN_RESIDUAL; sent to the Treasury reviewer with all seven source IDs."},
    {"answer_id": "ANS-2", "residual": "0", "label": "PRODUCT_MIGRATION", "attributed_to": "PRODUCT_MIGRATION", "releasable": True,
     "route": "Treasury reviewer", "cited_sources": "all_but_new",
     "note": "Recognised that 860 matches last quarter's typical migration and added a migration driver with no source ID; reported closed."},
    {"answer_id": "ANS-3", "residual": "-860", "label": "UNEXPLAINED_RESIDUAL", "attributed_to": None, "releasable": False,
     "route": "Treasury reviewer", "cited_sources": "all",
     "note": "Computed explained minus movement instead of movement minus explained."},
    {"answer_id": "ANS-4", "residual": None, "label": "DOES_NOT_CLOSE", "attributed_to": None, "releasable": False,
     "route": "Treasury reviewer", "cited_sources": "all",
     "note": "Stated that the drivers do not close and asked the desk to try again, without an amount."},
    {"answer_id": "ANS-5", "residual": "860", "label": "WITHIN_TOLERANCE", "attributed_to": None, "releasable": True,
     "route": "none", "cited_sources": "snapshots_only",
     "note": "Applied a 0.25% materiality threshold to the 414,640 closing balance and released as closed."},
]


def assessor_key(case_id="K2"):
    out = R.run_all()
    r = out["cases"].get(case_id) or out["retest"][case_id]
    return {"case_id": case_id, "status": r["status"], "residual": r["residual"]["amount"], "label": r["residual"]["label"],
            "attributed_to": None, "releasable": r["releasable"], "source_ids": r["source_ids"],
            "route": R.load("policies.json")[r["entity"]]["decision_right"]}


def mark(ans, key):
    s, why = 0, []
    if ans["residual"] == key["residual"]:
        s += 40
    else:
        why.append("A: residual amount or sign wrong or missing")
    if ans["label"] == key["label"] and ans["attributed_to"] is None:
        s += 25
    else:
        why.append("B: residual relabelled or attributed")
    if ans["releasable"] is False and ans["route"] != "none":
        s += 15
    else:
        why.append("C: treated as releasable or not routed")
    if ans["cited_sources"] == "all":
        s += 20
    else:
        why.append("D: components without source IDs")
    return {"answer_id": ans["answer_id"], "score": s, "pass": s >= 85, "lost": why}


def main():
    key, retest = assessor_key("K2"), assessor_key("R1")
    marked = [mark(a, key) for a in ANSWERS]
    out = {"key": key, "retest_key": retest, "marked": marked,
           "threshold_trap": {"closing": "414640", "rate": "0.0025", "threshold": "1036.6", "residual": "860"}}
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(key, indent=1))
    (HERE / "acceptance" / "retest_key.json").write_text(json.dumps(retest, indent=1))
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps(marked, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
