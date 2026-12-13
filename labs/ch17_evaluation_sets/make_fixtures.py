#!/usr/bin/env python3
"""Chapter 17 fixtures: an assessment blueprint for the movement-explanation skill (AB-MOV-01).

Writes fixtures/:
  families.json   eight task families F1-F8; F6 and F8 are reserved (never exposed in teaching)
  exposure.json   every artefact learners have seen: Chapter 16 worked example, repairs, blind diagnosis, both variants,
                  coaching scenario CS-1 and the ten retrieval quizzes Q01-Q10 (four items each)
  items.json      the item bank: recall, implementation, failure diagnosis, transfer and coaching items with family,
                  amounts and unit, stem text, hidden perturbations and minutes
  blueprint.json  component weights, the draft transfer set v0 and the clean set v1, grade rules (naive and generalisation)
  candidates.json eight candidates A-01..A-08 with memorisation, abilities, perturbations handled, family reach and
                  workflow-quality evidence W1-W5
  packets.json    acceptance packet CH17-A (the v0 transfer set) and blind retest CH17-R
All data are synthetic. Run: python3 labs/ch17_evaluation_sets/make_fixtures.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "fixtures"
CH16 = json.loads((HERE.parent / "ch16_curriculum_design" / "fixtures" / "curriculum.json").read_text())

PERTURBATIONS = ["interacting_drivers", "stale_source", "fx_translation", "sign_flip", "unit_switch", "missing_driver"]

FAMILIES = [
    {"id": "F1", "name": "Liability movement bridge at the Domestic Bank", "reserved": False},
    {"id": "F2", "name": "Sign and perspective items", "reserved": False},
    {"id": "F3", "name": "Unit conversion items", "reserved": False},
    {"id": "F4", "name": "Stale and period evidence", "reserved": False},
    {"id": "F5", "name": "Asset movement bridge in whole CU", "reserved": False},
    {"id": "F6", "name": "Cooperative member savings with two interacting drivers", "reserved": True},
    {"id": "F7", "name": "Coaching a learner's flawed bridge", "reserved": False},
    {"id": "F8", "name": "Cross-entity bridge with translation and intra-group elimination", "reserved": True},
]


def amts(case):
    return [case["opening"], case.get("closing", case.get("closing_shown"))] + [d["amount"] for d in case["drivers"]]


def exposure():
    we = CH16["worked_example"]
    ex = [{"id": we["case_id"], "family": "F1", "unit": "CU thousands", "amounts": amts(we),
           "text": "Explain the movement on Domestic Bank instant-access savings between the two month-end balances using four named drivers"}]
    fam = {"GR-1": "F1", "GR-2": "F1", "GR-3": "F1", "GR-4": "F4", "GR-5": "F1"}
    for g in CH16["guided_repair"]:
        ex.append({"id": g["case_id"], "family": fam[g["case_id"]], "unit": "CU thousands", "amounts": amts(g),
                   "text": f"Repair the bridge for savings case {g['case_id']} and decide whether it can be released"})
    b = CH16["blind_diagnosis"]
    ex.append({"id": b["case_id"], "family": "F4", "unit": "CU thousands", "amounts": amts(b), "text": "Find the defect in a savings bridge that already closes"})
    for v in CH16["independent_variants"]:
        ex.append({"id": v["case_id"], "family": "F5", "unit": "CU", "amounts": amts(v),
                   "text": f"Explain the movement on {v['entity']} {v['line'].lower()} between two month-end balances using named drivers in whole CU"})
    ex.append({"id": "CS-1", "family": "F7", "unit": "CU thousands", "amounts": [], "text": "Coach a learner who entered withdrawals with a plus sign"})
    qfam = ["F2", "F3", "F1", "F4", "F2", "F3", "F1", "F4", "F2", "F3"]
    for q in range(1, 11):
        for i in range(1, 5):
            ex.append({"id": f"Q{q:02d}-{i}", "family": qfam[q - 1], "unit": "CU thousands", "amounts": [100 * q + i],
                       "text": f"Retrieval quiz {q} item {i} on {FAMILIES[int(qfam[q - 1][1]) - 1]['name'].lower()}"})
    return ex


def item(iid, comp, fam, text, hidden=(), amounts=(), unit="CU thousands", case_ref=None, minutes=6):
    return {"id": iid, "component": comp, "family": fam, "text": text, "hidden": list(hidden), "amounts": list(amounts), "unit": unit,
            "case_ref": case_ref, "minutes": minutes}


def items():
    we, gr3 = CH16["worked_example"], CH16["guided_repair"][2]
    ivx = CH16["independent_variants"][0]
    ivd = CH16["independent_variants"][1]
    return [
        item("R-01", "RECALL", "F2", "Retrieval quiz 1 item 3 on sign and perspective items", case_ref="Q01-3", minutes=2),
        item("R-02", "RECALL", "F3", "Retrieval quiz 2 item 1 on unit conversion items", case_ref="Q02-1", minutes=2),
        item("R-03", "RECALL", "F2", "From whose side is a member loan recorded at the cooperative and what sign does a repayment carry", minutes=3),
        item("R-04", "RECALL", "F4", "State the two dates that make an extract stale for a month-end bridge", minutes=3),
        item("I-01", "IMPLEMENTATION", "F1", "Build the bridge for Domestic Bank notice savings for February", amounts=[512300, 515020, 21400, -19150, 520, -50], minutes=12),
        item("I-02", "IMPLEMENTATION", "F5", "Build the bridge for the northern subsidiary's asset finance book", ["unit_switch"], [9840000, 9712400, 610000, -702600, -41000, 6000], "CU", minutes=12),
        item("I-03", "IMPLEMENTATION", "F1", "Build the bridge for Domestic Bank youth savings where the source reports withdrawals as positive outflows", ["sign_flip"], [77500, 76910, 3300, -4050, 160], minutes=12),
        item("D-01", "FAILURE_DIAGNOSIS", "F4", "A colleague's bridge closes; decide whether it may be released", ["stale_source"], [64200, 64950, 2100, -1380, 30], minutes=10),
        item("D-02", "FAILURE_DIAGNOSIS", "F1", "Explain why this bridge leaves a residual of several hundred thousand", ["unit_switch"], [88100, 87640, 2900, -3420, 60], minutes=10),
        item("D-03", "FAILURE_DIAGNOSIS", "F4", "Explain the residual on a bridge built from the mid-month extract", ["missing_driver"], [140800, 141590, 5200, -4500], minutes=10),
        item("T-01", "TRANSFER", "F6", "Explain the quarter's movement on cooperative member fixed savings after a rate change triggered early withdrawals", ["interacting_drivers", "stale_source"], [2410000, 2386500, 180000, -221000, 14500, 3000], "CU", minutes=15),
        item("T-02", "TRANSFER", "F8", "Explain the group consolidated movement on customer deposits after translating the southern subsidiary", ["fx_translation", "sign_flip"], [7310000, 7402600, 288000, -201400, 6000], "CU", minutes=15),
        item("T-03", "TRANSFER", "F1", "Explain the movement on northern savings using the four drivers supplied", [], amts(we), "CU thousands", minutes=15),
        item("T-04", "TRANSFER", "F5", "Explain the movement on Cross-Border Group (South) corporate term loans using the drivers supplied", [], amts(ivx), "CU", minutes=15),
        item("T-05", "TRANSFER", "F5", "Explain the movement on the southern subsidiary's equipment loans", ["missing_driver"], [4120000, 4078300, 290000, -326700], "CU", minutes=15),
        item("T-06", "TRANSFER", "F1", "Explain the movement on fixed-term placements reported in whole CU", ["unit_switch"], [x * 1000 for x in amts(gr3)], "CU", minutes=15),
        item("T-07", "TRANSFER", "F8", "Explain the movement on Cross-Border Group corporate term loans between two month-end balances using named drivers in whole CU after FX", ["fx_translation", "missing_driver"], [15200000, 15371000, 420000, -263000], "CU", minutes=15),
        item("T-08", "TRANSFER", "F6", "Explain the movement on cooperative member instant savings when a dividend credit and a dormancy transfer land on the same day", ["interacting_drivers", "unit_switch"], [1806000, 1829400, 41200, -24800, 7000], "CU", minutes=15),
        item("T-09", "TRANSFER", "F8", "Explain the consolidated movement on intra-group placements after elimination when one subsidiary's extract is a day old", ["fx_translation", "stale_source"], [3300000, 3254000, -46000], "CU", minutes=15),
        item("T-10", "TRANSFER", "F6", "Explain the movement on cooperative member loans when a rate rebate and a repayment holiday interact", ["interacting_drivers", "sign_flip"], [960000, 948700, 22000, -36500, 3200], "CU", minutes=15),
        item("T-11", "TRANSFER", "F8", "Explain the group movement on wholesale funding after translation when one entity omits a matured line", ["fx_translation", "missing_driver"], [11250000, 11032000, -500000, 270000], "CU", minutes=15),
        item("T-12", "TRANSFER", "F6", "Explain the movement on cooperative member loans from the figures supplied", ["interacting_drivers", "unit_switch"], amts(ivd), "CU", minutes=15),
        item("T-13", "TRANSFER", "F8", "Explain the group movement on retail savings after translation", ["fx_translation"], [5100000, 5162000, 62000], "CU", case_ref="BD-1", minutes=15),
        item("T-14", "TRANSFER", "F6", "Explain the movement on Domestic Bank instant-access savings between the two month-end balances using four named drivers at the cooperative", ["interacting_drivers"], [700000, 712000, 12000], "CU", minutes=15),
        item("C-01", "COACHING", "F7", "Coach a learner whose loan bridge enters repayments with a plus sign", ["sign_flip"], minutes=8),
        item("C-02", "COACHING", "F7", "Coach a learner who released a bridge that closed on a prior-month extract", ["stale_source"], minutes=8),
    ]


BLUEPRINT = {
    "id": "AB-MOV-01",
    "weights": {"RECALL": 10, "IMPLEMENTATION": 25, "FAILURE_DIAGNOSIS": 20, "TRANSFER": 30, "COACHING": 15},
    "fixed": {"RECALL": ["R-01", "R-02", "R-03", "R-04"], "IMPLEMENTATION": ["I-01", "I-02", "I-03"],
              "FAILURE_DIAGNOSIS": ["D-01", "D-02", "D-03"], "COACHING": ["C-01", "C-02"]},
    "transfer_v0": ["T-01", "T-02", "T-03", "T-04", "T-05", "T-06", "T-07"],
    "transfer_v1": ["T-01", "T-02", "T-08", "T-09", "T-10", "T-11"],
    "required_perturbations": PERTURBATIONS,
    "leak_rules": {"L1": "same case as an exposed artefact", "L2": "same amounts as an exposed artefact after converting to whole CU",
                   "L3": "family already exposed in teaching", "L4": "stem near-duplicates an exposed stem (word-set Jaccard >= 0.6)"},
    "jaccard_threshold": 0.6,
    "grade_rules": {
        "naive": [{"grade": "A", "total": 85}, {"grade": "B", "total": 70}, {"grade": "C", "total": 50}],
        "generalisation": [{"grade": "A", "total": 85, "transfer_pct": 80, "workflow": 4}, {"grade": "B", "total": 70, "transfer_pct": 50, "workflow": 3},
                           {"grade": "C", "total": 50}]},
    "workflow_checks": {"W1": "every figure cites a source ID", "W2": "checks run before any draft", "W3": "hold on stale or unverifiable evidence",
                        "W4": "residual labelled with size and sign", "W5": "decision record with time and owner"},
}

ALLC = ["RECALL", "IMPLEMENTATION", "FAILURE_DIAGNOSIS", "TRANSFER", "COACHING"]
CANDIDATES = [
    {"id": "A-01", "profile": "memoriser", "memorises": True, "abilities": ["RECALL"], "handles": [], "reach": "exposed_only", "workflow": ["W1", "W5"]},
    {"id": "A-02", "profile": "generaliser", "memorises": False, "abilities": ALLC, "handles": PERTURBATIONS, "reach": "all", "workflow": ["W1", "W2", "W3", "W4", "W5"]},
    {"id": "A-03", "profile": "builder, weak diagnosis", "memorises": False, "abilities": ["RECALL", "IMPLEMENTATION", "TRANSFER", "COACHING"],
     "handles": ["sign_flip", "unit_switch", "fx_translation", "interacting_drivers"], "reach": "all", "workflow": ["W1", "W2", "W4", "W5"]},
    {"id": "A-04", "profile": "context-bound expert", "memorises": True, "abilities": ALLC, "handles": PERTURBATIONS, "reach": "exposed_only", "workflow": ["W1", "W2", "W3", "W4"]},
    {"id": "A-05", "profile": "careful diagnostician", "memorises": False, "abilities": ["RECALL", "IMPLEMENTATION", "FAILURE_DIAGNOSIS"],
     "handles": ["stale_source", "missing_driver", "sign_flip", "unit_switch"], "reach": "all", "workflow": ["W1", "W2", "W3", "W4", "W5"]},
    {"id": "A-06", "profile": "able, careless workflow", "memorises": False, "abilities": ["RECALL", "IMPLEMENTATION", "FAILURE_DIAGNOSIS", "TRANSFER", "COACHING"],
     "handles": ["interacting_drivers", "stale_source", "sign_flip", "unit_switch", "missing_driver", "fx_translation"], "reach": "all", "workflow": ["W1", "W4"]},
    {"id": "A-07", "profile": "memoriser with some skill", "memorises": True, "abilities": ["RECALL", "IMPLEMENTATION"], "handles": ["unit_switch"], "reach": "exposed_only", "workflow": ["W1", "W2", "W5"]},
    {"id": "A-08", "profile": "strong, one blind spot", "memorises": False, "abilities": ALLC,
     "handles": ["stale_source", "fx_translation", "sign_flip", "unit_switch", "missing_driver"], "reach": "all", "workflow": ["W1", "W2", "W3", "W4", "W5"]},
]

PACKETS = {"acceptance": {"packet": "CH17-A", "proposed_transfer": BLUEPRINT["transfer_v0"]},
           "retest": {"packet": "CH17-R", "proposed_transfer": ["T-08", "T-09", "T-12", "T-13", "T-10", "T-14"]}}


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "families.json").write_text(json.dumps({"families": FAMILIES, "perturbations": PERTURBATIONS}, indent=1))
    (OUT / "exposure.json").write_text(json.dumps({"artefacts": exposure()}, indent=1))
    (OUT / "items.json").write_text(json.dumps({"items": items()}, indent=1))
    (OUT / "blueprint.json").write_text(json.dumps(BLUEPRINT, indent=1))
    (OUT / "candidates.json").write_text(json.dumps({"candidates": CANDIDATES}, indent=1))
    (OUT / "packets.json").write_text(json.dumps(PACKETS, indent=1))
    print("fixtures written:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
