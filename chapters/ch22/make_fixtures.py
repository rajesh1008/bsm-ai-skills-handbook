#!/usr/bin/env python3
"""Chapter 22 fixtures (synthetic teaching data). Author: Rajesh Ranjan Mahapatra.

Writes fixtures/policy_change.json (POL-LIQ-04 v3 -> v4 for business unit XBG-N: operational deposit minimum
relationship 12 -> 24 months, effective 2027-03-01), fixtures/artefacts.json (definitions, lessons, example solutions,
permissions and skill manifests with dependencies and keyword flags), fixtures/certifications.json (CERT-01..CERT-12
with evidence and replay cases), fixtures/approval.json (approval record AR-POL-LIQ-04-v4, first draft and corrected),
fixtures/register.json (control register CTRL-GOV-01, C-01..C-08 with evidence validity), fixtures/course.json
(cohort XC-3, sessions S1-S5, learners XC3-01..XC3-08, reviewers RV-3 and RV-5), fixtures/institutions.json and
fixtures/packets.json (acceptance packet CH22-A and blind retest CH22-R). All values are synthetic."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)

policy = {"policy": "POL-LIQ-04", "title": "Operational deposit classification", "from_version": 3, "to_version": 4,
          "business_unit": "XBG-N", "group": "Cross-Border Group", "approved_by_committee": "2027-02-10", "effective": "2027-03-01",
          "rule_before": {"min_relationship_months": 12}, "rule_after": {"min_relationship_months": 24},
          "definition_before": "DEF-XBGN-OPD-v2", "definition_after": "DEF-XBGN-OPD-v3", "author": "U-PO-1"}

A = [
    ("POL-LIQ-04", "policy", "XBG-N", [], True), ("POL-LIQ-S02", "policy", "XBG-S", [], True), ("POL-DOM-11", "policy", "DOM", [], True),
    ("DEF-XBGN-OPD-v2", "definition", "XBG-N", ["POL-LIQ-04"], True),
    ("DEF-XBGS-OPD-v1", "definition", "XBG-S", ["POL-LIQ-S02"], True),
    ("DEF-DOM-OPD-v1", "definition", "DOM", ["POL-DOM-11"], True),
    ("ES-16-03", "example_solution", "XBG-N", ["DEF-XBGN-OPD-v2"], False),
    ("ES-19-01", "example_solution", "XBG-N", ["DEF-XBGN-OPD-v2"], False),
    ("ES-12-02", "example_solution", "DOM", ["DEF-DOM-OPD-v1"], True),
    ("ES-11-05", "example_solution", "DOM", [], False),
    ("LS-12-04", "lesson", "XBG", ["DEF-XBGN-OPD-v2", "DEF-XBGS-OPD-v1"], True),
    ("LS-16-07", "lesson", "XBG-N", ["ES-16-03"], False),
    ("LS-17-02", "lesson", "XBG-S", ["DEF-XBGS-OPD-v1"], True),
    ("LS-19-03", "lesson", "XBG-N", ["ES-19-01"], False),
    ("LS-10-02", "lesson", "DCB", [], False),
    ("PERM-XBGN-ANL-03", "permission", "XBG-N", ["DEF-XBGN-OPD-v2"], False),
    ("PERM-XBGS-ANL-02", "permission", "XBG-S", ["DEF-XBGS-OPD-v1"], False),
    ("SM-RT-XBGN-2.1.0", "skill_manifest", "XBG-N", ["DEF-XBGN-OPD-v2"], False),
    ("SM-DR-1.3.0", "skill_manifest", "XBG", ["DEF-XBGN-OPD-v2", "DEF-XBGS-OPD-v1", "DEF-DOM-OPD-v1"], True),
    ("SM-RT-DOM-2.1.0", "skill_manifest", "DOM", ["DEF-DOM-OPD-v1"], False),
]
artefacts = {"artefacts": [{"id": i, "type": t, "entity": e, "depends_on": d, "mentions_term": m} for i, t, e, d, m in A],
             "example_answers": {
                 "ES-16-03": {"deposits": {"DP-01": [40, 1200000], "DP-04": [30, 800000], "DP-07": [18, 650000], "DP-09": [6, 300000]}},
                 "ES-19-01": {"deposits": {"DQ-02": [36, 900000], "DQ-05": [60, 450000], "DQ-08": [9, 200000]}}}}

C = [
    ("CERT-01", "XC2-01", "XBG-N", ["ES-16-03", "LS-16-07"], [30, 18, 6]),
    ("CERT-02", "XC2-02", "XBG-N", ["ES-19-01"], [36, 8]),
    ("CERT-03", "XC2-03", "XBG-N", ["ES-19-01"], [14, 40]),
    ("CERT-04", "XC2-04", "XBG-S", ["LS-17-02"], [18]),
    ("CERT-05", "XC2-05", "XBG-S", ["LS-12-04"], [20]),
    ("CERT-06", "D-11", "DOM", ["ES-12-02"], [15]),
    ("CERT-07", "XC2-07", "XBG-N", ["ES-16-03"], [26, 50]),
    ("CERT-08", "XC2-08", "XBG-N", ["LS-19-03"], [22]),
    ("CERT-09", "M-04", "DCB", ["LS-10-02"], []),
    ("CERT-10", "XC2-10", "XBG-N", ["ES-19-01"], [60, 3]),
    ("CERT-11", "XC2-11", "XBG-S", ["LS-17-02"], [13]),
    ("CERT-12", "D-12", "DOM", ["ES-11-05"], []),
]
certs = {"certifications": [{"id": i, "learner": l, "entity": e, "evidence": ev, "case_relationship_months": cs} for i, l, e, ev, cs in C],
         "levels": {"R-A": {"name": "no action", "hours": 0}, "R-B": {"name": "briefing and attestation", "hours": 0.5},
                    "R-C": {"name": "targeted re-assessment on the changed rule", "hours": 2},
                    "R-D": {"name": "full re-assessment of the task family", "hours": 4}}}

approval = {"required_order": ["policy owner", "business unit head XBG-N", "skill owner", "training lead", "second line risk"],
            "draft": [{"role": "policy owner", "user": "U-PO-1", "date": "2027-02-11"},
                      {"role": "business unit head XBG-N", "user": "U-BU-2", "date": "2027-02-12"},
                      {"role": "skill owner", "user": "U-SO-1", "date": "2027-02-15"},
                      {"role": "training lead", "user": None, "date": None},
                      {"role": "second line risk", "user": "U-RK-4", "date": "2027-03-03"}],
            "corrected": [{"role": "policy owner", "user": "U-PO-2", "date": "2027-02-11"},
                          {"role": "business unit head XBG-N", "user": "U-BU-2", "date": "2027-02-12"},
                          {"role": "skill owner", "user": "U-SO-1", "date": "2027-02-15"},
                          {"role": "training lead", "user": "U-TL-1", "date": "2027-02-17"},
                          {"role": "second line risk", "user": "U-RK-4", "date": "2027-02-24"}]}

register = {"register": "CTRL-GOV-01", "controls": [
    {"id": "C-01", "control": "policy-to-definition attestation for XBG-N operational deposits", "owner": "definitions owner (finance policy)", "evidence": "ATT-OPD-v2", "valid_from": "2026-09-01", "valid_to": "2027-02-28", "scope": ["DEF-XBGN-OPD-v2"]},
    {"id": "C-02", "control": "definition retriever corpus currency check", "owner": "skill owner (treasury tooling lead)", "evidence": "RPT-DR-0207", "valid_from": "2027-02-07", "valid_to": "2027-03-07", "scope": ["SM-DR-1.3.0"]},
    {"id": "C-03", "control": "quarterly entitlement review", "owner": "platform entitlements owner", "evidence": "ER-2027-Q1", "valid_from": "2027-01-05", "valid_to": "2027-03-31", "scope": ["PERM-XBGN-ANL-03", "PERM-XBGS-ANL-02"]},
    {"id": "C-04", "control": "reviewer calibration certificate", "owner": "training lead", "evidence": "CAL-RV-3", "valid_from": "2026-09-09", "valid_to": "2027-03-08", "scope": ["RV-3"]},
    {"id": "C-05", "control": "example solution review", "owner": "lead trainer", "evidence": "ESR-2026-12", "valid_from": "2026-12-15", "valid_to": "2027-06-30", "scope": ["ES-16-03", "ES-19-01"]},
    {"id": "C-06", "control": "certification replay after a policy change", "owner": "training lead", "evidence": None, "valid_from": None, "valid_to": None, "scope": ["CERT-*"]},
    {"id": "C-07", "control": "skill manifest approval", "owner": "skill owner (treasury tooling lead)", "evidence": "SMA-RT-XBGN-210", "valid_from": "2026-11-01", "valid_to": "2027-04-30", "scope": ["SM-RT-XBGN-2.1.0"]},
    {"id": "C-08", "control": "course content sign-off for cohort XC-3", "owner": "training lead", "evidence": "CSO-XC3", "valid_from": "2027-02-01", "valid_to": "2027-02-28", "scope": ["LS-12-04", "LS-16-07", "LS-19-03"]},
]}

course = {"cohort": "XC-3", "learners": {"XC3-01": "XBG-N", "XC3-02": "XBG-N", "XC3-03": "XBG-N", "XC3-04": "XBG-N", "XC3-05": "XBG-N",
                                         "XC3-06": "XBG-S", "XC3-07": "XBG-S", "XC3-08": "XBG-S"},
          "sessions": [{"id": "S1", "date": "2027-02-16", "topic": "retrieving entity definitions", "uses": ["LS-12-04"], "controls": ["C-01", "C-02", "C-08"]},
                       {"id": "S2", "date": "2027-02-23", "topic": "worked example on deposit drivers", "uses": ["LS-16-07", "ES-16-03"], "controls": ["C-01", "C-05", "C-08"]},
                       {"id": "S3", "date": "2027-03-02", "topic": "guided repair on deposit classification", "uses": ["ES-16-03", "SM-RT-XBGN-2.1.0"], "controls": ["C-01", "C-05", "C-07", "C-08"]},
                       {"id": "S4", "date": "2027-03-09", "topic": "transfer practice", "uses": ["LS-19-03", "ES-19-01", "SM-DR-1.3.0"], "controls": ["C-01", "C-02", "C-05", "C-08"]},
                       {"id": "S5", "date": "2027-03-16", "topic": "assessment, marked by RV-3 and RV-5", "uses": ["ES-19-01"], "controls": ["C-01", "C-04", "C-08"], "markers": {"RV-3": ["XC3-01", "XC3-02", "XC3-03", "XC3-06"], "RV-5": ["XC3-04", "XC3-05", "XC3-07", "XC3-08"]}}]}

institutions = {"DOM": {"name": "Domestic Bank", "approvers": ["head of treasury", "trainer-generalist", "second-person reviewer"], "controls": 4,
                        "register": "one spreadsheet register reviewed monthly"},
                "XBG": {"name": "Cross-Border Group", "approvers": approval["required_order"], "controls": 8,
                        "register": "group register with entity columns; entity owners attest"},
                "DCB": {"name": "Digital Cooperative Bank", "approvers": ["member services lead", "tool steward", "board risk delegate", "remote reviewer"], "controls": 5,
                        "register": "register entries carried inside the signed offline package with expiry dates"}}

packets = {"CH22-A": {"id": "CH22-A", "as_of": "2027-03-01", "cohort": "XC-3",
                      "task": "Policy evidence for XBG-N operational deposits expired on 2027-02-28, mid-course. Assign remediation: which sessions and learners, which artefacts, which owner, by when, and what happens to the tool and to certification in the meantime."},
           "CH22-R": {"id": "CH22-R", "as_of": "2027-05-03", "business_unit": "DCB savings unit", "policy": "POL-DCB-SAV-02",
                      "change": "member share withdrawal notice from 30 to 60 days, effective 2027-05-01",
                      "evidence": {"id": "ATT-SHW-v1", "valid_to": "2027-04-30", "owner": "member services lead"},
                      "sessions": {"M1": "2027-04-20", "M2": "2027-04-27", "M3": "2027-05-04", "M4": "2027-05-11"},
                      "session_uses_rule": {"M1": False, "M2": True, "M3": True, "M4": True},
                      "package": {"id": "OFF-1.3.2", "carries_rule": "30 days", "expiry": "2027-05-07"},
                      "learners": {"M-01": "savings", "M-02": "savings", "M-03": "savings", "M-04": "lending", "M-05": "lending", "M-06": "savings"}}}

for name, obj in (("policy_change", policy), ("artefacts", artefacts), ("certifications", certs), ("approval", approval),
                  ("register", register), ("course", course), ("institutions", institutions), ("packets", packets)):
    (FX / f"{name}.json").write_text(json.dumps(obj, indent=1) + "\n")
print("fixtures written")
