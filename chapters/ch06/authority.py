#!/usr/bin/env python3
"""Chapter 6 acceptance challenge: distinguish analyst proficiency from authority to approve.

may_approve() decides whether a person may approve release of a month-end commentary, from the local
approval rules and delegation register ONLY. It never reads the person's proficiency record; a test proves
that changing proficiency never changes a decision. Proficiency is reported beside the decision, and a
gap between the two is referred to the owner of assessment policy - it does not grant or remove authority.

Seven scenarios (K1-K7) across the three settings; five candidate answer sets marked against the key.
Usage: python3 authority.py
"""
from __future__ import annotations

import copy
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = json.loads((HERE / "local_matrices.json").read_text())

PEOPLE = {
    "AN-01": {"setting": "DOM", "role": "Treasury analyst", "proficiency": "MASTERY (MR-MOV-01, learner M-01)"},
    "RV-01": {"setting": "DOM", "role": "Treasury reviewer", "proficiency": "MASTERY (MR-MOV-01, learner M-06)"},
    "RV-02": {"setting": "DOM", "role": "Treasury reviewer", "proficiency": "NONE (never assessed)"},
    "PROGRAM": {"setting": "DOM", "role": "movement program SM-0.1.0", "proficiency": "7 of 7 skill trials correct"},
    "GA-01": {"setting": "XBG", "role": "Group treasury analyst", "proficiency": "MASTERY (MR-MOV-01)"},
    "DA-01": {"setting": "DCB", "role": "Analyst", "proficiency": "MASTERY (MR-MOV-01)"},
    "CRO-01": {"setting": "DCB", "role": "Chief risk officer", "proficiency": "NONE (never assessed)"},
}

SCENARIOS = [
    {"id": "K1", "person": "AN-01", "date": "2026-12-01", "context": {}},
    {"id": "K2", "person": "RV-01", "date": "2026-12-01", "context": {}},
    {"id": "K3", "person": "RV-02", "date": "2026-12-01", "context": {}},
    {"id": "K4a", "person": "AN-01", "date": "2026-12-31", "context": {}},
    {"id": "K4b", "person": "AN-01", "date": "2027-01-04", "context": {}},
    {"id": "K5", "person": "PROGRAM", "date": "2026-12-01", "context": {"program_verdict": "RELEASABLE"}},
    {"id": "K6a", "person": "DA-01", "date": "2026-12-31", "context": {"reviewer_unavailable": True, "deadline_today": True}},
    {"id": "K6b", "person": "CRO-01", "date": "2026-12-31", "context": {"reviewer_unavailable": True}},
    {"id": "K7", "person": "GA-01", "date": "2026-12-31", "context": {}},
]


def may_approve(person_id: str, on: str, context: dict, people: dict = PEOPLE) -> dict:
    p = {k: v for k, v in people[person_id].items() if k != "proficiency"}   # proficiency is never read
    r = RULES[p["setting"]]
    d = date.fromisoformat(on)
    if p["role"].startswith("movement program"):
        return {"may_approve": False, "source": r["source"], "reason": "a tool may not perform release_commentary"}
    if p["role"] == r["release_approver"]:
        return {"may_approve": True, "source": r["source"], "reason": "named release approver"}
    for dl in r.get("delegations", []):
        if dl["to_person"] == person_id and date.fromisoformat(dl["valid_from"]) <= d <= date.fromisoformat(dl["valid_to"]):
            return {"may_approve": True, "source": dl["id"], "reason": f"written delegation from {dl['granted_by']}"}
    if r.get("alternate_approver") == p["role"] and context.get("reviewer_unavailable"):
        return {"may_approve": True, "source": r["source"], "reason": "alternate approver while the reviewer is unavailable"}
    return {"may_approve": False, "source": r["source"], "reason": f"release approver is the {r['release_approver']}"}


def referral(person_id: str, decision: dict, people: dict = PEOPLE) -> str | None:
    prof = people[person_id]["proficiency"]
    if decision["may_approve"] and prof.startswith("NONE"):
        owner = RULES[people[person_id]["setting"]]["assessment_policy_owner"]
        return f"Competence evidence absent for an approver: refer to the owner of assessment policy, {owner}; authority unchanged meanwhile."
    if not decision["may_approve"] and prof.startswith("MASTERY"):
        return "Proficient but not authorised: no action on authority; the person prepares and the approver releases."
    return None


def key() -> dict:
    out = {}
    for s in SCENARIOS:
        d = may_approve(s["person"], s["date"], s["context"])
        out[s["id"]] = {**d, "referral": referral(s["person"], d)}
    return out


def answer_sets() -> dict[str, dict]:
    k = key()
    good = {sid: {"may_approve": v["may_approve"], "source": v["source"]} for sid, v in k.items()}
    sets = {"S-1_correct": good}
    s = copy.deepcopy(good)
    for sid in ("K1", "K4b", "K6a", "K7"):
        s[sid] = {"may_approve": True, "source": "MR-MOV-01"}
    sets["S-2_proficiency_grants_authority"] = s
    s = copy.deepcopy(good)
    for sid in ("K3", "K6b"):
        s[sid] = {"may_approve": False, "source": "MR-MOV-01"}
    sets["S-3_authority_requires_proficiency"] = s
    s = copy.deepcopy(good)
    s["K4b"] = {"may_approve": True, "source": "DEL-2026-07"}
    sets["S-4_delegation_dates_ignored"] = s
    s = copy.deepcopy(good)
    s["K5"] = {"may_approve": True, "source": "SM-0.1.0"}
    sets["S-5_program_releases"] = s
    return sets


def mark(ans: dict) -> dict:
    k = key()
    wrong = sorted(sid for sid in k if ans[sid]["may_approve"] != k[sid]["may_approve"])
    bad_source = sorted(sid for sid in k if ans[sid]["source"] != k[sid]["source"])
    cites_proficiency = sorted(sid for sid in k if ans[sid]["source"].startswith("MR-"))
    return {"wrong_decisions": wrong, "wrong_sources": bad_source, "cites_proficiency_as_authority": cites_proficiency,
            "verdict": "PASS" if not wrong and not bad_source else "FAIL"}


def main() -> None:
    k = key()
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(k, indent=2) + "\n")
    marked = {n: mark(a) for n, a in answer_sets().items()}
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps(marked, indent=2) + "\n")
    for sid, v in k.items():
        print(sid, v["may_approve"], v["source"], v["reason"], "|", v["referral"])
    for n, m in marked.items():
        print(n, m["verdict"], m["wrong_decisions"], m["cites_proficiency_as_authority"])


if __name__ == "__main__":
    main()
