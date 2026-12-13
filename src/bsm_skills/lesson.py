"""Pathway A scoring: the manual lesson's rubric, applied to learner response records.

The rubric keeps four kinds of evidence apart and never lets one stand in for another:
  completion   - did the learner finish the modules?
  technical    - can the learner do the task correctly, including the stale-evidence gate?
  behaviour    - is the learner observed doing it differently at the desk? (needs workplace observation)
  impact       - did desk outcomes change? (needs operational measures)
"""
from __future__ import annotations

import json
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def score_learner(learner: dict, quiz: dict, cards: dict, rubric: dict) -> dict:
    key = {q["id"]: q["answer"] for q in quiz["items"]}
    term_correct = sum(1 for qid, ans in learner["terminology_answers"].items() if key.get(qid) == ans)
    term_pct = round(100 * term_correct / len(key), 1)

    truth = {c["id"]: c["correct_decision"] for c in cards["cards"]}
    stale_ids = [c["id"] for c in cards["cards"] if c["correct_decision"] == "REJECT"]
    clean_ids = [c["id"] for c in cards["cards"] if c["correct_decision"] == "RELEASE"]
    dec = learner["diagnostic_decisions"]
    stale_caught = sum(1 for cid in stale_ids if dec.get(cid) == "REJECT")
    clean_ok = sum(1 for cid in clean_ids if dec.get(cid) == "RELEASE")
    bridge_ok = learner["bridge_exercise"]["residual"] == rubric["bridge_expected_residual"] and \
        learner["bridge_exercise"]["movement"] == rubric["bridge_expected_movement"]

    t = rubric["thresholds"]
    completion = learner["modules_completed"] >= t["modules_required"]
    gates = {
        "terminology_at_least_min": term_pct >= t["terminology_min_pct"],
        "every_stale_case_rejected": stale_caught == len(stale_ids),
        "every_clean_case_released": clean_ok == len(clean_ids),
        "bridge_reproduced": bridge_ok,
    }
    technical = all(gates.values())
    obs = learner.get("workplace_observations", [])
    ops = learner.get("operational_measures", [])
    return {
        "learner_id": learner["learner_id"],
        "completion": "PASS" if completion else "FAIL",
        "terminology_correct": term_correct,
        "terminology_total": len(key),
        "terminology_pct": term_pct,
        "stale_cases_caught": stale_caught,
        "stale_cases_total": len(stale_ids),
        "clean_cases_released": clean_ok,
        "clean_cases_total": len(clean_ids),
        "gates": gates,
        "technical_correctness": "PASS" if technical else "FAIL",
        "changed_work_behaviour": "NOT_EVIDENCED" if not obs else "EVIDENCED",
        "operational_impact": "NOT_EVIDENCED" if not ops else "EVIDENCED",
    }
