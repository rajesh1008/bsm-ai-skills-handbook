#!/usr/bin/env python3
"""Writes the Examination 2 learner packet, reassessment packet, marked near-miss and the back-matter solutions
from raw_inputs.json, the contract and assessor_key.json / submissions_marked.json (run exam.py first).
Run: python3 labs/exam02_part_two/packets.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = json.loads((HERE / "raw_inputs.json").read_text())
RA = json.loads((HERE / "reassessment_inputs.json").read_text())
C = json.loads((HERE / "data_contract.json").read_text())
K = json.loads((HERE / "assessor_key.json").read_text())
M = json.loads((HERE / "submissions_marked.json").read_text())
DG = json.loads((HERE / "diagnostic_key.json").read_text())


def table(rows):
    L = ["| row_id | product_label | event | amount | unit | value_date | observed_at | status |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['row_id']} | {r['product_label']} | {r['event']} | {r['amount']} | {r['unit'] if r['unit'] else '(blank)'} | "
                 f"{r['value_date']} | {r['observed_at']} | {r['status']} |")
    return L


def learner_packet():
    L = ["# Examination 2 - Part 2 (after Chapters 6-10): rebuild a small case from its raw inputs", "",
         "Prerequisites: Chapters 6-10, in particular the evidence card (Chapter 9) and the minimum working records. "
         "Time: 120 minutes (plus up to 25 per cent on request, provision AX-2). Permitted aids: the Chapter 9 evidence-card template, "
         "a calculator, Python's standard library, your own notes. Not permitted: the assessor key; inferring any value the packet does not supply.", "",
         f"Entity {B['entity']} ({B['institution']}), {B['period']}. Opening term-deposit balance {B['opening']:,} CU thousands at 31 December 2026. "
         f"Cutoff (known-at) {B['cutoff']}. Control total supplied by the general ledger: closing {B['control']['closing']:,}.", ""]
    L += table(B["rows"])
    L += ["", "Tasks:", "1. Write an explicit data contract for these rows: key, allowed labels and perimeter, unit, direction of each event, value date, known-at rule, status and the meaning of a blank.",
          "2. Rebuild the closing balance and the movement by driver; list every row you kept out and why.",
          "3. Reconcile to the control total and explain any residual by named exceptions, or hold.",
          "4. State the disposition, who resolves each exception and one limitation of your result.",
          "5. The examiner will change one field (an ambiguous label, a late observation or a missing unit). Repeat tasks 2-4 on the changed packet.", "",
          "Diagnostic route for experienced readers: answer DG1-DG3 below; if all three are right, go straight to task 5.", ""]
    L += [f"- {k}: {v['question']}" for k, v in DG.items()]
    return "\n".join(L) + "\n"


def reassessment_packet():
    L = ["# Examination 2 - changed version for reassessment (February 2027)", "",
         f"Entity {RA['entity']}, {RA['period']}. Opening {RA['opening']:,} CU thousands. Cutoff {RA['cutoff']}. Control closing {RA['control']['closing']:,}.",
         "Same contract, same tasks 1-4. There is no task 5: the change is already in the data.", ""]
    L += table(RA["rows"])
    return "\n".join(L) + "\n"


def near_miss():
    x = M["X-02"]
    return "\n".join([
        "# Marked near-miss X-02 (variant V-UNIT)", "",
        f"Total {x['total']} of 100; pass: {x['pass']}. Marks: " + ", ".join(f"{d} {v}" for d, v in x["marks"].items()) + ".", "",
        "What X-02 got right: quarantined R01 because its unit is blank, kept R07 out as pending, rebuilt the closing at "
        f"{K['V-UNIT']['closing']:,}, saw that the residual of {K['V-UNIT']['residual']:,} is not explained by any admitted rule and held the figure.", "",
        "What cost the marks: the written contract has no known-at rule (D1 half credit), and the explanation does not say who resolves the unit "
        "or why 2,400,000 must not be divided by a thousand on a hunch (D6 half credit). Below the 85 gate; no critical mistake.", "",
        "Remedial route: rewrite the contract with all eight elements; re-sit on the reassessment packet.", ""])


def solutions():
    L = ["---", 'title: "Solutions to Examination 2"', 'book: "The Balance Sheet Management AI Skills Handbook"',
         'author: "Rajesh Ranjan Mahapatra"', 'section: "Back matter"', "---", "", "<!-- nw:exclude back-matter -->",
         "# Solutions to Examination 2", "",
         "Generated from labs/exam02_part_two/assessor_key.json (checked against labs/exam02_part_two/oracle.py). CU thousands.", ""]
    names = {"BASE": "Base case, January 2027", "V-LABEL": "Ambiguous label: R03 reads 'Deposits'",
             "V-LATE": "Late observation: R09 observed 3 February", "V-UNIT": "Missing unit: R01 blank, amount 2,400,000"}
    for v, title in names.items():
        k = K[v]
        L += [f"## {title}", "",
              f"- Opening {k['opening']:,}; closing {k['closing']:,}; movement {k['movement']:+,}; control {k['control']:,}; residual {k['residual']:,}.",
              "- Drivers: " + "; ".join(f"{d} {a:+,}" for d, a in k["drivers"].items()) + ".",
              "- Exceptions preserved: " + "; ".join(f"{e['row']} {e['code']}" for e in k["exceptions"]) + f". Out of perimeter: {', '.join(k['out_of_perimeter'])}.",
              f"- Disposition: {k['disposition']}. Contract relaxed (for contrast): closing {K['naive'][v]['closing']:,}, residual {K['naive'][v]['residual']:,}.", ""]
    rr = K["V-LATE"]["rerun_after_receipt"]
    L += [f"Rerun of V-LATE known at 4 February 09:00: closing {rr['closing']:,}, residual {rr['residual']}.", "",
          "## Changed version for reassessment, February 2027", "",
          f"- Closing {K['reassessment']['closing']:,}; control {K['reassessment']['control']:,}; residual {K['reassessment']['residual']:,}; "
          f"exceptions {', '.join(e['row'] + ' ' + e['code'] for e in K['reassessment']['exceptions'])}; disposition {K['reassessment']['disposition']}.",
          f"- Contract relaxed: closing {K['reassessment_naive']['closing']:,} (residual {K['reassessment_naive']['residual']}), which reconciles only because the blank unit happened to be thousands.", "",
          "## Diagnostic key", ""]
    L += [f"- {k}: {v['answer']}" for k, v in DG.items()]
    L += ["", "## Marked submissions", ""]
    for s, x in M.items():
        L.append(f"- {s} ({x['variant']}): {x['total']}; pass {x['pass']}; " + ("; ".join(x["critical"]) if x["critical"] else "no critical mistake") + ".")
    L += ["", "Owners: " + "; ".join(f"{k} - {v}" for k, v in K["owners"].items()) + ".", "<!-- /nw:exclude -->", ""]
    return "\n".join(L)


if __name__ == "__main__":
    (HERE / "learner_packet.md").write_text(learner_packet())
    (HERE / "reassessment_packet.md").write_text(reassessment_packet())
    (HERE / "near_miss_marked.md").write_text(near_miss())
    (ROOT / "manuscript" / "back-matter" / "solutions-examination-02.md").write_text(solutions())
    print("written")
