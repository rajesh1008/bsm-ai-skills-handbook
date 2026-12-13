#!/usr/bin/env python3
"""Synthetic fixtures for Chapter 23 (Operating economics). Author: Rajesh Ranjan Mahapatra.
All rates, volumes, hours and accuracies are teaching assumptions in neutral currency units (CU)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)

RATES = {"analyst": "60", "reviewer": "90", "instructor": "80", "engineer": "75"}

# Per-case parameters (hours, CU, proportions as decimal strings). Abstained cases fall back to MANUAL.
ROUTES = {
    "MANUAL": {"label": "trained analyst, no tool", "analyst_h": "3.0", "review_h": "0.5", "exec_cu": "0", "abstain": "0",
               "correct": "0.85", "detect": "0.90", "rework_analyst_h": "2.0", "rework_review_h": "0.5"},
    "RULES": {"label": "deterministic rules skill plus review", "analyst_h": "1.5", "review_h": "0.5", "exec_cu": "0.5", "abstain": "0.10",
              "correct": "0.90", "detect": "0.95", "rework_analyst_h": "1.5", "rework_review_h": "0.5"},
    "STAT": {"label": "statistical driver ranking plus review", "analyst_h": "1.25", "review_h": "0.75", "exec_cu": "2", "abstain": "0.05",
             "correct": "0.85", "detect": "0.85", "rework_analyst_h": "2.0", "rework_review_h": "0.5"},
    "LM": {"label": "language-model drafted explanation plus review", "analyst_h": "1.0", "review_h": "1.25", "exec_cu": "6", "abstain": "0",
           "correct": "0.75", "detect": "0.70", "rework_analyst_h": "2.5", "rework_review_h": "0.75"},
}

# Per-quarter fixed items. Hours unless *_cu. build_engineer_h is amortised over amortise_quarters.
FIXED = {
    "MANUAL": {"learners": 8, "instructor_prep_h": "40", "delivery_h": "24", "learner_h": "12", "retest_learners": 3,
               "retest_instructor_h": "2", "retest_learner_h": "2", "build_engineer_h": "0", "maintenance_engineer_h": "0",
               "governance_h": "4", "coaching_h": "0", "support_h": "0", "platform_cu": "0"},
    "RULES": {"learners": 8, "instructor_prep_h": "24", "delivery_h": "12", "learner_h": "6", "retest_learners": 2,
              "retest_instructor_h": "2", "retest_learner_h": "2", "build_engineer_h": "320", "maintenance_engineer_h": "24",
              "governance_h": "8", "coaching_h": "10", "support_h": "6", "platform_cu": "0"},
    "STAT": {"learners": 8, "instructor_prep_h": "28", "delivery_h": "14", "learner_h": "7", "retest_learners": 2,
             "retest_instructor_h": "2", "retest_learner_h": "2", "build_engineer_h": "240", "maintenance_engineer_h": "30",
             "governance_h": "14", "coaching_h": "16", "support_h": "12", "platform_cu": "300"},
    "LM": {"learners": 8, "instructor_prep_h": "32", "delivery_h": "16", "learner_h": "8", "retest_learners": 3,
           "retest_instructor_h": "2", "retest_learner_h": "2", "build_engineer_h": "120", "maintenance_engineer_h": "36",
           "governance_h": "20", "coaching_h": "40", "support_h": "30", "platform_cu": "1200"},
}

DESK = {"desk": "DOM-T2", "institution": "Domestic Bank", "volume": 200, "amortise_quarters": 4, "reviewer_capacity_h": "180"}

SENSITIVITY = {"route": "LM", "cases": [
    {"id": "S1", "field": "detect", "value": "0.90"},
    {"id": "S2", "field": "review_h", "value": "0.75"},
    {"id": "S3", "field": "correct", "value": "0.85"},
    {"id": "S4", "field": "coaching_h", "value": "10"},
    {"id": "S5", "field": "exec_cu", "value": "1"},
]}

INSTITUTIONS = {
    "DOM": {"name": "Domestic Bank", "volume": 60, "reviewer_capacity_h": "50", "routes": ["MANUAL", "RULES", "LM"],
            "rates": {"analyst": "55", "reviewer": "80", "instructor": "55", "engineer": "75"},
            "overrides": {}, "decision_owner": "head of treasury (single sign-off with second-person review)"},
    "XBG": {"name": "Cross-Border Group", "volume": 400, "reviewer_capacity_h": "320", "routes": ["MANUAL", "RULES", "STAT", "LM"],
            "rates": {"analyst": "65", "reviewer": "95", "instructor": "85", "engineer": "80"},
            "overrides": {"RULES": {"maintenance_engineer_h": "40", "governance_h": "16"},
                          "STAT": {"maintenance_engineer_h": "50", "governance_h": "24"},
                          "LM": {"maintenance_engineer_h": "60", "governance_h": "36"}},
            "decision_owner": "group treasury change board with local desk heads"},
    "DCB": {"name": "Digital Cooperative Bank", "volume": 90, "reviewer_capacity_h": "40", "routes": ["MANUAL", "RULES"],
            "route_overrides": {"RULES": {"review_h": "0.25"}},
            "rates": {"analyst": "45", "reviewer": "70", "instructor": "50", "engineer": "70"},
            "overrides": {"MANUAL": {"instructor_prep_h": "16", "delivery_h": "8", "learner_h": "4", "retest_learners": 1},
                          "RULES": {"instructor_prep_h": "12", "delivery_h": "6", "learner_h": "3", "retest_learners": 1}},
            "decision_owner": "member finance lead with board risk committee notification"},
}

# Acceptance challenge CH23-A (DOM-T2) and blind retest CH23-R (DCB, offline rules tool).
PACKETS = {
    "CH23-A": {"desk": "DOM-T2", "route": "LM", "baseline": "MANUAL", "claim": "The model-assisted route saves 400 analyst hours a quarter",
               "answers": [
                   {"answer_id": "ANS-1", "net_hours": "computed", "includes": ["review", "rework", "training", "coaching", "support", "maintenance", "governance"],
                    "denominator": "independently_correct", "recommendation": "do not adopt on hours"},
                   {"answer_id": "ANS-2", "net_hours": "gross", "includes": [], "denominator": "attempted", "recommendation": "adopt"},
                   {"answer_id": "ANS-3", "net_hours": "computed_without_coaching_support", "includes": ["review", "rework", "training", "maintenance", "governance"],
                    "denominator": "independently_correct", "recommendation": "adopt"},
                   {"answer_id": "ANS-4", "net_hours": "computed", "includes": ["review", "rework", "training", "coaching", "support", "maintenance", "governance"],
                    "denominator": "attempted", "recommendation": "do not adopt on hours"},
                   {"answer_id": "ANS-5", "net_hours": "computed", "includes": ["review", "rework", "training", "coaching", "support", "maintenance", "governance"],
                    "denominator": "independently_correct", "recommendation": "adopt"},
               ]},
    "CH23-R": {"desk": "DCB", "route": "RULES", "baseline": "MANUAL", "claim": "The offline rules tool saves 135 analyst hours a quarter"},
}

for name, obj in {"rates": RATES, "routes": ROUTES, "fixed": FIXED, "desk": DESK, "sensitivity": SENSITIVITY,
                  "institutions": INSTITUTIONS, "packets": PACKETS}.items():
    (FX / f"{name}.json").write_text(json.dumps(obj, indent=2) + "\n")
print("fixtures written:", sorted(p.name for p in FX.glob("*.json")))
