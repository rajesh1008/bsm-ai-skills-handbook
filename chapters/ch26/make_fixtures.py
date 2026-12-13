#!/usr/bin/env python3
"""Synthetic fixtures for Chapter 26 (Delivery at different scales). Author: Rajesh Ranjan Mahapatra.
Writes the role catalogue and constraints, the multi-desk programme PRG-MT-01 at the Cross-Border Group, the small
treasury roster and three candidate designs at the Domestic Bank, learner records, the multilingual transfer of
SK-MOV-2.3, the Digital Cooperative Bank branch roster, the change ledger and the CH26-A / CH26-R challenge data."""
import json
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
FX.mkdir(exist_ok=True)


def w(name, obj):
    (FX / f"{name}.json").write_text(json.dumps(obj, indent=2) + "\n")


ROLES = {
    "TRAINER": {"basis": "fixed", "hours": None, "note": "delivers sessions; hours set by the programme format"},
    "ASSESSOR": {"basis": "per_learner", "hours": 0.75, "note": "first marker of the unaided transfer task"},
    "BLIND_REVIEWER": {"basis": "per_learner", "hours": 0.75, "note": "second marker, blind to the first mark"},
    "ADJUDICATOR": {"basis": "per_disagreement", "hours": 0.5, "note": "resolves assessor v reviewer disagreement"},
    "DEFINITION_OWNER": {"basis": "fixed", "hours": 1.0, "note": "answers escalated terms"},
    "SKILL_OWNER": {"basis": "fixed", "hours": 3.0, "note": "maintains SK-MOV and its evaluation set"},
    "RELEASE_APPROVER": {"basis": "fixed", "hours": 1.0, "note": "approves the skill version for the desk"},
}
CONSTRAINTS = {
    "C1": "the blind reviewer is not the trainer of the learners they review",
    "C2": "assessor and blind reviewer are different people",
    "C3": "release approver is not the skill owner",
    "C4": "nobody marks their own transfer task",
    "C5": "assigned hours do not exceed each person's availability",
    "C6": "the adjudicator is neither the assessor nor the blind reviewer",
    "C7": "certification rests on independently marked unaided transfer evidence, never attendance or recall alone",
    "C8": "markers are certified on the skill or are designated domain reviewers",
}
w("roles", {"roles": ROLES, "constraints": CONSTRAINTS})

# Multi-desk programme at the Cross-Border Group (the starting design)
w("multi_desk", {
    "id": "PRG-MT-01", "institution": "Cross-Border Group", "desks": 4, "learners": 24,
    "sessions": 6, "session_hours": 2.0, "trainers": 2, "assessors": 4, "blind_reviewers": 4, "champions": 4,
    "definition_owners": 1, "skill_owners": 1, "release_approvers": 1, "disagreement_rate": "1/6",
    "champion_hours_per_learner": 0.25, "calibration_raters": 6,
})

# Domestic Bank: a two-person desk plus cover staff
w("small_roster", {
    "institution": "Domestic Bank", "desk": ["P1", "P2"],
    "people": {
        "P1": {"title": "treasury desk lead (doubles as trainer)", "hours": 14.0, "certified": True, "domain_reviewer": True},
        "P2": {"title": "treasury analyst", "hours": 2.0, "certified": False, "domain_reviewer": False},
        "R-FIN": {"title": "part-time reviewer, finance control", "hours": 5.0, "certified": False, "domain_reviewer": True},
        "R-RISK": {"title": "part-time reviewer, market and liquidity risk", "hours": 3.0, "certified": False, "domain_reviewer": True},
        "HFIN": {"title": "head of finance", "hours": 1.5, "certified": False, "domain_reviewer": False},
    },
    "learners": {"L-S1": "P2", "L-S2": "F1", "L-S3": "F2", "L-S4": "O1", "L-S5": "O2"},
    "small_format": {"sessions": 4, "session_hours": 1.5},
})

w("designs", {
    "D-COPY": {"label": "copy the multi-desk programme onto the desk lead",
               "assign": {"TRAINER": "P1", "ASSESSOR": "P1", "BLIND_REVIEWER": "P1", "ADJUDICATOR": "P1",
                          "DEFINITION_OWNER": "P1", "SKILL_OWNER": "P1", "RELEASE_APPROVER": "P1"},
               "certification_rule": "attendance"},
    "D-ATT": {"label": "borrowed reviewers, certification by attendance and recall",
              "assign": {"TRAINER": "P1", "ASSESSOR": "P1", "BLIND_REVIEWER": "R-FIN", "ADJUDICATOR": "R-RISK",
                         "DEFINITION_OWNER": "HFIN", "SKILL_OWNER": "P1", "RELEASE_APPROVER": "R-RISK"},
              "certification_rule": "attendance"},
    "D-PLAY": {"label": "small-team playbook",
               "assign": {"TRAINER": "P1", "ASSESSOR": "P1", "BLIND_REVIEWER": "R-FIN", "ADJUDICATOR": "R-RISK",
                          "DEFINITION_OWNER": "HFIN", "SKILL_OWNER": "P1", "RELEASE_APPROVER": "R-RISK"},
               "certification_rule": "evidence"},
})

