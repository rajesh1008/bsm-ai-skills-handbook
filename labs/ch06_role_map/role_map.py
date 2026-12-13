#!/usr/bin/env python3
"""Chapter 6 lab: role map from supplied interview evidence, a disagreement that derives a missing
requirement, and the same map at three institutions.

build_map() turns interview claims into a role x task map with relations:
  R performs, A approves (accountable), O owns the artefact, C consulted, and 'assumed' (a role says another does it).
Checks on the map (M1-M6):
  M1 every essential task has at least one performer or approver
  M2 no role approves a task that the same role performs (release, waiver, program approval)
  M3 the program performs only actions its manifest (SM-0.1.0) permits and AM-2 allows a tool to perform
  M4 every 'assumes_done_by' claim is matched by a 'performs' claim from the named role in the same mode
  M5 every task with two approvers is backed by a document naming both (joint approval, not ambiguity)
  M6 every role in the map has at least one essential task
derive_requirements() turns each M4 gap into an interface and a training requirement, sized from the review log.
Usage: python3 role_map.py
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EV = json.loads((HERE / "evidence.json").read_text())
CH01 = ROOT / "labs" / "ch01_two_million_movement" / "discovery_packet"
AM2 = json.loads((CH01 / "approval_matrix_v2.json").read_text())
SM = json.loads((CH01 / "skill_manifest.json").read_text())
SN1 = json.loads((CH01 / "sponsor_note.json").read_text())
TASK_ACTION = {"T04": "compute_bridge_and_checks", "T03": "compute_bridge_and_checks", "T05": "draft_commentary",
               "T07": "release_commentary", "T08": "waive_freshness_finding", "T10": "correct_evidence"}


def build_map(ev: dict = EV) -> dict:
    m = {t: {"R": set(), "A": set(), "C": set(), "assumed": []} for t in ev["tasks"]}
    for s in ev["interviews"]:
        for c in s["claims"]:
            t = m[c["task"]]
            if c["rel"] == "performs":
                t["R"].add(s["role"] + (":program" if c.get("mode") == "program" else ""))
            elif c["rel"] == "approves":
                t["A"].add(s["role"])
            elif c["rel"] == "consulted":
                t["C"].add(s["role"])
            elif c["rel"] == "assumes_done_by":
                t["assumed"].append({"by": s["role"], "other": c["other"], "mode": c.get("mode", "normal"), "statement": s["id"]})
    return m


def checks(m: dict, ev: dict = EV) -> dict[str, list]:
    out = {"M1": [], "M2": [], "M3": [], "M4": [], "M5": [], "M6": []}
    for t, v in m.items():
        if not v["R"] and not v["A"]:
            out["M1"].append(t)
        if {r.split(":")[0] for r in v["R"]} & v["A"]:
            out["M2"].append(t)
        if any(r.endswith(":program") for r in v["R"]):
            act = TASK_ACTION.get(t)
            allowed = next((a["tool_may_perform"] for a in AM2["actions"] if a["action"] == act), False)
            if not (act in SM["permitted_actions"] and allowed):
                out["M3"].append(t)
        for a in v["assumed"]:
            performer_claims = [c for s in ev["interviews"] if s["role"] == a["other"] for c in s["claims"]
                                if c["task"] == t and c["rel"] == "performs" and c.get("mode", "normal") in (a["mode"], "normal")]
            if not performer_claims:
                out["M4"].append({"task": t, "assumed_by": a["by"], "assumes": a["other"], "mode": a["mode"], "statement": a["statement"]})
        if len(v["A"]) > 1:
            docs = {s.get("source") for s in ev["interviews"] if s["role"] in v["A"] for c in s["claims"] if c["task"] == t}
            if not docs or None in docs:
                out["M5"].append(t)
    used = {r.split(":")[0] for v in m.values() for r in v["R"] | v["A"] | v["C"]}
    out["M6"] = sorted(set(ev["roles"]) - used)
    return out


def gap_size(ev: dict = EV) -> dict:
    log = ev["review_log"]
    fallback = [r for r in log if not r["program_run"]]
    unchecked = [r for r in fallback if not r["manual_checks_recorded"] and r["released"]]
    return {"month_ends": len(log), "fallback_month_ends": len(fallback), "released_without_any_check_record": len(unchecked),
            "share_released_unchecked": str(Fraction(len(unchecked), len(log))),
            "dates": [r["month_end"] for r in unchecked]}


def derive_requirements(m: dict, ev: dict = EV) -> list[dict]:
    """One interface and one training requirement per gap (task, mode), citing every statement that shows it."""
    gaps: dict[tuple, list[str]] = {}
    for g in checks(m, ev)["M4"]:
        gaps.setdefault((g["task"], g["mode"]), []).append(g["statement"])
    reqs = []
    for n, ((task, mode), stmts) in enumerate(sorted(gaps.items()), start=1):
        size = gap_size(ev)
        reqs.append({"id": f"IR-{n}", "kind": "interface", "task": task, "mode": mode,
                     "text": "Every pack submitted for release carries a check receipt listing each freshness and provenance rule in the governing definition set, "
                             "who or what ran it (program version or named analyst) and its result; the release step refuses a pack without one.",
                     "derived_from": sorted(stmts) + ["review_log"], "evidence": size})
        reqs.append({"id": f"TR-{n}", "kind": "training", "task": task, "mode": mode,
                     "text": "Reviewers recognise a missing or partial check receipt and can perform an unaided freshness and label spot check "
                             "on any one driver (CC-MOV-01 standard item H3, assessed under MR-MOV-01 conditions).",
                     "derived_from": sorted(stmts), "evidence": size})
    return reqs


DEFS = json.loads((ROOT / "labs" / "ch01_two_million_movement" / "definitions.json").read_text())
RECEIPT_RULES = sorted(DEFS["freshness_policy"]) + sorted(DEFS["provenance_policy"])


def receipt_check(receipt: dict | None) -> dict:
    """IR-1 acceptance test: the release step accepts a pack only with a complete check receipt."""
    if receipt is None:
        return {"decision": "REFUSE", "reasons": ["no check receipt"]}
    reasons = []
    missing = [r for r in RECEIPT_RULES if r not in receipt.get("rules", {})]
    if missing:
        reasons.append("rules missing: " + ", ".join(missing))
    if not receipt.get("ran_by"):
        reasons.append("ran_by not stated")
    return {"decision": "REFUSE" if reasons else "ACCEPT", "reasons": reasons}


def _full(result="pass"):
    return {r: result for r in RECEIPT_RULES}


TEST_PACKS = {
    "PK-A program receipt": {"ran_by": "SM-0.1.0", "rules": _full()},
    "PK-B manual receipt, named analyst": {"ran_by": "analyst A (manual, fallback)", "rules": _full()},
    "PK-C no receipt": None,
    "PK-D manual receipt, two rules missing": {"ran_by": "analyst A (manual, fallback)",
                                               "rules": {r: "pass" for r in RECEIPT_RULES if r not in ("F3", "P1")}},
    "PK-E complete rules, nobody named": {"ran_by": "", "rules": _full()},
}


SETTINGS = {
    "DOM": {"holders": {"AN": "analyst A", "RV": "reviewer B (also the trainer)", "DS": "steward C", "EN": "engineer D",
                        "PO": "platform owner E", "EX": "Head of Treasury F"},
            "trainer": "RV", "blind_assessor": "RV",
            "control": "Trainer may not be the blinded assessor of their own trainees: assessment marked by the head of treasury's nominee from another team, or blind exchange with a peer institution."},
    "XBG": {"holders": {"AN": "subsidiary analyst", "RV": "subsidiary finance reviewer", "DS": "subsidiary data steward",
                        "EN": "group engineer", "PO": "group platform owner", "EX": "group treasurer (rubric and assessment policy)"},
            "trainer": "EX", "blind_assessor": "RV",
            "control": "Customer-level extracts stay in the subsidiary: the group sees aggregated drivers only, so T03 must be performed locally and the receipt sent to group."},
    "DCB": {"holders": {"AN": "analyst", "RV": "part-time reviewer", "DS": "member services finance", "EN": "vendor-supported offline tool",
                        "PO": "operations manager", "EX": "chief executive"},
            "trainer": "AN", "blind_assessor": "RV",
            "control": "With one part-time reviewer, the offline tool must print the check receipt before the reviewer sees the pack, and an alternate approver is named for absence."},
}


def setting_checks() -> dict[str, dict]:
    out = {}
    for code, s in SETTINGS.items():
        conflict = s["trainer"] == s["blind_assessor"]
        out[code] = {"trainer_is_blind_assessor": conflict, "control": s["control"]}
    return out


def report() -> dict:
    m = build_map()
    return {"map": {t: {k: sorted(v) if isinstance(v, set) else v for k, v in d.items()} for t, d in m.items()},
            "checks": checks(m), "gap_size": gap_size(), "requirements": derive_requirements(m), "settings": setting_checks(),
            "receipt_rules": RECEIPT_RULES, "receipt_tests": {k: receipt_check(v) for k, v in TEST_PACKS.items()}}


DOC_PERFORMERS = {"T07": ("AN", "AM-2 release_commentary performer: Treasury analyst submits; reviewer approves"),
                  "T08": ("EX", "AM-2 waive_freshness_finding performer: Head of Treasury"),
                  "T12": ("PO+EX", "FS-CHG-3 and SN-1: joint approval; change board plus business acceptance")}


def work_product(r: dict) -> str:
    roles = EV["roles"]
    lines = ["# Role map RM-MOV-01 (Domestic Bank, movement job)", "",
             "Version 1.0. Owner: lesson designer role; approved for use by the Head of Treasury (T13). "
             "Evidence: labs/ch06_role_map/evidence.json. Review: whenever AM-2, SM-0.1.0, FS-CHG-3 or a role holder changes.", "",
             "## Roles", ""] + [f"- {k}: {v}" for k, v in roles.items()] + ["", "## Map", "",
             "| Task | Performs | Approves | Consulted | From documents | Open assumptions |", "|---|---|---|---|---|---|"]
    for t, d in r["map"].items():
        doc = DOC_PERFORMERS.get(t, ("", ""))
        ass = "; ".join(f"{a['statement']}: {a['by']} assumes {a['other']} ({a['mode']})" for a in d["assumed"])
        lines.append(f"| {t} {EV['tasks'][t]} | {', '.join(d['R'])} | {', '.join(d['A'])} | {', '.join(d['C'])} | {doc[1]} | {ass} |")
    c = r["checks"]
    lines += ["", "## Checks", ""] + [f"- {k}: {'pass' if not v else 'FAIL ' + json.dumps(v)}" for k, v in c.items()]
    g = r["gap_size"]
    lines += ["", "## Gap size", "", f"- {g['released_without_any_check_record']} of {g['month_ends']} month-ends released without any check record "
              f"({g['share_released_unchecked']}): {', '.join(g['dates'])}", "", "## Requirements", ""]
    lines += [f"- {q['id']} ({q['kind']}, {q['task']} {q['mode']}): {q['text']} Derived from: {', '.join(q['derived_from'])}." for q in r["requirements"]]
    lines += ["", "## Setting controls", ""]
    lines += [f"- {k}: trainer is blind assessor = {v['trainer_is_blind_assessor']}. Control: {v['control']}" for k, v in r["settings"].items()]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    r = report()
    (HERE / "role_map_work_product.md").write_text(work_product(r))
    (HERE / "role_map_report.json").write_text(json.dumps(r, indent=2) + "\n")
    for t, d in r["map"].items():
        print(t, d)
    print(json.dumps({k: r[k] for k in ("checks", "gap_size", "settings")}, indent=2))
    print([x["id"] for x in r["requirements"]])
    print(json.dumps(r["receipt_tests"], indent=2))
