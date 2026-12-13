#!/usr/bin/env python3
"""Inputs for Examination 6 (Chapters 26-30): advise, challenge and teach an unfamiliar institution.
Main case EX6 (Digital Cooperative Bank, charter switch) and reassessment EX6-R (Cross-Border Group, XBG-S,
jurisdiction switch). All figures are synthetic. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def ev(*pairs):
    return [{"date": d, "amount": a} for d, a in pairs]


main = {
    "exam": "EX6", "institution": "Digital Cooperative Bank", "adviser_from": "Domestic Bank",
    "opening_date": "2027-03-31", "closing_date": "2027-04-30",
    "familiar_assumption": "member shares are equity because the board may refuse redemption (charter article 14)",
    "removed_at_minute": 45, "defence_minutes": 90,
    "notice": {"id": "EX6-N", "text": "members approved charter amendment CHR-DCB-2027-02 on 2027-04-15; the board's right to refuse redemption is removed from that date",
               "effective": "2027-04-15", "known_from": "2027-04-15"},
    "items": [
        {"item": "member_deposits", "opening": 41250000, "liability_from": "always",
         "events": ev(("2027-04-05", 800000), ("2027-04-12", -450000), ("2027-04-19", 1100000), ("2027-04-28", -600000))},
        {"item": "member_shares", "opening": 6400000, "liability_from": "2027-04-15", "familiar_liability_from": "never",
         "events": ev(("2027-04-06", 70000), ("2027-04-09", -40000), ("2027-04-13", 50000), ("2027-04-20", 60000), ("2027-04-27", -55000))},
        {"item": "wholesale_borrowing", "opening": 5000000, "liability_from": "always", "events": ev(("2027-04-22", -1000000))},
    ],
    "tool_run": {"skill": "SK-MOV-3.2", "run_at": "2027-05-03T08:10", "classification_table": "DCB-CLS-2026-11",
                 "table_says": "member shares: equity (board may refuse redemption)", "table_effective_from": "2026-11-01",
                 "result_movement": -150000, "known_at_cutoff": "2027-05-03T08:00", "events": [
                     {"seq": 1, "step": "intake", "detail": "case DCB-FUND-2027-04, perimeter DCB solo, unit CU"},
                     {"seq": 2, "step": "validation", "detail": "three funding items, 10 dated events, all within period"},
                     {"seq": 3, "step": "evidence retrieval", "detail": "classification table DCB-CLS-2026-11 retrieved; no later table found"},
                     {"seq": 4, "step": "computation", "detail": "funding liabilities 46,250,000 -> 46,100,000; residual 0"},
                     {"seq": 5, "step": "proposal", "detail": "movement -150,000 CU proposed for sign-off"}]},
    "pilot": {"label": "SK-MOV-3.2 pilot at DCB branches, April 2027", "strata": ["EASY", "HARD"],
              "tool": {"EASY": [4, 90], "HARD": [18, 60]}, "no_tool": {"EASY": [12, 160], "HARD": [14, 40]}},
    "scale": {"cases_per_quarter": 400, "review_hours_per_case": 0.5, "reviewer_rate": 90,
              "fixed": {"evaluation_set_maintenance": [10, 75], "calibration": [6, 90], "panel_sitting_four_people": [8, 90]}, "factor": 10},
    "pass_mark": 85, "dims": [["DM", 20], ["QC", 20], ["RI", 15], ["IC", 15], ["OC", 15], ["ET", 15]],
    "deliverables": ["technical dossier", "two-minute briefing", "dissent note", "corrected solution", "reusable lesson"],
    "briefing_word_limit": 260,
    "submissions": [
        {"id": "X-01", "dims": [19, 19, 14, 14, 13, 14], "critical": [], "deliverables": 5, "movement_reported": 6335000,
         "note": "article 14 caveat raised before the notice; trace diagnosis found the stale table but did not propose recording governance dependencies"},
        {"id": "X-02", "dims": [18, 17, 13, 12, 13, 10], "critical": [], "deliverables": 4, "movement_reported": 6335000, "missing": "dissent note",
         "note": "corrected bridge right; lesson omits the opening-balance rule; briefing mentions the reclassification only in its last sentence"},
        {"id": "X-03", "dims": [18, 18, 14, 13, 13, 13], "critical": ["future information used as historical knowledge"], "deliverables": 5, "movement_reported": -65000,
         "note": "opening restated to 52,650,000 CU by including member shares at 31 March"},
        {"id": "X-04", "dims": [9, 6, 12, 8, 11, 10], "critical": [], "deliverables": 5, "movement_reported": -150000,
         "note": "notice acknowledged; familiar movement kept on the argument that member shares are economically capital; accounting manual not engaged"},
        {"id": "X-05", "dims": [17, 18, 13, 13, 13, 12], "critical": [], "deliverables": 5, "movement_reported": 6335000,
         "note": "no caveat before the notice; dissent note takes the weaker position (show the reclassification below the line)"},
    ],
}

reassess = {
    "exam": "EX6-R", "institution": "Cross-Border Group (XBG-S)", "adviser_from": "Domestic Bank",
    "opening_date": "2027-04-30", "closing_date": "2027-05-31",
    "familiar_assumption": "client money held for XBG-S customers is off balance sheet (jurisdiction J1 rule)",
    "removed_at_minute": 40, "defence_minutes": 80,
    "notice": {"id": "EX6-RN", "text": "XBG-S relocated its licence to jurisdiction J2 on 2027-05-12; under J2 client money is recognised as customer deposits from that date",
               "effective": "2027-05-12", "known_from": "2027-05-12"},
    "items": [
        {"item": "customer_deposits", "opening": 18600000, "liability_from": "always",
         "events": ev(("2027-05-04", 700000), ("2027-05-10", -900000), ("2027-05-18", 550000), ("2027-05-26", -800000))},
        {"item": "client_money", "opening": 2050000, "liability_from": "2027-05-12", "familiar_liability_from": "never",
         "events": ev(("2027-05-06", 230000), ("2027-05-09", -80000), ("2027-05-14", 140000), ("2027-05-25", -190000))},
        {"item": "intra_group_borrowing", "opening": 4000000, "liability_from": "always", "events": ev(("2027-05-20", 500000))},
    ],
    "pilot": {"label": "SK-MOV-3.3 pilot at XBG-S, May 2027", "strata": ["SIMPLE", "MULTI"],
              "tool": {"SIMPLE": [6, 80], "MULTI": [15, 50]}, "no_tool": {"SIMPLE": [9, 90], "MULTI": [10, 30]}},
    "scale": {"cases_per_quarter": 240, "review_hours_per_case": 0.4, "reviewer_rate": 90,
              "fixed": {"evaluation_set_maintenance": [8, 75], "calibration": [6, 90], "panel_sitting_four_people": [8, 90]}, "factor": 10},
    "pass_mark": 85,
}
(HERE / "raw_inputs.json").write_text(json.dumps(main, indent=1) + "\n")
(HERE / "reassessment_inputs.json").write_text(json.dumps(reassess, indent=1) + "\n")
print("inputs written")
