"""Minimum working records: load the normalised assessment tables into SQLite and run the
parameterised cohort query. Standard library only (sqlite3, csv)."""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

TABLES = ["task_item", "rubric", "cohort", "enrolment", "attempt", "review", "skill_trial"]
COLUMNS = ["cohort_size", "recall_attempted", "recall_pass", "transfer_attempted", "transfer_pass", "both_pass"]


def build_db(records_dir: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((records_dir / "schema.sql").read_text(encoding="utf-8"))
    for t in TABLES:
        with (records_dir / "data" / f"{t}.csv").open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            continue
        cols = list(rows[0])
        conn.executemany(f"INSERT INTO {t} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                         [[None if r[c] == "" else r[c] for c in cols] for r in rows])
    conn.commit()
    return conn


def run_query(conn: sqlite3.Connection, sql_path: Path, params: dict) -> dict:
    sql = sql_path.read_text(encoding="utf-8")
    used = {k: v for k, v in params.items() if f":{k}" in sql}
    row = conn.execute(sql, used).fetchone()
    return dict(zip(COLUMNS, (int(v or 0) for v in row)))


def cohort_rates(records_dir: Path, **params) -> dict:
    return run_query(build_db(records_dir), records_dir / "query_cohort_rates.sql", params)
