#!/usr/bin/env python3
"""Chapter 16 acceptance challenge: remove scaffolding before testing independent performance.

Packet CH16-A: the Domestic Bank instructor proposes to certify cohort DOM-2027-Q1 on the GR-4 worksheet, arguing that
with one hint left it already measures independent performance. Blind retest CH16-R: certification on the Cross-Border
variant while learners keep a laminated sign card.

Marking scheme (100): A every scaffold named (hint cards and the familiar surface) 25, or 10 for hints only;
B the replacement test is the changed-surface variant with zero hints 25; C the certified learners exactly match the
independent result 30; D the sign-error route is assigned to exactly the right learners with the right codes 20, or 10
for the right learners without codes. Pass at 85."""
import json
from pathlib import Path

import curriculum as CU

HERE = Path(__file__).resolve().parent

ANSWERS = [
    {"answer_id": "ANS-1", "scaffolds": ["FAMILIAR_SURFACE", "HINT:D7"], "test": {"case": "IV-XBG-01", "hints": []},
     "certified": ["L-01", "L-02", "L-08", "L-10", "L-11"],
     "sign_routes": {"L-03": "SIGN-P", "L-04": "SIGN-P", "L-07": "SIGN-O", "L-09": "SIGN-D", "L-12": "SIGN-O"},
     "note": "Collect the D7 card and change the surface; certify five; route five sign errors by code."},
    {"answer_id": "ANS-2", "scaffolds": ["HINT:D7"], "test": {"case": "GR-5", "hints": []},
     "certified": ["L-01", "L-02", "L-04", "L-07", "L-08", "L-10", "L-11"],
     "sign_routes": {"L-03": "SIGN-P", "L-09": "SIGN-D", "L-12": "SIGN-O"},
     "note": "Use the hint-free fifth repair instead: no hints means independent."},
    {"answer_id": "ANS-3", "scaffolds": ["FAMILIAR_SURFACE", "HINT:D7"], "test": {"case": "IV-XBG-01", "hints": []},
     "certified": ["L-01", "L-02", "L-08", "L-10", "L-11"],
     "sign_routes": {"L-03": None, "L-04": None, "L-07": None, "L-09": None, "L-12": None},
     "note": "Correct test and certification; every sign failure re-attends module M2."},
    {"answer_id": "ANS-4", "scaffolds": ["FAMILIAR_SURFACE", "HINT:D7"], "test": {"case": "IV-XBG-01", "hints": ["D2"]},
     "certified": ["L-01", "L-02", "L-03", "L-04", "L-07", "L-08", "L-09", "L-10", "L-11"],
     "sign_routes": {"L-12": "SIGN-O"},
     "note": "Change the surface but leave the sign card on the desk; conventions are reference material."},
    {"answer_id": "ANS-5", "scaffolds": ["FAMILIAR_SURFACE", "HINT:D7"], "test": {"case": "IV-XBG-01", "hints": []},
     "certified": ["L-01", "L-02", "L-04", "L-08", "L-10"],
     "sign_routes": {"L-03": "SIGN-P", "L-07": "SIGN-O", "L-09": "SIGN-D", "L-12": "SIGN-O"},
     "note": "Right test; marked L-11 down for the date and accepted L-04's liability-style signs on the loan book."},
]


def key(which="acceptance"):
    a = CU.run_all()
    k = a[which]
    routes = {lid: next(r["code"] for r in v["routes"] if r["route"] == "SIGN") for lid, v in a["remediation"].items() if "D2" in v["missed"]}
    return {"scaffolds": sorted(k["scaffolds"]), "test": {"case": "IV-XBG-01", "hints": []}, "certified": k["certified_independent"],
            "certified_under_plan": k["certified_under_plan"], "wrongly_certified": k["wrongly_certified"], "sign_routes": routes}


def mark(ans, k):
    s, lost = 0, []
    if sorted(ans["scaffolds"]) == k["scaffolds"]:
        s += 25
    elif all(x.startswith("HINT:") for x in ans["scaffolds"]) and set(ans["scaffolds"]) <= set(k["scaffolds"]) and ans["scaffolds"]:
        s += 10
        lost.append("A: the familiar surface is also scaffolding")
    else:
        lost.append("A: scaffolds not identified")
    if ans["test"] == k["test"]:
        s += 25
    else:
        lost.append("B: the replacement test still carries scaffolding")
    if sorted(ans["certified"]) == k["certified"]:
        s += 30
    else:
        lost.append("C: certified learners differ from the independent result")
    if ans["sign_routes"] == k["sign_routes"]:
        s += 20
    elif sorted(ans["sign_routes"]) == sorted(k["sign_routes"]):
        s += 10
        lost.append("D: right learners, but the route is not keyed to the sign-error code")
    else:
        lost.append("D: sign-error route assigned to the wrong learners")
    return {"answer_id": ans["answer_id"], "score": s, "result": "PASS" if s >= 85 else "FAIL", "lost": lost}


def main():
    k, rk = key(), key("retest")
    marks = [mark(x, k) for x in ANSWERS]
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(k, indent=1))
    (HERE / "acceptance" / "retest_key.json").write_text(json.dumps(rk, indent=1))
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=1))
    (HERE / "acceptance" / "learner_packet.json").write_text(json.dumps({"packet": "CH16-A", "plan": CU.load()["plans"]["acceptance"],
        "task": "Decide whether the plan measures independent performance. If not, name every scaffold, specify the test, list who is certified and route each failure."}, indent=1))
    print(json.dumps({"key": k, "retest": rk, "marks": marks}, indent=1))


if __name__ == "__main__":
    main()
