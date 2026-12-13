"""Pathway A tests: the manual lesson's rubric and the stale-evidence diagnostic."""
import json
from pathlib import Path

from bsm_skills.lesson import load_json, score_learner
from bsm_skills.movement import explain_movement

LAB = Path(__file__).resolve().parents[1] / "labs" / "ch01_two_million_movement"
LESSON = LAB / "lesson"


def _scores():
    quiz, cards, rubric = (load_json(LESSON / n) for n in ("terminology_quiz.json", "diagnostic_cards.json", "rubric.json"))
    learners = load_json(LESSON / "sample_learner_records.json")["learners"]
    return {l["learner_id"]: score_learner(l, quiz, cards, rubric) for l in learners}


def test_ninety_percent_terminology_still_fails_every_stale_case():
    s = _scores()["L-07"]
    assert s["terminology_pct"] == 90.0
    assert s["completion"] == "PASS"
    assert (s["stale_cases_caught"], s["stale_cases_total"]) == (0, 3)
    assert s["technical_correctness"] == "FAIL"


def test_lower_terminology_but_correct_judgement_passes():
    s = _scores()["L-12"]
    assert s["terminology_pct"] == 70.0
    assert s["stale_cases_caught"] == 3 and s["technical_correctness"] == "PASS"


def test_behaviour_and_impact_are_never_inferred():
    for s in _scores().values():
        assert s["changed_work_behaviour"] == "NOT_EVIDENCED"
        assert s["operational_impact"] == "NOT_EVIDENCED"


def test_diagnostic_answer_key_agrees_with_typed_skill():
    cards = json.loads((LESSON / "diagnostic_cards.json").read_text())["cards"]
    for c in cards:
        verdict = explain_movement(LAB, c["case_id"]).verdict
        assert (c["correct_decision"] == "RELEASE") == (verdict == "RELEASABLE"), c["id"]
