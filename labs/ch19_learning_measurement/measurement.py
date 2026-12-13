#!/usr/bin/env python3
"""Chapter 19 lab: human learning measurement for retention exercise RE-MOV-01. Author: Rajesh Ranjan Mahapatra.

Builds the observation records (brief schema), form difficulty from the calibration panel, phase summaries with
explicit denominators, difficulty-relative scores, attrition (completers versus non-completers at baseline,
completers-only gain, bounds for the full cohort), pass rates with bounds, the assisted-to-delayed drop, the pilot
practice effect (identical repeat versus changed task), the waitlist comparison and supervisor-observed practice.
Writes lab_report.json."""
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
INSTS = ["DOM", "XBG", "DCB"]


def load():
    return {n: json.loads((FX / f"{n}.json").read_text()) for n in ("forms", "design", "cohort", "pilot", "waitlist", "packets")}


def r1(x):
    return None if x is None else round(float(x), 1)


def r3(x):
    return None if x is None else round(float(x), 3)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return F(sum(xs), len(xs)) if xs else None


def records(D):
    out = []
    fm = {f["id"]: f for f in D["forms"]["forms"]}
    for p in D["cohort"]["participants"]:
        for phase, form, mode, score, reason in [
            ("baseline", "B0", "unaided", p["baseline"], None),
            ("assisted_immediate", "A1", "assisted", p["assisted"], None),
            ("delayed_transfer", "T2", "unaided", p["delayed"], p["delayed_missing_reason"]),
        ]:
            out.append({"trial_id": f"{p['id']}-{phase}", "participant": p["id"], "cohort": D["cohort"]["cohort"],
                        "task_family": D["forms"]["task_family"], "item_version": fm[form]["item_version"],
                        "assessment_phase": phase, "assistance_mode": mode, "blinded_reviewer": "REV-C",
                        "rubric_version": "RR-MOV-01 v1.1", "skill_version": "RT-MOV-01 1.1.0" if mode == "assisted" else None,
                        "outcome": score, "missing_reason": reason,
                        "critical_error": bool(phase == "delayed_transfer" and p["delayed_critical_error"])})
    return out


