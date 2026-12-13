#!/usr/bin/env python3
"""Validate pilot diagnosis PD-MOV-01 against the lab report and the independent oracle output (checks D1-D8)."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rep = json.loads((HERE / "lab_report.json").read_text())
subprocess.run([sys.executable, "-B", str(HERE / "oracle.py")], capture_output=True, check=True, cwd=str(HERE))
orc = json.loads((HERE / "oracle_output.json").read_text())
wp = (HERE / "pilot_diagnosis_work_product.md").read_text()
D = rep["DOM"]
checks = {
    "D1_headline_with_denominators": "70/400" in wp and "82/400" in wp and [D["naive_before_after"]["p0"]["rate"], D["naive_before_after"]["p1"]["rate"]] == orc["naive"],
    "D2_case_mix_tabulated": [D["mix"]["P0"]["HARD"], D["mix"]["P1"]["HARD"]] == orc["mix_hard"] and "HARD share P0 0.25" in wp,
    "D3_standardised_rate": D["p1_standardised_to_p0_mix"] == orc["p1_std_p0mix"] and str(orc["p1_std_p0mix"]) in wp,
    "D4_within_stratum_and_reversal": D["simpson_p1"]["reversal"] and all(D["simpson_p1"]["within"][s][a]["rate"] == orc["within_p1"][s][a] for s in ("EASY", "HARD") for a in ("tool", "no_tool")),
    "D5_selection_reported": D["selection_gaps"]["EASY"]["p0_gap_vol_minus_non"] < 0 and "Pre-pilot gaps" in wp,
    "D6_rollouts_match_oracle": D["did_first_rollout"] == orc["did_first"] and D["did_staggered"] == orc["did_staggered"] and D["evidence_did_first_rollout"]["HARD"] == orc["ev_did_first_hard"],
    "D7_assumptions_listed": all(f"AC{i}_" in wp for i in range(1, 7)),
    "D8_every_institution_diagnosed": set(rep["diagnosis"]) == {"DOM", "XBG", "DCB"} and (rep["DCB"]["positivity_ok"] or rep["diagnosis"]["DCB"]["finding"].startswith("INCONCLUSIVE")) and rep["DCB"]["min_arm_n"] == orc["DCB"]["min_arm"],
}
(HERE / "work_product_check.json").write_text(json.dumps(checks, indent=1))
print(json.dumps(checks))
sys.exit(0 if all(checks.values()) else 1)