w("learners", [
    {"id": "L-S1", "attendance": 1.0, "recall": 0.95, "assessor": "PASS", "reviewer": "PASS", "adjudicated": None, "critical_error": False},
    {"id": "L-S2", "attendance": 1.0, "recall": 0.9, "assessor": "PASS", "reviewer": "FAIL", "adjudicated": "FAIL", "critical_error": True},
    {"id": "L-S3", "attendance": 0.5, "recall": 0.7, "assessor": "PASS", "reviewer": "PASS", "adjudicated": None, "critical_error": False},
    {"id": "L-S4", "attendance": 0.9, "recall": 0.85, "assessor": "PASS", "reviewer": "FAIL", "adjudicated": "FAIL", "critical_error": False},
    {"id": "L-S5", "attendance": 1.0, "recall": 1.0, "assessor": None, "reviewer": None, "adjudicated": None, "critical_error": False},
])
w("thresholds", {"attendance": 0.8, "recall": 0.8, "language_release_passes": 10, "language_eval_cases": 12,
                 "min_fluent_reviewers": 2, "questions_per_learner_week": "1/3", "minutes_per_question": 20})

# Transfer of one skill to a larger multilingual setting (Cross-Border Group)
w("multilingual", {
    "skill": "SK-MOV-2.3", "institution": "Cross-Border Group", "glossary_terms": 24,
    "desks": {
        "HUB": {"language": "English", "learners": 10, "fluent_reviewers": 4, "terms_mapped": 24, "eval_passes": 12, "eval_cases": 12, "critical": 0, "question_multiplier": "1", "champion_minutes": 60},
        "DESK-DE": {"language": "German", "learners": 6, "fluent_reviewers": 2, "terms_mapped": 24, "eval_passes": 11, "eval_cases": 12, "critical": 0, "question_multiplier": "5/4", "champion_minutes": 60},
        "DESK-FR": {"language": "French", "learners": 5, "fluent_reviewers": 1, "terms_mapped": 21, "eval_passes": 8, "eval_cases": 12, "critical": 1, "question_multiplier": "3/2", "champion_minutes": 30},
        "DESK-ES": {"language": "Spanish", "learners": 3, "fluent_reviewers": 0, "terms_mapped": 22, "eval_passes": 10, "eval_cases": 12, "critical": 0, "question_multiplier": "3/2", "champion_minutes": 0},
    },
})

# Digital Cooperative Bank: branches with thin reviewer coverage
w("institutions", {
    "DOM": {"name": "Domestic Bank", "learners": 5, "independent_reviewer_hours": 8.0, "format": "4 x 1.5 h task-based sessions", "trainer_hours": 6.0},
    "XBG": {"name": "Cross-Border Group", "learners": 24, "independent_reviewer_hours": 21.0, "format": "6 x 2 h sessions across four desks", "trainer_hours": 24.0},
    "DCB": {"name": "Digital Cooperative Bank", "learners": 9, "independent_reviewer_hours": 4.0, "format": "8 x 30 min task sessions with an offline tool", "trainer_hours": 4.0},
})

w("change_ledger", [
    {"item": "deterministic bridge computation", "small": "REUSE", "large": "REUSE"},
    {"item": "schema validator and semantic checker", "small": "REUSE", "large": "REUSE"},
    {"item": "certification evidence rule (C7)", "small": "REUSE", "large": "REUSE"},
    {"item": "transfer task bank and assessor key", "small": "REUSE", "large": "CONFIGURE"},
    {"item": "glossary crosswalk", "small": "REUSE", "large": "CONFIGURE"},
    {"item": "permission scopes", "small": "CONFIGURE", "large": "CONFIGURE"},
    {"item": "release thresholds", "small": "REUSE", "large": "CONFIGURE"},
    {"item": "session format", "small": "REDESIGN", "large": "CONFIGURE"},
    {"item": "role coverage", "small": "REDESIGN", "large": "CONFIGURE"},
    {"item": "blind review sourcing", "small": "REDESIGN", "large": "REDESIGN"},
    {"item": "office hours and champions", "small": "REDESIGN", "large": "CONFIGURE"},
    {"item": "evaluation sample per language", "small": "REUSE", "large": "REDESIGN"},
    {"item": "calibration statistic", "small": "REDESIGN", "large": "REUSE"},
])