def run_all():
    D = load()
    pm = D["design"]["pass_mark"]
    P = D["cohort"]["participants"]
    forms = {f["id"]: {"panel_mean": r1(mean(f["panel"])), "exposed": f["exposed_to_cohort"], "style": f["institution_style"]} for f in D["forms"]["forms"]}
    pmean = {k: mean(f["panel"]) for k, f in ((f["id"], f) for f in D["forms"]["forms"])}
    rep = {"forms": forms, "n": len(P)}
    comp = [p for p in P if p["delayed"] is not None]
    miss = [p for p in P if p["delayed"] is None]
    rep["phases"] = {
        "baseline": {"n": len(P), "mean": r1(mean(p["baseline"] for p in P)), "pass": sum(p["baseline"] >= pm for p in P)},
        "assisted": {"n": len(P), "mean": r1(mean(p["assisted"] for p in P)), "pass": sum(p["assisted"] >= pm for p in P)},
        "delayed": {"scheduled": len(P), "observed": len(comp), "missing": len(miss), "mean_observed": r1(mean(p["delayed"] for p in comp)),
                    "pass_observed": sum(p["delayed"] >= pm for p in comp)},
        "observation": {"scheduled": len(P), "observed": sum(p["observed"] is not None for p in P),
                        "mean_observed": r1(mean(p["observed"] for p in P)),
                        "four_or_more": sum((p["observed"] or 0) >= 4 for p in P)},
    }
    d = rep["phases"]["delayed"]
    d["pass_rate_observed"] = r3(F(d["pass_observed"], d["observed"]))
    d["pass_rate_lower"] = r3(F(d["pass_observed"], len(P)))
    d["pass_rate_upper"] = r3(F(d["pass_observed"] + len(miss), len(P)))
    d["mean_bound_low"] = r1(F(sum(p["delayed"] for p in comp), len(P)))
    d["mean_bound_high"] = r1(F(sum(p["delayed"] for p in comp) + 100 * len(miss), len(P)))
    obs_sum = sum(p["delayed"] for p in comp)
    d["assumption_bounds"] = {
        "assumption": "each missing participant would have scored no lower than their baseline and no higher than their assisted score (true of every completer)",
        "holds_for_completers": all(p["baseline"] <= p["delayed"] <= p["assisted"] for p in comp),
        "mean_low": r1(F(obs_sum + sum(p["baseline"] for p in miss), len(P))),
        "mean_high": r1(F(obs_sum + sum(p["assisted"] for p in miss), len(P))),
        "pass_low": r3(F(d["pass_observed"] + sum(p["baseline"] >= pm for p in miss), len(P))),
        "pass_high": r3(F(d["pass_observed"] + sum(p["assisted"] >= pm for p in miss), len(P))),
        "missing_assisted_at_pass": [p["id"] for p in miss if p["assisted"] >= pm],
    }
    ob = [p["observed"] for p in P if p["observed"] is not None]
    rep["phases"]["observation"]["mean_bound_low"] = r1(F(sum(ob), len(P)))
    rep["phases"]["observation"]["mean_bound_high"] = r1(F(sum(ob) + 5 * (len(P) - len(ob)), len(P)))
    rep["phases"]["observation"]["four_or_more_bounds"] = [sum(o >= 4 for o in ob), sum(o >= 4 for o in ob) + len(P) - len(ob)]
    rep["missing"] = [{"participant": p["id"], "institution": p["institution"], "baseline": p["baseline"],
                       "reason": p["delayed_missing_reason"]} for p in miss]
    rep["observation_missing"] = [{"participant": p["id"], "reason": p["observed_missing_reason"]} for p in P if p["observed"] is None]
    rep["attrition"] = {"baseline_mean_completers": r1(mean(p["baseline"] for p in comp)),
                        "baseline_mean_missing": r1(mean(p["baseline"] for p in miss)),
                        "baseline_mean_all": r1(mean(p["baseline"] for p in P)),
                        "assisted_mean_completers": r1(mean(p["assisted"] for p in comp)),
                        "assisted_mean_missing": r1(mean(p["assisted"] for p in miss)),
                        "completer_gain_raw": r1(mean(p["delayed"] for p in comp) - mean(p["baseline"] for p in comp)),
                        "naive_gain_raw": r1(mean(p["delayed"] for p in comp) - mean(p["baseline"] for p in P)),
                        "missing_baseline_pass": sum(p["baseline"] >= pm for p in miss),
                        "lowest_quartile_missing": sum(p["baseline"] <= 30 for p in miss), "lowest_quartile_all": sum(p["baseline"] <= 30 for p in P)}
    rel = lambda score, form: F(score) / pmean[form]
    rep["relative"] = {"baseline_completers": r3(mean(rel(p["baseline"], "B0") for p in comp)),
                       "assisted_completers": r3(mean(rel(p["assisted"], "A1") for p in comp)),
                       "delayed_completers": r3(mean(rel(p["delayed"], "T2") for p in comp))}
    rep["individual_changes"] = {
        "assisted_minus_baseline": [min(p["assisted"] - p["baseline"] for p in P), max(p["assisted"] - p["baseline"] for p in P)],
        "delayed_minus_baseline_completers": [min(p["delayed"] - p["baseline"] for p in comp), max(p["delayed"] - p["baseline"] for p in comp)],
        "assisted_minus_delayed_completers": [min(p["assisted"] - p["delayed"] for p in comp), max(p["assisted"] - p["delayed"] for p in comp)],
    }
    rep["two_number_gain"] = r1(mean(p["assisted"] for p in P) - mean(p["baseline"] for p in P))
    rep["assisted_to_delayed_drop"] = r1(mean(p["assisted"] for p in comp) - mean(p["delayed"] for p in comp))
    rep["by_institution"] = {}
    for inst in INSTS:
        g = [p for p in P if p["institution"] == inst]
        gc = [p for p in g if p["delayed"] is not None]
        rep["by_institution"][inst] = {"n": len(g), "observed": len(gc), "baseline_mean": r1(mean(p["baseline"] for p in g)),
                                       "assisted_mean": r1(mean(p["assisted"] for p in g)),
                                       "delayed_mean_observed": r1(mean(p["delayed"] for p in gc)),
                                       "delayed_pass": sum(p["delayed"] >= pm for p in gc),
                                       "missing": [p["id"] for p in g if p["delayed"] is None]}
    rep["delayed_critical_errors"] = [p["id"] for p in comp if p["delayed_critical_error"]]
    rep["delayed_pass_ids"] = [p["id"] for p in comp if p["delayed"] >= pm and not p["delayed_critical_error"]]
    both = [p for p in P if p["delayed"] is not None and p["observed"] is not None]
    rep["observation_vs_delayed"] = {"both_measured": len(both),
                                     "pass_and_obs4": sum(p["delayed"] >= pm and p["observed"] >= 4 for p in both),
                                     "pass_and_obs_lt4": sum(p["delayed"] >= pm and p["observed"] < 4 for p in both),
                                     "fail_and_obs4": sum(p["delayed"] < pm and p["observed"] >= 4 for p in both),
                                     "fail_and_obs_lt4": sum(p["delayed"] < pm and p["observed"] < 4 for p in both),
                                     "delayed_only": [p["id"] for p in P if p["delayed"] is not None and p["observed"] is None]}
    PL = D["pilot"]["participants"]
    rep["pilot"] = {"n": len(PL), "baseline_mean": r1(mean(p["baseline_B0"] for p in PL)),
                    "repeat_mean": r1(mean(p["repeat_B0_day28"] for p in PL)), "changed_mean": r1(mean(p["changed_T2_day35"] for p in PL)),
                    "repeat_gain": r1(mean(p["repeat_B0_day28"] - p["baseline_B0"] for p in PL)),
                    "changed_gain": r1(mean(p["changed_T2_day35"] - p["baseline_B0"] for p in PL)),
                    "repeat_gain_range": [min(p["repeat_B0_day28"] - p["baseline_B0"] for p in PL), max(p["repeat_B0_day28"] - p["baseline_B0"] for p in PL)],
                    "changed_gain_range": [min(p["changed_T2_day35"] - p["baseline_B0"] for p in PL), max(p["changed_T2_day35"] - p["baseline_B0"] for p in PL)],
                    "repeat_pass": sum(p["repeat_B0_day28"] >= pm for p in PL), "changed_pass": sum(p["changed_T2_day35"] >= pm for p in PL),
                    "relative_baseline": r3(mean(rel(p["baseline_B0"], "B0") for p in PL)),
                    "relative_changed": r3(mean(rel(p["changed_T2_day35"], "T2") for p in PL))}
    WL = D["waitlist"]["participants"]
    rep["waitlist"] = {"n": len(WL), "baseline_mean": r1(mean(p["baseline_B0"] for p in WL)), "delayed_mean": r1(mean(p["delayed_T2"] for p in WL)),
                       "raw_change": r1(mean(p["delayed_T2"] - p["baseline_B0"] for p in WL)),
                       "relative_baseline": r3(mean(rel(p["baseline_B0"], "B0") for p in WL)),
                       "relative_delayed": r3(mean(rel(p["delayed_T2"], "T2") for p in WL))}
    rep["relative_change"] = {"completers": r3(mean(rel(p["delayed"], "T2") for p in comp) - mean(rel(p["baseline"], "B0") for p in comp)),
                              "waitlist": r3(mean(rel(p["delayed_T2"], "T2") for p in WL) - mean(rel(p["baseline_B0"], "B0") for p in WL))}
    rep["programme_vs_waitlist_relative"] = r3((mean(rel(p["delayed"], "T2") for p in comp) - mean(rel(p["baseline"], "B0") for p in comp))
                                               - (mean(rel(p["delayed_T2"], "T2") for p in WL) - mean(rel(p["baseline_B0"], "B0") for p in WL)))
    rep["records"] = records(D)
    return rep


if __name__ == "__main__":
    rep = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=2) + "\n")
    for k, v in rep.items():
        if k != "records":
            print(k, v)
    print("records", len(rep["records"]))
