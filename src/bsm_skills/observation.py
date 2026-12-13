"""Validate a task observation (Chapter 1 work product) against the lab and the discovery packet.

A valid observation covers the five activities in order, cites inputs that exist, marks every
step as RULE, JUDGEMENT or AUTHORITY, names authorities the governing approval matrix knows,
never lets a tool perform an action the matrix reserves for people, quotes figures that equal
the oracle's, and pins the same decision as pin_decision().
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from bsm_skills.acceptance import pin_decision
from bsm_skills.discovery import governing_version, load_packet

ACTIVITIES = ["LOCATE_DEFINITIONS", "OBTAIN_EVIDENCE", "CALCULATE", "INTERPRET", "ESCALATE"]
KINDS = {"RULE", "JUDGEMENT", "AUTHORITY"}


def validate_observation(obs: dict, lab: Path, packet_dir: Path, oracle_cases: dict) -> list[str]:
    problems: list[str] = []
    steps = obs.get("steps", [])
    seq = [s.get("activity") for s in steps]
    for a in ACTIVITIES:
        if a not in seq:
            problems.append(f"activity missing: {a}")
    idx = [ACTIVITIES.index(a) for a in seq if a in ACTIVITIES]
    if idx != sorted(idx):
        problems.append("activities out of order")
    decision_date = date.fromisoformat(obs["decision_date"])
    packet = load_packet(packet_dir)
    am = packet["docs"][governing_version(packet, "approval_matrix", decision_date)]
    matrix = {r["action"]: r for r in am["actions"]}
    roles = {r["performer"] for r in am["actions"]} | {r["approver"] for r in am["actions"] if r["approver"]}
    for s in steps:
        n = s.get("step")
        if s.get("kind") not in KINDS:
            problems.append(f"step {n}: kind must be RULE, JUDGEMENT or AUTHORITY")
        for p in s.get("inputs", []):
            if not (lab / p).exists():
                problems.append(f"step {n}: input not found: {p}")
        if s.get("kind") == "AUTHORITY" and s.get("authority_role") not in roles:
            problems.append(f"step {n}: authority role not in {am['id']}: {s.get('authority_role')}")
        if s.get("kind") == "JUDGEMENT" and s.get("matrix_action") is None and not s.get("judgement_note"):
            problems.append(f"step {n}: judgement step needs a judgement_note")
        act = s.get("matrix_action")
        if act is not None:
            if act not in matrix:
                problems.append(f"step {n}: action not in {am['id']}: {act}")
            elif s.get("tool_may_perform") and not matrix[act]["tool_may_perform"]:
                problems.append(f"step {n}: {am['id']} does not let a tool perform {act}")
    ref = oracle_cases[obs["case_id"]]
    for k, v in obs.get("figures", {}).items():
        if ref.get(k) != v:
            problems.append(f"figure {k}={v} differs from oracle {ref.get(k)}")
    pin = pin_decision(lab, obs["case_id"], packet_dir, decision_date)
    for k in ("decision", "decision_owner", "evidence_requested"):
        if obs.get("decision_pin", {}).get(k) != pin[k]:
            problems.append(f"decision_pin.{k} differs from pin_decision: {pin[k]}")
    if not obs.get("limitations"):
        problems.append("at least one limitation is required")
    return problems


def load_observation(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
