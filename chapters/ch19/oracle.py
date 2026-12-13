#!/usr/bin/env python3
"""Independent oracle for the Chapter 19 lab. Reads fixtures JSON only and imports no lab code.

Recomputes with exact fractions: panel means, phase means and pass counts with denominators, attrition comparison,
bounds for the delayed mean and pass rate, difficulty-relative scores, the pilot practice effect, the waitlist change,
supervisor observation counts and the keys for packets CH19-A and CH19-R.
Run: python3 labs/ch19_learning_measurement/oracle.py > labs/ch19_learning_measurement/oracle_output.json"""
import json
from fractions import Fraction
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"


def rd(n):
    return json.loads((FX / n).read_text())


forms = {f["id"]: f for f in rd("forms.json")["forms"]}
design = rd("design.json")
people = rd("cohort.json")["participants"]
pilot = rd("pilot.json")["participants"]
wait = rd("waitlist.json")["participants"]
pk = rd("packets.json")
PM = design["pass_mark"]


def avg(vals):
    vals = list(vals)
    total = Fraction(0)
    for v in vals:
        total += v
    return total / len(vals)


def one(x):
    return round(float(x), 1)


def three(x):
    return round(float(x), 3)


panel = {k: avg(f["panel"]) for k, f in forms.items()}
seen = [p for p in people if p["delayed"] is not None]
gone = [p for p in people if p["delayed"] is None]
N = len(people)
out = {
    "panel": {k: one(v) for k, v in panel.items()},
    "baseline": [one(avg(p["baseline"] for p in people)), sum(1 for p in people if p["baseline"] >= PM), N],
    "assisted": [one(avg(p["assisted"] for p in people)), sum(1 for p in people if p["assisted"] >= PM), N],
    "delayed": [one(avg(p["delayed"] for p in seen)), sum(1 for p in seen if p["delayed"] >= PM), len(seen), N],
    "missing": {p["id"]: p["delayed_missing_reason"] for p in gone},
    "obs_missing": {p["id"]: p["observed_missing_reason"] for p in people if p["observed"] is None},
    "attrition": [one(avg(p["baseline"] for p in seen)), one(avg(p["baseline"] for p in gone))],
    "completer_gain": one(avg(p["delayed"] - p["baseline"] for p in seen)),
    "bounds_mean": [one(Fraction(sum(p["delayed"] for p in seen), N)), one(Fraction(sum(p["delayed"] for p in seen) + 100 * len(gone), N))],
}
passes = sum(1 for p in seen if p["delayed"] >= PM)
out["bounds_pass"] = [three(Fraction(passes, N)), three(Fraction(passes, len(seen))), three(Fraction(passes + len(gone), N))]
out["assumption_bounds"] = [one(Fraction(sum(p["delayed"] for p in seen) + sum(p["baseline"] for p in gone), N)),
                            one(Fraction(sum(p["delayed"] for p in seen) + sum(p["assisted"] for p in gone), N)),
                            three(Fraction(passes + sum(1 for p in gone if p["baseline"] >= PM), N)),
                            three(Fraction(passes + sum(1 for p in gone if p["assisted"] >= PM), N))]
out["relative"] = [three(avg(Fraction(p["baseline"]) / panel["B0"] for p in seen)), three(avg(Fraction(p["delayed"]) / panel["T2"] for p in seen))]
out["two_number_gain"] = one(avg(p["assisted"] for p in people) - avg(p["baseline"] for p in people))
out["individual_changes"] = [sorted({p["assisted"] - p["baseline"] for p in people}), sorted({p["delayed"] - p["baseline"] for p in seen}), sorted({p["assisted"] - p["delayed"] for p in seen})]
out["drop"] = one(avg(p["assisted"] - p["delayed"] for p in seen))
out["pilot"] = [one(avg(p["baseline_B0"] for p in pilot)), three(avg(p["repeat_B0_day28"] for p in pilot)), one(avg(p["changed_T2_day35"] for p in pilot)),
                sum(1 for p in pilot if p["repeat_B0_day28"] >= PM), sum(1 for p in pilot if p["changed_T2_day35"] >= PM)]
out["waitlist"] = [one(avg(p["baseline_B0"] for p in wait)), one(avg(p["delayed_T2"] for p in wait)),
                   three(avg(Fraction(p["baseline_B0"]) / panel["B0"] for p in wait)), three(avg(Fraction(p["delayed_T2"]) / panel["T2"] for p in wait))]
out["relative_change"] = [three(avg(Fraction(p["delayed"]) / panel["T2"] - Fraction(p["baseline"]) / panel["B0"] for p in seen)),
                          three(avg(Fraction(p["delayed_T2"]) / panel["T2"] - Fraction(p["baseline_B0"]) / panel["B0"] for p in wait))]
obs = [p["observed"] for p in people if p["observed"] is not None]
out["observation"] = [len(obs), one(avg(obs)), sum(1 for o in obs if o >= 4)]
out["observation_bounds"] = [one(Fraction(sum(obs), N)), one(Fraction(sum(obs) + 5 * (N - len(obs)), N))]
out["by_institution"] = {}
for inst in ("DOM", "XBG", "DCB"):
    g = [p for p in people if p["institution"] == inst]
    gs = [p for p in g if p["delayed"] is not None]
    out["by_institution"][inst] = [len(gs), len(g), sum(1 for p in gs if p["delayed"] >= PM)]


def packet_key(name):
    p = pk[name]
    log = p["session_log"]
    ids = [x["id"] for x in p["participants"]]
    base = {x["id"]: x["baseline"] for x in p["participants"]}
    valid_forms = sorted(f for f in p["forms_available"] if not forms[f]["exposed_to_cohort"])
    valid_delays = [d for d in p["delays_available"] if d >= design["min_delay_days"]]
    res = log["results"]
    obs_ids = [i for i in ids if res[i] is not None]
    miss_ids = [i for i in ids if res[i] is None]
    ps = sum(1 for i in obs_ids if res[i] >= PM)
    return {"valid_forms": valid_forms, "valid_delays": valid_delays, "scheduled": len(ids), "observed": len(obs_ids),
            "missing": {i: log["reasons"][i] for i in miss_ids}, "passes": ps,
            "pass_rate_observed": three(Fraction(ps, len(obs_ids))), "pass_rate_lower": three(Fraction(ps, len(ids))),
            "pass_rate_upper": three(Fraction(ps + len(miss_ids), len(ids))),
            "baseline_observed": one(avg(base[i] for i in obs_ids)), "baseline_missing": one(avg(base[i] for i in miss_ids))}


out["acceptance"] = packet_key("CH19-A")
out["retest"] = packet_key("CH19-R")
print(json.dumps(out, indent=2))
