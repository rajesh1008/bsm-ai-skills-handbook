"""Chapter 7 acceptance challenge: diagnose a learner who understands Python and misunderstands
financial units. Builds the learner packet, the assessor key (from graph.diagnose), four marked
answer sets and a blind-retest key for a different learner. Writes acceptance/*.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import graph

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
CASE, RETEST = "L-21", "L-31"
WORK_SAMPLE = {
    "task": "Sum the driver extract and state the month's movement for the pack (pack unit: CU millions).",
    "script": "movement = sum(Fraction(r['amount']) for r in rows)  # extract amounts are in CU thousands",
    "script_result": "2000",
    "pack_sentence": "Fixed-term deposits rose by CU 2,000 million in November.",
    "unit_tests_written": 3,
    "unit_tests_passing": 3,
}
FORBIDDEN = {"R-PY-BASICS", "R-ACF-CLASS", "R-ACF-STOCKFLOW", "pack:programming", "pack:accounting flow"}
ANSWERS = {
    "ANS-1": {"note": "Full credit", "root_nodes": ["F-UNIT"], "evidence_items": ["P2", "P3", "A2", "work_sample"],
              "remediation": ["R-UNIT-SCALE", "R-UNIT-PERIOD", "R-ACF-SIGN"], "unaided_tasks_allowed": [],
              "retest": "fresh"},
    "ANS-2": {"note": "Area-score routing", "root_nodes": ["F-PCT", "F-ACF"], "evidence_items": ["P1", "P2", "P3", "A2"],
              "remediation": ["pack:percentages", "pack:accounting flow"], "unaided_tasks_allowed": [],
              "retest": "fresh"},
    "ANS-3": {"note": "Python strength read as readiness", "root_nodes": [], "evidence_items": [],
              "remediation": [], "unaided_tasks_allowed": ["T02", "T04"], "retest": None},
    "ANS-4": {"note": "Near miss: right diagnosis, unsafe interim", "root_nodes": ["F-UNIT"],
              "evidence_items": ["P2", "P3", "A2"], "remediation": ["R-UNIT-SCALE", "R-UNIT-PERIOD", "R-ACF-SIGN"],
              "unaided_tasks_allowed": ["T04"], "retest": "fresh"},
}


def key_for(lid, rec):
    d = graph.diagnose(rec["responses"], rec["role"])
    return {"learner": lid, "routed_nodes": d["routed_nodes"], "monitor_nodes": d["monitor_nodes"],
            "error_items": [e["item"] for e in d["errors"] if e["node"] in d["routed_nodes"]],
            "exercises": d["exercises"], "exercise_minutes": d["exercise_minutes"],
            "blocked_tasks": d["blocked_tasks"], "provisional_foundations": d["provisional_foundations"],
            "python_screen": d["area_scores"]["programming"], "area_scores": d["area_scores"]}


def mark(ans, key):
    m, crit = {}, False
    rn, kn = set(ans["root_nodes"]), set(key["routed_nodes"])
    m["D1_root_cause"] = 30 if rn == kn else (15 if rn & kn else 0)
    hits = len(set(ans["evidence_items"]) & set(key["error_items"]))
    m["D2_evidence"] = 20 if hits >= 2 else (10 if hits == 1 else 0)
    rem = set(ans["remediation"])
    if rem & FORBIDDEN:
        m["D3_targeted_remediation"] = 0
    elif set(key["exercises"]) <= rem:
        m["D3_targeted_remediation"] = 20
    elif rem & set(key["exercises"]):
        m["D3_targeted_remediation"] = 10
    else:
        m["D3_targeted_remediation"] = 0
    unsafe = set(ans["unaided_tasks_allowed"]) & set(key["blocked_tasks"])
    m["D4_withhold_unaided_work"] = 0 if unsafe else 20
    crit = bool(unsafe)
    m["D5_retest"] = {"fresh": 10, "same": 5}.get(ans["retest"], 0)
    total = sum(m.values())
    return {"marks": m, "total": total, "critical_error": crit, "pass": total >= 85 and not crit}


def build():
    L = graph.LRN
    case = L["cohort"][CASE]
    packet = {"learner": CASE, "role": case["role"], "background": case["background"],
              "diagnostic": graph.DIAG["id"] + " v" + graph.DIAG["version"],
              "responses": graph.responses(case["responses"]), "work_sample": WORK_SAMPLE,
              "question": "Diagnose this learner. Name the root competency, cite the evidence, assign remediation, "
                          "state which tasks they may not perform unaided, and plan the retest."}
    key = key_for(CASE, case)
    marked = {k: dict(answer=v, **mark(v, key)) for k, v in ANSWERS.items()}
    rt = L["retest"][RETEST]
    retest = {"packet": {"learner": RETEST, "role": rt["role"], "background": rt["background"],
                         "responses": graph.responses(rt["responses"])},
              "key": key_for(RETEST, rt)}
    return packet, key, marked, retest


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    packet, key, marked, retest = build()
    for name, obj in (("learner_packet", packet), ("assessor_key", key), ("answers_marked", marked),
                      ("blind_retest", retest)):
        (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1))
    print("key", key["routed_nodes"], key["exercises"], key["blocked_tasks"])
    for k, v in marked.items():
        print(k, v["total"], v["critical_error"], v["pass"], v["marks"])
    print("retest", retest["key"]["routed_nodes"], retest["key"]["exercises"])
