#!/usr/bin/env python3
"""Chapter 16 fixtures: a curriculum for the movement-explanation skill (instructor guide IG-MOV-01).

Writes fixtures/:
  curriculum.json  seven visible decisions D1-D7, the worked example WE-DOM-01, five guided-repair cases GR-1..GR-5 with a
                   fading-hint schedule, blind diagnosis BD-1, independent variants IV-XBG-01 and IV-DCB-01, modules M1-M5,
                   stage minutes, pass rule and the sign-error remediation route
  cohort.json      twelve Domestic Bank learners L-01..L-12 (mastered, hint-dependent and context-bound decisions, sign codes)
  settings.json    Domestic Bank, Cross-Border Group and Digital Cooperative Bank: session days, minutes, learners, panels, teach plan
  plans.json       acceptance packet CH16-A (certify on GR-4) and blind retest CH16-R (variant test with a sign card)
All data are synthetic. Run: python3 labs/ch16_curriculum_design/make_fixtures.py"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "fixtures"

DECISIONS = [
    {"id": "D1", "name": "Pin the business date and the two balance dates", "module": "M1"},
    {"id": "D2", "name": "Fix the perspective and sign convention", "module": "M2"},
    {"id": "D3", "name": "Fix the unit of every amount", "module": "M3"},
    {"id": "D4", "name": "List the drivers from named sources", "module": "M4"},
    {"id": "D5", "name": "Sum the drivers and compare with the movement", "module": "M4"},
    {"id": "D6", "name": "Close or label the residual", "module": "M4"},
    {"id": "D7", "name": "Check freshness and decide release or hold", "module": "M5"},
]


def drv(code, amt, sid, asof="2027-01-31"):
    return {"driver": code, "amount": amt, "source_id": sid, "as_of": asof}


WE = {
    "case_id": "WE-DOM-01", "entity": "Domestic Bank", "line": "Instant-access savings", "side": "LIABILITY",
    "unit": "CU thousands", "sign_convention": "liability balance positive; inflow to customer balances positive",
    "business_date": "2027-01-31", "opening_date": "2026-12-31", "opening": 286400, "closing": 289150,
    "drivers": [drv("new_deposits", 14200, "SRC-DOM-301"), drv("withdrawals", -12050, "SRC-DOM-302"),
                drv("interest_capitalised", 640, "SRC-DOM-303"), drv("reclass_to_fixed_term", -40, "SRC-DOM-304")],
    "steps": [
        {"decision": "D1", "chosen": "Business date 31 January 2027; opening 31 December 2026; closing 31 January 2027",
         "rejected": "Closing balance from the 30 January extract that arrived first", "why": "The movement is defined between two month-end balances; a day-early extract measures a different period", "evidence": "SRC-DOM-300 balance file header"},
        {"decision": "D2", "chosen": "Bank perspective: deposits are a liability; money in from customers raises the balance and carries a plus sign",
         "rejected": "Customer perspective, under which a deposit is an asset and a withdrawal is cash received", "why": "The line belongs to the bank's balance sheet, so the bank is the party from whose perspective events are recorded", "evidence": "Line definition GL-DOM-2110"},
        {"decision": "D3", "chosen": "All amounts in CU thousands",
         "rejected": "Interest file in whole CU taken at face value", "why": "SRC-DOM-303 states unit CU thousands in its header; every other source agrees", "evidence": "Source headers SRC-DOM-301 to 304"},
        {"decision": "D4", "chosen": "Four drivers, each from one named source",
         "rejected": "A fifth 'other' driver to absorb whatever is left", "why": "An unnamed balancing driver hides exactly the residual the bridge must expose", "evidence": "Driver register DR-DOM-2110"},
        {"decision": "D5", "chosen": "14,200 - 12,050 + 640 - 40 = 2,750 against a movement of 289,150 - 286,400 = 2,750",
         "rejected": "Comparing the drivers with the closing balance", "why": "Drivers explain a change, not a level", "evidence": "Arithmetic shown"},
        {"decision": "D6", "chosen": "Residual 0: the bridge closes", "rejected": "Rounding a small gap to zero without a label",
         "why": "Only an exact zero closes; any other gap is labelled with its size and sign", "evidence": "Residual policy RP-1"},
        {"decision": "D7", "chosen": "All four sources as of 31 January 2027, extracted 1 February: release",
         "rejected": "Release because the arithmetic closes", "why": "A bridge that closes on stale evidence is still not releasable", "evidence": "Freshness rule F-1"},
    ],
}

GR = [
    {"case_id": "GR-1", "opening": 301200, "closing": 303480, "hints": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"],
     "drivers": [drv("new_deposits", 9800, "SRC-DOM-311"), drv("withdrawals", -8120, "SRC-DOM-312"), drv("interest_capitalised", 560, "SRC-DOM-313"), drv("reclass_from_fixed_term", 40, "SRC-DOM-314")],
     "planted": {"type": "SIGN", "decision": "D2", "driver": "withdrawals", "shown_amount": 8120}},
    {"case_id": "GR-2", "opening": 198750, "closing": 197910, "hints": ["D2", "D4", "D5", "D6", "D7"],
     "drivers": [drv("new_deposits", 6300, "SRC-DOM-321"), drv("withdrawals", -7480, "SRC-DOM-322"), drv("interest_capitalised", 380, "SRC-DOM-323"), drv("reclass_to_fixed_term", -40, "SRC-DOM-324")],
     "planted": {"type": "UNIT", "decision": "D3", "driver": "interest_capitalised", "shown_amount": 380000}},
    {"case_id": "GR-3", "opening": 412640, "closing": 414640, "hints": ["D2", "D6", "D7"],
     "drivers": [drv("new_placements", 18350, "SRC-DOM-331"), drv("maturities", -21900, "SRC-DOM-332"), drv("rollovers", 4120, "SRC-DOM-333"),
                 drv("interest_capitalised", 1180, "SRC-DOM-334"), drv("early_withdrawals", -610, "SRC-DOM-335"), drv("reclassification", 860, "SRC-DOM-336")],
     "planted": {"type": "MISSING_DRIVER", "decision": "D4", "driver": "reclassification", "shown_amount": None}},
    {"case_id": "GR-4", "opening": 155300, "closing": 156020, "hints": ["D7"],
     "drivers": [drv("new_deposits", 5100, "SRC-DOM-341"), drv("withdrawals", -4620, "SRC-DOM-342", "2026-12-31"), drv("interest_capitalised", 260, "SRC-DOM-343"), drv("reclass_to_fixed_term", -20, "SRC-DOM-344")],
     "planted": {"type": "STALE", "decision": "D7", "driver": "withdrawals", "shown_amount": -4620}},
    {"case_id": "GR-5", "opening": 244000, "closing": 243260, "hints": [],
     "drivers": [drv("new_deposits", 7900, "SRC-DOM-351"), drv("withdrawals", -8960, "SRC-DOM-352"), drv("interest_capitalised", 320, "SRC-DOM-353")],
     "planted": {"type": "DOUBLE_NEGATION", "decision": "D2", "driver": "withdrawals", "shown_amount": 8960}},
]

BD = {"case_id": "BD-1", "opening": 120400, "closing_shown": 121075, "closing_shown_date": "2027-01-30", "closing_true": 121175,
      "drivers": [drv("new_deposits", 4450, "SRC-DOM-361"), drv("withdrawals", -3890, "SRC-DOM-362"), drv("interest_capitalised", 135, "SRC-DOM-363"), drv("reclass_to_fixed_term", -20, "SRC-DOM-364")],
      "planted": {"type": "PERIOD", "decision": "D1"}}

IV = [
    {"case_id": "IV-XBG-01", "entity": "Cross-Border Group (North)", "line": "Corporate term loans", "side": "ASSET", "unit": "CU",
     "sign_convention": "asset balance positive; repayments reduce the balance", "business_date": "2027-02-28", "opening": 58420000, "closing": 57905500,
     "changes": ["entity", "side", "unit", "driver_names"], "hints": [],
     "drivers": [drv("drawdowns", 2140000, "SRC-XBN-501", "2027-02-28"), drv("scheduled_repayments", -2380500, "SRC-XBN-502", "2027-02-28"), drv("prepayments", -310000, "SRC-XBN-503", "2027-02-28"),
                 drv("capitalised_interest", 41000, "SRC-XBN-504", "2027-02-28"), drv("write_off", -5000, "SRC-XBN-505", "2027-02-28")]},
    {"case_id": "IV-DCB-01", "entity": "Digital Cooperative Bank", "line": "Member personal loans", "side": "ASSET", "unit": "CU",
     "sign_convention": "asset balance positive; repayments reduce the balance", "business_date": "2027-03-31", "opening": 3204000, "closing": 3251600,
     "changes": ["entity", "side", "unit", "driver_names"], "hints": [],
     "drivers": [drv("new_loans", 412000, "SRC-DCB-601", "2027-03-31"), drv("repayments", -366800, "SRC-DCB-602", "2027-03-31"), drv("interest_capitalised", 2400, "SRC-DCB-603", "2027-03-31")]},
]

MODULES = [{"id": "M1", "name": "Dates and periods", "decisions": ["D1"]}, {"id": "M2", "name": "Perspective and sign", "decisions": ["D2"]},
           {"id": "M3", "name": "Units", "decisions": ["D3"]}, {"id": "M4", "name": "Drivers and residual", "decisions": ["D4", "D5", "D6"]},
           {"id": "M5", "name": "Freshness and release", "decisions": ["D7"]}]

STAGE_MINUTES = {"teach_module": 45, "worked_example": 40, "guided_repair_each": 25, "blind_diagnosis": 30, "independent_variant": 35,
                 "case_defence_per_learner": 15, "retrieval_per_module": 8, "paper_surcharge_per_repair": 5}

PASS_RULE = {"min_correct": 6, "of": 7, "critical": ["D2", "D7"]}

RETRIEVAL = {"delays": [2, 7, 21], "stretch_factor": 1.5}

REMEDIATION = {
    "sign": {"codes": {
        "SIGN-P": "Perspective flipped: the learner recorded the event from the counterparty's side",
        "SIGN-O": "Outflow entered with a plus sign",
        "SIGN-D": "Double negation: an outflow already carrying a minus was subtracted"},
        "contrast": {"SIGN-P": "Same four events tabulated from the bank's and the customer's side, then for an asset line",
                     "SIGN-O": "Flow table with separate inflow and outflow columns before any sign is applied",
                     "SIGN-D": "Rewrite rule: record each outflow once with a minus sign; never subtract a negative"},
        "steps": [{"step": "R1", "name": "Diagnostic sign items (four events, two lines)", "minutes": 10},
                  {"step": "R2", "name": "Worked contrast matched to the code", "minutes": 20},
                  {"step": "R3", "name": "Faded repair with a hint on D2 only", "minutes": 25},
                  {"step": "R4", "name": "Fresh independent variant IV-DCB-01, no hints", "minutes": 35},
                  {"step": "R5", "name": "Delayed sign check at least 7 days later, no hints", "minutes": 10}],
        "exit": "R4 passed under the pass rule with D2 correct and R5 sign items all correct"},
    "other": {"D1": "M1 re-teach with BD-style period traps", "D3": "M3 units drill on mixed-unit sources",
              "D4": "M4 driver register exercise", "D5": "M4 arithmetic check", "D6": "M4 residual labelling", "D7": "M5 freshness cases"},
}

COHORT = [
    {"id": "L-01", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": [], "context_bound": [], "sign_code": None},
    {"id": "L-02", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": [], "context_bound": ["D3"], "sign_code": None},
    {"id": "L-03", "mastered": ["D1", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": ["D2"], "context_bound": [], "sign_code": "SIGN-P"},
    {"id": "L-04", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": [], "context_bound": ["D2"], "sign_code": "SIGN-P"},
    {"id": "L-05", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6"], "hint_dependent": ["D7"], "context_bound": [], "sign_code": None},
    {"id": "L-06", "mastered": ["D1", "D2", "D4", "D5"], "hint_dependent": ["D3", "D6", "D7"], "context_bound": [], "sign_code": None},
    {"id": "L-07", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": [], "context_bound": ["D2", "D3"], "sign_code": "SIGN-O"},
    {"id": "L-08", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": [], "context_bound": [], "sign_code": None},
    {"id": "L-09", "mastered": ["D1", "D3", "D4", "D5", "D7"], "hint_dependent": ["D2", "D6"], "context_bound": [], "sign_code": "SIGN-D"},
    {"id": "L-10", "mastered": ["D1", "D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": [], "context_bound": [], "sign_code": None},
    {"id": "L-11", "mastered": ["D2", "D3", "D4", "D5", "D6", "D7"], "hint_dependent": ["D1"], "context_bound": [], "sign_code": None},
    {"id": "L-12", "mastered": ["D1", "D4", "D5", "D6"], "hint_dependent": ["D2", "D3", "D7"], "context_bound": [], "sign_code": "SIGN-O"},
]

SETTINGS = [
    {"id": "DOM", "name": "Domestic Bank", "mode": "classroom", "learners": 12, "panels": 2, "minutes_per_session": 90,
     "session_days": [1, 3, 5, 8, 10, 12, 15, 19, 26, 33], "teach_day": {"M1": 1, "M2": 3, "M3": 5, "M4": 8, "M5": 10}},
    {"id": "XBG", "name": "Cross-Border Group", "mode": "split-site live with asynchronous repairs", "learners": 10, "panels": 1, "minutes_per_session": 60,
     "session_days": [1, 2, 4, 8, 9, 11, 16, 22, 30, 37, 45], "teach_day": {"M1": 1, "M2": 2, "M3": 4, "M4": 8, "M5": 9}},
    {"id": "DCB", "name": "Digital Cooperative Bank", "mode": "offline paper packets", "learners": 4, "panels": 1, "minutes_per_session": 120,
     "session_days": [1, 8, 15, 22, 29, 36, 50], "teach_day": {"M1": 1, "M2": 8, "M3": 8, "M4": 15, "M5": 22}},
]

PLANS = {
    "acceptance": {"packet": "CH16-A", "setting": "DOM", "test_case": "GR-4", "hints": ["D7"], "surface": "FAMILIAR",
                   "claim": "Certify the Domestic Bank cohort on the GR-4 worksheet: only one hint is left, so this is independent performance."},
    "retest": {"packet": "CH16-R", "setting": "DOM", "test_case": "IV-XBG-01", "hints": ["D2"], "surface": "VARIANT",
               "claim": "Certify on the Cross-Border variant; learners may keep the laminated sign card because conventions are reference material."},
}


def main():
    OUT.mkdir(exist_ok=True)
    cur = {"decisions": DECISIONS, "worked_example": WE, "guided_repair": GR, "blind_diagnosis": BD, "independent_variants": IV,
           "modules": MODULES, "stage_minutes": STAGE_MINUTES, "pass_rule": PASS_RULE, "retrieval": RETRIEVAL, "remediation": REMEDIATION}
    (OUT / "curriculum.json").write_text(json.dumps(cur, indent=1))
    (OUT / "cohort.json").write_text(json.dumps({"cohort": "DOM-2027-Q1", "learners": COHORT}, indent=1))
    (OUT / "settings.json").write_text(json.dumps({"settings": SETTINGS}, indent=1))
    (OUT / "plans.json").write_text(json.dumps(PLANS, indent=1))
    print("fixtures written:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
