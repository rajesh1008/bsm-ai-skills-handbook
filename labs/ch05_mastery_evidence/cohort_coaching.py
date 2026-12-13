#!/usr/bin/env python3
"""Required investigation (1), completed: cohort recall/transfer rates and a targeted coaching plan.

Reads the Chapter 1 minimum working records (labs/ch01_two_million_movement/records/data/*.csv) directly.
Governing rules (the same as Chapter 1's query): recall = item R-01 POST; unaided transfer = item T-01 POST
UNAIDED, blinded reviews only, the latest blinded review known by the cutoff governs; assisted = T-01
TOOL_ASSISTED; delayed = T-02 DELAYED. Rates are exact fractions.

Usage: python3 cohort_coaching.py [cutoff]   (default 2026-12-10T00:00:00)
"""
from __future__ import annotations

import csv
import json
import sys
from fractions import Fraction
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "ch01_two_million_movement" / "records" / "data"


def rows(name: str) -> list[dict]:
    with (DATA / f"{name}.csv").open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def outcomes(cutoff: str) -> dict[str, dict]:
    att = {a["attempt_id"]: a for a in rows("attempt")}
    learners = sorted(e["learner_ref"] for e in rows("enrolment"))
    out = {p: {"recall": None, "transfer": None, "assisted": None, "delayed": None,
               "unblinded_ignored": [], "blinded_reviews": []} for p in learners}
    revs = sorted((r for r in rows("review") if r["known_at"] <= cutoff), key=lambda r: r["known_at"])
    for r in revs:
        a = att[r["attempt_id"]]
        p, item, mode, phase = a["learner_ref"], a["item_id"], a["assistance_mode"], a["assessment_phase"]
        if item == "R-01" and phase == "POST":
            out[p]["recall"] = r["outcome"]
        elif item == "T-01" and phase == "POST" and mode == "UNAIDED":
            if r["blinded_reviewer"] == "1":
                out[p]["transfer"] = r["outcome"]
                out[p]["blinded_reviews"].append(f"{r['reviewer_ref']}:{r['outcome']}@{r['known_at'][:10]}")
            else:
                out[p]["unblinded_ignored"].append(f"{r['reviewer_ref']}:{r['outcome']}@{r['known_at'][:10]}")
        elif item == "T-01" and mode == "TOOL_ASSISTED":
            out[p]["assisted"] = r["outcome"]
        elif item == "T-02" and phase == "DELAYED":
            out[p]["delayed"] = r["outcome"]
    return out


def rates(o: dict) -> dict:
    n = len(o)
    R = {p for p, v in o.items() if v["recall"] == "PASS"}
    T = {p for p, v in o.items() if v["transfer"] == "PASS"}
    d_att = [p for p, v in o.items() if v["delayed"]]
    d_pass = [p for p in d_att if o[p]["delayed"] == "PASS"]
    f = lambda a, b: Fraction(a, b) if b else None
    return {"cohort": n, "recall": len(R), "transfer": len(T), "both": len(R & T),
            "recall_only": len(R - T), "transfer_only": len(T - R), "neither": n - len(R | T),
            "recall_rate": f(len(R), n), "transfer_rate": f(len(T), n), "both_rate": f(len(R & T), n),
            "transfer_given_recall": f(len(R & T), len(R)), "recall_given_transfer": f(len(R & T), len(T)),
            "delayed_attempted": len(d_att), "delayed_pass": len(d_pass), "delayed_rate_among_attempted": f(len(d_pass), len(d_att))}


def coaching_plan(o: dict) -> dict[str, dict]:
    groups = {
        "G1_secure": {"action": "No coaching; include in the next delayed check.", "members": []},
        "G2_tool_dependent": {"action": "Unaided practice on unfamiliar cases with the program withdrawn; re-sit unaided.", "members": []},
        "G3_unfamiliar_case_practice": {"action": "Two short sessions on stale-evidence cases worked aloud, then a blind re-sit.", "members": []},
        "G4_vocabulary_refresher": {"action": "Short terminology refresher; no unfamiliar-case coaching needed.", "members": []},
        "G5_retention": {"action": "Spaced retrieval: one changed case a week for three weeks, then a delayed re-check.", "members": []},
        "G6_retest_only": {"action": "Later evidence of transfer: blind re-sit of the original task family, no coaching first.", "members": []},
        "G7_adjudication_pending": {"action": "Blinded reviewers disagree; adjudicate before assigning coaching.", "members": []},
    }
    for p, v in o.items():
        r, t = v["recall"] == "PASS", v["transfer"] == "PASS"
        reviews = {x.split(":")[1].split("@")[0] for x in v["blinded_reviews"]}
        if len(reviews) > 1:
            g = "G7_adjudication_pending"
        elif r and t and v["delayed"] == "FAIL":
            g = "G5_retention"
        elif r and t:
            g = "G1_secure"
        elif t and not r:
            g = "G4_vocabulary_refresher"
        elif v["delayed"] == "PASS":
            g = "G6_retest_only"
        elif v["assisted"] == "PASS":
            g = "G2_tool_dependent"
        else:
            g = "G3_unfamiliar_case_practice"
        groups[g]["members"].append(p)
    return groups


def report(cutoff: str = "2026-12-10T00:00:00") -> dict:
    o = outcomes(cutoff)
    r = rates(o)
    return {"cutoff": cutoff, "rates": {k: (str(v) if isinstance(v, Fraction) else v) for k, v in r.items()},
            "learners": o, "coaching": coaching_plan(o)}


if __name__ == "__main__":
    rep = report(*(sys.argv[1:2] or []))
    print(json.dumps({"cutoff": rep["cutoff"], "rates": rep["rates"],
                      "coaching": {g: v["members"] for g, v in rep["coaching"].items()}}, indent=2))
