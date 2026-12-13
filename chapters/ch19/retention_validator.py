#!/usr/bin/env python3
"""Work-product checks R1-R10 for retention exercise RE-MOV-01. Writes work_product_check.json and
retention_exercise_work_product.md. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import measurement as M

HERE = Path(__file__).resolve().parent


def checks():
    D = M.load()
    rep = M.run_all()
    recs = rep["records"]
    fm = {f["id"]: f for f in D["forms"]["forms"]}
    codes = set(D["design"]["reason_codes"])
    P = D["cohort"]["participants"]
    base = [r for r in recs if r["assessment_phase"] == "baseline"]
    dl = [r for r in recs if r["assessment_phase"] == "delayed_transfer"]
    return {
        "R1 independent baseline recorded unaided for every participant": len(base) == len(P) and all(r["assistance_mode"] == "unaided" and r["outcome"] is not None for r in base),
        "R2 assisted immediate phase labelled assisted with the skill version": all(r["assistance_mode"] == "assisted" and r["skill_version"] for r in recs if r["assessment_phase"] == "assisted_immediate"),
        "R3 delayed follow-up at least the minimum delay": D["design"]["delayed_day"] >= D["design"]["min_delay_days"],
        "R4 delayed task changed (unexposed form, different institution style)": not fm["T2"]["exposed_to_cohort"] and fm["T2"]["institution_style"] != fm["B0"]["institution_style"] and all(r["item_version"].startswith("T2") for r in dl),
        "R5 delayed follow-up unaided": all(r["assistance_mode"] == "unaided" for r in dl),
        "R6 every missing observation has a reason code": all((r["outcome"] is None) == (r["missing_reason"] is not None) and (r["missing_reason"] in codes or r["missing_reason"] is None) for r in dl) and all(x["reason"] in codes for x in rep["observation_missing"]),
        "R7 denominators stated for every rate (scheduled, observed, missing)": rep["phases"]["delayed"]["scheduled"] == rep["phases"]["delayed"]["observed"] + rep["phases"]["delayed"]["missing"],
        "R8 attrition compared at baseline and bounds reported": rep["attrition"]["baseline_mean_missing"] is not None and rep["phases"]["delayed"]["mean_bound_low"] < rep["phases"]["delayed"]["mean_bound_high"],
        "R9 task difficulty recorded for every form from the calibration panel": all(v["panel_mean"] is not None for v in rep["forms"].values()),
        "R10 practice effect addressed (identical-repeat pilot and untrained comparison)": rep["pilot"]["repeat_gain"] is not None and rep["waitlist"]["n"] > 0,
    }


def write():
    c = checks()
    rep = M.run_all()
    (HERE / "work_product_check.json").write_text(json.dumps(c, indent=2) + "\n")
    ph = rep["phases"]
    d = ph["delayed"]
    a = rep["attrition"]
    lines = ["# Retention exercise RE-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixture.", "",
             "| Phase | Form | Mode | Scheduled | Observed | Mean (observed) | At or above 70 |", "|---|---|---|---|---|---|---|",
             f"| Baseline | B0 | unaided | {ph['baseline']['n']} | {ph['baseline']['n']} | {ph['baseline']['mean']} | {ph['baseline']['pass']} |",
             f"| Assisted immediate | A1 | assisted | {ph['assisted']['n']} | {ph['assisted']['n']} | {ph['assisted']['mean']} | {ph['assisted']['pass']} |",
             f"| Delayed transfer (day 28) | T2 | unaided | {d['scheduled']} | {d['observed']} | {d['mean_observed']} | {d['pass_observed']} |",
             "", f"Form difficulty (calibration panel mean): " + ", ".join(f"{k} {v['panel_mean']}" for k, v in rep["forms"].items()), "",
             f"Missing at day 28: " + "; ".join(f"{m['participant']} {m['reason']} (baseline {m['baseline']})" for m in rep["missing"]), "",
             f"Baseline mean of completers {a['baseline_mean_completers']} against {a['baseline_mean_missing']} for those missing. Delayed mean bounds for all {d['scheduled']}: {d['mean_bound_low']} to {d['mean_bound_high']}. Pass rate {d['pass_observed']}/{d['observed']} observed; bounds {d['pass_rate_lower']} to {d['pass_rate_upper']}.", "",
             f"Practice: pilot identical repeat {rep['pilot']['baseline_mean']} -> {rep['pilot']['repeat_mean']}; changed task {rep['pilot']['changed_mean']}. Waitlist raw {rep['waitlist']['baseline_mean']} -> {rep['waitlist']['delayed_mean']}, relative {rep['waitlist']['relative_baseline']} -> {rep['waitlist']['relative_delayed']}.", "",
             "Checks:"] + [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in c.items()]
    (HERE / "retention_exercise_work_product.md").write_text("\n".join(lines) + "\n")
    return c


if __name__ == "__main__":
    c = write()
    print(sum(c.values()), "of", len(c), "checks pass")
    raise SystemExit(0 if all(c.values()) else 1)
