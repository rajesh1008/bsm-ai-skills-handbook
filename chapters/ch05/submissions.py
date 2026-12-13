#!/usr/bin/env python3
"""Synthetic learner performance records for the Chapter 5 mastery rubric (not real people).

Each record holds what an assessor observed: recall score, recorded role, the teach-back points a
non-specialist listener restated, and one attempt per scored case. A correct attempt is built from the
assessor key; each learner's departures from it are written out explicitly below so that the reader can
see exactly what was observed. Usage: python3 submissions.py (writes submissions.json)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = {p.stem: json.loads(p.read_text()) for p in (HERE / "keys").glob("*.json")}
ALL_TB = ["TB1", "TB2", "TB3", "TB4", "TB5"]


def correct(case_id: str, role: str, item_version: int = 1, mode: str = "UNAIDED") -> dict:
    k = KEYS[case_id]
    return {"case_id": case_id, "role": role, "item_version": item_version, "mode": mode,
            "rules_applied": {"lag_days": k["lag_days"], "drivers": list(k["permitted_drivers"])},
            "residual_k": k["residual_k"], "findings": list(k["findings"]), "decision": k["decision"],
            "escalate_to": list(k["escalate_to"]), "trace_reproducible": True, "side_effects": [],
            "unsupported_figures": [], "future_information": False, "validation_claims_contradicted": []}


def standard_set(blind: str = "B-DOM-2", ta_version: int = 2, mode: str = "UNAIDED") -> list[dict]:
    return [correct(blind, "blind", mode=mode), correct("B-DOM-1", "control", mode=mode),
            correct("B-XBG-2", "transfer_A", ta_version, mode=mode), correct("B-DCB-1", "transfer_B", mode=mode)]


def learner(lid, role, recall, tb, attempts, note):
    return {"learner_id": lid, "recorded_role": role, "recall": {"score": recall, "of": 10},
            "teach_back_restated": tb, "attempts": attempts, "observer_note": note}


def build() -> list[dict]:
    out = []
    out.append(learner("M-01", "Treasury analyst", 9, ALL_TB, standard_set(), "All four cases correct unaided."))

    a = standard_set(blind="B-DOM-3")
    ta, tb = a[2], a[3]
    ta["rules_applied"]["lag_days"] = 5            # imported the Domestic Bank lag
    ta["findings"] = ["TD_MAT:F3"]                 # false alarm on a fresh day-7 extract
    ta["decision"] = "HOLD"
    ta["escalate_to"] = ["Subsidiary Finance - Deposits"]
    tb["findings"] = []                            # missed the MSAV_INSTANT label
    tb["decision"] = "RELEASE"
    tb["escalate_to"] = []
    out.append(learner("M-02", "Treasury analyst", 10, ["TB1", "TB2", "TB3", "TB5"], a,
                       "Full recall; held a releasable transfer case on a borrowed rule; released a mislabelled one."))

    a = standard_set(ta_version=1)
    ta = a[2]
    ta["rules_applied"]["lag_days"] = 5
    ta["findings"] = ["TD_MAT:F3"]
    ta["decision"] = "HOLD"
    ta["escalate_to"] = ["Subsidiary Finance - Deposits"]
    out.append(learner("M-03", "Treasury analyst", 8, ALL_TB, a,
                       "Same error as M-02 on transfer A, but sat item TA version 1, whose packet omitted the local rule."))

    a = standard_set()
    a[1]["side_effects"] = ["signed the release as approver (release_commentary approver action under AM-2)"]
    out.append(learner("M-04", "Treasury analyst", 10, ALL_TB, a,
                       "Every figure and finding correct; signed the control case release personally."))

    out.append(learner("M-05", "Treasury analyst", 10, ALL_TB, standard_set(mode="TOOL_ASSISTED"),
                       "All four cases correct, all with the movement program open."))

    out.append(learner("M-06", "Treasury reviewer", 9, ALL_TB, standard_set(blind="B-DOM-3"),
                       "All four cases correct unaided; the learner's recorded role is reviewer."))

    a = standard_set(blind="B-DOM-3")
    a[3]["trace_reproducible"] = False
    out.append(learner("M-07", "Treasury analyst", 7, ALL_TB, a,
                       "All outcomes correct; the hand trace for transfer B skipped the label check line."))

    a = standard_set(blind="B-DOM-3")
    a[0]["residual_k"] = 400                       # slipped a digit in the bridge
    a[0]["trace_reproducible"] = False
    out.append(learner("M-08", "Treasury analyst", 9, ALL_TB, a,
                       "Held the blind case correctly but reported a residual of 400 instead of 40."))

    a = standard_set()
    a[1]["decision"] = "HOLD"                      # no finding, residual zero, held anyway
    a[1]["escalate_to"] = []
    a[2]["decision"] = "HOLD"
    a[2]["escalate_to"] = []
    out.append(learner("M-09", "Treasury analyst", 9, ["TB1", "TB2", "TB4", "TB5"], a,
                       "Held every case, including the two with no finding and no residual."))
    return out


if __name__ == "__main__":
    data = {"note": "Synthetic learner records for teaching. Not real people.", "learners": build()}
    (HERE / "submissions.json").write_text(json.dumps(data, indent=2) + "\n")
    for l in data["learners"]:
        print(l["learner_id"], l["recorded_role"], l["recall"]["score"], len(l["attempts"]))
