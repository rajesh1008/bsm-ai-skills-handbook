#!/usr/bin/env python3
"""Chapter 21 fixtures (synthetic teaching data). Author: Rajesh Ranjan Mahapatra.

Writes fixtures/plan.json (canary release CR-MOV-01: versions, stages, pilot and comparison groups, predeclared
acceptable outcomes and rollback triggers T1-T5, an outcome-only plan for contrast, error-class owners),
fixtures/pilot_log.json (96 pilot cases on candidate 2.2.0 and 96 comparison cases on production 2.1.0 over twelve
days), fixtures/factorial.json (2x2 training-by-tool design with a tool-off probe), fixtures/institutions.json
(Domestic Bank, Cross-Border Group and Digital Cooperative Bank pathways) and fixtures/packets.json (acceptance
packet CH21-A and blind retest CH21-R). All values are synthetic; prices and thresholds are teaching devices."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)

plan = {
    "release_id": "CR-MOV-01", "skill": "reconcile_movement",
    "production_version": "2.1.0", "candidate_version": "2.2.0",
    "change": "2.2.0 adds an FX translation driver so that cases with foreign-currency items no longer abstain to the manual checklist",
    "manual_process": "CL-MOV-01", "materiality_cu": 250000,
    "stages": [
        {"id": "S0", "name": "shadow", "days": [1, 2, 3, 4], "tool_output_used": False, "review": "none (manual decision stands)"},
        {"id": "S1", "name": "assisted review", "days": [5, 6, 7, 8], "tool_output_used": True, "review": "every case reviewed"},
        {"id": "S2", "name": "bounded autonomy", "days": [9, 10, 11, 12], "tool_output_used": True, "review": "cases at or above materiality reviewed; below materiality analyst only"},
    ],
    "pilot_group": {"id": "DOM-T2", "analysts": ["A-01", "A-02", "A-03", "A-04", "A-05", "A-06"], "trained_on": "2.2.0 lesson LS-21-01"},
    "comparison_group": {"id": "DOM-T3", "analysts": ["B-01", "B-02", "B-03", "B-04", "B-05", "B-06"], "version": "2.1.0"},
    "acceptable_outcomes": {"independently_correct_rate_min": 0.85, "critical_committed_max": 0, "abstention_rate_max": 0.20, "p95_latency_s_max": 20},
    "triggers": [
        {"id": "T1", "rule": "any critical error committed (accepted into the desk's work without correction)", "action": "immediate rollback"},
        {"id": "T2", "rule": "tool error rate over the last 20 tool-in-use cases greater than 0.10", "action": "rollback", "window": 20, "threshold": 0.10},
        {"id": "T3", "rule": "shadow disagreement with the manual decision greater than 0.15 at the end of S0", "action": "no promotion", "threshold": 0.15},
        {"id": "T4", "rule": "any tool commit on a stale or missing source, whether or not a reviewer caught it", "action": "immediate rollback"},
        {"id": "T5", "rule": "daily p95 latency above 20 seconds on two consecutive days", "action": "rollback", "threshold_s": 20},
    ],
    "outcome_only_plan": {"id": "OO-MOV-01", "triggers": ["T1"], "note": "watches committed critical errors only"},
    "owners": {
        "E-SKILL": {"owner": "skill owner (treasury tooling lead)", "action": "fix and re-release through shadow", "rollback": True},
        "E-DATA": {"owner": "data owner (market data)", "action": "repair feed and freshness flag", "rollback": False},
        "E-DEF": {"owner": "definitions owner (finance policy)", "action": "clarify definition and update glossary", "rollback": False},
        "E-USE": {"owner": "trainer and desk lead", "action": "coaching and checklist reminder", "rollback": False},
    },
}

EX = {
    (2, 3): {"fx": True, "v22": "CORRECT", "manual": "ERROR", "note": "manual missed the FX translation; the candidate was right"},
    (3, 6): {"v22": "OVER_ABSTAIN", "note": "currency code missing from the candidate rate table"},
    (4, 1): {"v22": "ABSTAIN_CORRECT", "manual": "ESCALATE", "note": "missing source"},
    (5, 2): {"v22": "ERROR", "class": "E-DEF", "critical": False, "note": "classification read from a field the current glossary defines differently"},
    (6, 5): {"v22": "ABSTAIN_CORRECT"},
    (7, 4): {"fx": True, "fx_stale": True, "note": "stale closing-date rate used instead of abstaining", "v22": "ERROR", "class": "E-SKILL", "critical": True, "amount": 340000},
    (7, 7): {"fx": True, "fx_stale": True, "v22": "ERROR", "class": "E-SKILL", "critical": True, "amount": 520000},
    (8, 1): {"human_error": "E-USE", "note": "analyst overrode a correct abstention; reviewer reversed it"},
    (9, 3): {"v22": "ABSTAIN_CORRECT", "amount": 410000},
    (10, 5): {"fx": True, "fx_stale": True, "v22": "ERROR", "class": "E-SKILL", "critical": True, "amount": 180000},
    (10, 6): {"fx": True, "fx_stale": True, "v22": "ERROR", "class": "E-SKILL", "critical": True, "amount": 620000},
    (11, 2): {"v22": "OVER_ABSTAIN"},
    (12, 4): {"v22": "ERROR", "class": "E-DATA", "critical": False, "amount": 90000, "note": "incomplete balance extract with no warning flag"},
}
CEX = {(4, 2): {"human_error": "E-USE"}, (9, 6): {"tool": "ABSTAIN_CORRECT"}}


def amount(day, k):
    return 50000 + ((day * 37 + k * 53) % 20) * 30000


def stage(day):
    return "S0" if day <= 4 else ("S1" if day <= 8 else "S2")


pilot, comp = [], []
for day in range(1, 13):
    for k in range(1, 9):
        e = EX.get((day, k), {})
        fx = e.get("fx", (day + k) % 3 == 0)
        lat = 7 + (6 if fx else 0) + (k % 4) + (2 if e.get("fx_stale") else 0)
        pilot.append({"case_id": f"P-{day:02d}-{k}", "group": "DOM-T2", "day": day, "stage": stage(day), "version": "2.2.0",
                      "amount_cu": e.get("amount", amount(day, k)), "fx_items": fx, "fx_stale": e.get("fx_stale", False),
                      "tool_outcome": e.get("v22", "CORRECT"), "error_class": e.get("class"), "critical": e.get("critical", False),
                      "manual_outcome": e.get("manual", "CORRECT") if day <= 4 else None,
                      "human_error": e.get("human_error"), "latency_s": lat, "note": e.get("note")})
        c = CEX.get((day, k), {})
        cfx = (day + 2 * k) % 3 == 0
        comp.append({"case_id": f"C-{day:02d}-{k}", "group": "DOM-T3", "day": day, "version": "2.1.0", "fx_items": cfx,
                     "tool_outcome": "ABSTAIN_UNSUPPORTED" if cfx else c.get("tool", "CORRECT"),
                     "route": "manual" if cfx or c.get("tool") == "ABSTAIN_CORRECT" else "tool",
                     "human_error": c.get("human_error"), "latency_s": 6 + (k % 3)})

factorial = {"design": "2x2 training by tool, Domestic Bank, four analyst groups of three, 16 held-out decisions each",
             "n_per_cell": 48,
             "groups": {
                 "G1": {"training": True, "tool": True, "pre_unaided": 30, "post_aided": 44, "post_tool_off": 35},
                 "G2": {"training": True, "tool": False, "pre_unaided": 26, "post_aided": 34, "post_tool_off": 34},
                 "G3": {"training": False, "tool": True, "pre_unaided": 27, "post_aided": 36, "post_tool_off": 26},
                 "G4": {"training": False, "tool": False, "pre_unaided": 26, "post_aided": 28, "post_tool_off": 28}},
             "note": "post_aided for groups without the tool is the same unaided measurement"}

institutions = {
    "DOM": {"name": "Domestic Bank", "pilot": "DOM-T2 (six analysts)", "review": "second-person review by the trainer-generalist",
            "rollback": "registry route pinned back to 2.1.0", "rollback_hours": 1, "manual": "CL-MOV-01 printed and on the shared drive"},
    "XBG": {"name": "Cross-Border Group", "entities": {"XBG-N": 3, "XBG-S": 2}, "canary_entity": "XBG-N",
            "review": "common rubric RR-MOV-01 v1.1 across entities", "rollback": "per-entity configuration pin", "rollback_hours": 4,
            "vocabulary_terms": 4, "manual": "entity checklists CL-XBGN-01 and CL-XBGS-01"},
    "DCB": {"name": "Digital Cooperative Bank", "branches": 9, "cases_per_branch_day": 4, "max_sync_lag_days": 3,
            "review_sampling": "1 in 4", "package_expiry_days": 7, "rollback": "redistribute signed package 1.3.2 at next sync",
            "manual": "paper checklist CL-DCB-02"},
}

packets = {
    "CH21-A": {"id": "CH21-A", "situation": "end of day 10 of a pilot that followed the outcome-only plan; case P-10-5 committed a stale-rate FX error",
               "troublesome_version": "2.2.0", "previous_version": "2.1.0", "manual_process": "CL-MOV-01",
               "task": "Roll back one troublesome version without removing the manual process. State the route, the fallback, the cases to re-review, the owners, what happens to training and certification, the re-entry criteria and the record."},
    "CH21-R": {"id": "CH21-R", "situation": "Digital Cooperative Bank offline package 1.4.0 flips the sign of member share capital movements",
               "troublesome_version": "1.4.0", "previous_version": "1.3.2", "manual_process": "CL-DCB-02", "decision_day": 4,
               "sync": {"B-01": 1, "B-02": 1, "B-03": 2, "B-04": 3, "B-05": None, "B-06": None, "B-07": None, "B-08": None, "B-09": None},
               "cases_per_branch_day": 4},
}

for name, obj in (("plan", plan), ("pilot_log", {"pilot": pilot, "comparison": comp}), ("factorial", factorial),
                  ("institutions", institutions), ("packets", packets)):
    (FX / f"{name}.json").write_text(json.dumps(obj, indent=1) + "\n")
print("fixtures written")
