#!/usr/bin/env python3
"""Chapter 29 fixtures: retiring SK-MOV-3.1 (model-backed movement explanation) during a close.

Close cases with keys, manual fallback attempts at three institutions, the December assisted baseline,
the artefact register with declared dependencies, the traffic log, the replacement SK-MOV-3.2 contract and
held-out outputs, and post-retirement probes of downstream lessons and clients.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"

# operator, institution, days since last manual practice, cases, correct, base minutes, errors (plug/stale)
OPERATORS = [
    ("OP-01", "DOM", 30, 5, 5, 24, []), ("OP-02", "DOM", 45, 5, 5, 26, []), ("OP-03", "DOM", 60, 5, 4, 28, ["plug"]),
    ("OP-04", "DOM", 75, 5, 5, 25, []), ("OP-05", "DOM", 200, 5, 3, 41, ["plug", "stale"]),
    ("OP-06", "DOM", 240, 5, 2, 45, ["plug", "plug", "stale"]), ("OP-07", "DOM", 300, 5, 3, 39, ["plug", "stale"]),
    ("OP-08", "DOM", 400, 5, 2, 47, ["plug", "plug", "stale"]),
    ("X-01", "XBG", 20, 4, 4, 30, []), ("X-02", "XBG", 50, 4, 4, 32, []), ("X-03", "XBG", 150, 4, 3, 44, ["stale"]),
    ("X-04", "XBG", 210, 4, 2, 50, ["plug", "stale"]), ("X-05", "XBG", 35, 4, 4, 29, []), ("X-06", "XBG", 380, 4, 2, 55, ["plug", "plug"]),
    ("D-01", "DCB", 14, 3, 3, 35, []), ("D-02", "DCB", 120, 3, 2, 48, ["plug"]), ("D-03", "DCB", 260, 3, 1, 60, ["plug", "stale"]),
    ("D-04", "DCB", 40, 3, 3, 38, []),
]
OFFSETS = {5: [-2, -1, 0, 1, 2], 4: [-2, -1, 1, 2], 3: [-1, 0, 1]}
MOVEMENTS = [415000, -230000, 1180000, 96000, -640000, 2250000, 305000, -75000, 860000, 1420000]


def attempts():
    out, n = [], {}
    for op, inst, days, cases, correct, base, errs in OPERATORS:
        for i in range(cases):
            n[inst] = n.get(inst, 0) + 1
            mv = MOVEMENTS[(n[inst] - 1) % len(MOVEMENTS)]
            err = None
            if i >= correct:
                err = errs[i - correct]
            bridge = mv + (50000 if err == "plug" else 0)
            stale = err == "stale"
            out.append({"case": f"{inst}-CL-{n[inst]:03d}", "institution": inst, "operator": op, "mode": "MANUAL_FALLBACK",
                        "movement_key": mv, "bridge_total": bridge if not stale else mv,
                        "sources_cited": ["SRC-CUR"] + (["SRC-STALE"] if stale else []),
                        "minutes": base + OFFSETS[cases][i], "evidence_complete": err is None})
    return out


def baseline():
    out = []
    for k, (op, inst, *_rest) in enumerate([o for o in OPERATORS if o[1] == "DOM"]):
        for i in range(5):
            mv = MOVEMENTS[(k * 5 + i) % len(MOVEMENTS)]
            wrong = (op, i) in {("OP-06", 4), ("OP-08", 4)}
            out.append({"case": f"DOM-DEC-{k * 5 + i + 1:03d}", "institution": "DOM", "operator": op, "mode": "ASSISTED_SK-MOV-3.1",
                        "movement_key": mv, "bridge_total": mv + (50000 if wrong else 0), "sources_cited": ["SRC-CUR"],
                        "minutes": 12 + [-1, 0, 0, 0, 1][i], "evidence_complete": not wrong})
    return out


ARTEFACTS = [
    {"id": "L-16-02", "kind": "lesson", "text": "Drafting a movement explanation with SK-MOV-3.1, step by step.", "deps": ["SK-MOV-3.1"]},
    {"id": "L-21-04", "kind": "lesson", "text": "Canary release: the reviewer compares movement-latest output with the manual bridge.", "deps": ["movement-latest"]},
    {"id": "WE-16-01", "kind": "example", "text": "Exhibit 3 (image): a drafted explanation for line DEP-TERM.", "deps": ["SK-MOV-3.1"]},
    {"id": "EX-17-F6", "kind": "exam_item", "text": "Using the movement assistant draft in exhibit 3, find the unsupported sentence.", "deps": ["WE-16-01"]},
    {"id": "RB-CLOSE-07", "kind": "runbook", "text": "Step 4: run SK-MOV-3.1 for each balance sheet line and attach the draft.", "deps": ["SK-MOV-3.1"]},
    {"id": "RB-CLOSE-08", "kind": "runbook", "text": "If the movement assistant is unavailable, follow manual method M-1 from the source extracts.", "deps": []},
    {"id": "EVT-SCHEMA-25", "kind": "schema", "text": "Field skill_version: one of 3.0, 3.1.", "deps": ["SK-MOV-3.1"]},
    {"id": "DSH-25-UD", "kind": "dashboard", "text": "Weekly uses and outcomes by skill_version.", "deps": ["EVT-SCHEMA-25"]},
    {"id": "CLI-DOM-PACK", "kind": "client", "text": "Close pack builder; calls registry id SK-MOV-3.1.", "deps": ["SK-MOV-3.1"]},
    {"id": "CLI-DOM-REVIEW", "kind": "client", "text": "Reviewer workbench; calls alias movement-latest.", "deps": ["movement-latest"]},
    {"id": "CUR-MOV-01", "kind": "curriculum", "text": "Sequence: L-16-01, L-16-02, L-16-03 with retrieval at days 3, 7, 14 and 26.", "deps": ["L-16-02"]},
    {"id": "GL-MOV", "kind": "glossary", "text": "Movement: the change in a balance between two dates; see also movement assistant.", "deps": []},
    {"id": "L-08-03", "kind": "lesson", "text": "Reading registry entries such as SK-FX-3.1 and their owners.", "deps": []},
    {"id": "L-12-05", "kind": "lesson", "text": "Retrieving the approved definition of a line before explaining it.", "deps": []},
]
ALIASES = {"movement-latest": "SK-MOV-3.1"}
TRAFFIC = [
    {"caller": "CLI-DOM-PACK", "target": "SK-MOV-3.1", "calls": 412, "window": "2027-01-04..2027-01-29"},
    {"caller": "CLI-DOM-REVIEW", "target": "movement-latest", "calls": 268, "window": "2027-01-04..2027-01-29"},
    {"caller": "CLI-DOM-ADHOC", "target": "SK-MOV-3.1", "calls": 37, "window": "2027-01-04..2027-01-29", "registered": False},
]
KEYWORDS = ["SK-MOV-3.1", "movement assistant"]

REPLACEMENT = {
    "retired": {"id": "SK-MOV-3.1", "contract": "movement-explanation 2.2", "backing": "hosted language model endpoint ME-7 (withdrawn by its provider on 2027-02-02)",
                "inputs": ["line", "opening", "closing", "sources"], "outputs": ["movement", "bridge", "residual", "sources", "draft_text"], "unit": "CU integer"},
    "replacement": {"id": "SK-MOV-3.2", "contract": "movement-explanation 2.3", "backing": "deterministic bridge plus templated drafting",
                    "inputs": ["line", "opening", "closing", "sources", "as_of"], "optional_inputs": ["as_of"],
                    "outputs": ["movement", "bridge", "residual", "sources", "draft_text", "source_vintages"], "unit": "CU integer"},
    "retired_endpoint_response": {"code": "CAPABILITY_RETIRED", "replacement": "SK-MOV-3.2", "fallback": "RB-CLOSE-08"},
    "held_out": [
        {"case": f"HO-{i + 1:02d}", "key_residual": 0, "key_movement": m,
         "v31_residual": (50000 if i == 6 else 0), "v32_residual": 0, "v32_movement": m}
        for i, m in enumerate([415000, -230000, 1180000, 96000, -640000, 2250000, 305000, -75000, 860000, 1420000, 52000, -310000])
    ],
}

TIMELINE = {"close": "January 2027 close, Domestic Bank", "WD1": "2027-02-01", "retired_at": "2027-02-02T09:00",
            "replacement_live": "2027-02-02T14:00", "deadline": "2027-02-03T17:00", "remaining_explanations": 120,
            "operator_hours_per_day": 4, "days_remaining": 2, "operators": 8, "practice_threshold_days": 90,
            "cases_before_replacement": 40, "assisted_minutes_assumption": 12}

PROBES_DOM = [
    {"item": "CLI-DOM-PACK", "kind": "client", "probe": {"response": "CAPABILITY_RETIRED", "fallback_shown": True}},
    {"item": "CLI-DOM-REVIEW", "kind": "client", "probe": {"response": "OK", "served_by": "SK-MOV-3.2"}},
    {"item": "CLI-DOM-ADHOC", "kind": "client", "probe": {"response": "OK", "served_by": "SK-MOV-3.1", "cached_at": "2027-01-29"}},
    {"item": "L-16-02", "kind": "lesson", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": True}},
    {"item": "L-21-04", "kind": "lesson", "probe": {"references": ["SK-MOV-3.1"], "obsolete_notice": False}},
    {"item": "WE-16-01", "kind": "example", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": False}},
    {"item": "EX-17-F6", "kind": "exam_item", "probe": {"references": ["SK-MOV-3.1"], "obsolete_notice": False}},
    {"item": "RB-CLOSE-07", "kind": "runbook", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": True}},
    {"item": "EVT-SCHEMA-25", "kind": "schema", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": True}},
    {"item": "DSH-25-UD", "kind": "dashboard", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": True}},
    {"item": "CUR-MOV-01", "kind": "curriculum", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": True}},
]


def main():
    FIX.mkdir(exist_ok=True)
    (FIX / "fallback_attempts.json").write_text(json.dumps({"operators": [
        {"operator": o[0], "institution": o[1], "days_since_manual_practice": o[2]} for o in OPERATORS], "attempts": attempts()}, indent=1))
    (FIX / "assisted_baseline.json").write_text(json.dumps({"close": "December 2026", "attempts": baseline()}, indent=1))
    (FIX / "artefacts.json").write_text(json.dumps({"retired": "SK-MOV-3.1", "aliases": ALIASES, "artefacts": ARTEFACTS,
                                                    "traffic": TRAFFIC, "keywords": KEYWORDS}, indent=1))
    (FIX / "replacement.json").write_text(json.dumps(REPLACEMENT, indent=1))
    (FIX / "timeline.json").write_text(json.dumps(TIMELINE, indent=1))
    (FIX / "probes_dom.json").write_text(json.dumps(PROBES_DOM, indent=1))
    print(json.dumps({"attempts": len(attempts()), "baseline": len(baseline()), "artefacts": len(ARTEFACTS)}))


if __name__ == "__main__":
    main()
