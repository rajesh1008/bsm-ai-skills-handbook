"""The brief's starter.py must reproduce the reference output exactly; the variant script must agree with hand calculation."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VARIANT = ROOT / "labs" / "ch01_two_million_movement" / "starter_variant.py"
REFERENCE = "Transfer among recall passers 55.6%; recall among transfer passers 83.3%\n"


def test_starter_matches_brief_reference_output():
    out = subprocess.run([sys.executable, str(ROOT / "starter.py")], capture_output=True, text=True, check=True)
    assert out.stdout == REFERENCE


def _variant(*counts):
    return subprocess.run([sys.executable, str(VARIANT), *map(str, counts)], capture_output=True, text=True)


def test_variant_reproduces_starter_rates():
    d = json.loads(_variant(20, 18, 12, 10).stdout)
    assert d["transfer_given_recall"] == {"fraction": "5/9", "pct": 55.6}
    assert d["recall_given_transfer"] == {"fraction": "5/6", "pct": 83.3}
    assert (d["recall_only"], d["neither"]) == (8, 0)


def test_variant_all_transfer_passers_recalled():
    d = json.loads(_variant(20, 18, 12, 12).stdout)
    assert d["transfer_given_recall"] == {"fraction": "2/3", "pct": 66.7}
    assert d["recall_given_transfer"]["pct"] == 100.0 and d["neither"] == 2


def test_variant_rejects_impossible_overlap():
    r = _variant(20, 18, 12, 8)
    assert r.returncode != 0 and "exceeds cohort" in r.stderr
