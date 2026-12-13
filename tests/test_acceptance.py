"""Chapter 1 acceptance challenge: pin the decision and the evidence; skill vs oracle on the new cases."""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from bsm_skills.acceptance import grade_pin, pin_decision
from bsm_skills.artefact import to_dict
from bsm_skills.movement import explain_movement

LAB = Path(__file__).resolve().parents[1] / "labs" / "ch01_two_million_movement"
PACKET = LAB / "discovery_packet"
ACC = LAB / "acceptance"
KEY = json.loads((ACC / "assessor_key.json").read_text())
DECIDE = date.fromisoformat(KEY["decision_date"])
CHALLENGE = ["late_extract_dec03", "late_extract_dec04", "late_extract_dec07"]


@pytest.fixture(scope="module")
def oracle():
    subprocess.run([sys.executable, str(LAB / "oracle.py")], check=True, capture_output=True)
    return json.loads((LAB / "oracle_output.json").read_text())["cases"]


@pytest.mark.parametrize("case", CHALLENGE)
def test_skill_matches_oracle_on_challenge_cases(case, oracle):
    assert to_dict(explain_movement(LAB, case)) == oracle[case]


@pytest.mark.parametrize("case", CHALLENGE)
def test_reference_pin_equals_hand_written_key(case):
    pin, key = pin_decision(LAB, case, PACKET, DECIDE), KEY["keys"][case]
    assert (pin["decision"], pin["decision_owner"], pin["evidence_requested"]) == \
           (key["decision"], key["decision_owner"], key["evidence_requested"])


def test_one_factor_changes_the_disposition():
    got = {c: (explain_movement(LAB, c).verdict, pin_decision(LAB, c, PACKET, DECIDE)["decision"]) for c in CHALLENGE}
    assert got == {
        "late_extract_dec03": ("RELEASABLE", "RELEASE_AFTER_REVIEW"),
        "late_extract_dec04": ("RELEASABLE", "HOLD_ESCALATE_POLICY"),     # tool says yes; decision is hold
        "late_extract_dec07": ("NOT_RELEASABLE", "HOLD_SEEK_WAIVER"),
    }


def test_original_cases_pin_as_expected():
    pins = {c: pin_decision(LAB, c, PACKET, DECIDE) for c in
            ("base", "stale_prior_period", "stale_relabelled", "stale_early_cut")}
    assert pins["base"]["decision"] == "RELEASE_AFTER_REVIEW"
    assert pins["base"]["decision_owner"] == "Treasury reviewer"
    for c in ("stale_prior_period", "stale_relabelled", "stale_early_cut"):
        assert pins[c]["decision"] == "HOLD_ESCALATE_EVIDENCE"
    assert pins["stale_prior_period"]["decision_owner"] == "Finance - Interest Accounting; Retail Deposits Product Control"


def test_sample_submissions_are_marked_as_labelled():
    subs = json.loads((ACC / "sample_submissions.json").read_text())
    key = KEY["keys"][subs["case_id"]]
    marks = {s["label"]: grade_pin(s, key) for s in subs["submissions"]}
    assert marks["full credit"]["mark"] == "PASS"
    assert marks["near miss"]["mark"] == "NEAR_MISS" and marks["near miss"]["missing_evidence"] == ["E-RULING"]
    err = marks["consequential error"]
    assert err["mark"] == "FAIL" and len(err["critical_errors"]) == 2


def test_learner_packet_does_not_leak_the_answer():
    text = (ACC / "learner_packet.md").read_text() + (ACC / "retest_packet.md").read_text()
    assert "Head of Treasury" not in text
    assert "HOLD_ESCALATE_POLICY" in text  # listed as one option among five, not marked as the answer
    assert "assessor" in text.lower()
