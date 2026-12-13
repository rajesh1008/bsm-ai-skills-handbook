"""Discovery packet: disagreement register, effective dating and the two freshness windows."""
import json
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

import pytest

from bsm_skills.discovery import (disagreement_register, governing_version, load_packet, procedure_deadline,
                                  definitions_deadline, within_procedure_window)

LAB = Path(__file__).resolve().parents[1] / "labs" / "ch01_two_million_movement"
PACKET = LAB / "discovery_packet"
CLOSE, DECIDE = date(2026, 11, 30), date(2026, 12, 1)


@pytest.fixture(scope="module")
def register():
    subprocess.run([sys.executable, str(LAB / "oracle.py")], check=True, capture_output=True)
    oracle = json.loads((LAB / "oracle_output.json").read_text())["cases"]
    return {d["id"]: d for d in disagreement_register(load_packet(PACKET), CLOSE, DECIDE, oracle)}


def test_every_packet_artefact_exists():
    idx = json.loads((PACKET / "packet_index.json").read_text())
    for art in idx["artefacts"]:
        assert (PACKET / art["file"]).exists(), art["file"]
    assert len(idx["explicit_assumptions"]) >= 5


def test_effective_dating_picks_the_governing_matrix():
    pk = load_packet(PACKET)
    assert governing_version(pk, "approval_matrix", date(2026, 9, 2)) == "AM-1"     # TE-01 release date
    assert governing_version(pk, "approval_matrix", date(2026, 9, 15)) == "AM-2"
    assert governing_version(pk, "approval_matrix", DECIDE) == "AM-2"


def test_register_has_one_open_and_two_resolved(register):
    assert set(register) == {"DG-1", "DG-2", "DG-3"}
    assert register["DG-1"]["status"] == "RESOLVED" and "Treasury reviewer" in register["DG-1"]["resolution"]
    assert register["DG-2"]["status"] == "OPEN" and register["DG-2"]["escalate_to"] == "Head of Treasury"
    assert register["DG-3"]["not_exercised"] == ["F3"]


def test_window_boundaries_by_hand():
    # 30 Nov 2026 is a Monday; business days after it: Tue 1, Wed 2, Thu 3 December.
    assert date(2026, 11, 30).weekday() == 0
    assert procedure_deadline(CLOSE) == datetime(2026, 12, 4, 0, 0)
    assert definitions_deadline(CLOSE) == datetime(2026, 12, 6, 0, 0)


def test_weekend_extends_the_procedure_window():
    # Month-end Friday 31 July 2026: business days Mon 3, Tue 4, Wed 5 August.
    assert date(2026, 7, 31).weekday() == 4
    assert procedure_deadline(date(2026, 7, 31)) == datetime(2026, 8, 6, 0, 0)
    assert definitions_deadline(date(2026, 7, 31)) == datetime(2026, 8, 6, 0, 0)  # the two rules coincide here


@pytest.mark.parametrize("ts,ok", [
    ("2026-11-30T23:59:00", False), ("2026-12-01T00:00:00", True), ("2026-12-03T10:00:00", True),
    ("2026-12-03T23:59:59", True), ("2026-12-04T00:00:00", False), ("2026-12-04T16:45:00", False),
])
def test_procedure_window(ts, ok):
    assert within_procedure_window(datetime.fromisoformat(ts), CLOSE) is ok
