"""Discovery before design: read a (fictional) discovery packet and build a disagreement register.

The register records, for each disagreement between artefacts, whether the packet itself
resolves it (and how) or whether it stays open and must be referred to the role that the
governing approval matrix authorises. Nothing here picks the more convenient document.
"""
from __future__ import annotations

import json
from datetime import date, datetime, time, timedelta
from pathlib import Path

from bsm_skills.movement import MAX_EXTRACT_LAG_DAYS


def load_packet(packet_dir: Path) -> dict:
    index = json.loads((packet_dir / "packet_index.json").read_text(encoding="utf-8"))
    docs = {}
    for art in index["artefacts"]:
        path = packet_dir / art["file"]
        if path.is_file():
            docs[art["id"]] = json.loads(path.read_text(encoding="utf-8"))
    return {"index": index, "docs": docs, "dir": packet_dir}


def governing_version(packet: dict, family: str, on: date) -> str:
    """Id of the artefact in `family` effective on date `on` (latest effective_from not after it)."""
    cands = [a for a in packet["index"]["artefacts"]
             if a["family"] == family and date.fromisoformat(a["effective_from"]) <= on]
    if not cands:
        raise LookupError(f"no {family} effective on {on}")
    return max(cands, key=lambda a: a["effective_from"])["id"]


def authorised_role(packet: dict, action: str, on: date) -> str:
    am = packet["docs"][governing_version(packet, "approval_matrix", on)]
    for row in am["actions"]:
        if row["action"] == action:
            return row["performer"]
    raise LookupError(action)


def approver_role(packet: dict, action: str, on: date) -> str | None:
    am = packet["docs"][governing_version(packet, "approval_matrix", on)]
    return next(r["approver"] for r in am["actions"] if r["action"] == action)


def close_boundary(closing_date: date) -> datetime:
    """Midnight at the start of the day after the closing date: the period has closed."""
    return datetime.combine(closing_date + timedelta(days=1), time.min)


def definitions_deadline(closing_date: date) -> datetime:
    """Latest extraction time allowed by definitions.json F3 (inclusive)."""
    return close_boundary(closing_date) + timedelta(days=MAX_EXTRACT_LAG_DAYS)


def procedure_deadline(closing_date: date, business_days: int = 3) -> datetime:
    """Start of the day after the n-th business day after month-end (exclusive boundary).

    Business days are Monday to Friday; the packet supplies no holiday calendar (assumption PA2).
    """
    d, counted = closing_date, 0
    while counted < business_days:
        d += timedelta(days=1)
        if d.weekday() < 5:
            counted += 1
    return datetime.combine(d + timedelta(days=1), time.min)


def within_procedure_window(extracted_at: datetime, closing_date: date, business_days: int = 3) -> bool:
    return close_boundary(closing_date) <= extracted_at < procedure_deadline(closing_date, business_days)


def disagreement_register(packet: dict, closing_date: date, decision_date: date,
                          oracle_cases: dict | None = None) -> list[dict]:
    docs = packet["docs"]
    reg: list[dict] = []

    # DG-1: who approves release? Two versions of the same family; effective dating resolves it.
    am_id = governing_version(packet, "approval_matrix", decision_date)
    old = docs["AM-1"]["actions"]
    old_appr = next(r["approver"] for r in old if r["action"] == "release_commentary")
    new_appr = approver_role(packet, "release_commentary", decision_date)
    if old_appr != new_appr:
        reg.append({"id": "DG-1", "topic": "Approval needed to release commentary",
                    "artefacts": ["AM-1", "AM-2", "TE-01", "TE-03"], "status": "RESOLVED",
                    "resolution": f"{am_id} governs on {decision_date.isoformat()}: release needs approval by "
                                  f"{new_appr}. AM-1 explains TE-01 (released by the analyst alone, August).",
                    "rule_applied": "PA3"})

    # DG-2: freshness window. Two different families; dates alone do not decide (PA4).
    cp = docs["CP-1.4"]["extract_window"]
    d_dead = definitions_deadline(closing_date)
    p_dead = procedure_deadline(closing_date, cp["after_close"])
    if d_dead != p_dead:
        lo, hi = sorted([d_dead, p_dead])
        reg.append({"id": "DG-2", "topic": "Latest permitted extraction time for driver evidence",
                    "artefacts": ["DEF-3.2", "CP-1.4", "SM-0.1.0"], "status": "OPEN",
                    "definitions_deadline_inclusive": d_dead.isoformat(),
                    "procedure_deadline_exclusive": p_dead.isoformat(),
                    "contested_interval": [lo.isoformat(), hi.isoformat()],
                    "escalate_to": authorised_role(packet, "resolve_policy_conflict", decision_date),
                    "rule_applied": "PA4"})

    # DG-3: test-set documentation claims versus what the listed cases actually exercise.
    if oracle_cases is not None:
        ts = docs["TS-1"]
        exercised = sorted({f["rule"] for c in ts["cases"] for f in oracle_cases[c]["findings"]
                            if f["rule"].startswith("F")})
        missing = sorted(set(ts["claimed_freshness_rules_exercised"]) - set(exercised))
        if missing:
            reg.append({"id": "DG-3", "topic": "Freshness rules exercised by the documented test set",
                        "artefacts": ["TS-1", "oracle_output.json"], "status": "RESOLVED",
                        "resolution": f"Claim is false: the listed cases exercise {', '.join(exercised)} only; "
                                      f"not exercised: {', '.join(missing)}.",
                        "exercised": exercised, "not_exercised": missing, "rule_applied": "run the cases"})
    return reg
