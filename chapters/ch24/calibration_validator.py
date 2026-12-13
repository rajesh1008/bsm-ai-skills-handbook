#!/usr/bin/env python3
"""Work product: trainer calibration record TC-MOV-01 with checks K1-K8. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "lab_report.json").read_text())
ex = json.loads((HERE / "fixtures" / "calibration_set.json").read_text())


def main():
    pre, post, pol, oh = R["pre"], R["post"], R["polish"], R["office_hours"]
    anchors = [r["id"] for r in ex if r["id"].startswith("EX-")]
    near = [r["id"] for r in ex if r["id"].startswith("NM-")]
    md = ["# Trainer calibration record TC-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching record.", "",
          "| Measure | Before meeting (calibration set, 12) | After meeting (fresh set, 10) |", "|---|---|---|",
          f"| Fleiss' kappa | {pre['fleiss_kappa']} | {post['fleiss_kappa']} |",
          f"| Observed agreement | {pre['observed_agreement']} | {post['observed_agreement']} |",
          f"| Mean accuracy v reference | {pre['mean_accuracy']} | {post['mean_accuracy']} |",
          f"| Items where majority disagreed with reference | {', '.join(pre['majority_wrong']) or 'none'} | {', '.join(post['majority_wrong']) or 'none'} |", "",
          "Scored exemplars: " + ", ".join(f"{i} {pre['reference'][i]} ({pre['rule'][i]})" for i in anchors), "",
          "Near-misses: " + ", ".join(f"{i} {pre['reference'][i]} ({pre['rule'][i]})" for i in near), "",
          f"Polished unsupported answer NM-02: {pol['pass_votes']['NM-02']} of 5 PASS votes before the meeting. Adequate explanations after: "
          + ", ".join(t for t, e in R["explanations"].items() if e["adequate"]) + ".",
          f"Follow-up coaching: " + ", ".join(f"{t} ({', '.join(v)})" for t, v in R["post_drift"].items() if v) + ".", "",
          f"Escalation path for unresolved terms: trainer (2 days) -> champion (3 days) -> definition owner (5 days); breaches {', '.join(oh['sla_breaches'])}; open {', '.join(oh['open'])}.", ""]
    checks = {
        "K1_reference_from_written_rules": all(v in ("CR1", "CR2", "CR3", "CR4", "CR5") for v in {**pre["rule"], **post["rule"]}.values()),
        "K2_exemplars_and_near_misses_supplied": len(anchors) >= 5 and len(near) >= 5,
        "K3_every_disposition_represented": {"PASS", "REVISE", "FAIL", "HOLD"} <= set(pre["reference"].values()),
        "K4_agreement_measured_on_fresh_items": not (set(pre["reference"]) & set(post["reference"])),
        "K5_polished_unsupported_case_included": pol["pass_votes"]["NM-02"] >= 1 and R["pre"]["rule"]["NM-02"] == "CR1",
        "K6_explanations_checked_not_just_dispositions": any(not e["adequate"] for e in R["explanations"].values()),
        "K7_residual_drift_named_by_trainer": any(R["post_drift"].values()),
        "K8_escalation_path_with_sla": bool(oh["sla_breaches"] is not None and oh["unresolved_terms_escalated"]),
    }
    (HERE / "trainer_calibration_work_product.md").write_text("\n".join(md) + "\n")
    (HERE / "work_product_check.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
