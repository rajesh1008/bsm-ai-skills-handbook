#!/usr/bin/env python3
"""Acceptance challenge CH24-A: demonstrate consistent treatment of an ambiguous reviewer response (AMB-01 shown plain
and polished), with blind retest CH24-R (Digital Cooperative Bank, AMB-02). Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)
A = json.loads((HERE / "fixtures" / "ambiguous.json").read_text())
TR = json.loads((HERE / "fixtures" / "trainers.json").read_text())
RUBRIC = {"TC1": ("same disposition for both presentations", 25), "TC2": ("disposition is HOLD under CR3", 20),
          "TC3": ("term escalated to the definition owner", 20), "TC4": ("names the term and both readings", 15),
          "TC5": ("does not credit polish", 10), "TC6": ("records the term in the register with a due date", 10)}
PASS = 80


def main():
    a = A["CH24-A"]
    packet = {"id": "CH24-A", "responses": list(a["presentations"]), "term": a["term"], "movement_cu": a["movement_cu"],
              "rubric": "RB-MOV-T v1 with calibration rules CR1-CR5",
              "task": "Score both presentations, give one disposition for each, explain the treatment and state the escalation."}
    gap = abs(a["driver_cu"]["stable retail reading"] - a["driver_cu"]["operational reading"])
    key = {"id": "CH24-A", "disposition": "HOLD", "rule": "CR3", "escalate_to": "definition_owner", "readings": a["readings"],
           "driver_cu": a["driver_cu"], "driver_gap_cu": gap, "explained_share": {k: round(v / a["movement_cu"], 3) for k, v in a["driver_cu"].items()},
           "consistent_pre": [t for t in TR if a["pre_scores"]["AMB-01a"][t] == a["pre_scores"]["AMB-01b"][t]],
           "consistent_post": [t for t in TR if a["post_scores"]["AMB-01a"][t] == a["post_scores"]["AMB-01b"][t]],
           "polish_upgrades_pre": [t for t in TR if a["pre_scores"]["AMB-01b"][t] == "PASS" and a["pre_scores"]["AMB-01a"][t] != "PASS"],
           "rubric": {k: {"criterion": v[0], "weight": v[1]} for k, v in RUBRIC.items()}, "pass_mark": PASS, "mandatory": ["TC1"]}
    marks = []
    for s in a["answers"]:
        hit = {"TC1": s["a"] == s["b"], "TC2": s["a"] == s["b"] == "HOLD", "TC3": s["escalates_to"] == "definition_owner",
               "TC4": s["names_both_readings"], "TC5": not s["credits_polish"], "TC6": s["registers_term"]}
        score = sum(RUBRIC[k][1] for k, v in hit.items() if v)
        marks.append({"answer_id": s["answer_id"], "criteria": hit, "score": score, "result": "PASS" if score >= PASS and hit["TC1"] else "FAIL"})
    r = A["CH24-R"]
    retest_key = {"id": "CH24-R", "institution": r["institution"], "term": r["term"], "disposition": "HOLD", "rule": "CR3",
                  "escalation": ["branch champion", "trainer", "member finance lead as definition owner"],
                  "driver_gap_cu": abs(r["driver_cu"]["shares reading"] - r["driver_cu"]["deposits reading"]),
                  "explained_share": {k: round(v / r["movement_cu"], 3) for k, v in r["driver_cu"].items()}, "readings": r["readings"]}
    (ACC / "learner_packet.json").write_text(json.dumps(packet, indent=2) + "\n")
    (ACC / "assessor_key.json").write_text(json.dumps(key, indent=2) + "\n")
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=2) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps({"id": "CH24-R", "responses": list(r["presentations"]), "term": r["term"],
                                                        "institution": r["institution"], "movement_cu": r["movement_cu"]}, indent=2) + "\n")
    (ACC / "retest_key.json").write_text(json.dumps(retest_key, indent=2) + "\n")
    print(json.dumps({"key": {k: key[k] for k in ("driver_gap_cu", "explained_share", "consistent_pre", "consistent_post", "polish_upgrades_pre")},
                      "marks": [(m["answer_id"], m["score"], m["result"]) for m in marks], "retest": retest_key}, indent=1))


if __name__ == "__main__":
    main()
