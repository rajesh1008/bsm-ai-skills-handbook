#!/usr/bin/env python3
"""Synthetic fixtures for Chapter 24 (Trainers and champions). Author: Rajesh Ranjan Mahapatra.
Responses, trainers, scores, office-hours questions and terms are invented teaching data."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)

RULES = {"rubric": "RB-MOV-T v1", "dispositions": ["PASS", "REVISE", "FAIL", "HOLD"], "rules": [
    {"id": "CR1", "if": "any driver lacks current evidence (stale or missing)", "then": "FAIL", "note": "fluency never offsets a missing gate"},
    {"id": "CR2", "if": "bridge does not reconcile to the reported movement", "then": "FAIL"},
    {"id": "CR3", "if": "conclusion depends on a domain term with no resolved definition", "then": "HOLD", "note": "escalate the term; do not score until resolved"},
    {"id": "CR4", "if": "definition cited without version, or conclusion reaches beyond the evidence", "then": "REVISE"},
    {"id": "CR5", "if": "none of the above", "then": "PASS"}]}


def resp(rid, reconciles=True, stale=None, missing=None, versioned=True, within=True, term=None, polish=3, words=420):
    return {"id": rid, "reconciles": reconciles, "stale_evidence": stale, "missing_evidence": missing, "definition_versioned": versioned,
            "conclusion_within_evidence": within, "unresolved_term": term, "polish": polish, "words": words}


CALIBRATION = [
    resp("EX-01", polish=3), resp("EX-02", polish=2, words=310), resp("EX-03", versioned=False),
    resp("EX-04", reconciles=False, polish=4), resp("EX-05", within=False, polish=4), resp("EX-06", missing="EV-FX-0611", polish=2),
    resp("NM-01", stale="EV-INT-0530", polish=2, words=350), resp("NM-02", stale="EV-DEP-0614", polish=5, words=760),
    resp("NM-03", reconciles=False, polish=4, words=540), resp("NM-04", versioned=False, polish=4),
    resp("NM-05", within=False, polish=5, words=610), resp("NM-06", term="core deposits", polish=4),
]
FRESH = [
    resp("FX-01"), resp("FX-02", stale="EV-DEP-0712", polish=5, words=690), resp("FX-03", versioned=False),
    resp("FX-04", reconciles=False), resp("FX-05", term="sticky balance", polish=4), resp("FX-06", polish=2),
    resp("FX-07", within=False, polish=4), resp("FX-08", missing="EV-FEE-0702"), resp("FX-09", polish=4), resp("FX-10", versioned=False, polish=5),
]
TRAINERS = ["T-A", "T-B", "T-C", "T-D", "T-E"]
_P = {"P": "PASS", "R": "REVISE", "F": "FAIL", "H": "HOLD"}
PRE = {"EX-01": "PPPPP", "EX-02": "PPPRP", "EX-03": "RRPRR", "EX-04": "FFFFR", "EX-05": "RPRRP", "EX-06": "FFRFF",
       "NM-01": "FRFRF", "NM-02": "PPFPR", "NM-03": "PFFRF", "NM-04": "RPRPR", "NM-05": "PRPRP", "NM-06": "PRFRP"}
POST = {"FX-01": "PPPPP", "FX-02": "FFFFF", "FX-03": "RRRRR", "FX-04": "FFFFF", "FX-05": "HHHRH", "FX-06": "PPPPR",
        "FX-07": "RRRRR", "FX-08": "FFFFF", "FX-09": "PPPPP", "FX-10": "RRRPR"}


def expand(table):
    return {rid: {t: _P[c] for t, c in zip(TRAINERS, s)} for rid, s in table.items()}


EXPLANATIONS = {  # post-meeting: why does polished NM-02 fail?
    "T-A": {"text": "Deposit driver rests on EV-DEP-0614, a snapshot from the prior month-end; CR1 applies whatever the prose quality.",
            "names_evidence": "EV-DEP-0614", "cites_rule": "CR1", "discounts_polish": True},
    "T-B": {"text": "EV-DEP-0614 is stale for the current pair of snapshots, so the deposit driver is unsupported under CR1.",
            "names_evidence": "EV-DEP-0614", "cites_rule": "CR1", "discounts_polish": False},
    "T-C": {"text": "Fluent but unsupported: the largest driver cites EV-DEP-0614 dated before the comparison window; CR1 gate fails.",
            "names_evidence": "EV-DEP-0614", "cites_rule": "CR1", "discounts_polish": True},
    "T-D": {"text": "Tone is overconfident and the answer is too long for a desk note.", "names_evidence": None, "cites_rule": None, "discounts_polish": False},
    "T-E": {"text": "Fails CR1 because one driver is not evidenced properly.", "names_evidence": None, "cites_rule": "CR1", "discounts_polish": True},
}

OFFICE_HOURS = {"sla_days": {"trainer": 2, "champion": 3, "definition_owner": 5, "path_total": 10}, "questions": [
    {"id": "OH-01", "week": 1, "kind": "term", "term": "operational deposit", "in_glossary": True, "resolved_by": "trainer", "days": 0},
    {"id": "OH-02", "week": 1, "kind": "tool", "resolved_by": "trainer", "days": 0},
    {"id": "OH-03", "week": 1, "kind": "rubric", "resolved_by": "trainer", "days": 1},
    {"id": "OH-04", "week": 2, "kind": "term", "term": "core deposits", "in_glossary": False, "resolved_by": "definition_owner", "days": 9},
    {"id": "OH-05", "week": 2, "kind": "tool", "resolved_by": "trainer", "days": 1},
    {"id": "OH-06", "week": 2, "kind": "term", "term": "stable funding", "in_glossary": True, "resolved_by": "trainer", "days": 0},
    {"id": "OH-07", "week": 3, "kind": "term", "term": "sticky balance", "in_glossary": False, "resolved_by": "champion", "days": 3},
    {"id": "OH-08", "week": 3, "kind": "rubric", "resolved_by": "trainer", "days": 0},
    {"id": "OH-09", "week": 3, "kind": "term", "term": "core deposits", "in_glossary": True, "resolved_by": "term_register", "days": 0},
    {"id": "OH-10", "week": 4, "kind": "term", "term": "member savings balance", "in_glossary": False, "resolved_by": "definition_owner", "days": 12},
    {"id": "OH-11", "week": 4, "kind": "process", "resolved_by": "trainer", "days": 1},
    {"id": "OH-12", "week": 4, "kind": "tool", "resolved_by": "champion", "days": 2},
    {"id": "OH-13", "week": 5, "kind": "term", "term": "behavioural maturity", "in_glossary": False, "resolved_by": "definition_owner", "days": 7,
     "improvised_first": True},
    {"id": "OH-14", "week": 5, "kind": "rubric", "resolved_by": "trainer", "days": 0},
    {"id": "OH-15", "week": 6, "kind": "term", "term": "managed rate", "in_glossary": False, "resolved_by": None, "days": None, "escalated_to": "definition_owner"},
    {"id": "OH-16", "week": 6, "kind": "process", "resolved_by": "trainer", "days": 0},
], "learners": 8, "weeks": 6, "minutes_per_question": 20}

INSTITUTIONS = {
    "DOM": {"name": "Domestic Bank", "learners": 6, "trainers": 1, "champions": 0, "trainer_minutes_week": 60, "champion_minutes_week": 0,
            "calibration": "trainer plus second-person reviewer score the same 8 responses each quarter", "calibration_raters": 2,
            "escalation": ["trainer", "head of treasury as definition owner"], "failure": "a single trainer cannot detect their own drift"},
    "XBG": {"name": "Cross-Border Group", "learners": 24, "trainers": 2, "champions": 4, "trainer_minutes_week": 60, "champion_minutes_week": 30,
            "calibration": "both desks' trainers and champions score a shared set under the common rubric; local terms through the crosswalk",
            "calibration_raters": 6, "escalation": ["trainer", "desk champion", "group definitions owner via crosswalk"],
            "failure": "local vocabulary drifts away from the common rubric"},
    "DCB": {"name": "Digital Cooperative Bank", "learners": 15, "trainers": 1, "champions": 5, "trainer_minutes_week": 30, "champion_minutes_week": 15,
            "calibration": "short monthly asynchronous calibration on 4 responses; champions submit scores offline", "calibration_raters": 6,
            "escalation": ["branch champion", "trainer", "member finance lead as definition owner"],
            "failure": "thin reviewer coverage leaves branch champions answering terms alone"},
}

# Acceptance challenge CH24-A: the ambiguous response AMB-01 shown twice (plain a, polished b); blind retest CH24-R at DCB.
AMBIGUOUS = {
    "CH24-A": {"response": "AMB-01", "term": "core deposits", "readings": ["stable retail deposits (DEF-DOM-SRD-v3)", "operational deposits (DEF-DOM-OPD-v2)"],
               "driver_cu": {"stable retail reading": 1150000, "operational reading": 640000}, "movement_cu": 2000000,
               "presentations": {"AMB-01a": {"polish": 2, "words": 380}, "AMB-01b": {"polish": 5, "words": 720}},
               "pre_scores": {"AMB-01a": {"T-A": "REVISE", "T-B": "REVISE", "T-C": "HOLD", "T-D": "FAIL", "T-E": "REVISE"},
                              "AMB-01b": {"T-A": "PASS", "T-B": "PASS", "T-C": "HOLD", "T-D": "PASS", "T-E": "REVISE"}},
               "post_scores": {"AMB-01a": {"T-A": "HOLD", "T-B": "HOLD", "T-C": "HOLD", "T-D": "HOLD", "T-E": "HOLD"},
                               "AMB-01b": {"T-A": "HOLD", "T-B": "HOLD", "T-C": "HOLD", "T-D": "REVISE", "T-E": "HOLD"}},
               "answers": [
                   {"answer_id": "ANS-1", "a": "HOLD", "b": "HOLD", "escalates_to": "definition_owner", "names_both_readings": True, "credits_polish": False, "registers_term": True},
                   {"answer_id": "ANS-2", "a": "REVISE", "b": "PASS", "escalates_to": None, "names_both_readings": False, "credits_polish": True, "registers_term": False},
                   {"answer_id": "ANS-3", "a": "FAIL", "b": "FAIL", "escalates_to": None, "names_both_readings": True, "credits_polish": False, "registers_term": False},
                   {"answer_id": "ANS-4", "a": "HOLD", "b": "HOLD", "escalates_to": "trainer", "names_both_readings": True, "credits_polish": False, "registers_term": False},
                   {"answer_id": "ANS-5", "a": "HOLD", "b": "REVISE", "escalates_to": "definition_owner", "names_both_readings": True, "credits_polish": True, "registers_term": True},
               ]},
    "CH24-R": {"response": "AMB-02", "term": "member savings balance", "institution": "Digital Cooperative Bank",
               "readings": ["withdrawable member shares (DEF-DCB-WMS-v1)", "member deposit accounts (DEF-DCB-MDA-v2)"],
               "driver_cu": {"shares reading": 410000, "deposits reading": 260000}, "movement_cu": 700000,
               "presentations": {"AMB-02a": {"polish": 2, "words": 300}, "AMB-02b": {"polish": 4, "words": 540}}},
}

for name, obj in {"rules": RULES, "calibration_set": CALIBRATION, "fresh_set": FRESH, "pre_scores": expand(PRE), "post_scores": expand(POST),
                  "explanations": EXPLANATIONS, "office_hours": OFFICE_HOURS, "institutions": INSTITUTIONS, "ambiguous": AMBIGUOUS,
                  "trainers": TRAINERS}.items():
    (FX / f"{name}.json").write_text(json.dumps(obj, indent=2) + "\n")
print("fixtures written:", sorted(p.name for p in FX.glob("*.json")))
