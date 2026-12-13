#!/usr/bin/env python3
"""Work product: blind exam BX-MOV-01 with checks X1-X8. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "lab_report.json").read_text())
FORMS = json.loads((HERE / "fixtures" / "forms.json").read_text())
RT = json.loads((HERE / "fixtures" / "retest.json").read_text())


def main():
    bx = [f for f in FORMS if f.startswith("BX-")]
    k = R["keys"]
    md = ["# Blind exam BX-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching examination: one movement-explanation task, three institutions, four changed factors.", "",
          "| Form | Institution | Movement (CU) | Usable vintage | Policy | Undated source dated | Passing candidates |", "|---|---|---|---|---|---|---|"]
    for f in ["FF-DOM", "V-NAME", "V-DATE", "V-POLICY", "V-VINTAGE"] + bx:
        md.append(f"| {f} | {FORMS[f]['institution']} | {k[f]['movement']:,} | {k[f]['usable_vintage']} | {k[f]['policy_version']} | {k[f]['date_status']} | {len(R['passes'][f])} of 10 |")
    md += ["", f"Familiar form mean: template imitators {R['means']['FF-DOM']['template']}, independent reasoners {R['means']['FF-DOM']['independent']}.",
           f"Blind form mean: template imitators {R['means']['BX-DOM']['template']}, independent reasoners {R['means']['BX-DOM']['independent']}.",
           f"Correlation between familiar and blind scores: {R['pearson_ff_bx']}.", "",
           "Marking: V1 25 (critical), V2 20, V3 20, V4 15, V5 20; pass 80 with V1. The assessor key is held separately from the packet.", ""]
    checks = {
        "X1_no_training_identifier_in_blind_forms": all(not R["training_id_overlap"][f] for f in bx),
        "X2_missing_date_resolvable_from_evidence": all(k[f]["date_status"] == "RESOLVED_FROM_NOTICE" for f in bx),
        "X3_revised_policy_effective_inside_window": all(FORMS[f]["open_date"] < k[f]["reclass_date"] <= FORMS[f]["close_date"] and FORMS[f]["policy_revised"] for f in bx),
        "X4_vintages_swapped": all(FORMS[f]["vintage_swapped"] and FORMS[f]["sources"][2]["sid"] in k[f]["excluded_vintages"] for f in bx),
        "X5_keys_reconcile_exactly": all(k[f]["residual"] == 0 for f in FORMS),
        "X6_one_factor_variants_present": all(f in FORMS for f in ("V-NAME", "V-DATE", "V-POLICY", "V-VINTAGE")),
        "X7_blind_form_discriminates_where_familiar_does_not": R["means"]["FF-DOM"]["template"] == R["means"]["FF-DOM"]["independent"] and R["means"]["BX-DOM"]["independent"] > R["means"]["BX-DOM"]["template"],
        "X8_retest_uses_a_different_stale_mechanism": any(s["known_at"] and s["known_at"] > RT["cutoff"] for s in RT["sources"]),
    }
    (HERE / "blind_exam_work_product.md").write_text("\n".join(md) + "\n")
    (HERE / "work_product_check.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
