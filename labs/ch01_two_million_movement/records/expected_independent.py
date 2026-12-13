#!/usr/bin/env python3
"""Independent calculation of the cohort counts from the CSV records, without SQL or bsm_skills.

Plain loops over csv.DictReader rows, written separately from query_cohort_rates.sql, so the
query can be checked against a second implementation of the same rules.
Usage: python3 expected_independent.py COHORT TASK_FAMILY PHASE CUTOFF
"""
import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def counts(cohort, family, phase, cutoff):
    items = {(r["item_id"], r["item_version"]): r for r in rows("task_item.csv")}
    best = {}
    for r in rows("review.csv"):
        if r["blinded_reviewer"] != "1" or r["known_at"] > cutoff:
            continue
        cur = best.get(r["attempt_id"])
        if cur is None or (r["known_at"], r["review_id"]) > (cur["known_at"], cur["review_id"]):
            best[r["attempt_id"]] = r
    learners = [r["learner_ref"] for r in rows("enrolment.csv") if r["cohort_id"] == cohort]
    flags = {p: {"RECALL": [False, False], "TRANSFER": [False, False]} for p in learners}
    for a in rows("attempt.csv"):
        it = items[(a["item_id"], a["item_version"])]
        day = a["submitted_at"][:10]
        if (a["cohort_id"] != cohort or it["task_family"] != family or a["assessment_phase"] != phase
                or a["assistance_mode"] != "UNAIDED" or a["submitted_at"] > cutoff
                or day < it["effective_from"] or (it["effective_to"] and day > it["effective_to"])
                or a["attempt_id"] not in best):
            continue
        f = flags[a["learner_ref"]][it["item_kind"]]
        f[0] = True
        f[1] = f[1] or best[a["attempt_id"]]["outcome"] == "PASS"
    return {
        "cohort_size": len(learners),
        "recall_attempted": sum(f["RECALL"][0] for f in flags.values()),
        "recall_pass": sum(f["RECALL"][1] for f in flags.values()),
        "transfer_attempted": sum(f["TRANSFER"][0] for f in flags.values()),
        "transfer_pass": sum(f["TRANSFER"][1] for f in flags.values()),
        "both_pass": sum(f["RECALL"][1] and f["TRANSFER"][1] for f in flags.values()),
    }


if __name__ == "__main__":
    print(json.dumps(counts(*sys.argv[1:5])))
