#!/usr/bin/env python3
"""Acceptance challenge: assign remediation when evidence expires mid-course (packet CH22-A, answer sets ANS-1..ANS-5)
and blind retest CH22-R. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import governance as G

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)

CRITERIA = {"GR1": ("distinguishes expiry from content change; S1 and S2 stand as delivered", 10, False),
            "GR2": ("attestation renewal assigned to the definitions owner before S3", 15, True),
            "GR3": ("delta remediation targeted to the five XBG-N learners only", 15, True),
            "GR4": ("tool function bounded to the manual fallback until the manifest is re-approved", 15, False),
            "GR5": ("ES-16-03 revised with the new answer 2,000,000", 10, False),
            "GR6": ("RV-3 recalibrated or the four scripts second-marked", 10, False),
            "GR7": ("prior certifications replayed proportionately (5/3/2/2)", 15, False),
            "GR8": ("every item has an owner and a due date in the register", 10, False)}
ANSWERS = {
    "ANS-1": {"summary": "eight items with owners and dates; S1-S2 stand; delta for XC3-01..XC3-05; tool abstains to CL-XBGN-01; replay 5/3/2/2", "met": list(CRITERIA)},
    "ANS-2": {"summary": "cancels the course, recertifies all twelve prior certifications in full and suspends the tool", "met": ["GR2", "GR4", "GR8"]},
    "ANS-3": {"summary": "renews the attestation and suspends the tool but sends all eight learners to the delta session and ignores RV-3", "met": ["GR1", "GR2", "GR4", "GR5", "GR7", "GR8"]},
    "ANS-4": {"summary": "right substance but every item assigned to the training lead with no dates", "met": ["GR1", "GR3", "GR4", "GR5", "GR6", "GR7"]},
    "ANS-5": {"summary": "as ANS-1 but RV-3's scripts are left as marked", "met": [k for k in CRITERIA if k != "GR6"]},
}


def mark(met):
    s = sum(CRITERIA[k][1] for k in met)
    return s, "PASS" if s >= 80 and all(k in met for k, v in CRITERIA.items() if v[2]) else "FAIL"


if __name__ == "__main__":
    L = G.load()
    rep = G.run_all()
    (ACC / "learner_packet.json").write_text(json.dumps(L["packets"]["CH22-A"], indent=1) + "\n")
    key = {"criteria": {k: v[0] for k, v in CRITERIA.items()}, "items": rep["remediation"]["items"],
           "delta_learners": rep["remediation"]["delta_learners"], "sessions_standing": rep["remediation"]["sessions_standing"],
           "certification_levels": rep["certifications"]["counts"], "rv3_scripts": rep["remediation"]["rv3_scripts"]}
    (ACC / "assessor_key.json").write_text(json.dumps(key, indent=1) + "\n")
    marks = [{"answer_id": a, "summary": v["summary"], "score": mark(v["met"])[0], "result": mark(v["met"])[1],
              "missed": [k for k in CRITERIA if k not in v["met"]]} for a, v in ANSWERS.items()]
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=1) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps(L["packets"]["CH22-R"], indent=1) + "\n")
    (ACC / "retest_key.json").write_text(json.dumps(rep["retest"], indent=1) + "\n")
    print(json.dumps([(m["answer_id"], m["score"], m["result"]) for m in marks]))
