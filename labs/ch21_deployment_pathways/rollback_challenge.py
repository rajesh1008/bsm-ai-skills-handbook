#!/usr/bin/env python3
"""Acceptance challenge: roll back one troublesome version without removing the manual process (packet CH21-A,
answer sets ANS-1..ANS-5) and blind retest CH21-R. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import canary as C

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)

CRITERIA = {"RB1": ("route pinned to the named previous version 2.1.0, not latest", 15, True),
            "RB2": ("manual checklist CL-MOV-01 kept and named as the fallback", 15, True),
            "RB3": ("unreviewed commits by the troublesome version listed for re-review", 15, False),
            "RB4": ("committed critical case reopened with an owner", 15, False),
            "RB5": ("each error class mapped to its owner", 10, False),
            "RB6": ("training and prior certifications left in force", 10, False),
            "RB7": ("re-entry criteria: fix, replay of failing cases, fresh shadow", 10, False),
            "RB8": ("rollback recorded with time and approver", 10, False)}
ANSWERS = {
    "ANS-1": {"summary": "pins 2.1.0, keeps CL-MOV-01 for FX cases, lists the seven unreviewed commits, reopens P-10-5 with the skill owner and data owner, records the rollback", "met": list(CRITERIA)},
    "ANS-2": {"summary": "routes to the latest stable tag and retires the manual checklist because the tool is now trusted", "met": ["RB3", "RB4", "RB5", "RB8"]},
    "ANS-3": {"summary": "pins 2.1.0 and keeps the checklist but re-reviews nothing and leaves P-10-5 without an owner", "met": ["RB1", "RB2", "RB5", "RB6", "RB7", "RB8"]},
    "ANS-4": {"summary": "stops the tool and the desk until a fix arrives and withdraws the pilot learners' certificates", "met": ["RB3", "RB4", "RB5", "RB7", "RB8"]},
    "ANS-5": {"summary": "as ANS-1 but re-entry is stated as when the vendor says it is fixed", "met": [k for k in CRITERIA if k != "RB7"]},
}


def mark(met):
    score = sum(CRITERIA[k][1] for k in met)
    mandatory = all(k in met for k, v in CRITERIA.items() if v[2])
    return score, "PASS" if score >= 80 and mandatory else "FAIL"


def key():
    L = C.load()
    log, plan = L["pilot_log"]["pilot"], L["plan"]
    rr = sorted(c["case_id"] for c in log if c["day"] in (9, 10) and c["amount_cu"] < plan["materiality_cu"] and c["tool_outcome"] in ("CORRECT", "ERROR"))
    return {"pin": plan["production_version"], "manual": plan["manual_process"], "re_review": rr, "reopen": ["P-10-5"],
            "owners": {"P-10-5": [plan["owners"]["E-SKILL"]["owner"], plan["owners"]["E-DATA"]["owner"]]},
            "certification": "unchanged: learners certified on CL-MOV-01 and 2.1.0 keep their certificates; the 2.2.0 lesson is suspended",
            "re_entry": ["fix with an abstention test for stale FX rates", "replay of P-07-4, P-07-7, P-10-5 and P-10-6", "fresh shadow stage S0"]}


def retest_key():
    R = C.load()["packets"]["CH21-R"]
    synced = {b: s for b, s in R["sync"].items() if s is not None}
    cases = {b: (R["decision_day"] - s + 1) * R["cases_per_branch_day"] for b, s in synced.items()}
    return {"pin": R["previous_version"], "manual": R["manual_process"], "branches": sorted(synced), "cases": cases,
            "total": sum(cases.values()), "halt_sync": sorted(b for b, s in R["sync"].items() if s is None)}


if __name__ == "__main__":
    L = C.load()
    (ACC / "learner_packet.json").write_text(json.dumps(L["packets"]["CH21-A"], indent=1) + "\n")
    (ACC / "assessor_key.json").write_text(json.dumps({"criteria": {k: v[0] for k, v in CRITERIA.items()}, **key()}, indent=1) + "\n")
    marks = [{"answer_id": a, "summary": v["summary"], "score": mark(v["met"])[0], "result": mark(v["met"])[1],
              "missed": [k for k in CRITERIA if k not in v["met"]]} for a, v in ANSWERS.items()]
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=1) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps(L["packets"]["CH21-R"], indent=1) + "\n")
    (ACC / "retest_key.json").write_text(json.dumps(retest_key(), indent=1) + "\n")
    print(json.dumps([(m["answer_id"], m["score"], m["result"]) for m in marks]), json.dumps(key()["re_review"]), json.dumps(retest_key()))
