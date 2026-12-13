"""Loaders: read definitions, snapshots, evidence records and extracts from a lab folder."""
from __future__ import annotations

import csv
import json
from datetime import date, datetime
from pathlib import Path

from bsm_skills.models import EvidenceRecord, ExtractRow, SnapshotLine


def load_definitions(lab: Path) -> dict:
    return json.loads((lab / "definitions.json").read_text(encoding="utf-8"))


def load_snapshot(lab: Path, snapshot_date: date) -> list[SnapshotLine]:
    path = lab / "snapshots" / f"snapshot_{snapshot_date.isoformat()}.csv"
    with path.open(newline="", encoding="utf-8") as fh:
        return [
            SnapshotLine(
                snapshot_date=date.fromisoformat(r["snapshot_date"]),
                entity=r["entity"], line_id=r["line_id"], line_name=r["line_name"],
                currency=r["currency"], unit=r["unit"],
                definition_version=r["definition_version"], scope=r["scope"],
                balance=int(r["balance"]),
            )
            for r in csv.DictReader(fh)
        ]


def load_case(case_dir: Path) -> tuple[dict, list[EvidenceRecord]]:
    doc = json.loads((case_dir / "evidence.json").read_text(encoding="utf-8"))
    records = [
        EvidenceRecord(
            driver_code=e["driver_code"], description=e["description"], line_id=e["line_id"],
            claimed_amount=int(e["claimed_amount_k"]), source_system=e["source_system"],
            owner=e["owner"], extract_path=e["extract_path"], sha256=e["sha256"],
            as_of_date=date.fromisoformat(e["as_of_date"]),
            extracted_at=datetime.fromisoformat(e["extracted_at"]),
        )
        for e in doc["evidence"]
    ]
    return doc, records


def load_extract(case_dir: Path, record: EvidenceRecord) -> tuple[bytes, list[ExtractRow]]:
    raw = (case_dir / record.extract_path).read_bytes()
    reader = csv.DictReader(raw.decode("utf-8").splitlines())
    rows = [
        ExtractRow(date.fromisoformat(r["posting_date"]), r["driver_code"], r["product_code"],
                   r["line_id"], int(r["amount_k"]))
        for r in reader
    ]
    return raw, rows
