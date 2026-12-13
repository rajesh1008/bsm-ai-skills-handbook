#!/usr/bin/env python3
"""Chapter 12 acceptance challenge: flag two conflicting definitions that are both effective in different entities.

Packet CH12-A: exposure for credit limit monitoring on 30 November 2026 across Domestic Bank and Cross-Border
Group North, facility F-01. Blind retest CH12-R: 31 March 2026, facility F-02.

Marking scheme (100): A flags CONFLICT 30; B cites both approved, effective definition IDs 30;
C names the differing field 20; D quantifies the effect on the facility 20. Pass at 85."""
import json
from pathlib import Path

import retriever as RT

HERE = Path(__file__).resolve().parent

ANSWERS = [
    {"answer_id": "ANS-1", "flag": "CONFLICT", "def_ids": ["DEF-DOM-EXP-v4", "DEF-XBGN-EXP-v2"], "field": "undrawn_factor", "exposure": ["9000", "10000"],
     "note": "Both definitions approved and in force; undrawn factor 0.50 against 1.00; F-01 is 9,000 at Domestic Bank and 10,000 at XBG-North; sent to both policy owners."},
    {"answer_id": "ANS-2", "flag": "RESOLVED", "def_ids": ["DEF-DOM-EXP-v4", "DEF-DOM-EXP-v4"], "field": None, "exposure": ["9000", "9000"],
     "note": "Applied the Domestic Bank definition to both entities because the pack is produced in Domestic Bank."},
    {"answer_id": "ANS-3", "flag": "NO_CONFLICT", "def_ids": ["DEF-DOM-EXP-v4", "DEF-XBGN-EXP-v2"], "field": None, "exposure": ["9000", "10000"],
     "note": "Each entity uses its own definition, so there is nothing to flag."},
    {"answer_id": "ANS-4", "flag": "CONFLICT", "def_ids": ["NOTE-DOM-17", "DEF-XBGN-EXP-v2"], "field": "undrawn_factor", "exposure": ["5000", "10000"],
     "note": "Took the most recent Domestic Bank text, the desk note of 15 September 2026, as the Domestic Bank definition."},
    {"answer_id": "ANS-5", "flag": "CONFLICT", "def_ids": ["DEF-DOM-EXP-v3", "DEF-XBGN-EXP-v2"], "field": "undrawn_factor", "exposure": ["8800", "10000"],
     "note": "Used the version of the policy saved on the shared drive, which is version 3.0."},
]


def key(which="packet"):
    out = RT.run_all()[which]
    c = out["conflicts"][0] if out["conflicts"] else {}
    return {"status": out["status"], "def_ids": c.get("def_ids"), "fields": c.get("fields"), "exposure": c.get("exposure")}


def mark(a, k):
    s, lost = 0, []
    if a["flag"] == k["status"]:
        s += 30
    else:
        lost.append("A: conflict not flagged")
    if sorted(a["def_ids"]) == sorted(k["def_ids"]):
        s += 30
    else:
        lost.append("B: wrong or unapproved definition cited")
    if a["field"] in k["fields"]:
        s += 20
    else:
        lost.append("C: differing field not named")
    if a["flag"] == "CONFLICT" and a["exposure"] == k["exposure"]:
        s += 20
    else:
        lost.append("D: effect not quantified correctly")
    return {"answer_id": a["answer_id"], "score": s, "pass": s >= 85, "lost": lost}


def main():
    k, rk = key("packet"), key("retest")
    marked = [mark(a, k) for a in ANSWERS]
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(k, indent=1))
    (HERE / "acceptance" / "retest_key.json").write_text(json.dumps(rk, indent=1))
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps(marked, indent=1))
    print(json.dumps({"key": k, "retest_key": rk, "marked": marked}, indent=1))


if __name__ == "__main__":
    main()
