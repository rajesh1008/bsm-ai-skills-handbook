#!/usr/bin/env python3
"""Validate retirement drill RD-MOV-01 against the lab report and the independent oracle (checks R1-R8)."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rep = json.loads((HERE / "lab_report.json").read_text())
subprocess.run([sys.executable, "-B", str(HERE / "oracle.py")], capture_output=True, check=True, cwd=str(HERE))
orc = json.loads((HERE / "oracle_output.json").read_text())
wp = (HERE / "retirement_drill_work_product.md").read_text()
fb = rep["fallback"]
checks = {
    "R1_retirement_and_replacement_times_stated": "2027-02-02T09:00" in wp and "2027-02-02T14:00" in wp,
    "R2_fallback_measured_against_baseline": all(fb[i]["all"]["correct"] == orc["fallback"][i]["correct"] and fb[i]["all"]["mean_minutes"] == orc["fallback"][i]["mean_minutes"] for i in fb)
    and rep["baseline"]["correct"] == orc["baseline"]["correct"] and "29/40" in wp and "38/40" in wp,
    "R3_practice_recency_reported": fb["DOM"]["recent"]["correct"] == orc["fallback"]["DOM"]["recent_correct"] and "Practised within 90 days" in wp,
    "R4_capacity_scenarios": any(s["fits"] for s in rep["capacity"].values()) and not rep["capacity"]["S1_all_manual_all_operators"]["fits"],
    "R5_dependents_from_trace_match_oracle": rep["discovery"]["dependents"] == orc["dependents"] and rep["discovery"]["keyword"]["hits"] == orc["keyword_hits"],
    "R6_replacement_compatible_and_tested": rep["compatibility"]["compatible"] and rep["compatibility"]["held_out"]["v32_correct"] == orc["held_out"]["v32"] == orc["held_out"]["n"],
    "R7_every_dependent_probed": rep["recognition"]["dependents_probed"] == rep["recognition"]["dependents_total"] and not rep["recognition"]["unprobed_dependents"],
    "R8_recognition_matches_oracle_and_open_items_listed": rep["recognition"]["classes"] == orc["recognition_dom"] and all(p in wp for p in rep["recognition"]["problems"]),
}
(HERE / "work_product_check.json").write_text(json.dumps(checks, indent=1))
print(json.dumps(checks))
sys.exit(0 if all(checks.values()) else 1)
