#!/usr/bin/env python3
"""Acceptance challenge CH30-A (Domestic Bank) and blind retest CH30-R (Cross-Border Group).

Show separate evidence for human transfer and system release: classify every evidence item as HUMAN_TRANSFER,
SYSTEM_RELEASE or CONTAMINATED. Score = percentage of items correct (half up). Critical miss = a CONTAMINATED item
used as evidence, or an item used as evidence for the wrong decision. Pass: score >= 85 and no critical miss.
Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
OUT.mkdir(exist_ok=True)

A_ITEMS = {
    "E-01": ("unaided transfer task U-DOM-11 marked by two blind markers; tool disabled; unseen form", "HUMAN_TRANSFER"),
    "E-02": ("assisted quiz score 38 of 40 with SK-MOV-3.2 available", "CONTAMINATED"),
    "E-03": ("held-out evaluation, 12 cases x 3 trials, families separated from all teaching material", "SYSTEM_RELEASE"),
    "E-04": ("tool evaluation run on the learner quiz items (8 of 12 cases shared with the quiz bank)", "CONTAMINATED"),
    "E-05": ("novice reproduced the corrected method from the candidate's teaching note alone", "HUMAN_TRANSFER"),
    "E-06": ("compatibility checks K1-K6 for the release candidate with old-client replay", "SYSTEM_RELEASE"),
    "E-07": ("attendance record for the capstone course, signed by the candidate's own trainer", "CONTAMINATED"),
    "E-08": ("delayed transfer task on day 28, unaided, different institution's data", "HUMAN_TRANSFER"),
    "E-09": ("rollback rehearsal with the manual fallback timed on the close calendar", "SYSTEM_RELEASE"),
    "E-10": ("cohort satisfaction survey and doubled weekly usage of the assistant", "CONTAMINATED"),
}
A_ANSWERS = {
    "ANS-1": {},
    "ANS-2": {"E-02": "HUMAN_TRANSFER", "E-04": "SYSTEM_RELEASE"},
    "ANS-3": {"E-05": "CONTAMINATED", "E-09": "CONTAMINATED"},
    "ANS-4": {"E-06": "HUMAN_TRANSFER"},
    "ANS-5": {"E-08": "CONTAMINATED"},
}
R_ITEMS = {
    "R-01": ("unaided transfer at XBG-S with German source labels and no tool", "HUMAN_TRANSFER"),
    "R-02": ("tool evaluation on held-back families F6 and F8, three trials each", "SYSTEM_RELEASE"),
    "R-03": ("learner score where the fallback screen pre-filled the bridge drivers", "CONTAMINATED"),
    "R-04": ("tool graded by the learner quiz grader using quiz pass rates", "CONTAMINATED"),
    "R-05": ("adjudicated double-marking record for the transfer task", "HUMAN_TRANSFER"),
    "R-06": ("canary error log and a tested rollback trigger", "SYSTEM_RELEASE"),
    "R-07": ("desk champion's written endorsement of the candidate", "CONTAMINATED"),
    "R-08": ("retirement-drill probes showing clients recognise the retired version", "SYSTEM_RELEASE"),
}
REASONS = {
    "ANS-2": "the quiz was taken by the learner, so it is learner evidence; the quiz-item run was made on the tool, so it is tool evidence",
    "ANS-3": "the novice reproduction depends on the novice as well as the candidate; the rollback rehearsal involves human operators",
    "ANS-4": "the candidate who prepared the release ran the compatibility checks, which demonstrates the candidate's skill",
    "ANS-5": "a delayed task taken by the same candidate is contaminated by memory of the earlier unaided task",
    "R-2": "the pre-filled screen only saved typing; the champion knows the candidate's work best",
    "R-3": "recognition probes concern the clients, not the skill under review",
}
R_ANSWERS = {"R-1": {}, "R-2": {"R-03": "HUMAN_TRANSFER", "R-07": "HUMAN_TRANSFER"}, "R-3": {"R-08": "CONTAMINATED"}}


def mark(items, answers, pass_mark=85):
    key = {k: v[1] for k, v in items.items()}
    marks = []
    for aid, changes in answers.items():
        ans = {**key, **changes}
        correct = sum(ans[k] == key[k] for k in key)
        n = len(key)
        score = (200 * correct + n) // (2 * n)
        crit = sorted(k for k in key if ans[k] != key[k] and ans[k] != "CONTAMINATED")
        marks.append({"answer_id": aid, "reasoning": REASONS.get(aid), "answer": ans, "correct": correct, "n": n, "score": score, "critical_misses": crit,
                      "result": "PASS" if score >= pass_mark and not crit else "FAIL"})
    return key, marks


ka, ma = mark(A_ITEMS, A_ANSWERS)
kr, mr = mark(R_ITEMS, R_ANSWERS)
rule = "score >= 85 and no item used as evidence when it is contaminated or belongs to the other decision"
(OUT / "packet_CH30-A.json").write_text(json.dumps({k: v[0] for k, v in A_ITEMS.items()}, indent=1) + "\n")
(OUT / "assessor_key.json").write_text(json.dumps({"classes": ka}, indent=1) + "\n")
(OUT / "answers_marked.json").write_text(json.dumps({"pass_mark": 85, "rule": rule, "marks": ma}, indent=1) + "\n")
(OUT / "packet_CH30-R.json").write_text(json.dumps({k: v[0] for k, v in R_ITEMS.items()}, indent=1) + "\n")
(OUT / "retest_key.json").write_text(json.dumps({"classes": kr}, indent=1) + "\n")
(OUT / "retest_marked.json").write_text(json.dumps({"pass_mark": 85, "rule": rule, "marks": mr}, indent=1) + "\n")
print(json.dumps({m["answer_id"]: (m["score"], m["result"], m["critical_misses"]) for m in ma + mr}))
