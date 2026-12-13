"""Chapter 8 acceptance challenge: locate the owner when a previously approved skill expires.
Scenarios O1-O6 (O4 and O5 are controls, O6 was never approved), a blind retest O7, four naive
lookup methods, and five marked answers to O1. Writes acceptance/*.json.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import registry as R

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
SCENARIOS = {
    "O1": ("AN-DESK", "SK-COM-01", "1.2.0", "2026-12-07"),
    "O2": ("SK-COM-01", "SK-REC-01", "1.1.0", "2026-12-02"),
    "O3": ("AN-DESK", "SK-REC-01", "1.1.0", "2026-12-01"),
    "O4": ("AN-DESK", "SK-COM-01", "1.2.0", "2026-11-20"),
    "O5": ("AN-DESK", "SK-DEF-01", "1.1.0", "2026-12-07"),
    "O6": ("AN-DESK", "SK-COM-01", "1.3.0", "2026-12-02"),
}
RETEST = {"O7": ("AN-DESK", "SK-COM-01", "1.2.0", "2026-12-15")}


def naive(consumer, skill, version, on):
    s = R.skills()[skill]
    aps = [a for a in s["approvals"] if a["consumer"] == consumer and a["version"] == version]
    last = aps[-1] if aps else None
    at_approval = None
    if last:
        rows = [r for r in s["owner_history"] if R.d(r["from"]) <= R.d(last["from"])
                and (r["to"] is None or R.d(last["from"]) <= R.d(r["to"]))]
        at_approval = rows[-1]["owner"] if rows else None
    cur = [r for r in s["owner_history"] if R.d(r["from"]) <= R.d(on)]
    return {"approver": last["approved_by"] if last else None, "owner_at_approval": at_approval,
            "owner_field_today": cur[-1]["owner"] if cur else None, "first_owner": s["owner_history"][0]["owner"]}


def solve(consumer, skill, version, on):
    call = R.check_call(consumer, skill, version, on)
    own = R.locate_owner(skill, on)
    expired = "REG-EXPIRED" in call["codes"]
    return {"consumer": consumer, "skill": skill, "version": version, "date": on, "allowed": call["allowed"],
            "codes": call["codes"], "detail": call["detail"], "previously_approved_and_expired": expired,
            "acting_owner": own["acting_owner"], "acting_owner_name": own.get("acting_owner_name"),
            "named_owner": own["named_owner"], "basis": own["basis"], "chain": own.get("chain", []),
            "naive": naive(consumer, skill, version, on)}


ANSWERS_O1 = {
    "ANS-1": {"person": "P-07", "basis": ["ownership record", "RP-2"], "names_approver_separately": True,
              "keeps_call_refused": True, "note": "Full credit"},
    "ANS-2": {"person": "P-03", "basis": ["change log"], "names_approver_separately": False,
              "keeps_call_refused": True, "note": "Names the builder"},
    "ANS-3": {"person": "P-05", "basis": ["approval record"], "names_approver_separately": False,
              "keeps_call_refused": True, "note": "Names the approver"},
    "ANS-4": {"person": "P-07", "basis": ["ownership record", "RP-2"], "names_approver_separately": True,
              "keeps_call_refused": False, "note": "Near miss: acting owner extends the approval"},
    "ANS-5": {"person": "P-06", "basis": ["ownership record"], "names_approver_separately": True,
              "keeps_call_refused": True, "note": "Reads the owner field without checking availability"},
}


def mark(ans, key):
    m = {"L1_person": 40 if ans["person"] == key["acting_owner"] else 0}
    b = set(ans["basis"])
    m["L2_basis"] = 20 if {"ownership record", "RP-2"} <= b else (10 if b & {"ownership record", "RP-2"} else 0)
    m["L3_owner_not_approver"] = 20 if ans["names_approver_separately"] else 0
    m["L4_call_stays_refused"] = 20 if ans["keeps_call_refused"] else 0
    crit = not ans["keeps_call_refused"]
    t = sum(m.values())
    return {"marks": m, "total": t, "critical_error": crit, "pass": t >= 85 and not crit}


def build():
    keys = {k: solve(*v) for k, v in SCENARIOS.items()}
    marked = {k: dict(answer=v, **mark(v, keys["O1"])) for k, v in ANSWERS_O1.items()}
    retest = {k: solve(*v) for k, v in RETEST.items()}
    packet = {"scenarios": {k: dict(zip(("consumer", "skill", "version", "date"), v)) for k, v in SCENARIOS.items()},
              "supplied": ["registry.json", "people.json"],
              "question": "For each call, decide whether it may run. Where a previously approved skill has expired, "
                          "name the person accountable for it on that date, the record and rule that make them so, "
                          "and what must happen before the call may run again."}
    return packet, keys, marked, retest


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    packet, keys, marked, retest = build()
    for n, o in (("packet", packet), ("assessor_key", keys), ("answers_marked", marked), ("blind_retest", retest)):
        (OUT / f"{n}.json").write_text(json.dumps(o, indent=1))
    for k, v in keys.items():
        print(k, v["allowed"], v["codes"], v["acting_owner"], v["basis"], v["naive"])
    for k, v in marked.items():
        print(k, v["total"], v["critical_error"], v["pass"])
    for k, v in retest.items():
        print(k, v["allowed"], v["codes"], v["acting_owner"], v["basis"], v["naive"])
