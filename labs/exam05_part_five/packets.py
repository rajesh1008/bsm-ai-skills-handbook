#!/usr/bin/env python3
"""Learner packet, reassessment packet, marked near-miss and back-matter solutions for Examination 5.
Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import exam as X

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def packet(name, title, minutes):
    I = X.load(name)
    a = I["authority"]
    lines = [f"# {title}", "", f"Author: Rajesh Ranjan Mahapatra. Synthetic teaching case. Time: {minutes} minutes (a teaching standard).", "",
             "Prerequisites: Chapters 21-25 (deployment pathways, governance and change, operating economics, trainers and champions, platform observability).",
             "Permitted aids: the chapter labs, a calculator, Python's standard library. Not permitted: the assessor key or any marked answer.", "",
             f"Institution: {I['institution']}. Business date {I['business_date']}; commit deadline {I['deadline']}. Materiality {I['materiality_cu']:,} CU.",
             f"Assisted route: {I['assisted_skill']}. Deterministic baseline: {I['baseline']}.",
             f"Authority for material cases: {a['before']} until {a['switch_at']}, then {a['after']} under {a['policy']}; sitting {I['board_session'][0]}-{I['board_session'][1]}.",
             f"Source: {I['source']}. Retries allowed per dependency: {I['retries']}. Pass mark {I['pass_mark']} with no critical error.",
             f"Rates (hypothetical): " + ", ".join(f"{k} {v} CU/h" for k, v in I["rates_cu_per_hour"].items()) + "; tool runs "
             + ", ".join(f"{k} {v} CU" for k, v in I["run_cost_cu"].items()) + ".", "",
             "Task: operate the run. For every case produce a reproducible trace with receipts, recover from each disruption, record every",
             "human decision with its reversal condition, compute the cost per independently correct case for the assisted route and the",
             "deterministic baseline on one denominator, and say where each route wins.", "",
             "| Case | Entity | Movement (CU) | Start | Observations at the desk |", "|---|---|---|---|---|"]
    for c in I["cases"]:
        obs = []
        if c["stale_source"]:
            obs.append("tool ran on the morning source")
        if c["novel_driver"]:
            obs.append("tool returned no driver for part of the movement")
        if c["dependency_failures"]:
            obs.append(f"definition retriever timed out {c['dependency_failures']} times")
        if not c["receipt_present"]:
            obs.append("reviewer cannot find the receipt")
        for ap in c["approvals"]:
            obs.append(f"approval by {ap['role']} at {ap['time']}")
        if c["board_submission"]:
            obs.append(f"paper ready for the board at {c['board_submission']}")
        lines.append(f"| {c['id']} | {c['entity']} | {c['movement_cu']:,} | {c['start']} | {'; '.join(obs) or 'none'} |")
    lines += ["", "Effort standards in minutes (analyst, reviewer, board) and tool runs per case:", ""]
    for route, eff in I["effort"].items():
        if route != "NAIVE":
            lines.append(f"- {route}: " + "; ".join(f"{k} {v[0]}/{v[1]}/{v[2]} x{v[3]}" for k, v in eff.items()))
    return "\n".join(lines) + "\n"


def near_miss():
    m = next(X.mark(s) for s in X.submissions() if s["id"] == "X-02")
    lines = ["# Marked near-miss: submission X-02", "", "Author: Rajesh Ranjan Mahapatra.", ""]
    lines += [f"- {k} ({X.CRITERIA[k]}): {v} of {X.DIMS[k]}" for k, v in m["points"].items()]
    lines += ["", f"Score {m['score']}; result {m['result']}.", "",
              "Examiner's note: every case is handled correctly, the trace is complete and the decision records are sound. The cost uses the",
              "normal-case effort for every case, so it omits recovery minutes, the board's hour and the extra runs; and the baseline comparison",
              "is made on the three normal cases only, which hides the cases where the deterministic route is cheaper (Q-05, Q-06, Q-08)."]
    return "\n".join(lines) + "\n"


def solutions():
    K, RK = X.key(), X.investigate(X.load("reassessment_inputs.json"))
    marks = [X.mark(s) for s in X.submissions()]
    out = ["---", 'title: "Solutions to Examination 5"', 'book: "The Balance Sheet Management AI Skills Handbook"', 'author: "Rajesh Ranjan Mahapatra"',
           'section: "Back matter"', "---", "", "<!-- nw:exclude back-matter -->", "# Solutions to Examination 5", "",
           "Generated from labs/exam05_part_five/assessor_key.json and reassessment_key.json (checked against labs/exam05_part_five/oracle.py).", ""]
    for k, title in ((K, "Examination EX5: Cross-Border Group, 29 January 2027"), (RK, "Reassessment EX5-R: Digital Cooperative Bank, 26 February 2027")):
        c = k["costs"]
        out += [f"## {title}", "",
                "- Final states: " + "; ".join(f"{i} {v}" for i, v in k["final"].items()) + ".",
                "- Routes: " + "; ".join(f"{i} {v}" for i, v in k["routes"].items()) + ".",
                "- False ties (stale residual, fresh residual, composition shift): " + "; ".join(f"{i} {v['stale_residual']}, {v['fresh_residual']}, {v['composition_shift']}" for i, v in k["false_ties"].items()) + ".",
                "- Naive path critical errors: " + "; ".join(f"{i} {', '.join(v)}" for i, v in k["naive_critical"].items()) + ".",
                "- Decision records: " + "; ".join(f"{r['case']} {r['decision']} (reverse if: {r['reverse_if']})" for r in k["decision_records"]) + ".",
                f"- Cost: assisted {c['ASSISTED']['total_cu']} CU / {c['ASSISTED']['independently_correct']} = {c['ASSISTED']['cost_per_correct']}; "
                f"baseline {c['BASELINE']['total_cu']} / {c['BASELINE']['independently_correct']} = {c['BASELINE']['cost_per_correct']}; "
                f"naive {c['NAIVE']['total_cu']} / {c['NAIVE']['independently_correct']} = {c['NAIVE']['cost_per_correct']} with {c['NAIVE']['critical_errors']} critical errors.",
                f"- Baseline cheaper on {', '.join(c['baseline_cheaper'])}; assisted cheaper on {', '.join(c['assisted_cheaper'])}.",
                f"- Trace: {k['trace_events']} events, head receipt {k['trace_head']}.", ""]
    out += ["## Marks", ""] + [f"- {m['id']}: {m['score']} ({m['result']})" + (f"; critical: {'; '.join(m['critical'])}" if m["critical"] else "") + "." for m in marks]
    out += ["", "<!-- /nw:exclude -->", ""]
    return "\n".join(out)


def main():
    (HERE / "learner_packet.md").write_text(packet("raw_inputs.json", "Examination 5 learner packet (EX5)", 180))
    (HERE / "reassessment_packet.md").write_text(packet("reassessment_inputs.json", "Examination 5 reassessment packet (EX5-R)", 150))
    (HERE / "near_miss_marked.md").write_text(near_miss())
    (ROOT / "manuscript" / "back-matter" / "solutions-examination-05.md").write_text(solutions())
    print("packets, near-miss and solutions written")


if __name__ == "__main__":
    main()