# Calibration with two raters at the Domestic Bank: ten keyed exemplars from the Chapter 24 set
w("calibration_pair", {
    "items": ["KX-01", "KX-02", "KX-03", "KX-04", "KX-05", "KX-06", "KX-07", "KX-08", "KX-09", "KX-10"],
    "key": ["PASS", "FAIL", "REVISE", "FAIL", "PASS", "HOLD", "REVISE", "FAIL", "PASS", "REVISE"],
    "gate": ["", "stale source", "", "missing evidence", "", "undefined term", "", "stale source", "", ""],
    "P1": ["PASS", "PASS", "REVISE", "FAIL", "PASS", "REVISE", "REVISE", "FAIL", "PASS", "PASS"],
    "R-FIN": ["PASS", "FAIL", "REVISE", "FAIL", "REVISE", "HOLD", "REVISE", "FAIL", "PASS", "REVISE"],
})

# Acceptance challenge data
w("challenge", {
    "CH26-A": {
        "institution": "Domestic Bank", "event": "R-FIN withdrawn for the quarter-end close in week 3",
        "people": {
            "P1": {"hours": 14.0, "certified": True, "domain_reviewer": True, "trainer": True},
            "P2": {"hours": 4.0, "certified": True, "domain_reviewer": True, "trainer": False},
            "R-RISK": {"hours": 3.0, "certified": False, "domain_reviewer": True, "trainer": False},
            "HFIN": {"hours": 1.5, "certified": False, "domain_reviewer": False, "trainer": False},
        },
        "learners": [
            {"id": "L-A1", "attendance": 1.0, "recall": 0.9, "assessor": "PASS", "reviewer": "PASS", "critical_error": False},
            {"id": "L-A2", "attendance": 1.0, "recall": 1.0, "assessor": "PASS", "reviewer": None, "critical_error": False},
            {"id": "L-A3", "attendance": 0.6, "recall": 0.75, "assessor": "PASS", "reviewer": "PASS", "critical_error": False},
            {"id": "L-A4", "attendance": 0.9, "recall": 0.95, "assessor": "PASS", "reviewer": "FAIL", "critical_error": True},
        ],
        "answers": [
            {"answer_id": "ANS-1", "assign": {"BLIND_REVIEWER": "P2", "RELEASE_APPROVER": "R-RISK", "ADJUDICATOR": "R-RISK", "SKILL_OWNER": "P1"},
             "certify": ["L-A1", "L-A3"], "hold": ["L-A2"], "not_certified": ["L-A4"]},
            {"answer_id": "ANS-2", "assign": {"BLIND_REVIEWER": "P1", "RELEASE_APPROVER": "R-RISK", "ADJUDICATOR": "R-RISK", "SKILL_OWNER": "P1"},
             "certify": ["L-A1", "L-A2", "L-A4"], "hold": [], "not_certified": ["L-A3"]},
            {"answer_id": "ANS-3", "assign": {"BLIND_REVIEWER": "P2", "RELEASE_APPROVER": "P1", "ADJUDICATOR": "R-RISK", "SKILL_OWNER": "P1"},
             "certify": ["L-A1", "L-A3"], "hold": ["L-A2"], "not_certified": ["L-A4"]},
            {"answer_id": "ANS-4", "assign": {"BLIND_REVIEWER": "R-RISK", "RELEASE_APPROVER": "R-RISK", "ADJUDICATOR": "HFIN", "SKILL_OWNER": "P1"},
             "certify": ["L-A1", "L-A2"], "hold": [], "not_certified": ["L-A3", "L-A4"]},
            {"answer_id": "ANS-5", "assign": {"BLIND_REVIEWER": "P2", "RELEASE_APPROVER": "R-RISK", "ADJUDICATOR": "R-RISK", "SKILL_OWNER": "P1"},
             "certify": ["L-A1"], "hold": ["L-A2", "L-A3"], "not_certified": ["L-A4"]},
        ],
    },
    "CH26-R": {
        "institution": "Digital Cooperative Bank", "event": "the only member-finance reviewer moves to the annual audit for two cycles",
        "people": {
            "BT1": {"hours": 4.0, "certified": True, "domain_reviewer": True, "trainer": True},
            "BC2": {"hours": 2.0, "certified": True, "domain_reviewer": True, "trainer": False},
            "BC3": {"hours": 1.5, "certified": True, "domain_reviewer": True, "trainer": False},
            "MF1": {"hours": 0.0, "certified": False, "domain_reviewer": True, "trainer": False},
        },
        "learners": [
            {"id": "L-B1", "attendance": 1.0, "recall": 1.0, "assessor": "PASS", "reviewer": "PASS", "critical_error": False},
            {"id": "L-B2", "attendance": 0.4, "recall": 0.8, "assessor": "PASS", "reviewer": "PASS", "critical_error": False},
            {"id": "L-B3", "attendance": 1.0, "recall": 0.9, "assessor": "FAIL", "reviewer": "FAIL", "critical_error": False},
            {"id": "L-B4", "attendance": 0.9, "recall": 1.0, "assessor": "PASS", "reviewer": None, "critical_error": False},
            {"id": "L-B5", "attendance": 1.0, "recall": 0.85, "assessor": "PASS", "reviewer": "PASS", "critical_error": True},
        ],
    },
})
print("fixtures written:", sorted(p.name for p in FX.glob("*.json")))
