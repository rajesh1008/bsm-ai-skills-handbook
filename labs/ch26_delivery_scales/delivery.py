#!/usr/bin/env python3
"""Delivery at different scales. Author: Rajesh Ranjan Mahapatra.

Computes role hours for the multi-desk programme and the small-team designs, checks constraints C1-C8 for each
design, certifies learners by the attendance rule and by the evidence rule, analyses the multilingual transfer of
SK-MOV-2.3 (per-language release, reviewer coverage and support demand), compares blind-review coverage at the
three institutions and tallies the change ledger -> lab_report.json."""
import json
import math
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(n):
    return json.loads((HERE / "fixtures" / f"{n}.json").read_text())


def r3(x):
    return float(round(x, 3))


def disagreements(learners):
    return sum(1 for l in learners if l["assessor"] and l["reviewer"] and l["assessor"] != l["reviewer"])


def role_hours(roles, n_learners, n_disagree, trainer_hours):
    out = {}
    for r, spec in roles.items():
        if r == "TRAINER":
            out[r] = trainer_hours
        elif spec["basis"] == "per_learner":
            out[r] = spec["hours"] * n_learners
        elif spec["basis"] == "per_disagreement":
            out[r] = spec["hours"] * n_disagree
        else:
            out[r] = spec["hours"]
    return out


def check_design(design, roster, hours):
    a, people = design["assign"], roster["people"]
    load_by = {}
    for role, who in a.items():
        load_by[who] = load_by.get(who, 0.0) + hours[role]
    v = []
    if a["BLIND_REVIEWER"] == a["TRAINER"]:
        v.append("C1")
    if a["BLIND_REVIEWER"] == a["ASSESSOR"]:
        v.append("C2")
    if a["RELEASE_APPROVER"] == a["SKILL_OWNER"]:
        v.append("C3")
    learner_people = set(roster["learners"].values())
    if any(a[r] in learner_people and not people[a[r]]["certified"] for r in ("ASSESSOR", "BLIND_REVIEWER")):
        v.append("C4")
    over = {p: h for p, h in load_by.items() if h > people[p]["hours"]}
    if over:
        v.append("C5")
    if a["ADJUDICATOR"] in (a["ASSESSOR"], a["BLIND_REVIEWER"]):
        v.append("C6")
    if design["certification_rule"] != "evidence":
        v.append("C7")
    if any(not (people[a[r]]["certified"] or people[a[r]]["domain_reviewer"]) for r in ("ASSESSOR", "BLIND_REVIEWER", "ADJUDICATOR")):
        v.append("C8")
    return {"violations": v, "load": {p: r3(h) for p, h in sorted(load_by.items())},
            "over_hours": {p: r3(h) for p, h in over.items()}}


def certify_attendance(l, t):
    return "CERTIFY" if l["attendance"] >= t["attendance"] and l["recall"] >= t["recall"] else "NOT_CERTIFIED"


def certify_evidence(l):
    if l["assessor"] is None or l["reviewer"] is None:
        return "HOLD", "no independently marked transfer evidence"
    if l["critical_error"]:
        return "NOT_CERTIFIED", "critical error on the transfer task"
    final = l["assessor"] if l["assessor"] == l["reviewer"] else l.get("adjudicated")
    if final is None:
        return "HOLD", "disagreement awaiting adjudication"
    if final == "PASS":
        return "CERTIFY", "both markers (or adjudication) pass the unaided transfer task"
    return "NOT_CERTIFIED", "transfer task failed after adjudication" if l["assessor"] != l["reviewer"] else "transfer task failed"


