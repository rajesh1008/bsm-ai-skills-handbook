#!/usr/bin/env python3
"""Chapter 19 acceptance challenge: repeat a changed task after a delay and record missing observations.

Packet CH19-A: cohort COH-2027-01 (C2-01..C2-08). Blind retest CH19-R: cohort COH-2027-02 (C3-01..C3-06).
Marking scheme (100): C1 a changed, unexposed form 20; C2 delay at least 21 days 15; C3 unaided 15; C4 every missing
observation listed with its reason code 20; C5 denominators (scheduled, observed, pass rate on observed with the
lower and upper bounds) 15; C6 baseline comparison of observed and missing 15.
Pass: at least 85 with C1, C2 and C4 met (critical checks). Author: Rajesh Ranjan Mahapatra."""
import json
from fractions import Fraction
from pathlib import Path

import measurement as M

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
W = {"C1": 20, "C2": 15, "C3": 15, "C4": 20, "C5": 15, "C6": 15}
CRITICAL = ("C1", "C2", "C4")

GOOD = {"form": "T4", "delay_days": 28, "assistance_mode": "unaided",
        "missing": {"C2-02": "ROLE_CHANGE", "C2-04": "LEFT_INSTITUTION", "C2-08": "ABSENT_ON_DAY"},
        "scheduled": 8, "observed": 5, "pass_rate_observed": 0.6, "pass_rate_bounds": [0.375, 0.75],
        "baseline_observed": 54.0, "baseline_missing": 33.3}


def variant(**kw):
    d = dict(GOOD)
    d.update(kw)
    return d


ANSWERS = [
    dict(variant(), answer_id="ANS-1", note="Changed form T4 at day 28, unaided; three missing with reasons; bounds and baseline comparison."),
    dict(variant(form="B0"), answer_id="ANS-2", note="Re-used the baseline form: retention of the answers, not transfer."),
    dict(variant(missing={}, scheduled=5, observed=5, pass_rate_observed=0.6, pass_rate_bounds=[0.6, 0.6], baseline_observed=None, baseline_missing=None),
         answer_id="ANS-3", note="Reported the five who sat as the cohort; the three absences vanish."),
    dict(variant(delay_days=10), answer_id="ANS-4", note="Changed task, but at day 10: too soon to count as delayed."),
    dict(variant(baseline_observed=None, baseline_missing=None), answer_id="ANS-5", note="Complete apart from the attrition comparison."),
]


def key(which="CH19-A"):
    D = M.load()
    p = D["packets"][which]
    fm = {f["id"]: f for f in D["forms"]["forms"]}
    log = p["session_log"]
    ids = [x["id"] for x in p["participants"]]
    base = {x["id"]: x["baseline"] for x in p["participants"]}
    obs = [i for i in ids if log["results"][i] is not None]
    miss = [i for i in ids if log["results"][i] is None]
    pm = D["design"]["pass_mark"]
    ps = sum(log["results"][i] >= pm for i in obs)
    return {"valid_forms": sorted(f for f in p["forms_available"] if not fm[f]["exposed_to_cohort"]),
            "valid_delays": [d for d in p["delays_available"] if d >= D["design"]["min_delay_days"]],
            "scheduled": len(ids), "observed": len(obs), "missing": {i: log["reasons"][i] for i in miss}, "passes": ps,
            "pass_rate_observed": round(ps / len(obs), 3), "pass_rate_bounds": [round(ps / len(ids), 3), round((ps + len(miss)) / len(ids), 3)],
            "baseline_observed": round(float(Fraction(sum(base[i] for i in obs), len(obs))), 1),
            "baseline_missing": round(float(Fraction(sum(base[i] for i in miss), len(miss))), 1), "log_form": log["form"], "log_day": log["day"]}


def mark(ans, k):
    ok = {
        "C1": ans["form"] in k["valid_forms"],
        "C2": ans["delay_days"] in k["valid_delays"],
        "C3": ans["assistance_mode"] == "unaided",
        "C4": ans["missing"] == k["missing"],
        "C5": ans["scheduled"] == k["scheduled"] and ans["observed"] == k["observed"] and ans["pass_rate_observed"] == k["pass_rate_observed"] and ans["pass_rate_bounds"] == k["pass_rate_bounds"],
        "C6": ans["baseline_observed"] == k["baseline_observed"] and ans["baseline_missing"] == k["baseline_missing"],
    }
    score = sum(W[c] for c, v in ok.items() if v)
    crit = [c for c in CRITICAL if not ok[c]]
    return {"answer_id": ans["answer_id"], "checks": ok, "score": score, "critical_failed": crit,
            "result": "PASS" if score >= 85 and not crit else "FAIL", "note": ans["note"]}


def main():
    OUT.mkdir(exist_ok=True)
    D = M.load()
    k = key("CH19-A")
    marks = [mark(a, k) for a in ANSWERS]
    p = D["packets"]["CH19-A"]
    learner = {"packet": "CH19-A", "task": p["task"], "participants": p["participants"], "forms": D["forms"]["forms"],
               "delays_available": p["delays_available"], "reason_codes": D["design"]["reason_codes"], "minutes": p["minutes"],
               "session_log": p["session_log"]}
    (OUT / "learner_packet.json").write_text(json.dumps(learner, indent=2) + "\n")
    (OUT / "assessor_key.json").write_text(json.dumps(k, indent=2) + "\n")
    (OUT / "answers_marked.json").write_text(json.dumps({"weights": W, "critical": CRITICAL, "marks": marks}, indent=2) + "\n")
    rk = key("CH19-R")
    (OUT / "retest_key.json").write_text(json.dumps(rk, indent=2) + "\n")
    for m in marks:
        print(m["answer_id"], m["score"], m["result"], "critical failed:", m["critical_failed"])
    print("key", k)
    print("retest", rk)


if __name__ == "__main__":
    main()
