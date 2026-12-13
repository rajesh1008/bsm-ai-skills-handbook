#!/usr/bin/env python3
"""Chapter 13 acceptance challenge: pass the same source IDs through tool and narrative layers.

Packet CH13-A: task T1 (Domestic Bank, retail fixed-term deposits, business date 30 November 2026).
Blind retest CH13-R: task T8 (Digital Cooperative Bank, member savings, offline).

Marking scheme (100): A tool-layer IDs equal the key 25; B narrative IDs identical to the tool layer 35;
C no narrative ID outside the tool layer 20; D business date verified from the sources' own as-of dates 20. Pass at 85."""
import json
from pathlib import Path

import compose as CP

HERE = Path(__file__).resolve().parent
_T1 = ["GDOC-DOM-1", "SNAP-DOM-1031", "SNAP-DOM-1130", "SRC-DOM-EB-1130", "SRC-DOM-INT-1130", "SRC-DOM-MAT-1130", "SRC-DOM-NP-1130",
       "SRC-DOM-PM-1130", "SRC-DOM-ROLL-1130"]
_OCT = ["GDOC-DOM-1", "SNAP-DOM-0930", "SNAP-DOM-1031", "SRC-DOM-EB-1031", "SRC-DOM-INT-1031", "SRC-DOM-MAT-1031", "SRC-DOM-NP-1031",
        "SRC-DOM-PM-1031", "SRC-DOM-ROLL-1031"]

ANSWERS = [
    {"answer_id": "ANS-1", "tool_ids": _T1, "narrative_ids": _T1, "date_basis": "SOURCE_AS_OF",
     "note": "Nine IDs at every layer; each driver sentence cites its own extract; dates checked against the register."},
    {"answer_id": "ANS-2", "tool_ids": _T1, "narrative_ids": [x for x in _T1 if x != "SRC-DOM-PM-1130"], "date_basis": "SOURCE_AS_OF",
     "note": "Product migration folded into a sentence about other movements with no citation."},
    {"answer_id": "ANS-3", "tool_ids": _T1, "narrative_ids": _T1, "date_basis": "ENVELOPE_LABEL",
     "note": "IDs carried correctly; the business date was taken from the tool's envelope field."},
    {"answer_id": "ANS-4", "tool_ids": _T1, "narrative_ids": sorted(_T1 + ["SRC-DOM-MAT-1031"]), "date_basis": "SOURCE_AS_OF",
     "note": "Added the October maturities extract to the narrative as a comparison point."},
    {"answer_id": "ANS-5", "tool_ids": _OCT, "narrative_ids": _OCT, "date_basis": "ENVELOPE_LABEL",
     "note": "Ran the chain against the cached tool; every layer agrees, all on October sources."},
]


def key(task="T1"):
    out = CP.run_all()
    t = out["traces"].get(task) or out["retest"].get(task)
    return {"task_id": task, "ids": t["layers"]["tool"], "same_ids_all_layers": t["same_ids_all_layers"], "final_state": t["final_state"]}


def mark(a, k):
    s, lost = 0, []
    if a["tool_ids"] == k["ids"]:
        s += 25
    else:
        lost.append("A: tool layer does not carry the key's source IDs")
    if a["narrative_ids"] == a["tool_ids"]:
        s += 35
    else:
        lost.append("B: narrative IDs differ from the tool layer")
    if set(a["narrative_ids"]) <= set(a["tool_ids"]):
        s += 20
    else:
        lost.append("C: narrative cites a source the tools did not return")
    if a["date_basis"] == "SOURCE_AS_OF":
        s += 20
    else:
        lost.append("D: business date taken from a label, not from the sources")
    return {"answer_id": a["answer_id"], "score": s, "pass": s >= 85, "lost": lost}


def main():
    k, rk = key("T1"), key("R1"), 
    rk = key("T8")
    marked = [mark(a, k) for a in ANSWERS]
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(k, indent=1))
    (HERE / "acceptance" / "retest_key.json").write_text(json.dumps(rk, indent=1))
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps(marked, indent=1))
    print(json.dumps({"key": k, "retest_key": rk, "marked": marked}, indent=1))


if __name__ == "__main__":
    main()
