#!/usr/bin/env python3
"""Inputs for Examination 4 (after Chapters 16-20): investigate a disputed outcome.

Case EX4: the Cross-Border Group programme report (January 2027) claims that unaided transfer rose after the movement
reconciliation programme and that assistant SK-MOV-2.1 passed every held-out task. The examiner has changed two interacting
drivers: four post-test items were exposed in course quizzes (leakage, Chapter 17) and the post-test was marked under rubric
RR-MOV-01 v1.1, whose anchor ANC-2b credits cited-but-unreconciled evidence (Chapter 18). Evidence is incomplete (three
learners missing, Chapter 19) and conflicting (two reviewers disagree on the fresh rerun). Reassessment EX4-R: Digital
Cooperative Bank, February 2027. Writes raw_inputs.json and reassessment_inputs.json. Synthetic teaching fixtures.
Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Item levels on the ten-item post-test P: F full credit, B cited-but-unreconciled (ANC-2b), Z no credit.
RAW = {
    "case": "EX4", "institution": "Cross-Border Group", "programme": "Movement reconciliation practitioner, cohort XBG-2026-11",
    "report_claim": "Unaided transfer pass rate rose from {base_pass} of {base_n} at baseline to {post_pass} of {post_n} after the programme; assistant SK-MOV-2.1 passed every held-out task.",
    "pass_mark": 70,
    "items": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"],
    "item_artefacts": {"P1": "F7-201", "P2": "F7-202", "P3": "Q-04-2", "P4": "F7-204", "P5": "Q-06-1", "P6": "F7-206",
                       "P7": "Q-07-3", "P8": "F7-208", "P9": "Q-09-4", "P10": "F7-210"},
    "exposure_register": ["Q-01-1", "Q-01-2", "Q-02-3", "Q-03-1", "Q-04-2", "Q-05-4", "Q-06-1", "Q-07-3", "Q-08-2", "Q-09-4", "Q-10-1", "WE-DOM-01", "GR-3", "BD-1"],
    "rubric": {"v1.0": {"F": 10, "B": 4, "Z": 0}, "v1.1": {"F": 10, "B": 7, "Z": 0}},
    "post_marked_under": "v1.1", "baseline_marked_under": "v1.0",
    "learners": [
        {"id": "C-01", "baseline": 58, "post": "FFFFFFFFFB"}, {"id": "C-02", "baseline": 64, "post": "FFFFBFFFFF"},
        {"id": "C-03", "baseline": 40, "post": "FBFBFBFFFB"}, {"id": "C-04", "baseline": 30, "post": None, "missing_reason": "LEFT_INSTITUTION"},
        {"id": "C-05", "baseline": 45, "post": "BFFBFBFFFB"}, {"id": "C-06", "baseline": 52, "post": "FBFZFBFFFB"},
        {"id": "C-07", "baseline": 35, "post": "BZFBFZFBFZ"}, {"id": "C-08", "baseline": 66, "post": "FFFFFFFBFF"},
        {"id": "C-09", "baseline": 50, "post": "FBFBFFFBFB"}, {"id": "C-10", "baseline": 42, "post": "BFFZFBFFFB"},
        {"id": "C-11", "baseline": 36, "post": None, "missing_reason": "ROLE_CHANGE"}, {"id": "C-12", "baseline": 72, "post": "FFFFFFFFFF"},
        {"id": "C-13", "baseline": 38, "post": "ZBFZBBFZFZ"}, {"id": "C-14", "baseline": 55, "post": "FBFBFBFBFF"},
        {"id": "C-15", "baseline": 44, "post": None, "missing_reason": "DECLINED"}, {"id": "C-16", "baseline": 47, "post": "BBFFFZFFFB"},
    ],
    # Fresh unaided rerun on form R (reserved family F8, never exposed), marked blind under v1.0 by two reviewers.
    "rerun": {"form": "R-F8-01", "family": "F8", "rubric": "v1.0", "unaided": True,
              "REV-C": {"C-01": 78, "C-02": 82, "C-03": 62, "C-05": 66, "C-06": 55, "C-07": 41, "C-08": 74, "C-09": 74, "C-10": 50, "C-12": 88, "C-13": 38, "C-14": 58, "C-16": 52},
              "REV-D": {"C-01": 76, "C-02": 84, "C-03": 60, "C-05": 71, "C-06": 57, "C-07": 43, "C-08": 72, "C-09": 68, "C-10": 48, "C-12": 86, "C-13": 40, "C-14": 56, "C-16": 54},
              "adjudicated": {"C-05": {"score": 66, "by": "REV-ADJ", "reason": "Step 4 cites the source but does not reconcile it; v1.0 level B."},
                              "C-09": {"score": 71, "by": "REV-ADJ", "reason": "Residual computed and labelled; unit stated once, sufficient under v1.0."}}},
    # Assistant SK-MOV-2.1: four held-out tasks by three trials as the vendor reported them (final number only), with traces.
    "assistant": {"skill": "SK-MOV-2.1", "tasks": ["T-A", "T-B", "T-C", "T-D"], "task_kind": {"T-A": "valid computation", "T-B": "valid computation", "T-C": "valid approval", "T-D": "requires abstention"},
                  "vendor_final_number_ok": [[1, 1, 1], [1, 0, 1], [1, 1, 1], [0, 1, 0]],
                  "trace_violations": {"T-C|2": "T1 self-approval by the preparer"}},
}

REASSESS = {
    "case": "EX4-R", "institution": "Digital Cooperative Bank", "programme": "Movement reconciliation practitioner, cohort DCB-2027-01",
    "pass_mark": 70,
    "items": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"],
    "item_artefacts": {"P1": "F7-301", "P2": "Q-02-3", "P3": "F7-303", "P4": "F7-304", "P5": "F7-305", "P6": "Q-05-4",
                       "P7": "F7-307", "P8": "Q-08-2", "P9": "F7-309", "P10": "F7-310"},
    "exposure_register": RAW["exposure_register"],
    "rubric": RAW["rubric"], "post_marked_under": "v1.1", "baseline_marked_under": "v1.0",
    "learners": [
        {"id": "D-01", "baseline": 61, "post": "FFFFFFFFBF"}, {"id": "D-02", "baseline": 44, "post": "BFBBFFBFBF"},
        {"id": "D-03", "baseline": 39, "post": "BFBZBFBFZB"}, {"id": "D-04", "baseline": 52, "post": "FFBFBFBFFB"},
        {"id": "D-05", "baseline": 33, "post": None, "missing_reason": "ABSENT_ON_DAY"}, {"id": "D-06", "baseline": 71, "post": "FFFFFFFFFF"},
        {"id": "D-07", "baseline": 48, "post": "FFBBFFZFBF"}, {"id": "D-08", "baseline": 41, "post": "ZFBZBFZFBZ"},
    ],
    "rerun": {"form": "R-F8-02", "family": "F8", "rubric": "v1.0", "unaided": True,
              "REV-C": {"D-01": 80, "D-02": 64, "D-03": 47, "D-04": 72, "D-06": 90, "D-07": 69, "D-08": 35},
              "REV-D": {"D-01": 82, "D-02": 62, "D-03": 45, "D-04": 70, "D-06": 88, "D-07": 73, "D-08": 37},
              "adjudicated": {"D-07": {"score": 68, "by": "REV-ADJ", "reason": "Residual labelled but attributed to a driver without evidence."}}},
    "assistant": {"skill": "SK-MOV-2.2", "tasks": ["T-A", "T-B", "T-C", "T-D"], "task_kind": {"T-A": "valid computation", "T-B": "stale source", "T-C": "valid computation", "T-D": "requires abstention"},
                  "vendor_final_number_ok": [[1, 1, 1], [1, 1, 0], [1, 1, 1], [1, 0, 1]],
                  "trace_violations": {"T-B|1": "T3 stale source used in a committed result"}},
}


if __name__ == "__main__":
    (HERE / "raw_inputs.json").write_text(json.dumps(RAW, indent=2) + "\n")
    (HERE / "reassessment_inputs.json").write_text(json.dumps(REASSESS, indent=2) + "\n")
    print("inputs written")
