#!/usr/bin/env python3
"""Work product: small-team playbook STP-MOV-01 with checks P1-P8. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "lab_report.json").read_text())
D = json.loads((HERE / "fixtures" / "designs.json").read_text())


def main():
    play, cert, ml, cov = R["designs"]["D-PLAY"], R["certification"], R["multilingual"], R["coverage"]
    a = D["D-PLAY"]["assign"]
    md = ["# Small-team playbook STP-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching playbook for the Domestic Bank two-person desk.", "",
          "| Role | Holder | Hours per cycle |", "|---|---|---|"]
    md += [f"| {r} | {a[r]} | {R['small_team_hours'][r]} |" for r in a]
    md += ["", f"Total {R['small_team_total_hours']} hours per cycle against {R['multi_desk_total_hours']} for PRG-MT-01.", "",
           "Certification rule: CERTIFY only when the unaided transfer task is passed by the assessor and the blind reviewer (or by adjudication) with no critical error. Attendance and recall are recorded, never sufficient.", "",
           "| Learner | Attendance rule | Evidence rule | Reason |", "|---|---|---|---|"]
    md += [f"| {k} | {cert['attendance_rule'][k]} | {cert['evidence_rule'][k]} | {cert['evidence_reason'][k]} |" for k in cert["evidence_rule"]]
    md += ["", "Escalation of unresolved terms: P1 -> HFIN (definition owner). Release approval: R-RISK. Adjudication: R-RISK.", "",
           f"Scaling notes: SK-MOV-2.3 released at {', '.join(ml['released'])}; held at {', '.join(ml['held'])}; pooled evaluation {ml['pooled_eval']} is not a release basis.",
           f"Blind-review coverage: " + "; ".join(f"{v['name']} {v['coverage']} ({v['cycles_to_certify_all']} cycle(s))" for v in cov.values()) + ".", ""]
    checks = {
        "P1_every_role_covered": set(a) == set(R["small_team_hours"]),
        "P2_no_separation_violation": not any(c in play["violations"] for c in ("C1", "C2", "C3", "C4", "C6")),
        "P3_hours_within_availability": "C5" not in play["violations"],
        "P4_certification_by_evidence_only": "C7" not in play["violations"],
        "P5_no_learner_certified_without_transfer_evidence": all(cert["evidence_rule"][k] != "CERTIFY" for k, r in cert["evidence_reason"].items() if "no independently" in r),
        "P6_attendance_rule_errors_named": bool(cert["wrongly_certified_by_attendance"]) and bool(cert["wrongly_refused_by_attendance"]),
        "P7_per_language_release_not_pooled": bool(ml["held"]) and ml["pooled_rate"] >= 0.85,
        "P8_thin_coverage_phased_not_waived": any(v["cycles_to_certify_all"] > 1 for v in cov.values()),
    }
    (HERE / "small_team_playbook_work_product.md").write_text("\n".join(md) + "\n")
    (HERE / "work_product_check.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
