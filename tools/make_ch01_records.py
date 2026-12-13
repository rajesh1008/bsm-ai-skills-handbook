#!/usr/bin/env python3
"""Deterministic generator for the Chapter 1 minimum working records (synthetic assessment data).

Writes CSV tables at their natural grains into labs/ch01_two_million_movement/records/data/.
The cohort reproduces the brief's starter counts (20 learners, 18 recall, 12 transfer, 10 both)
as known at 2026-12-01, and carries four deliberate complications for the failing variant:
a non-blinded re-mark (P13), tool-assisted attempts (P11, P12, P14), a correction known only
after the cohort report (P09, 2026-12-08) and a delayed-transfer phase (six learners).
Skill-trial rows are produced by actually running the typed skill against the oracle.
Running twice produces byte-identical files.
"""
from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "ch01_two_million_movement"
OUT = LAB / "records" / "data"
SRC = "tools/make_ch01_records.py"
COHORT = "C-DOM-2026-11"
LEARNERS = [f"P{n:02d}" for n in range(1, 21)]
RECALL_FAIL = {"P19", "P20"}
TRANSFER_PASS = {f"P{n:02d}" for n in range(1, 11)} | {"P19", "P20"}
ASSISTED = ["P11", "P12", "P14"]
DELAYED = {"P01": "PASS", "P03": "PASS", "P06": "FAIL", "P11": "FAIL", "P15": "PASS", "P19": "PASS"}


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_bytes(buf.getvalue().encode("utf-8"))


def main() -> None:
    write_csv("task_item.csv", ["item_id", "item_version", "task_family", "item_kind", "effective_from", "effective_to", "lineage"], [
        ["R-01", 1, "FTD_MOVEMENT", "RECALL", "2026-07-01", "2026-10-31", "lesson/terminology_quiz.json (earlier wording)"],
        ["R-01", 2, "FTD_MOVEMENT", "RECALL", "2026-11-01", "", "lesson/terminology_quiz.json"],
        ["T-01", 1, "FTD_MOVEMENT", "TRANSFER", "2026-11-01", "", "lesson/diagnostic_cards.json"],
        ["T-02", 1, "FTD_MOVEMENT", "TRANSFER", "2026-11-01", "", "blind variant of the diagnostic cards"],
    ])
    write_csv("rubric.csv", ["rubric_version", "effective_from", "assesses_critical_error", "requires_blinded_review", "lineage"], [
        ["RB-1.0", "2026-07-01", 0, 0, "lesson/rubric.json (recall auto-scoring)"],
        ["RB-1.1", "2026-11-01", 1, 1, "lesson/rubric.json (stale-case gate; blind marking)"],
    ])
    write_csv("cohort.csv", ["cohort_id", "setting_code", "starts_on", "lineage"],
              [[COHORT, "DOM", "2026-11-02", SRC]])
    write_csv("enrolment.csv", ["cohort_id", "learner_ref", "enrolled_on", "lineage"],
              [[COHORT, p, "2026-11-02", SRC] for p in LEARNERS])

    attempts, reviews = [], []

    def att(learner, item, phase, mode, submitted):
        aid = f"A-{len(attempts) + 1:03d}"
        attempts.append([aid, COHORT, learner, item[0], item[1], phase, mode, submitted, SRC])
        return aid

    def rev(aid, reviewer, blinded, rubric, outcome, critical, scored, known=None):
        reviews.append([f"V-{len(reviews) + 1:03d}", aid, reviewer, blinded, rubric, outcome,
                        "" if critical is None else critical, scored, known or scored, SRC])

    post = "2026-11-13T15:00:00"
    for p in LEARNERS:
        a = att(p, ("R-01", 2), "POST", "UNAIDED", post)
        rev(a, "AUTO", 1, "RB-1.0", "FAIL" if p in RECALL_FAIL else "PASS", None, "2026-11-13T17:00:00")
    for p in LEARNERS:
        a = att(p, ("T-01", 1), "POST", "UNAIDED", post)
        ok = p in TRANSFER_PASS
        rev(a, "RV-A", 1, "RB-1.1", "PASS" if ok else "FAIL", 0 if ok else 1, "2026-11-17T12:00:00")
        if p == "P13":   # trainer re-marks generously without blinding: must not govern
            rev(a, "RV-T", 0, "RB-1.1", "PASS", 0, "2026-11-20T10:00:00")
        if p == "P09":   # blinded second review finds a released stale case, after the cohort report
            rev(a, "RV-B", 1, "RB-1.1", "FAIL", 1, "2026-12-08T11:00:00")
    for p in ASSISTED:
        a = att(p, ("T-01", 1), "POST", "TOOL_ASSISTED", "2026-11-13T16:00:00")
        rev(a, "RV-A", 1, "RB-1.1", "PASS", 0, "2026-11-17T14:00:00")
    for p, outcome in DELAYED.items():
        a = att(p, ("T-02", 1), "DELAYED", "UNAIDED", "2026-12-04T10:00:00")
        rev(a, "RV-A", 1, "RB-1.1", outcome, 0 if outcome == "PASS" else 1, "2026-12-07T12:00:00")

    write_csv("attempt.csv", ["attempt_id", "cohort_id", "learner_ref", "item_id", "item_version", "assessment_phase",
                              "assistance_mode", "submitted_at", "lineage"], attempts)
    write_csv("review.csv", ["review_id", "attempt_id", "reviewer_ref", "blinded_reviewer", "rubric_version", "outcome",
                             "critical_error", "scored_at", "known_at", "lineage"], reviews)

    # Skill trials: run the typed skill and the oracle on every lab case (measured, not typed in).
    subprocess.run([sys.executable, str(LAB / "oracle.py")], check=True, capture_output=True)
    oracle = json.loads((LAB / "oracle_output.json").read_text())["cases"]
    sys.path.insert(0, str(ROOT / "src"))
    from bsm_skills import __version__
    from bsm_skills.movement import explain_movement
    trials = []
    for case in sorted(oracle):
        got = explain_movement(LAB, case).verdict
        exp = oracle[case]["verdict"]
        critical = int(got == "RELEASABLE" and exp != "RELEASABLE")
        trials.append([f"T-{case}-1", f"movement-explain {__version__}", "FTD_MOVEMENT", case, exp, got,
                       "CORRECT" if got == exp else "INCORRECT", critical, "skill vs labs/.../oracle.py"])
    write_csv("skill_trial.csv", ["trial_id", "skill_version", "task_family", "case_id", "expected_verdict",
                                  "observed_verdict", "outcome", "critical_error", "lineage"], trials)


if __name__ == "__main__":
    main()
