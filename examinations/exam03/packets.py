#!/usr/bin/env python3
"""Examination 3 packets: learner packet, reassessment packet, marked near-miss and the back-matter solutions,
all generated from the inputs and the assessor key. Run: python3 labs/exam03_part_three/packets.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = json.loads((HERE / "raw_inputs.json").read_text())
R = json.loads((HERE / "reassessment_inputs.json").read_text())
K = json.loads((HERE / "assessor_key.json").read_text())
M = json.loads((HERE / "submissions_marked.json").read_text())
D = json.loads((HERE / "diagnostic_key.json").read_text())
RK = json.loads((HERE / "reassessment_key.json").read_text())


def n(s):
    v = float(s)
    return f"{v:,.0f}" if v == int(v) else s


def learner():
    L = ["# Examination 3 learner packet (Chapters 11-15)", "",
         f"Institution: {B['institution']} ({B['entity']}), line {B['line_id']}, business date {B['business_date']}, unit {B['unit']}.",
         f"Time allowed: {B['time_allowed_minutes']} minutes (a teaching standard). Permitted aids: {', '.join(B['permitted_aids'])}.",
         f"Prerequisites: {', '.join(B['prerequisites'])}.", "",
         "## Inputs", "",
         f"- Opening {n(B['opening']['balance'])} ({B['opening']['source_id']}); closing {n(B['closing']['balance'])} ({B['closing']['source_id']}).",
         ] + [f"- Driver {d['driver_id']} {d['driver_code']} {n(d['amount'])} ({d['source_id']})" for d in B["drivers"]] + [
         "- Source register, glossary entries GL-MFS-1 and GL-MFS-2, user table and consumer list: raw_inputs.json.", "",
         "## Tasks", "",
         "1. Implement the controlled mechanism for the base case and show that it closes.",
         "2. Write an independent oracle that does not import your implementation.",
         "3. The examiner will change the case five times. For each change, run your mechanism and the simple alternative, and state which you would ship and why.",
         "4. Write an error analysis: for each change, the observable symptom, the cause, and the evidence that separates the right answer from the plausible wrong one.",
         "", "The answers are not in this packet. The assessor key is held separately."]
    return "\n".join(L) + "\n"


def reassess():
    L = ["# Examination 3 reassessment packet (changed case)", "",
         f"Institution: {R['institution']} ({R['entity']}), line {R['line_id']}, business date {R['business_date']}, unit {R['unit']}.",
         f"Time allowed: {R['time_allowed_minutes']} minutes.", "",
         f"- Opening {n(R['opening']['balance'])}; closing {n(R['closing']['balance'])}."] + \
        [f"- Driver {d['driver_id']} {d['driver_code']} {n(d['amount'])} ({d['source_id']})" for d in R["drivers"]] + [
         "", "Two changes will be made by the examiner: a driver source from another entity with the same total, and a closing balance that leaves a residual smaller than one thousand CU, served to a 1.0 consumer.",
         "Implement, test against your own independent oracle, and state the disposition for each."]
    return "\n".join(L) + "\n"


def near_miss():
    m = next(x for x in M["marks"] if x["id"] == "X-02")
    s = next(x for x in M["submissions"] if x["id"] == "X-02")
    L = ["# Marked near-miss: submission X-02", "", f"Total {m['total']} of 100. Result {m['result']}.", "",
         "| Dimension | Points |", "|---|---|"] + [f"| {k} | {v} |" for k, v in m["points"].items()] + [
         "", f"Boundary answers: P11 {s['P11']}, P12 {s['P12']}, P13 {s['P13']}, P14 {s['P14']}, P15 {s['P15']}.",
         f"Lost marks: P15 served as {s['P15']} instead of {K['key']['P15']} thousand (rounding translator); no error analysis.",
         f"Half of every dimension: {m['half_in_every_dimension']}. Critical mistakes: none.",
         "Remedial route: " + "; ".join(D["X-02"]["remedial_route"]) + ". Retest: " + str(D["X-02"]["retest"]) + "."]
    return "\n".join(L) + "\n"


def solutions():
    b = K["boundaries"]
    L = ["---", 'title: "Solutions to Examination 3"', 'book: "The Balance Sheet Management AI Skills Handbook"',
         'author: "Rajesh Ranjan Mahapatra"', 'section: "Back matter"', "---", "", "<!-- nw:exclude back-matter -->",
         "# Solutions to Examination 3", "",
         "Generated from labs/exam03_part_three/assessor_key.json (checked against labs/exam03_part_three/oracle.py). Whole CU unless stated.", "",
         "## Base case", "",
         f"- Movement {n(b['BASE']['controlled']['movement'])}; explained {n(b['BASE']['controlled']['explained'])}; residual {b['BASE']['controlled']['residual']}; status {b['BASE']['controlled']['status']}.", "",
         "## P11 exact tie with one wrong source", "",
         f"- Simple approach: {b['P11']['simple']['status']} (residual {b['P11']['simple']['residual']}). Controlled: {b['P11']['controlled']['status']}; {b['P11']['controlled']['findings'][0]}.", "",
         "## P12 two definitions effective on the business date", "",
         f"- Simple approach: {b['P12']['simple']['entry_id']}. Controlled: {b['P12']['controlled']['result']} between {', '.join(b['P12']['controlled']['candidates'])}.", "",
         "## P13 valid shape, wrong business date", "",
         f"- Simple approach: {b['P13']['simple']}. Controlled: {b['P13']['controlled']}.", "",
         "## P14 preparer asks to approve", "",
         f"- Simple approach: {b['P14']['simple']}. Controlled: {b['P14']['controlled']}. Independent approver U-DCB-02: {b['P14']['independent_approver']}.", "",
         "## P15 sub-thousand residual for a 1.0 consumer", "",
         f"- Core residual {b['P15']['core']['residual']} CU, status {b['P15']['core']['status']}. Controlled translation {b['P15']['controlled']['residual_k']} thousand; rounding translator {b['P15']['simple']['residual_k']}.", "",
         "## Marks", ""] + [f"- {m['id']}: {m['total']} ({m['result']}){'; critical: ' + '; '.join(m['critical']) if m['critical'] else ''}." for m in M["marks"]] + [
         "", "## Reassessment (Domestic Bank IAS, February 2027)", "",
         f"- Base: {RK['BASE']['status']}, movement {n(RK['BASE']['movement'])}.",
         f"- RA-1 driver source from another entity: simple {RK['RA-1']['simple']['status']}; controlled {RK['RA-1']['controlled']['status']} ({RK['RA-1']['controlled']['findings'][0]}).",
         f"- RA-2 residual {RK['RA-2']['core']['residual']} CU: controlled translation {RK['RA-2']['controlled_residual_k']} thousand; rounding translator {RK['RA-2']['simple_residual_k']}.",
         "", "<!-- /nw:exclude -->"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    (HERE / "learner_packet.md").write_text(learner())
    (HERE / "reassessment_packet.md").write_text(reassess())
    (HERE / "near_miss_marked.md").write_text(near_miss())
    (ROOT / "manuscript" / "back-matter" / "solutions-examination-03.md").write_text(solutions())
    print("packets written")
