#!/usr/bin/env python3
"""Validate independent sign-offs SO-MOV-01 against the lab report, the fixtures and the independent oracle (S1-S8)."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
rep = json.loads((HERE / "lab_report.json").read_text())
so = json.loads((HERE / "fixtures" / "signoffs.json").read_text())
subprocess.run([sys.executable, "-B", str(HERE / "oracle.py")], capture_output=True, check=True, cwd=str(HERE))
orc = json.loads((HERE / "oracle_output.json").read_text())
wp = (HERE / "independent_signoffs_work_product.md").read_text()
lp, sp = rep["learner"], rep["system"]
L, S = set(so["panels"]["LEARNER"]), set(so["panels"]["SYSTEM"])
trainers = {p for p, v in so["conflicts"].items() if v.get("trained")}
builders = {p for p, v in so["conflicts"].items() if v.get("built")}
learner_section = wp.split("## Learner panel")[1].split("## System panel")[0]
system_section = wp.split("## System panel")[1].split("## Effect of retiring")[0]
checks = {
    "S1_learner_decisions_cite_unaided_evidence_only": "quiz" not in learner_section.lower() and "unaided transfer marks" in learner_section,
    "S2_system_decisions_cite_held_out_evidence_only": "quiz" not in system_section.lower() and "held-out trials" in system_section,
    "S3_nobody_on_both_panels": not (L & S),
    "S4_no_trainer_or_builder_signs_own_work": not (L & trainers) and not (S & builders),
    "S5_two_signers_per_panel": len(L) == 2 and len(S) == 2,
    "S6_every_candidate_and_skill_decided_and_matches_oracle": {k: v["decision"] for k, v in lp["candidates"].items()} == orc["learner_decisions"]
    and {k: v["decision"] for k, v in sp["skills"].items()} == {k: v["decision"] for k, v in orc["system"].items()},
    "S7_critical_findings_carried_to_decisions": "K-X1" in lp["not_certified"] and "H-04" in sp["skills"]["SK-DEF-1.4"]["critical_cases"]
    and sp["skills"]["SK-DEF-1.4"]["decision"] == "HOLD",
    "S8_changed_assumptions_recorded": "2027-04-01" in wp and "INC-30-02" in wp and f"{rep['definition_shift']['definition_effect_at_opening']:,}" in wp,
}
(HERE / "work_product_check.json").write_text(json.dumps(checks, indent=1))
print(json.dumps(checks))
sys.exit(0 if all(checks.values()) else 1)
