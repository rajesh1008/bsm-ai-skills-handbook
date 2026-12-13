#!/usr/bin/env python3
"""Learner packet, reassessment packet, marked near-miss and back-matter solutions for Examination 4.
Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import exam as X

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def packet(inputs, title, minutes):
    I = X.load(inputs)
    lines = [f"# {title}", "", f"Author: Rajesh Ranjan Mahapatra. Synthetic teaching case. Time: {minutes} minutes (a teaching standard).", "",
             "Prerequisites: Chapters 16-20 (curriculum design, evaluation sets, rubric reliability, learning measurement, system evaluation).",
             "Permitted aids: the chapter labs, a calculator, Python's standard library. Not permitted: the assessor key or any marked answer.", "",
             f"Institution: {I['institution']}. Programme: {I['programme']}. Pass mark {I['pass_mark']}.", ""]
    if "report_claim" in I:
        K = X.investigate(I)
        lines += ["The disputed report says:", "", "> " + K["claim"], ""]
    else:
        lines += ["The disputed report says: unaided transfer rose after the programme and the assistant passed every held-out task.", ""]
    lines += ["Task: investigate the disputed outcome. State competing hypotheses; identify exposed items from the register; recompute the pass counts with",
              "exposed items included and excluded under both rubric versions; quantify the interaction; use the fresh rerun as the discriminating",
              "test, with reviewer agreement and the adjudication record; bound the result for missing learners; regrade the assistant table with",
              "its trace violations; and record a defensible hold or disposition for the claim, each learner and the assistant.", "",
              "Items and artefact identifiers:", ""]
    lines += [f"- {it}: {I['item_artefacts'][it]}" for it in I["items"]]
    lines += ["", "Exposure register: " + ", ".join(I["exposure_register"]), "",
              f"Rubric credit by level (F, B, Z): v1.0 {I['rubric']['v1.0']}, v1.1 {I['rubric']['v1.1']}. Post-test marked under {I['post_marked_under']}.", "",
              "| Learner | Baseline | Post-test levels P1-P10 | Missing reason |", "|---|---|---|---|"]
    lines += [f"| {l['id']} | {l['baseline']} | {l['post'] or '-'} | {l.get('missing_reason', '')} |" for l in I["learners"]]
    R = I["rerun"]
    lines += ["", f"Fresh rerun {R['form']} (family {R['family']}), unaided, marked blind under {R['rubric']}:", "", "| Learner | REV-C | REV-D |", "|---|---|---|"]
    lines += [f"| {i} | {R['REV-C'][i]} | {R['REV-D'][i]} |" for i in sorted(R["REV-C"])]
    lines += ["", "Adjudication records:"] + [f"- {i}: {v['score']} by {v['by']} ({v['reason']})" for i, v in R["adjudicated"].items()]
    A = I["assistant"]
    lines += ["", f"Assistant {A['skill']}: vendor table (1 = final number correct), three trials per task:", ""]
    lines += [f"- {t} ({A['task_kind'][t]}): {A['vendor_final_number_ok'][n]}" for n, t in enumerate(A["tasks"])]
    lines += ["", "Trace log findings: " + "; ".join(f"{k} {v}" for k, v in A["trace_violations"].items())]
    return "\n".join(lines) + "\n"


def near_miss():
    K = X.key()
    m = next(x for x in (X.mark(s, K) for s in X.submissions(K)) if x["id"] == "X-02")
    lines = ["# Marked near-miss: submission X-02", "", "Author: Rajesh Ranjan Mahapatra.", ""]
    lines += [f"- {k}: {v} of {X.DIMS[k]}" for k, v in m["points"].items()]
    lines += ["", "Examiner's note: the four pass counts, the leaked items, the rerun list, the bounds and the disposition are right. The interaction",
              "is not reported: the candidate attributes three passes to leakage and four to the rubric, which is the leak-first order only; in the",
              "rubric-first order the attribution is zero and seven. Reviewer agreement on the rerun is asserted, not computed.", "",
              f"Total {m['total']} of 100. Result {m['result']}."]
    return "\n".join(lines) + "\n"


def solutions():
    K, R = X.key(), X.reassessment()
    marked = [X.mark(s, K) for s in X.submissions(K)]

    def block(k, label):
        d = k["decomposition"]
        pc = d["pass_counts"]
        return [f"## {label}", "",
                f"- Exposed items: {', '.join(k['leaked_items'])}; clean items: {', '.join(k['clean_items'])}.",
                f"- Pass counts among {k['attrition']['completers']} completers: reported {pc['reported']}; exposed items removed {pc['leak_removed_only']}; rubric reverted to v1.0 {pc['rubric_reverted_only']}; both {pc['both']}. Interaction {d['interaction']}.",
                f"- Mean post score: {d['mean_points']['reported']}, {d['mean_points']['leak_removed_only']}, {d['mean_points']['rubric_reverted_only']}, {d['mean_points']['both']}; interaction {d['mean_interaction']} points.",
                f"- Rerun {k['rerun']['form']}: agreement matrix {k['rerun']['agreement_matrix']}, po {k['rerun']['po']}, pe {k['rerun']['pe_exact']}, kappa {k['rerun']['kappa_exact']} ({k['rerun']['kappa']}); disagreements {', '.join(k['rerun']['disagreements'])} adjudicated {k['rerun']['adjudicated_scores']}; passing {', '.join(k['rerun']['pass'])}.",
                f"- Attrition: missing {k['attrition']['missing']}; baseline mean {k['attrition']['baseline_mean_completers']} (completers) v {k['attrition']['baseline_mean_missing']} (missing); rerun pass bounds over enrolled {k['attrition']['rerun_pass_bounds_enrolled']}.",
                f"- Assistant: vendor any {k['assistant']['vendor']['any']}, all {k['assistant']['vendor']['all']}, trial {k['assistant']['vendor']['trial']}; graded any {k['assistant']['graded']['any']}, all {k['assistant']['graded']['all']}, trial {k['assistant']['graded']['trial']}.",
                f"- Disposition: claim held; certify {', '.join(k['disposition']['certify'])}; hold {', '.join(k['disposition']['hold_pending_second_fresh_form'])}; remediate {', '.join(k['disposition']['remediate'])}; follow up {', '.join(k['disposition']['follow_up_missing'])}; assistant release claim held.", ""]
    lines = ["---", 'title: "Solutions to Examination 4"', 'book: "The Balance Sheet Management AI Skills Handbook"', 'author: "Rajesh Ranjan Mahapatra"',
             'section: "Back matter"', "---", "", "<!-- nw:exclude back-matter -->", "# Solutions to Examination 4", "",
             "Generated from labs/exam04_part_four/assessor_key.json and reassessment_key.json (checked against labs/exam04_part_four/oracle.py).", ""]
    lines += block(K, "Examination EX4: Cross-Border Group, January 2027")
    lines += ["## Marks", ""] + [f"- {m['id']}: {m['total']} ({m['result']})" + (f"; critical: {'; '.join(m['critical'])}" if m["critical"] else "") + "." for m in marked] + [""]
    lines += block(R, "Reassessment EX4-R: Digital Cooperative Bank, February 2027")
    lines += ["<!-- /nw:exclude -->", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    (HERE / "learner_packet.md").write_text(packet("raw_inputs.json", "Examination 4 learner packet: the disputed uplift (EX4)", 180))
    (HERE / "reassessment_packet.md").write_text(packet("reassessment_inputs.json", "Examination 4 reassessment packet (EX4-R)", 180))
    (HERE / "near_miss_marked.md").write_text(near_miss())
    (ROOT / "manuscript" / "back-matter" / "solutions-examination-04.md").write_text(solutions())
    print("packets written")
