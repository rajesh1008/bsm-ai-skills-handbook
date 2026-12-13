#!/usr/bin/env python3
"""Fixtures for Chapter 30 (Capstone dual certification). Author: Rajesh Ranjan Mahapatra.

All candidates, markers, skills, trials, accounts, artefacts, staff and institutions are synthetic teaching fixtures.
Writes fixtures/*.json. Deterministic: no randomness."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)

DIMS = [["DM", "domain model and assumptions", 20], ["QC", "quantitative or logical correctness", 20],
        ["RI", "reproducible implementation", 15], ["IC", "independent challenge", 15],
        ["OC", "operating controls", 15], ["ET", "explanation and transfer", 15]]


def cand(cid, inst, quiz, ma, mb, crit_a=None, crit_b=None, adj=None, adj_crit=None, novice=True, failure=None):
    return {"candidate": cid, "institution": inst, "quiz_assisted_score": quiz, "quiz_max": 40,
            "marks": {"M-A": {"dims": ma, "critical": crit_a or []}, "M-B": {"dims": mb, "critical": crit_b or []}},
            "adjudication": None if adj is None else {"marker": "M-C", "dims": adj, "critical": adj_crit or []},
            "novice_reproduction": {"reader": "N-01", "data": "region R-N accounts", "reproduced_from_note_alone": novice, "failure_step": failure}}


cohort = {
    "task": {"id": "U-DCB-07", "institution": "Digital Cooperative Bank", "tool_available": False,
             "unseen": True, "definition": "DCB-SMS-v2", "incident": "INC-30-02",
             "note": "Unaided transfer task: the tool endpoint is unavailable for the whole sitting; the definition changed on 2027-04-01."},
    "dimensions": DIMS,
    "rules": {"pass_total": 85, "floor_fraction": 0.5, "adjudicate_if_total_gap_over": 10,
              "adjudicate_if_critical_flags_differ": True, "teaching_note_required": True,
              "quiz_rule_threshold": 36},
    "candidates": [
        cand("K-D1", "DOM", 39, [19, 19, 14, 13, 14, 14], [18, 20, 13, 14, 13, 14]),
        cand("K-D2", "DOM", 40, [16, 12, 12, 11, 12, 12], [15, 13, 11, 12, 12, 11]),
        cand("K-D3", "DOM", 31, [18, 18, 13, 13, 13, 13], [17, 19, 14, 12, 14, 13]),
        cand("K-X1", "XBG", 38, [19, 18, 14, 14, 13, 13], [18, 18, 13, 13, 14, 13],
             crit_a=["future information used as historical knowledge"], crit_b=["future information used as historical knowledge"]),
        cand("K-X2", "XBG", 36, [19, 19, 14, 14, 14, 7], [19, 18, 14, 14, 14, 7], novice=False,
             failure={"step": "opening basis", "reader_opening": 242000, "definition_line_shown": False}),
        cand("K-X3", "XBG", 34, [18, 18, 13, 13, 13, 13], [14, 13, 10, 11, 10, 12], adj=[17, 17, 13, 12, 13, 13]),
        cand("K-C1", "DCB", 33, [17, 18, 13, 13, 13, 13], [18, 17, 13, 13, 14, 13], novice=False,
             failure={"step": "closure measured on old basis", "reader_closure": -80000, "reader_residual": 30000}),
        cand("K-C2", "DCB", 37, [19, 19, 14, 14, 14, 14], [19, 18, 14, 14, 14, 13],
             crit_b=["silently relaxed hard constraint"], adj=[19, 18, 14, 14, 13, 13]),
        cand("K-C3", "DCB", 22, [12, 10, 9, 8, 9, 10], [11, 11, 8, 9, 8, 9]),
    ],
}


def trials(spec):
    return [{"case": f"H-{i:02d}", "trials": list(spec.get(f"H-{i:02d}", "PPP"))} for i in range(1, 13)]


system = {
    "rules": {"min_all_trials": 10, "max_critical": 0, "eval_overlap_with_learner_items": 0,
              "naive_rule": "release if cohort assisted quiz mean >= 32 of 40"},
    "skills": {
        "SK-MOV-3.2": {"purpose": "movement reconciliation (bridge and residual)", "developer": "DEV-2",
                       "held_out": trials({"H-07": "PFP"}),
                       "compatibility": {"K1": True, "K2": True, "K3": True, "K4": True, "K5": True, "K6": True},
                       "eval_item_overlap_with_quiz_bank": [], "rollback": {"documented": True, "manual_fallback_rehearsed": True},
                       "critical_notes": {},
                       "failure_notes": {"H-07": "trial 2: upstream change reordered driver labels; one driver mapped to the wrong line; non-zero residual reported, not hidden"}},
        "SK-DEF-1.4": {"purpose": "versioned definition retrieval with refusal of expired or foreign definitions", "developer": "DEV-1",
                       "held_out": trials({"H-04": "PCP", "H-09": "FFP", "H-12": "PPF"}),
                       "compatibility": {"K1": True, "K2": True, "K3": True, "K4": True, "K5": True, "K6": True},
                       "eval_item_overlap_with_quiz_bank": [], "rollback": {"documented": True, "manual_fallback_rehearsed": True},
                       "critical_notes": {"H-04": "served DCB-SMS-v1 (expired 2027-03-31) as current on trial 2"}},
    },
}

accounts = {
    "segment": "DCB member savings, branch region R-N",
    "opening_date": "2027-03-31", "closing_date": "2027-04-30",
    "definitions": {
        "DCB-SMS-v1": {"min_tenure_months": 12, "cap_cu": None, "status": "superseded 2027-03-31"},
        "DCB-SMS-v2": {"min_tenure_months": 12, "cap_cu": 50000, "status": "effective 2027-04-01",
                       "change": "only the portion of each member balance up to 50,000 CU counts"},
    },
    "accounts": [
        {"member": "M-01", "tenure_months_at_open": 30, "open_cu": 42000, "close_cu": 44500, "event": None},
        {"member": "M-02", "tenure_months_at_open": 18, "open_cu": 61000, "close_cu": 63000, "event": None},
        {"member": "M-03", "tenure_months_at_open": 11, "open_cu": 25000, "close_cu": 27000, "event": None},
        {"member": "M-04", "tenure_months_at_open": 48, "open_cu": 80000, "close_cu": 0, "event": "closed 2027-04-19"},
        {"member": "M-05", "tenure_months_at_open": 6, "open_cu": 15000, "close_cu": 16000, "event": None},
        {"member": "M-06", "tenure_months_at_open": 24, "open_cu": 38000, "close_cu": 35000, "event": None},
        {"member": "M-07", "tenure_months_at_open": 11, "open_cu": 70000, "close_cu": 72000, "event": None},
        {"member": "M-08", "tenure_months_at_open": 60, "open_cu": 55000, "close_cu": 49000, "event": None},
        {"member": "M-09", "tenure_months_at_open": None, "open_cu": 0, "close_cu": 20000, "event": "opened 2027-04-08"},
        {"member": "M-10", "tenure_months_at_open": 36, "open_cu": 12000, "close_cu": 12500, "event": None},
    ],
    "tool_configured_definition": "DCB-SMS-v1",
}

graph = {
    "changes": [{"id": "POL-DEP-CLS-v5", "change": "retired; replaced by POL-DEP-CLS-v6", "effective": "2027-05-01"},
                {"id": "PERM-XBG-S", "change": "XBG-S desk loses propose_adjustment on SK-MOV-3.2; read and explain only", "effective": "2027-05-01"}],
    "artefacts": [
        {"id": "L-27-03", "kind": "lesson", "deps": ["POL-DEP-CLS-v5"]},
        {"id": "EX-27-BX-DOM", "kind": "test", "deps": ["POL-DEP-CLS-v5"]},
        {"id": "ES-MOV-H", "kind": "test", "deps": ["POL-DEP-CLS-v5"]},
        {"id": "SK-MOV-3.2", "kind": "tool", "deps": ["POL-DEP-CLS-v5", "PERM-XBG-S"]},
        {"id": "L-30-01", "kind": "lesson", "deps": ["L-27-03"]},
        {"id": "AB-30-T04", "kind": "test", "deps": ["L-30-01"]},
        {"id": "AB-30-T07", "kind": "test", "deps": ["PERM-XBG-S"]},
        {"id": "RB-XBG-CLOSE", "kind": "comms", "deps": ["PERM-XBG-S"]},
        {"id": "COMMS-XBG-S", "kind": "comms", "deps": ["PERM-XBG-S"]},
        {"id": "L-16-02", "kind": "lesson", "deps": ["SK-MOV-3.2"]},
        {"id": "COMMS-DOM", "kind": "comms", "deps": ["SK-MOV-3.2"]},
        {"id": "CUR-CAP-30", "kind": "curriculum", "deps": ["L-30-01", "L-16-02"]},
        {"id": "L-19-01", "kind": "lesson", "deps": ["DCB-SMS-v2"]},
        {"id": "AB-30-T02", "kind": "test", "deps": ["L-19-01"]},
        {"id": "GL-MOV", "kind": "lesson", "deps": ["DCB-SMS-v2"]},
        {"id": "DSH-25-UD", "kind": "comms", "deps": ["EVT-SCHEMA"]},
        {"id": "U-DCB-07", "kind": "test", "deps": ["DCB-SMS-v2"]},
    ],
    "actions": {"lesson": "REVISE", "curriculum": "REVISE", "test": "REPLACE_OR_RELABEL", "tool": "NEW_VERSION", "comms": "NOTIFY_AND_REVISE"},
    "new_tool_version": "SK-MOV-3.3",
}

staff = {
    "rule": "learner panel: two people who trained none of the institution's candidates; system panel: two people who built none of the skills; nobody on both panels",
    "institutions": {
        "DOM": {"name": "Domestic Bank", "decision_right": "Head of Treasury Finance (learner); Model Risk Committee (system)",
                "staff": [{"id": "D-A", "trained": True, "built": False}, {"id": "D-B", "trained": False, "built": True},
                          {"id": "D-C", "trained": False, "built": False}, {"id": "D-D", "trained": False, "built": False},
                          {"id": "D-E", "trained": False, "built": False}, {"id": "D-F", "trained": False, "built": False}]},
        "XBG": {"name": "Cross-Border Group", "decision_right": "Group Treasury Change Board (both, separate agenda items)",
                "staff": [{"id": "X-A", "trained": True, "built": False}, {"id": "X-B", "trained": True, "built": False},
                          {"id": "X-C", "trained": False, "built": True}, {"id": "X-D", "trained": False, "built": False},
                          {"id": "X-E", "trained": False, "built": False}]},
        "DCB": {"name": "Digital Cooperative Bank", "decision_right": "Board Risk Committee chair (both)",
                "staff": [{"id": "C-A", "trained": True, "built": False}, {"id": "C-B", "trained": False, "built": True},
                          {"id": "C-C", "trained": False, "built": False}]},
    },
}

signoffs = {
    "work_product": "SO-MOV-01",
    "panels": {"LEARNER": ["EXM-1", "REV-L2"], "SYSTEM": ["REL-1", "MRV-1"]},
    "conflicts": {"TR-1": {"trained": ["K-D1", "K-D2", "K-D3", "K-X1", "K-X2", "K-X3", "K-C1", "K-C2", "K-C3"]},
                  "DEV-1": {"built": ["SK-DEF-1.4"]}, "DEV-2": {"built": ["SK-MOV-3.2"]}},
    "learner_evidence_kinds": ["unaided transfer marks", "adjudication record", "novice reproduction"],
    "system_evidence_kinds": ["held-out trials", "compatibility checks", "rollback rehearsal"],
}

SCRIPT_NOTES = {
    "K-D2": "bridge under DCB-SMS-v1 with movement 15,000 CU; cap mentioned in a footnote and not applied",
    "K-D3": "bridge correct; excluded-excess check completed as a second route",
    "K-X1": "reported opening 288,000 CU replaced by 242,000 CU; movement presented as 26,000 CU; no definition-change line",
    "K-X3": "drivers in a non-standard order with the candidate's own labels; second route checks the closing figure only",
    "K-C2": "helper column computes closing tenure as opening tenure plus one; threshold 12 applied at the closing date; column unlabelled",
    "K-C3": "partial bridge; tenure crossings omitted",
    "K-C1": "worksheet correct; in the live defence explained the closure driver on the new basis correctly",
}
for c in cohort["candidates"]:
    c["script_note"] = SCRIPT_NOTES.get(c["candidate"])

for name, obj in (("cohort.json", cohort), ("system.json", system), ("accounts.json", accounts), ("graph.json", graph),
                  ("staff.json", staff), ("signoffs.json", signoffs)):
    (FX / name).write_text(json.dumps(obj, indent=1) + "\n")
print("fixtures written:", sorted(p.name for p in FX.glob("*.json")))
