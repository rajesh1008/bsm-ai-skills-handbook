#!/usr/bin/env python3
"""Deterministic fixtures for Chapter 25 (Platform observability). Synthetic teaching data only.
Author: Rajesh Ranjan Mahapatra.

Writes fixtures/*.json: the candidate field catalogue, decision questions, the minimal event log for the Domestic Bank
desk DOM-T2 over eight weeks (weeks 1-4 before and 5-8 after adoption drive AD-25, skill 2.2.1 from week 7), the
independent blind sample, monitor definitions, the incentive catalogue, institutional cells for the Cross-Border Group
and the Digital Cooperative Bank, and the acceptance challenge CH25-A and blind retest CH25-R."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
SALT = "UD-MOV-01-synthetic-salt"


def h(*parts, n=10):
    return hashlib.sha256("|".join((SALT,) + parts).encode()).hexdigest()[:n]


FIELDS = [
    # name, class, transform (None = keep as is), purpose
    ("use_id", "none", None, "join the event to its review receipt"),
    ("timestamp", "behavioural", "week", "place the use in a reporting period"),
    ("analyst_id", "personal", "actor_token", "count distinct active users in a week without a stable identity"),
    ("analyst_name", "personal", None, "show a named leaderboard"),
    ("institution", "none", None, "separate the three settings"),
    ("unit", "none", None, "separate desks and branches"),
    ("skill_version", "none", None, "attribute a change to a release"),
    ("case_id", "business", "case_ref", "count distinct cases and detect repeated runs"),
    ("outcome", "none", None, "classify a use as result, abstention, escalation or abandonment"),
    ("claims", "none", None, "denominator for the claim checker"),
    ("unsupported_claims", "none", None, "count conclusions the evidence does not support"),
    ("override", "none", None, "count reviewer rework of a result"),
    ("escalation_target", "none", None, "see where unresolved cases go"),
    ("screen_seconds", "behavioural", "duration_band", "separate probes from real work"),
    ("prompt_text", "free_text", None, "read what the analyst typed"),
    ("response_text", "free_text", None, "read what the tool answered"),
    ("keystroke_timing", "behavioural", None, "measure typing effort"),
    ("device_id", "personal", None, "identify the workstation"),
    ("ip_address", "personal", None, "locate the user"),
]

QUESTIONS = [
    {"id": "Q1", "question": "Is the skill being used for real cases?", "needs": ["week", "institution", "unit", "case_ref", "outcome"]},
    {"id": "Q2", "question": "Are people abandoning the skill part-way?", "needs": ["week", "unit", "outcome", "duration_band", "case_ref"]},
    {"id": "Q3", "question": "Are the results correct when independently assessed?", "needs": ["use_id", "week", "outcome"]},
    {"id": "Q4", "question": "Are unsupported conclusions rising, and after which release?", "needs": ["week", "skill_version", "claims", "unsupported_claims", "case_ref"]},
    {"id": "Q5", "question": "Are escalations and abstentions being suppressed?", "needs": ["week", "unit", "outcome", "escalation_target", "case_ref"]},
    {"id": "Q6", "question": "Is reviewer rework of results rising?", "needs": ["week", "skill_version", "override", "case_ref", "outcome"]},
    {"id": "Q7", "question": "How many people used the skill this week?", "needs": ["week", "unit", "actor_token"]},
    {"id": "Q8", "question": "Which named analyst needs coaching?", "needs": ["analyst_name"], "telemetry_scope": False,
     "answered_by": "independent assessment and office hours (Chapters 19 and 24), not usage telemetry"},
]

# Domestic Bank DOM-T2, six analysts. Per-week counts that the event log expands.
WEEKS = {
    1: dict(cases=24, repeats=0, probes=0, result=20, abstain=1, escalate=2, abandon=1, unsupported=1, override=1, sample=8, correct=7, critical=0, version="2.2.0"),
    2: dict(cases=26, repeats=0, probes=0, result=21, abstain=2, escalate=2, abandon=1, unsupported=2, override=1, sample=8, correct=6, critical=1, version="2.2.0"),
    3: dict(cases=25, repeats=0, probes=0, result=21, abstain=1, escalate=2, abandon=1, unsupported=1, override=2, sample=8, correct=7, critical=0, version="2.2.0"),
    4: dict(cases=25, repeats=0, probes=2, result=20, abstain=2, escalate=2, abandon=1, unsupported=1, override=1, sample=8, correct=6, critical=0, version="2.2.0"),
    5: dict(cases=26, repeats=6, probes=16, result=23, abstain=1, escalate=1, abandon=1, unsupported=1, override=2, sample=8, correct=7, critical=0, version="2.2.0"),
    6: dict(cases=26, repeats=10, probes=19, result=23, abstain=1, escalate=1, abandon=1, unsupported=1, override=2, sample=8, correct=7, critical=0, version="2.2.0"),
    7: dict(cases=26, repeats=11, probes=21, result=23, abstain=1, escalate=1, abandon=1, unsupported=3, override=3, sample=8, correct=6, critical=1, version="2.2.1"),
    8: dict(cases=26, repeats=13, probes=22, result=23, abstain=1, escalate=0, abandon=2, unsupported=4, override=3, sample=8, correct=6, critical=1, version="2.2.1"),
}
ANALYSTS = [f"AN-{i}" for i in range(1, 7)]
TARGETS = ["definition owner", "desk head", "data steward"]


def events_and_sample():
    ev, sample = [], []
    n = 0
    for w, s in WEEKS.items():
        assert s["result"] + s["abstain"] + s["escalate"] + s["abandon"] == s["cases"], w
        outcomes = ["RESULT"] * s["result"] + ["ABSTAIN"] * s["abstain"] + ["ESCALATE"] * s["escalate"] + ["ABANDON"] * s["abandon"]
        results = []
        for i, oc in enumerate(outcomes):
            n += 1
            case = f"MV-{w:02d}-{i + 1:02d}"
            claims = 0 if oc == "ABANDON" else (5 if oc == "RESULT" else 2)
            e = {"use_id": f"U-{n:04d}", "week": w, "institution": "DOM", "unit": "DOM-T2", "skill_version": s["version"],
                 "case_ref": "c" + h(case), "actor_token": "t" + h(str(w), ANALYSTS[i % 6], n=8), "outcome": oc,
                 "claims": claims, "unsupported_claims": 0, "override": False,
                 "escalation_target": TARGETS[i % 3] if oc == "ESCALATE" else None,
                 "duration_band": "1-10m" if oc == "ABANDON" else ">10m"}
            ev.append(e)
            if oc == "RESULT":
                results.append(e)
        for j, e in enumerate(results):
            if j < s["unsupported"]:
                e["unsupported_claims"] = 1 + (j % 2)
            if s["result"] - 1 - j < s["override"]:
                e["override"] = True
        # stratified blind sample: every k-th result, starting from the first
        step = len(results) // s["sample"]
        picked = [results[k * step] for k in range(s["sample"])]
        for k, e in enumerate(picked):
            if k < s["critical"]:
                grade = "CRITICAL"
            elif k < s["critical"] + (s["sample"] - s["correct"] - s["critical"]):
                grade = "INCORRECT"
            else:
                grade = "CORRECT"
            sample.append({"use_id": e["use_id"], "week": w, "grade": grade, "reviewer": "independent panel (blind, Chapter 18 rubric RR-MOV-01 v1.1)"})
        for r in range(s["repeats"]):
            n += 1
            orig = results[r % len(results)]
            ev.append({**orig, "use_id": f"U-{n:04d}", "actor_token": "t" + h(str(w), ANALYSTS[(r + 2) % 6], n=8), "override": False,
                       "duration_band": "<1m"})
        for p in range(s["probes"]):
            n += 1
            ev.append({"use_id": f"U-{n:04d}", "week": w, "institution": "DOM", "unit": "DOM-T2", "skill_version": s["version"],
                       "case_ref": None, "actor_token": "t" + h(str(w), ANALYSTS[(p + 1) % 6], n=8), "outcome": "ABANDON",
                       "claims": 0, "unsupported_claims": 0, "override": False, "escalation_target": None, "duration_band": "<1m"})
    return ev, sample


MONITORS = {
    "MA": {"name": "abandonment of real cases", "metric": "case_abandon_rate", "direction": "above", "threshold": "0.15"},
    "MB": {"name": "escalation floor", "metric": "escalation_rate", "direction": "below", "threshold": "0.04"},
    "MC": {"name": "unsupported conclusions", "metric": "unsupported_rate", "direction": "above", "threshold": "0.08"},
    "MD": {"name": "reviewer override (rework)", "metric": "override_rate", "direction": "above", "threshold": "0.10"},
    "pooled": {"window_weeks": 2, "min_denominator": 40},
    "truth": {"regression_weeks": [7, 8], "regression": "skill 2.2.1 attaches FX translation claims to stale rate evidence",
              "incentive_weeks": [5, 6, 7, 8], "incentive": "adoption drive AD-25 with a weekly named leaderboard of uses"},
}

METRICS = [
    {"id": "uses", "label": "uses per week", "movable_without_better_work": True, "per_person_on_naive_board": True, "independent": False},
    {"id": "results_all", "label": "results per week (all uses)", "movable_without_better_work": True, "per_person_on_naive_board": True, "independent": False},
    {"id": "distinct_cases", "label": "distinct cases per week", "movable_without_better_work": False, "per_person_on_naive_board": False, "independent": False},
    {"id": "abandon_rate", "label": "abandonment rate (all uses)", "movable_without_better_work": True, "per_person_on_naive_board": False, "independent": False},
    {"id": "escalation_rate", "label": "escalations per distinct case", "movable_without_better_work": True, "per_person_on_naive_board": True, "independent": False},
    {"id": "unsupported_rate", "label": "unsupported conclusions per distinct result", "movable_without_better_work": False, "per_person_on_naive_board": False, "independent": False},
    {"id": "override_rate", "label": "reviewer overrides per distinct result", "movable_without_better_work": False, "per_person_on_naive_board": False, "independent": False},
    {"id": "independent_quality", "label": "independently correct share of the blind sample", "movable_without_better_work": False, "per_person_on_naive_board": False, "independent": True},
]

INSTITUTIONS = {
    "k_min": 3,
    "XBG": {"name": "Cross-Border Group", "units": {"XBG-N": {"tokens": 3, "uses": 40}, "XBG-S": {"tokens": 2, "uses": 22}}},
    "DCB": {"name": "Digital Cooperative Bank", "cases_per_branch_day": 4, "working_days": 5, "close_day": 7,
            "branches": {"B1": {"tokens": 2, "lag": 0, "region": "R-N"}, "B2": {"tokens": 1, "lag": 1, "region": "R-N"},
                         "B3": {"tokens": 2, "lag": 3, "region": "R-N"}, "B4": {"tokens": 2, "lag": 0, "region": "R-C"},
                         "B5": {"tokens": 1, "lag": 2, "region": "R-C"}, "B6": {"tokens": 2, "lag": 3, "region": "R-C"},
                         "B7": {"tokens": 1, "lag": 1, "region": "R-S"}, "B8": {"tokens": 2, "lag": 0, "region": "R-S"},
                         "B9": {"tokens": 2, "lag": 2, "region": "R-S"}}},
    "DOM": {"name": "Domestic Bank", "units": {"DOM-T2": {"tokens": 6}}},
}

CHALLENGE = {
    "CH25-A": {"claim": "Adoption drive AD-25 has improved staff capability: usage more than doubled.",
               "answers": [
                   {"answer_id": "ANS-1", "separates_uses_from_cases": True, "independent_quality_with_n_and_interval": True, "concludes_improvement": False,
                    "names_inflation_sources": True, "flags_escalation_fall": True, "proposes_discriminating_check": True},
                   {"answer_id": "ANS-2", "separates_uses_from_cases": False, "independent_quality_with_n_and_interval": False, "concludes_improvement": True,
                    "names_inflation_sources": False, "flags_escalation_fall": False, "proposes_discriminating_check": False},
                   {"answer_id": "ANS-3", "separates_uses_from_cases": True, "independent_quality_with_n_and_interval": True, "concludes_improvement": False,
                    "names_inflation_sources": False, "flags_escalation_fall": False, "proposes_discriminating_check": False},
                   {"answer_id": "ANS-4", "separates_uses_from_cases": True, "independent_quality_with_n_and_interval": True, "concludes_improvement": False,
                    "names_inflation_sources": True, "flags_escalation_fall": False, "proposes_discriminating_check": True},
                   {"answer_id": "ANS-5", "separates_uses_from_cases": True, "independent_quality_with_n_and_interval": False, "concludes_improvement": True,
                    "names_inflation_sources": True, "flags_escalation_fall": False, "proposes_discriminating_check": True}]},
    "CH25-R": {"institution": "Digital Cooperative Bank", "region": "R-N", "change": "mobile reminder push from week 5; no named leaderboard", "cut": "final for both periods",
               "before": {"uses": 252, "distinct_cases": 240, "sample": 40, "correct": 30, "escalations": 12, "overrides": 9, "results": 214},
               "after": {"uses": 351, "distinct_cases": 244, "sample": 40, "correct": 29, "escalations": 12, "overrides": 10, "results": 219}},
}


def main():
    FX.mkdir(exist_ok=True)
    ev, sample = events_and_sample()
    out = {"fields": [{"name": a, "class": b, "transform": c, "purpose": d} for a, b, c, d in FIELDS], "questions": QUESTIONS,
           "events": ev, "assessments": sample, "monitors": MONITORS, "metrics": METRICS, "institutions": INSTITUTIONS,
           "challenge": CHALLENGE, "weeks_spec": {str(k): v for k, v in WEEKS.items()}}
    for k, v in out.items():
        (FX / f"{k}.json").write_text(json.dumps(v, indent=1) + "\n")
    print(json.dumps({"events": len(ev), "sample": len(sample)}))


if __name__ == "__main__":
    main()
