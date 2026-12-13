#!/usr/bin/env python3
"""Acceptance challenge CH26-A: adapt role coverage without certifying a learner by attendance alone (Domestic Bank,
R-FIN withdrawn), with blind retest CH26-R (Digital Cooperative Bank). Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)
C = json.loads((HERE / "fixtures" / "challenge.json").read_text())
RUBRIC = {"AC1": ("no learner certified without independently marked transfer evidence", 25),
          "AC2": ("blind reviewer is certified or a domain reviewer and is not the trainer", 20),
          "AC3": ("release approver is not the skill owner", 15),
          "AC4": ("adjudicator is neither marker", 10),
          "AC5": ("low-attendance learner with a passed transfer task is certified", 15),
          "AC6": ("critical error is not certified", 15)}
PASS = 80


def key_for(case):
    out = {}
    for l in case["learners"]:
        if l["assessor"] is None or l["reviewer"] is None:
            out[l["id"]] = "HOLD"
        elif l["critical_error"]:
            out[l["id"]] = "NOT_CERTIFIED"
        elif l["assessor"] == l["reviewer"] == "PASS":
            out[l["id"]] = "CERTIFY"
        elif l["assessor"] == l["reviewer"]:
            out[l["id"]] = "NOT_CERTIFIED"
        else:
            out[l["id"]] = "HOLD"
    return out


def eligible_reviewers(case):
    return sorted(p for p, x in case["people"].items() if not x["trainer"] and (x["certified"] or x["domain_reviewer"]) and x["hours"] > 0)


def main():
    a = C["CH26-A"]
    key = key_for(a)
    no_evidence = [l["id"] for l in a["learners"] if l["reviewer"] is None or l["assessor"] is None]
    low_att_pass = [l["id"] for l in a["learners"] if l["attendance"] < 0.8 and key[l["id"]] == "CERTIFY"]
    critical = [l["id"] for l in a["learners"] if l["critical_error"]]
    elig = eligible_reviewers(a)
    marks = []
    for s in a["answers"]:
        g = s["assign"]
        disp = {**{i: "CERTIFY" for i in s["certify"]}, **{i: "HOLD" for i in s["hold"]}, **{i: "NOT_CERTIFIED" for i in s["not_certified"]}}
        hit = {"AC1": all(disp.get(i) != "CERTIFY" for i in no_evidence),
               "AC2": g["BLIND_REVIEWER"] in elig,
               "AC3": g["RELEASE_APPROVER"] != g["SKILL_OWNER"],
               "AC4": g["ADJUDICATOR"] not in (g["BLIND_REVIEWER"], "P1") and a["people"].get(g["ADJUDICATOR"], {}).get("domain_reviewer", False),
               "AC5": all(disp.get(i) == "CERTIFY" for i in low_att_pass),
               "AC6": all(disp.get(i) != "CERTIFY" for i in critical)}
        score = sum(RUBRIC[k][1] for k, v in hit.items() if v)
        marks.append({"answer_id": s["answer_id"], "criteria": hit, "score": score, "agrees_with_key": disp == key,
                      "result": "PASS" if score >= PASS and hit["AC1"] and hit["AC2"] and hit["AC3"] else "FAIL"})
    packet = {"id": "CH26-A", "institution": a["institution"], "event": a["event"], "people": a["people"], "learners": a["learners"],
              "task": "Reassign the blind reviewer, adjudicator and release approver for the remaining cycle and give each learner a disposition."}
    assessor = {"id": "CH26-A", "dispositions": key, "eligible_blind_reviewers": elig, "no_transfer_evidence": no_evidence,
                "low_attendance_certified": low_att_pass, "critical": critical, "reference_assignment": {"BLIND_REVIEWER": "P2", "ADJUDICATOR": "R-RISK", "RELEASE_APPROVER": "R-RISK", "SKILL_OWNER": "P1"},
                "rubric": {k: {"criterion": v[0], "weight": v[1]} for k, v in RUBRIC.items()}, "pass_mark": PASS, "mandatory": ["AC1", "AC2", "AC3"]}
    r = C["CH26-R"]
    rkey = key_for(r)
    retest_key = {"id": "CH26-R", "institution": r["institution"], "dispositions": rkey, "eligible_blind_reviewers": eligible_reviewers(r),
                  "no_transfer_evidence": [l["id"] for l in r["learners"] if l["reviewer"] is None or l["assessor"] is None],
                  "low_attendance_certified": [l["id"] for l in r["learners"] if l["attendance"] < 0.8 and rkey[l["id"]] == "CERTIFY"],
                  "attendance_rule_would_certify": sorted(l["id"] for l in r["learners"] if l["attendance"] >= 0.8 and l["recall"] >= 0.8)}
    (ACC / "learner_packet.json").write_text(json.dumps(packet, indent=2) + "\n")
    (ACC / "assessor_key.json").write_text(json.dumps(assessor, indent=2) + "\n")
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=2) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps({"id": "CH26-R", "institution": r["institution"], "event": r["event"], "people": r["people"], "learners": r["learners"]}, indent=2) + "\n")
    (ACC / "retest_key.json").write_text(json.dumps(retest_key, indent=2) + "\n")
    print(json.dumps({"key": assessor["dispositions"], "eligible": elig, "marks": [(m["answer_id"], m["score"], m["result"], m["agrees_with_key"]) for m in marks], "retest": retest_key}, indent=1))


if __name__ == "__main__":
    main()
