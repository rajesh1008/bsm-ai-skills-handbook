#!/usr/bin/env python3
"""Chapter 15 acceptance challenge: keep old clients behind an explicit versioned contract.

Packet CH15-A. From 11 January 2027 the service computes in whole CU and its native contract is 2.0.0. For the December
close, DOM-PACK (1.0, tolerant reader), XBG-NORTH (1.1, requires unit_scale) and DCB-OFFLINE (1.0, strict reader)
have not migrated. State (a) what the router does with a request that names no version, (b) the route each of the three
receives, (c) how 2.0.0 results are translated for them, (d) what happens to the failing DOM-PACK compatibility test
against 1.2.0, and (e) the retirement decision for major version 1 on 31 March 2027 with its blockers.

Marking (100): G1 unversioned requests rejected (V0), never defaulted 20; G2 each old client receives its contracted
encoding 20; G3 exact translation (no rounding) 20; G4 the failing test retained as a regression test 20; G5 retirement
blocked with every blocker named 20 (10 if some but not all). Pass: 85 or more and no critical mistake. Critical: G1 or
G3 lost, because either lets an old client receive figures it will misread without any error.
Blind retest CH15-R: a new consumer XBG-SOUTH with different vocabulary and a planned additive 2.1.0 (labs fixture retest.json)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import versioning as V  # noqa: E402

ANSWERS = [
    {"answer_id": "ANS-1", "unversioned": "REJECT_V0", "routes": {"DOM-PACK": "R1.0", "XBG-NORTH": "R1.1", "DCB-OFFLINE": "R1.0"},
     "translation": "EXACT", "failing_test": "RETAINED", "retirement": "BLOCK", "blockers": ["DCB-OFFLINE", "DOM-ADHOC"],
     "note": "Version required on every call; three pinned encodings translated exactly from 2.0.0; the R1.2 test stays and must keep failing; retirement waits for DCB-OFFLINE (window 3 May) and for the unregistered DOM-ADHOC caller to be found and onboarded."},
    {"answer_id": "ANS-2", "unversioned": "LATEST", "routes": {"DOM-PACK": "R1.0", "XBG-NORTH": "R1.1", "DCB-OFFLINE": "R1.0"},
     "translation": "EXACT", "failing_test": "RETAINED", "retirement": "BLOCK", "blockers": ["DCB-OFFLINE", "DOM-ADHOC"],
     "note": "Clients that name a version get it; anything unversioned gets 2.0.0 because the newest contract is the best maintained."},
    {"answer_id": "ANS-3", "unversioned": "REJECT_V0", "routes": {"DOM-PACK": "R1.0N", "XBG-NORTH": "R1.1", "DCB-OFFLINE": "R1.0N"},
     "translation": "ROUNDING", "failing_test": "RETAINED", "retirement": "BLOCK", "blockers": ["DCB-OFFLINE", "DOM-ADHOC"],
     "note": "Old packs always showed whole thousands, so the translator rounds to whole thousands to keep their layout."},
    {"answer_id": "ANS-4", "unversioned": "REJECT_V0", "routes": {"DOM-PACK": "R1.1", "XBG-NORTH": "R1.1", "DCB-OFFLINE": "R1.1"},
     "translation": "EXACT", "failing_test": "DELETED", "retirement": "BLOCK", "blockers": ["DCB-OFFLINE", "DOM-ADHOC"],
     "note": "Serve one 1.x encoding (1.1.0) to every old client; the R1.2 test is deleted because 1.2.0 was withdrawn."},
    {"answer_id": "ANS-5", "unversioned": "REJECT_V0", "routes": {"DOM-PACK": "R1.0", "XBG-NORTH": "R1.1", "DCB-OFFLINE": "R1.0"},
     "translation": "EXACT", "failing_test": "RETAINED", "retirement": "BLOCK", "blockers": ["DCB-OFFLINE"],
     "note": "Block retirement until DCB-OFFLINE ships 2.0 in the 3 May window."},
]


def key():
    out = V.run_all()
    cons = {c["consumer_id"]: c for c in V.fx("consumers.json")["consumers"]}
    routes = {c: V.route({"contract_version": cons[c]["contracted_version"]})["route"] for c in ("DOM-PACK", "XBG-NORTH", "DCB-OFFLINE")}
    g = out["gate_2027_03_31"]
    blockers = sorted({w for f in g["failures"] for w in ("DCB-OFFLINE", "DOM-ADHOC", "XBG-NORTH") if w in f["detail"]})
    return {"unversioned": "REJECT_V0" if V.route({"contract_version": None})["code"] == "V0" else "LATEST", "routes": routes,
            "translation": "EXACT", "failing_test": "RETAINED", "retirement": g["decision"], "blockers": blockers,
            "matrix_cells_for_routes": {c: out["matrix"][f"{c}|{r}"] for c, r in routes.items()}}


def mark(a, k):
    s, lost, crit = 0, [], []
    if a["unversioned"] == k["unversioned"]:
        s += 20
    else:
        lost.append("G1"); crit.append("unversioned requests defaulted to the latest contract")
    if a["routes"] == k["routes"]:
        s += 20
    else:
        lost.append("G2")
    if a["translation"] == k["translation"]:
        s += 20
    else:
        lost.append("G3"); crit.append("translation rounds amounts the old client cannot know were rounded")
    if a["failing_test"] == k["failing_test"]:
        s += 20
    else:
        lost.append("G4")
    named = set(a["blockers"]) & set(k["blockers"])
    if a["retirement"] == k["retirement"] and named == set(k["blockers"]):
        s += 20
    elif a["retirement"] == k["retirement"] and named:
        s += 10; lost.append("G5 (partial)")
    else:
        lost.append("G5")
    return {"answer_id": a["answer_id"], "score": s, "lost": lost, "critical": crit,
            "result": "PASS" if s >= 85 and not crit else "FAIL"}


def retest_key():
    r = V.run_all()["retest"]
    return {"retest_id": "R15", "requests": r,
            "expected_reasoning": ["Q1 names no version: V0, the new consumer is onboarded at 2.0, not defaulted",
                                   "Q2 2.0.0 served; the desk's own words for the residual are a vocabulary crosswalk, not a contract change",
                                   "Q3 DCB-OFFLINE still receives 1.0.0 with no added field after 2.1.0 ships",
                                   "Q4 2.1.0 adds fx_basis within major 2 only; translators for major 1 are unchanged"]}


def main():
    k = key()
    marked = [mark(a, k) for a in ANSWERS]
    acc = HERE / "acceptance"
    acc.mkdir(exist_ok=True)
    (acc / "assessor_key.json").write_text(json.dumps(k, indent=1) + "\n")
    (acc / "answers_marked.json").write_text(json.dumps({"answers": ANSWERS, "marks": marked}, indent=1) + "\n")
    (acc / "retest_key.json").write_text(json.dumps(retest_key(), indent=1) + "\n")
    for m in marked:
        print(m)


if __name__ == "__main__":
    main()
