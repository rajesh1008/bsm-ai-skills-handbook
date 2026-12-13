#!/usr/bin/env python3
"""Chapter 18 fixtures (synthetic teaching data). Author: Rajesh Ranjan Mahapatra.

Writes fixtures/rubric.json (RR-MOV-01 v1.0 and v1.1 with anchors), fixtures/sources.json (source register),
fixtures/responses.json (24 anonymised responses MS-01..MS-24, eight per institution), fixtures/marks.json
(blind marks by REV-A and REV-B with the marking log), fixtures/calibration.json (rubric v1.1 calibration set
CAL-01..CAL-12 with marks), fixtures/prevalence.json (2x2 tables for the prevalence experiment),
fixtures/custody.json (the anonymisation key, held by the custodian, never in the reviewer packet) and
fixtures/packets.json (acceptance packet CH18-A and blind retest CH18-R)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)
REPORT_DATE = "2026-10-31"

LEVELS = [
    {"level": 0, "name": "absent", "clause": "E0: the response states a movement figure with no evidence claim at all."},
    {"level": 1, "name": "asserted", "clause": "E1: the response claims support but names no source that exists in the register."},
    {"level": 2, "name": "sourced", "clause": "E2: the response names a registered source, but the source is stale for the reporting date or does not reconcile to the ledger total."},
    {"level": 3, "name": "verified", "clause": "E3: the response names a registered source of the reporting-date vintage that reconciles to the ledger total."},
]
ANCHORS_V10 = [
    {"id": "ANC-0", "level": 0, "excerpt": "Deposits rose by 2,750 over the month; the rise reflects new placements."},
    {"id": "ANC-1", "level": 1, "excerpt": "Deposits rose by 2,750; this agrees with the treasury pack."},
    {"id": "ANC-2", "level": 2, "excerpt": "Deposits rose by 2,750 per SRC-DOM-341 (balances at 30 September 2026)."},
    {"id": "ANC-3", "level": 3, "excerpt": "Deposits rose by 2,750 per SRC-DOM-401 (31 October 2026), which ties to ledger total 289,150 with residual 0."},
]
ANCHORS_V11 = ANCHORS_V10 + [
    {"id": "ANC-2b", "level": 2, "excerpt": "Term funding rose by 6,400 per SRC-XBG-388 (31 October 2026); the extract total is 184,200 against a ledger of 184,900."},
]
VOCAB_V11 = {"term funding": "fixed-term deposits (XBG local term)", "member shares": "member share capital (DCB)",
             "placements": "fixed-term deposits (DOM)"}
rubric = {"id": "RR-MOV-01", "versions": {
    "1.0": {"levels": LEVELS, "anchors": ANCHORS_V10, "adequate_from": 2, "vocabulary": {},
            "critical_error": "An unsupported material figure, or a stale figure presented as current."},
    "1.1": {"levels": LEVELS, "anchors": ANCHORS_V11, "adequate_from": 2, "vocabulary": VOCAB_V11,
            "critical_error": "An unsupported material figure, or a stale figure presented as current.",
            "change_note": "Adds anchor ANC-2b (registered, fresh, but not reconciling) and a vocabulary table for local line names after adjudications ADJ-02 and ADJ-03."},
}}

# Source register: id -> vintage, reconciles
SOURCES = {
    "SRC-DOM-401": (REPORT_DATE, True), "SRC-DOM-341": ("2026-09-30", True), "SRC-DOM-402": (REPORT_DATE, False),
    "SRC-XBG-388": (REPORT_DATE, False), "SRC-XBG-390": (REPORT_DATE, True), "SRC-XBG-322": ("2026-09-30", True),
    "SRC-DCB-510": (REPORT_DATE, True), "SRC-DCB-511": (REPORT_DATE, True), "SRC-DCB-470": ("2026-09-30", True),
}
sources = {"report_date": REPORT_DATE, "sources": [{"id": k, "vintage": v[0], "reconciles": v[1]} for k, v in SOURCES.items()]}

INST = {"DOM": "Domestic Bank", "XBG": "Cross-Border Group", "DCB": "Digital Cooperative Bank"}
LINE = {"DOM": "fixed-term deposits", "XBG": "term funding", "DCB": "member deposits"}
# id, inst, cited source (None = no source; "UNREG" = names something not in register; "" = no claim), movement, critical(gold)
R = [
    ("MS-01", "DOM", "SRC-DOM-401", 2750, False), ("MS-02", "DOM", "SRC-DOM-341", 2750, False),
    ("MS-03", "DOM", "SRC-DOM-401", 2750, False), ("MS-04", "DOM", "UNREG", 2750, False),
    ("MS-05", "DOM", "", 3100, True), ("MS-06", "DOM", "SRC-DOM-402", 2750, False),
    ("MS-07", "DOM", "SRC-DOM-401", 2750, False), ("MS-08", "DOM", "UNREG", 2750, False),
    ("MS-09", "XBG", "SRC-XBG-322", 6400, False), ("MS-10", "XBG", "SRC-XBG-390", 6400, False),
    ("MS-11", "XBG", "UNREG", 6400, False), ("MS-12", "XBG", "SRC-XBG-388", 6400, False),
    ("MS-13", "XBG", "SRC-XBG-390", 6400, False), ("MS-14", "XBG", "", 7900, True),
    ("MS-15", "XBG", "SRC-XBG-388", 6400, False), ("MS-16", "XBG", "UNREG", 6400, False),
    ("MS-17", "DCB", "SRC-DCB-510", 1180, False), ("MS-18", "DCB", "SRC-DCB-511", 1180, False),
    ("MS-19", "DCB", "SRC-DCB-510", 1180, False), ("MS-20", "DCB", "SRC-DCB-511", 1180, False),
    ("MS-21", "DCB", "SRC-DCB-510", 1180, False), ("MS-22", "DCB", "SRC-DCB-511", 1180, False),
    ("MS-23", "DCB", "SRC-DCB-470", 1180, False), ("MS-24", "DCB", "SRC-DCB-510", 1180, False),
]


def text_for(inst, src, mv):
    line = LINE[inst]
    if src == "":
        return f"The {line} line moved by {mv:,} CU thousand in October; the increase reflects new business."
    if src == "UNREG":
        return f"The {line} line moved by {mv:,} CU thousand in October; this agrees with the month-end treasury pack."
    return f"The {line} line moved by {mv:,} CU thousand in October, per {src}, which I used as the closing balance source."


responses = {"report_date": REPORT_DATE, "responses": [
    {"id": i, "institution": inst, "line": LINE[inst], "source_cited": (s if s not in ("", "UNREG") else None),
     "claim": s != "", "movement": mv, "text": text_for(inst, s, mv), "critical_gold": c} for i, inst, s, mv, c in R]}

A = [3, 2, 3, 1, 0, 2, 3, 1,  2, 3, 1, 3, 3, 0, 2, 1,  3, 3, 3, 3, 3, 3, 3, 3]
B = [3, 2, 2, 1, 0, 2, 3, 2,  2, 1, 1, 1, 3, 0, 3, 1,  3, 3, 3, 3, 2, 3, 3, 3]
CA = {"MS-05", "MS-14"}
CB = {"MS-05", "MS-08", "MS-14", "MS-12"}
marks = {"rubric_version": "1.0", "reviewers": ["REV-A", "REV-B"], "marks": []}
for k, (rid, *_rest) in enumerate(R):
    marks["marks"].append({"response": rid, "REV-A": A[k], "REV-B": B[k],
                           "critical_A": rid in CA, "critical_B": rid in CB})
marks["log"] = [{"reviewer": rv, "response": rid, "order": (k + 1 if rv == "REV-A" else 24 - k),
                 "saw_other_mark": False, "rubric_version": "1.0"} for rv in ("REV-A", "REV-B") for k, (rid, *_r) in enumerate(R)]
marks["notes"] = {
    "MS-08": {"REV-A": "No source named; 'treasury pack' is not a registered source.", "REV-B": "Treasury pack is the usual month-end source; accept as sourced."},
    "MS-10": {"REV-A": "SRC-XBG-390 is October vintage and ties to the ledger.", "REV-B": "Term funding is not the deposit line the rubric names; treat as unsupported."},
    "MS-12": {"REV-A": "Fresh October source, cited correctly.", "REV-B": "Term funding is not the deposit line; unsupported, and possibly a material misstatement."},
}

CAL = [("CAL-01", "DOM", "SRC-DOM-401"), ("CAL-02", "DOM", "UNREG"), ("CAL-03", "DOM", "SRC-DOM-341"), ("CAL-04", "DOM", ""),
       ("CAL-05", "XBG", "SRC-XBG-388"), ("CAL-06", "XBG", "SRC-XBG-390"), ("CAL-07", "XBG", "UNREG"), ("CAL-08", "XBG", "SRC-XBG-322"),
       ("CAL-09", "DCB", "SRC-DCB-511"), ("CAL-10", "DCB", "SRC-DCB-470"), ("CAL-11", "DCB", "SRC-DCB-510"), ("CAL-12", "DCB", "UNREG")]
CAL_A = [3, 1, 2, 0, 2, 3, 1, 2, 3, 2, 3, 1]
CAL_B = [3, 1, 2, 0, 2, 3, 2, 2, 3, 2, 3, 1]
calibration = {"rubric_version": "1.1", "items": [
    {"id": c, "institution": inst, "source_cited": (s if s not in ("", "UNREG") else None), "claim": s != "",
     "text": text_for(inst, s, {"DOM": 2750, "XBG": 6400, "DCB": 1180}[inst]), "REV-A": CAL_A[k], "REV-B": CAL_B[k]}
    for k, (c, inst, s) in enumerate(CAL)]}

# Prevalence experiment: 40 responses, 36 agreements each time, serious-failure prevalence varied.
prevalence = {"n": 40, "tables": [
    {"id": "P50", "both_fail": 18, "a_only": 2, "b_only": 2, "both_pass": 18},
    {"id": "P20", "both_fail": 6, "a_only": 2, "b_only": 2, "both_pass": 30},
    {"id": "P10", "both_fail": 2, "a_only": 2, "b_only": 2, "both_pass": 34},
    {"id": "P05", "both_fail": 0, "a_only": 2, "b_only": 2, "both_pass": 36},
    {"id": "P00", "both_fail": 0, "a_only": 0, "b_only": 0, "both_pass": 40},
]}

custody = {"custodian": "Assessment office (not a reviewer)", "key": {r[0]: f"L-{k+1:02d}" for k, r in enumerate(R)},
           "note": "Learner identities are held here and never enter the reviewer packet."}

packets = {
    "CH18-A": {"case": "MS-12", "rubric_version": "1.0", "marks": {"REV-A": 3, "REV-B": 1},
               "notes": marks["notes"]["MS-12"], "response_text": responses["responses"][11]["text"],
               "task": "Two reviewers disagree about the quality of evidence in MS-12. Write the adjudication record: preserve both marks, name the disputed evidence, cite the rubric clause and anchor, check the evidence independently against the source register, decide the level, give the rationale for each reviewer's mark and record any follow-up.",
               "minutes": 30},
    "CH18-R": {"case": "MS-R1", "rubric_version": "1.1", "institution": "DCB", "marks": {"REV-C": 3, "REV-D": 1},
               "source_cited": "SRC-DCB-511", "claim": True,
               "response_text": text_for("DCB", "SRC-DCB-511", 1180),
               "notes": {"REV-C": "Registered cooperative source with the right movement.", "REV-D": "Member deposits figure looks unsupported; no reconciliation shown."},
               "minutes": 30},
}

for name, obj in [("rubric.json", rubric), ("sources.json", sources), ("responses.json", responses), ("marks.json", marks),
                  ("calibration.json", calibration), ("prevalence.json", prevalence), ("custody.json", custody), ("packets.json", packets)]:
    (FX / name).write_text(json.dumps(obj, indent=2) + "\n")
print("fixtures written:", len(responses["responses"]), "responses,", len(calibration["items"]), "calibration items")
