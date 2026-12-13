"""Chapter 1 work product: the task observation validates against lab, packet and oracle."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

from bsm_skills.observation import load_observation, validate_observation

LAB = Path(__file__).resolve().parents[1] / "labs" / "ch01_two_million_movement"
PACKET = LAB / "discovery_packet"


@pytest.fixture(scope="module")
def oracle():
    subprocess.run([sys.executable, str(LAB / "oracle.py")], check=True, capture_output=True)
    return json.loads((LAB / "oracle_output.json").read_text())["cases"]


@pytest.fixture()
def obs():
    return load_observation(LAB / "task_observation.json")


def test_completed_observation_is_valid(obs, oracle):
    assert validate_observation(obs, LAB, PACKET, oracle) == []


def test_missing_escalation_is_caught(obs, oracle):
    obs["steps"] = [s for s in obs["steps"] if s["activity"] != "ESCALATE"]
    assert "activity missing: ESCALATE" in validate_observation(obs, LAB, PACKET, oracle)


def test_tool_may_not_release(obs, oracle):
    step = next(s for s in obs["steps"] if s.get("matrix_action") == "release_commentary")
    step["tool_may_perform"] = True
    assert any("does not let a tool perform release_commentary" in p
               for p in validate_observation(obs, LAB, PACKET, oracle))


def test_unknown_authority_and_wrong_figure_are_caught(obs, oracle):
    bad = copy.deepcopy(obs)
    bad["steps"][-2]["authority_role"] = "Desk head"
    bad["figures"]["movement"] = 2
    probs = validate_observation(bad, LAB, PACKET, oracle)
    assert any("authority role not in AM-2" in p for p in probs)
    assert any("figure movement=2" in p for p in probs)


def test_judgement_steps_are_marked(obs):
    kinds = [s["kind"] for s in obs["steps"]]
    assert kinds.count("JUDGEMENT") >= 3 and kinds.count("AUTHORITY") >= 2


def test_exit_task_reference_answer_is_valid(oracle):
    ans = load_observation(LAB / "task_observation_stale_relabelled.json")
    assert validate_observation(ans, LAB, PACKET, oracle) == []
    assert ans["decision_pin"]["decision"] == "HOLD_ESCALATE_EVIDENCE"
