"""The movement-explanation skill: comparability, deterministic bridge, evidence checks, verdict."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

from bsm_skills.loaders import load_case, load_definitions, load_extract, load_snapshot
from bsm_skills.models import Bridge, BridgeLine, EvidenceRecord, ExtractRow, Finding, SnapshotLine

MAX_EXTRACT_LAG_DAYS = 5


@dataclass
class MovementResult:
    case_id: str
    title: str
    entity: str
    line_name: str
    bridge: Bridge
    comparability_failures: list[str]
    findings: list[Finding]
    provenance: list[dict]

    @property
    def releasable(self) -> bool:
        return not self.comparability_failures and self.bridge.residual == 0 and not self.findings

    @property
    def verdict(self) -> str:
        return "RELEASABLE" if self.releasable else "NOT_RELEASABLE"


def _pick(lines: list[SnapshotLine], line_id: str) -> list[SnapshotLine]:
    return [ln for ln in lines if ln.line_id == line_id]


def check_comparability(opening: list[SnapshotLine], closing: list[SnapshotLine], line_id: str) -> list[str]:
    o, c = _pick(opening, line_id), _pick(closing, line_id)
    fails: set[str] = set()
    if len(o) != 1 or len(c) != 1:
        return ["C4"]
    a, b = o[0], c[0]
    if a.definition_version != b.definition_version:
        fails.add("C1")
    if a.currency != b.currency or a.unit != b.unit:
        fails.add("C2")
    if a.scope != b.scope:
        fails.add("C3")
    if not b.snapshot_date > a.snapshot_date:
        fails.add("C4")
    return sorted(fails)


def check_evidence(record: EvidenceRecord, raw: bytes, rows: list[ExtractRow],
                   opening_date: date, closing_date: date) -> list[Finding]:
    out: list[Finding] = []
    code = record.driver_code
    if hashlib.sha256(raw).hexdigest() != record.sha256:
        out.append(Finding(code, "P1", "Extract file does not match the recorded sha256."))
    total = sum(r.amount for r in rows)
    if total != record.claimed_amount:
        out.append(Finding(code, "P2", f"Claimed {record.claimed_amount} but extract rows sum to {total}."))
    if record.as_of_date != closing_date:
        out.append(Finding(code, "F1", f"Evidence is as of {record.as_of_date}, not the closing date {closing_date}."))
    close = datetime.combine(closing_date + timedelta(days=1), time.min)
    if record.extracted_at < close:
        out.append(Finding(code, "F2", f"Extracted at {record.extracted_at.isoformat()}, before the period closed."))
    if record.extracted_at > close + timedelta(days=MAX_EXTRACT_LAG_DAYS):
        out.append(Finding(code, "F3", "Extracted more than 5 days after the period closed."))
    outside = [r for r in rows if not (opening_date < r.posting_date <= closing_date)]
    if outside:
        out.append(Finding(code, "F4", f"{len(outside)} of {len(rows)} extract rows are dated outside the period "
                                       f"({min(r.posting_date for r in outside)} to {max(r.posting_date for r in outside)})."))
    return out


def explain_movement(lab: Path, case_id: str) -> MovementResult:
    case_dir = lab / "cases" / case_id
    defs = load_definitions(lab)
    doc, records = load_case(case_dir)
    line_id = doc["line_id"]
    o_date, c_date = date.fromisoformat(doc["opening_date"]), date.fromisoformat(doc["closing_date"])
    opening, closing = load_snapshot(lab, o_date), load_snapshot(lab, c_date)
    comp = check_comparability(opening, closing, line_id)
    o_line, c_line = _pick(opening, line_id)[0], _pick(closing, line_id)[0]

    permitted = defs["lines"][line_id]["permitted_drivers"]
    codes = [r.driver_code for r in records]
    findings: list[Finding] = []
    for code in permitted:
        if codes.count(code) != 1:
            findings.append(Finding(code, "P3", "Permitted driver missing or duplicated."))
    for code in sorted(set(codes) - set(permitted)):
        findings.append(Finding(code, "P3", "Driver is not permitted for this line."))

    bridge = Bridge(line_id, o_date, c_date, o_line.balance, c_line.balance)
    provenance = []
    for rec in records:
        raw, rows = load_extract(case_dir, rec)
        findings.extend(check_evidence(rec, raw, rows, o_date, c_date))
        bridge.lines.append(BridgeLine(rec.driver_code, rec.description, sum(r.amount for r in rows)))
        provenance.append({"driver_code": rec.driver_code, "source_system": rec.source_system, "owner": rec.owner,
                           "extract_path": rec.extract_path, "sha256": rec.sha256,
                           "as_of_date": rec.as_of_date.isoformat(), "extracted_at": rec.extracted_at.isoformat(),
                           "rows": len(rows)})
    findings.sort(key=lambda f: (f.driver_code, f.rule))
    return MovementResult(case_id, doc["title"], o_line.entity, o_line.line_name, bridge, comp, findings, provenance)
