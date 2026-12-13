#!/usr/bin/env python3
"""Independent oracle for Chapter 6. Imports neither role_map nor authority. From evidence.json,
local_matrices.json and the Chapter 1 approval matrix it recomputes: who performs/approves each task,
the tasks where one role assumes another does the work but the other never claims it, the review-log
gap as an exact fraction, and every authority scenario's decision and source."""
import json
from datetime import date
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ev = json.loads((HERE / "evidence.json").read_text())
rules = json.loads((HERE / "local_matrices.json").read_text())


def performers(task, mode):
    who = set()
    for st in ev["interviews"]:
        for c in st["claims"]:
            if c["task"] == task and c["rel"] == "performs" and c.get("mode", "normal") in (mode, "normal"):
                who.add(st["role"])
    return who


def unmatched():
    out = []
    for st in ev["interviews"]:
        for c in st["claims"]:
            if c["rel"] == "assumes_done_by" and c["other"] not in performers(c["task"], c.get("mode", "normal")):
                out.append((c["task"], st["id"]))
    return sorted(out)


def approvers():
    a = {}
    for st in ev["interviews"]:
        for c in st["claims"]:
            if c["rel"] == "approves":
                a.setdefault(c["task"], set()).add(st["role"])
    return {t: sorted(v) for t, v in a.items()}


def decide(setting, role, person, on, unavailable=False):
    r = rules[setting]
    if role.startswith("movement program"):
        return False, r["source"]
    if role == r["release_approver"]:
        return True, r["source"]
    for d in r["delegations"]:
        if d["to_person"] == person and d["valid_from"] <= on <= d["valid_to"]:
            return True, d["id"]
    if unavailable and r.get("alternate_approver") == role:
        return True, r["source"]
    return False, r["source"]


defs = json.loads((HERE.parents[1] / "labs" / "ch01_two_million_movement" / "definitions.json").read_text())
need = set(defs["freshness_policy"]) | set(defs["provenance_policy"])
packs = {"PK-A": ("SM-0.1.0", need), "PK-B": ("analyst A", need), "PK-C": None,
         "PK-D": ("analyst A", need - {"F3", "P1"}), "PK-E": ("", need)}
receipts = {k: ("REFUSE" if v is None or not v[0] or need - v[1] else "ACCEPT") for k, v in packs.items()}

log = ev["review_log"]
bad = [x["month_end"] for x in log if not x["program_run"] and not x["manual_checks_recorded"] and x["released"]]
scen = {
    "K1": decide("DOM", "Treasury analyst", "AN-01", "2026-12-01"),
    "K2": decide("DOM", "Treasury reviewer", "RV-01", "2026-12-01"),
    "K3": decide("DOM", "Treasury reviewer", "RV-02", "2026-12-01"),
    "K4a": decide("DOM", "Treasury analyst", "AN-01", "2026-12-31"),
    "K4b": decide("DOM", "Treasury analyst", "AN-01", "2027-01-04"),
    "K5": decide("DOM", "movement program SM-0.1.0", "PROGRAM", "2026-12-01"),
    "K6a": decide("DCB", "Analyst", "DA-01", "2026-12-31", True),
    "K6b": decide("DCB", "Chief risk officer", "CRO-01", "2026-12-31", True),
    "K7": decide("XBG", "Group treasury analyst", "GA-01", "2026-12-31"),
}
print(json.dumps({"unmatched": unmatched(), "approvers": approvers(), "gap": [len(bad), len(log), str(Fraction(len(bad), len(log)))],
                  "gap_dates": bad, "receipts": receipts, "receipt_rule_count": len(need), "scenarios": {k: list(v) for k, v in scen.items()}}, indent=2))