def main():
    rc, multi, roster, designs = load("roles"), load("multi_desk"), load("small_roster"), load("designs")
    learners, t, ml, inst, ledger = load("learners"), load("thresholds"), load("multilingual"), load("institutions"), load("change_ledger")
    roles = rc["roles"]
    # multi-desk hours
    m_dis = F(multi["disagreement_rate"]) * multi["learners"]
    m_hours = role_hours(roles, multi["learners"], m_dis, multi["sessions"] * multi["session_hours"] * multi["trainers"])
    m_hours["CHAMPION"] = multi["champion_hours_per_learner"] * multi["learners"] * multi["sessions"]
    # small-team hours
    nd = disagreements(learners)
    sf = roster["small_format"]
    s_hours = role_hours(roles, len(learners), nd, sf["sessions"] * sf["session_hours"])
    design_checks = {k: {"label": d["label"], **check_design(d, roster, s_hours)} for k, d in designs.items()}
    # certification
    att = {l["id"]: certify_attendance(l, t) for l in learners}
    evid = {l["id"]: certify_evidence(l) for l in learners}
    cert = {"attendance_rule": att, "evidence_rule": {k: v[0] for k, v in evid.items()}, "evidence_reason": {k: v[1] for k, v in evid.items()},
            "certified_by_attendance": sorted(k for k, v in att.items() if v == "CERTIFY"),
            "certified_by_evidence": sorted(k for k, v in evid.items() if v[0] == "CERTIFY"),
            "wrongly_certified_by_attendance": sorted(k for k in att if att[k] == "CERTIFY" and evid[k][0] != "CERTIFY"),
            "wrongly_refused_by_attendance": sorted(k for k in att if att[k] != "CERTIFY" and evid[k][0] == "CERTIFY"),
            "disagreements": nd}
    # multilingual transfer
    q = F(t["questions_per_learner_week"])
    desks, pooled_pass, pooled_n = {}, 0, 0
    for code, d in ml["desks"].items():
        pooled_pass += d["eval_passes"]
        pooled_n += d["eval_cases"]
        reasons = []
        if d["eval_passes"] < t["language_release_passes"]:
            reasons.append("evaluation below 10 of 12")
        if d["critical"]:
            reasons.append("critical failure")
        if d["terms_mapped"] < ml["glossary_terms"]:
            reasons.append(f"{ml['glossary_terms'] - d['terms_mapped']} glossary terms unmapped")
        if d["fluent_reviewers"] < t["min_fluent_reviewers"]:
            reasons.append("fewer than two fluent blind reviewers")
        demand = q * F(d["question_multiplier"]) * d["learners"] * t["minutes_per_question"]
        desks[code] = {"language": d["language"], "learners": d["learners"], "eval": f"{d['eval_passes']}/{d['eval_cases']}",
                       "eval_rate": r3(F(d["eval_passes"], d["eval_cases"])), "release": "RELEASE" if not reasons else "HOLD", "reasons": reasons,
                       "support_demand_minutes": r3(demand), "champion_minutes": d["champion_minutes"],
                       "support_coverage": r3(F(d["champion_minutes"]) / demand) if demand else None,
                       "kappa_computable": d["fluent_reviewers"] >= 2}
    multilingual = {"skill": ml["skill"], "desks": desks, "pooled_eval": f"{pooled_pass}/{pooled_n}", "pooled_rate": r3(F(pooled_pass, pooled_n)),
                    "released": sorted(k for k, v in desks.items() if v["release"] == "RELEASE"),
                    "held": sorted(k for k, v in desks.items() if v["release"] == "HOLD"),
                    "total_support_demand_minutes": r3(sum(F(str(v["support_demand_minutes"])) for v in desks.values()))}
    # institutional blind-review coverage
    cover = {}
    for code, I in inst.items():
        need = F(roles["BLIND_REVIEWER"]["hours"]).limit_denominator() * I["learners"]
        have = F(I["independent_reviewer_hours"]).limit_denominator()
        cover[code] = {"name": I["name"], "learners": I["learners"], "blind_hours_needed": r3(need), "independent_hours": r3(have),
                       "coverage": r3(have / need), "cycles_to_certify_all": math.ceil(need / have),
                       "learners_per_cycle": int(have / F(3, 4)) if have < need else I["learners"], "format": I["format"],
                       "trainer_hours": I["trainer_hours"]}
    tally = {}
    for scale in ("small", "large"):
        tally[scale] = {c: sum(1 for x in ledger if x[scale] == c) for c in ("REUSE", "CONFIGURE", "REDESIGN")}
    cp = load("calibration_pair")
    cats = sorted(set(cp["key"]) | set(cp["P1"]) | set(cp["R-FIN"]))
    n = len(cp["items"])
    po = F(sum(a == b for a, b in zip(cp["P1"], cp["R-FIN"])), n)
    pe = sum(F(cp["P1"].count(c), n) * F(cp["R-FIN"].count(c), n) for c in cats)
    pair = {"items": n, "accuracy": {r: f"{sum(a == k for a, k in zip(cp[r], cp['key']))}/{n}" for r in ("P1", "R-FIN")},
            "observed_agreement": r3(po), "chance_agreement": r3(pe), "cohen_kappa": r3((po - pe) / (1 - pe)),
            "errors": {r: [i for i, a, k in zip(cp["items"], cp[r], cp["key"]) if a != k] for r in ("P1", "R-FIN")},
            "gate_errors": {r: [i for i, a, k, g in zip(cp["items"], cp[r], cp["key"], cp["gate"]) if a != k and g] for r in ("P1", "R-FIN")},
            "both_wrong": [i for i, a, b, k in zip(cp["items"], cp["P1"], cp["R-FIN"], cp["key"]) if a != k and b != k]}
    report = {"calibration_pair": pair, "multi_desk_hours": {k: r3(v) for k, v in m_hours.items()}, "multi_desk_total_hours": r3(sum(m_hours.values())),
              "small_team_hours": {k: r3(v) for k, v in s_hours.items()}, "small_team_total_hours": r3(sum(s_hours.values())),
              "designs": design_checks, "certification": cert, "multilingual": multilingual, "coverage": cover,
              "ledger_tally": tally, "unchanged_everywhere": [x["item"] for x in ledger if x["small"] == x["large"] == "REUSE"]}
    (HERE / "lab_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
