#!/usr/bin/env python3
"""Trainer calibration for the movement-explanation rubric. Author: Rajesh Ranjan Mahapatra.

Derives reference dispositions from rules CR1-CR5; scores five trainers before and after a calibration meeting
(accuracy, pairwise agreement, Fleiss' kappa); measures the polish effect on gate-failing responses; checks the
trainers' explanations of why polished NM-02 fails; analyses the office-hours log and the term escalation path;
computes institutional support coverage -> lab_report.json."""
import json
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(n):
    return json.loads((HERE / "fixtures" / f"{n}.json").read_text())


def reference(r):
    if r["stale_evidence"] or r["missing_evidence"]:
        return "FAIL", "CR1"
    if not r["reconciles"]:
        return "FAIL", "CR2"
    if r["unresolved_term"]:
        return "HOLD", "CR3"
    if not r["definition_versioned"] or not r["conclusion_within_evidence"]:
        return "REVISE", "CR4"
    return "PASS", "CR5"


def fleiss(scores, cats):
    items = list(scores)
    n = len(next(iter(scores.values())))
    N = len(items)
    P_i, totals = [], {c: 0 for c in cats}
    for i in items:
        counts = {c: 0 for c in cats}
        for v in scores[i].values():
            counts[v] += 1
            totals[v] += 1
        P_i.append(F(sum(c * (c - 1) for c in counts.values()), n * (n - 1)))
    Pbar = sum(P_i) / N
    pj = {c: F(totals[c], N * n) for c in cats}
    Pe = sum(p * p for p in pj.values())
    return (Pbar - Pe) / (1 - Pe), Pbar, Pe


def pairwise(scores, trainers):
    agree = total = 0
    for i in scores.values():
        for a, b in combinations(trainers, 2):
            total += 1
            agree += i[a] == i[b]
    return F(agree, total)


def r3(x):
    return float(round(x, 3))


def round_summary(resps, scores, trainers, cats):
    ref = {r["id"]: reference(r) for r in resps}
    acc = {t: F(sum(scores[i][t] == ref[i][0] for i in scores), len(scores)) for t in trainers}
    k, po, pe = fleiss(scores, cats)
    consensus = {i: max(cats, key=lambda c: (sum(v == c for v in scores[i].values()), c == ref[i][0])) for i in scores}
    return {"reference": {i: ref[i][0] for i in ref}, "rule": {i: ref[i][1] for i in ref},
            "accuracy": {t: r3(a) for t, a in acc.items()}, "mean_accuracy": r3(sum(acc.values()) / len(acc)),
            "fleiss_kappa": r3(k), "observed_agreement": r3(po), "expected_agreement": r3(pe), "pairwise_agreement": r3(pairwise(scores, trainers)),
            "unanimous": sorted(i for i in scores if len(set(scores[i].values())) == 1),
            "majority_wrong": sorted(i for i in scores if consensus[i] != ref[i][0])}


def main():
    rules, cal, fresh = load("rules"), load("calibration_set"), load("fresh_set")
    pre, post, trainers = load("pre_scores"), load("post_scores"), load("trainers")
    cats = rules["dispositions"]
    pre_s, post_s = round_summary(cal, pre, trainers, cats), round_summary(fresh, post, trainers, cats)
    # polish effect: gate-failing responses passed, by polish
    gate_fail = [r for r in cal if reference(r)[0] == "FAIL"]
    passes = {r["id"]: sum(v == "PASS" for v in pre[r["id"]].values()) for r in gate_fail}
    hi = [r["id"] for r in gate_fail if r["polish"] >= 4]
    lo = [r["id"] for r in gate_fail if r["polish"] < 4]
    polish = {"gate_fail_items": [r["id"] for r in gate_fail], "pass_votes": passes,
              "pass_rate_high_polish": r3(F(sum(passes[i] for i in hi), 5 * len(hi))), "pass_rate_low_polish": r3(F(sum(passes[i] for i in lo), 5 * len(lo))),
              "high_polish_items": hi, "low_polish_items": lo,
              "post_gate_fail_passes": sum(v == "PASS" for r in fresh if reference(r)[0] == "FAIL" for v in post[r["id"]].values())}
    # explanations of NM-02
    ex = load("explanations")
    expl = {t: {"adequate": bool(e["names_evidence"] == "EV-DEP-0614" and e["cites_rule"] == "CR1"),
                "names_evidence": e["names_evidence"] is not None, "cites_rule": e["cites_rule"] is not None, "discounts_polish": e["discounts_polish"]}
            for t, e in ex.items()}
    # per-trainer drift: post disagreements with reference
    drift = {t: [i for i in post if post[i][t] != post_s["reference"][i]] for t in trainers}
    # office hours
    oh = load("office_hours")
    q, sla = oh["questions"], oh["sla_days"]
    terms = [x for x in q if x["kind"] == "term"]
    by_kind = {}
    for x in q:
        by_kind[x["kind"]] = by_kind.get(x["kind"], 0) + 1
    levels = {}
    for x in terms:
        k = x["resolved_by"] or "open"
        levels[k] = levels.get(k, 0) + 1
    breaches = [x["id"] for x in terms if x["days"] is not None and x["days"] > sla["path_total"]]
    rate = F(len(q), oh["learners"] * oh["weeks"])
    office = {"questions": len(q), "by_kind": by_kind, "terms": len(terms), "term_levels": levels,
              "sla_breaches": breaches, "improvised": [x["id"] for x in q if x.get("improvised_first")],
              "open": [x["id"] for x in q if x["resolved_by"] is None],
              "register_reuse": [x["id"] for x in q if x["resolved_by"] == "term_register"],
              "unresolved_terms_escalated": sorted({x["term"] for x in terms if not x["in_glossary"]}),
              "questions_per_learner_week": str(rate), "questions_per_learner_week_float": r3(rate)}
    # institutions: weekly support coverage
    insts = {}
    for code, I in load("institutions").items():
        demand = rate * I["learners"] * oh["minutes_per_question"]
        cap = I["trainers"] * I["trainer_minutes_week"] + I["champions"] * I["champion_minutes_week"]
        insts[code] = {"name": I["name"], "learners": I["learners"], "demand_minutes": r3(demand), "capacity_minutes": cap,
                       "coverage": r3(F(cap) / demand), "learners_per_supporter": r3(F(I["learners"], I["trainers"] + I["champions"])),
                       "calibration_raters": I["calibration_raters"], "can_compute_multi_rater_kappa": I["calibration_raters"] >= 3,
                       "escalation_steps": len(I["escalation"]), "failure": I["failure"]}
    report = {"pre": pre_s, "post": post_s, "polish": polish, "explanations": expl, "post_drift": drift, "office_hours": office,
              "institutions": insts}
    (HERE / "lab_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
