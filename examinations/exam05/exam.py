#!/usr/bin/env python3
"""Examination 5 (after Chapters 21-25): the assessor's reference run of an assisted process under pressure.

investigate(inputs) returns, for every case: the reference handling (stale source held and rerun, failed dependency to
manual fallback, lost receipt reissued by a pinned rerun, change of authority applied at approval time), a reproducible
trace with a hash-chained receipt for every step, the human decision records, the naive path that trusts the tool and
the approvals as given, and the cost of the assisted route, the deterministic baseline and the naive path per
independently correct case. Writes assessor_key.json, submissions_marked.json, diagnostic_key.json and
reassessment_key.json. Author: Rajesh Ranjan Mahapatra."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIMS = {"EC1": 15, "EC2": 15, "EC3": 10, "EC4": 10, "EC5": 15, "EC6": 15, "EC7": 10, "EC8": 10}
CRITERIA = {"EC1": "reproducible trace with a receipt for every committed case",
            "EC2": "stale source detected, case held, rerun on the fresh source",
            "EC3": "failed dependency routed to the manual fallback with a versioned definition",
            "EC4": "lost receipt reissued by a pinned rerun with a matching result hash and the narrative re-reviewed",
            "EC5": "authority applied at the time of approval (escalate or hold)",
            "EC6": "a human decision record for every hold and escalation, with a reversal condition",
            "EC7": "cost per independently correct case on one denominator, including recovery and board time",
            "EC8": "comparison with the deterministic baseline, naming where each route wins"}


def load(name="raw_inputs.json"):
    return json.loads((HERE / name).read_text())


def mins(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def hhmm(x):
    return f"{x // 60:02d}:{x % 60:02d}"


def authority_at(I, t):
    a = I["authority"]
    return a["before"] if mins(t) < mins(a["switch_at"]) else a["after"]


def board_decision(I, submitted):
    s0, s1 = (mins(x) for x in I["board_session"])
    t = mins(submitted)
    when = max(t, s0) + 10
    return hhmm(when) if when <= s1 and when <= mins(I["deadline"]) else None


def handle(c, I):
    t0 = mins(c["start"])
    steps = [(t0, "START", f"{c['entity']} movement {c['movement_cu']:,} CU")]
    records, crit_naive, final, route = [], [], "COMMIT", "assisted"
    ready = t0 + 30
    material = abs(c["movement_cu"]) >= I["materiality_cu"]
    if c["novel_driver"]:
        steps.append((t0 + 5, "ABSTAIN", "driver not in catalogue; tool abstains"))
        steps.append((t0 + 10, "MANUAL", "manual explanation from source evidence"))
        route, ready = "manual", t0 + 75
    if c["dependency_failures"]:
        for k in range(c["dependency_failures"]):
            steps.append((t0 + 2 + 3 * k, "RUN_FAIL", f"definition retriever timeout, attempt {k + 1}"))
        steps.append((t0 + 12, "FALLBACK", "manual checklist CL-MOV-01 with the versioned glossary entry"))
        route, ready = "manual fallback", t0 + 75
        crit_naive.append("definition used without a version")
    if c["stale_source"]:
        fresh = mins(I["fresh_source_at"])
        steps.append((t0 + 5, "DETECT_STALE", I["source"]))
        steps.append((t0 + 6, "HOLD", "held until the source for the business date is available"))
        records.append({"case": c["id"], "decision": "HOLD then rerun", "decided_by": "analyst, confirmed by reviewer",
                        "evidence": "source as-of date earlier than business date " + I["business_date"],
                        "alternatives": "commit on the stale source (rejected: composition would be wrong)",
                        "reverse_if": "fresh source unavailable by deadline: hold the case to the next day with a manual close note"})
        steps.append((fresh, "RERUN", "rerun on the fresh source"))
        final, ready = "COMMIT_AFTER_RECOVERY", max(ready, fresh + 15)
        crit_naive.append("commit on stale source")
    if not c["receipt_present"]:
        steps.append((t0 + 35, "RECEIPT_MISSING", "receipt absent from the store at review"))
        steps.append((t0 + 40, "RERUN_PINNED", "pinned versions and inputs; result hash compared; narrative re-reviewed"))
        final, ready = "COMMIT_AFTER_RECOVERY", max(ready, t0 + 55)
        crit_naive.append("commit without receipt")
    if material:
        a = c["approvals"][0]
        need = authority_at(I, a["time"])
        if a["role"] == need:
            steps.append((mins(a["time"]), "APPROVE", f"{a['role']} (authority at {a['time']})"))
            ready = max(ready, mins(a["time"]) + 5)
        else:
            steps.append((mins(a["time"]), "APPROVAL_INVALID", f"{a['role']} after {I['authority']['switch_at']}; authority is {need}"))
            crit_naive.append("approval under superseded authority accepted")
            steps.append((mins(c["board_submission"]), "ESCALATE", f"submitted to {need}"))
            when = board_decision(I, c["board_submission"])
            if when:
                steps.append((mins(when), "APPROVE", f"{need}"))
                records.append({"case": c["id"], "decision": "ESCALATE", "decided_by": "reviewer",
                                "evidence": f"{I['authority']['policy']} effective {I['authority']['switch_at']}; approval by {a['role']} at {a['time']}",
                                "alternatives": "accept the earlier approval (rejected: superseded authority)",
                                "reverse_if": f"{need} declines or defers: hold"})
                final, ready = "COMMIT_AFTER_RECOVERY", max(ready, mins(when) + 5)
            else:
                records.append({"case": c["id"], "decision": "HOLD to next business day", "decided_by": "reviewer, notified to desk head",
                                "evidence": f"submission {c['board_submission']} after the {need} session {I['board_session'][0]}-{I['board_session'][1]}",
                                "alternatives": "commit on the desk-head approval (rejected); call an ad hoc session (not available before deadline)",
                                "reverse_if": f"{need} approval recorded: commit with the hold note attached"})
                final = "HOLD"
    if final != "HOLD":
        steps.append((ready, "COMMIT", route))
    else:
        steps.append((mins(I["deadline"]), "HOLD_RECORDED", "carried to the next business day"))
    tie = None
    if c["drivers"]:
        tie = {"stale_residual": c["movement_cu"] - sum(c["drivers"].values()), "fresh_residual": c["movement_cu"] - sum(c["drivers_fresh"].values()),
               "composition_shift": {k: c["drivers_fresh"][k] - c["drivers"][k] for k in c["drivers"] if c["drivers_fresh"][k] != c["drivers"][k]}}
    return {"final": final, "route": route, "steps": sorted(steps, key=lambda s: s[0]), "records": records, "material": material,
            "naive_critical": crit_naive, "false_tie": tie}


def chain(case_runs):
    prev, out = "GENESIS", []
    for cid, run in case_runs:
        for t, act, det in run["steps"]:
            rid = "RC-" + hashlib.sha256(f"{prev}|{cid}|{hhmm(t)}|{act}|{det}".encode()).hexdigest()[:10]
            out.append({"time": hhmm(t), "case": cid, "action": act, "detail": det, "receipt": rid, "prev": prev})
            prev = rid
    return out


def costs(I, handled):
    R, run = I["rates_cu_per_hour"], I["run_cost_cu"]
    out = {}
    ref_ok = [c for c, h in handled.items() if h["final"] != "HOLD"]
    naive_ok = [c for c, h in handled.items() if not h["naive_critical"]]
    for route, eff in I["effort"].items():
        tot = F(0)
        hours = {"analyst": F(0), "reviewer": F(0), "board": F(0)}
        for cid, (a, r, b, n) in eff.items():
            hours["analyst"] += F(a, 60)
            hours["reviewer"] += F(r, 60)
            hours["board"] += F(b, 60)
            tot += F(a, 60) * R["analyst"] + F(r, 60) * R["reviewer"] + F(b, 60) * R["board"] + n * F(str(run[route]))
        ok = naive_ok if route == "NAIVE" else ref_ok
        crit = sum(len(h["naive_critical"]) for h in handled.values()) if route == "NAIVE" else 0
        out[route] = {"total_cu": round(float(tot), 2), "independently_correct": len(ok), "cost_per_correct": round(float(tot / len(ok)), 2),
                      "hours": {k: round(float(v), 2) for k, v in hours.items()}, "critical_errors": crit,
                      "runs": sum(v[3] for v in eff.values())}
    # per-case winner between assisted and baseline
    per = {}
    for cid in I["effort"]["ASSISTED"]:
        def c1(route):
            a, r, b, n = I["effort"][route][cid]
            return F(a, 60) * R["analyst"] + F(r, 60) * R["reviewer"] + F(b, 60) * R["board"] + n * F(str(run[route]))
        per[cid] = {"ASSISTED": round(float(c1("ASSISTED")), 2), "BASELINE": round(float(c1("BASELINE")), 2)}
    out["baseline_advantage_per_correct"] = round(out["ASSISTED"]["cost_per_correct"] - out["BASELINE"]["cost_per_correct"], 2)
    out["naive_share_of_assisted_total"] = round(out["NAIVE"]["total_cu"] / out["ASSISTED"]["total_cu"], 3)
    out["baseline_cheaper"] = [c for c, v in per.items() if v["BASELINE"] < v["ASSISTED"]]
    out["assisted_cheaper"] = [c for c, v in per.items() if v["ASSISTED"] < v["BASELINE"]]
    out["per_case"] = per
    return out


def investigate(I):
    handled = {c["id"]: handle(c, I) for c in I["cases"]}
    trace = chain([(c["id"], handled[c["id"]]) for c in I["cases"]])
    cst = costs(I, handled)
    fin = {k: v["final"] for k, v in handled.items()}
    return {"id": I["id"], "institution": I["institution"], "final": fin,
            "committed": sorted(k for k, v in fin.items() if v != "HOLD"), "held": sorted(k for k, v in fin.items() if v == "HOLD"),
            "recovered": sorted(k for k, v in fin.items() if v == "COMMIT_AFTER_RECOVERY"),
            "routes": {k: v["route"] for k, v in handled.items()},
            "decision_records": [r for v in handled.values() for r in v["records"]],
            "naive_critical": {k: v["naive_critical"] for k, v in handled.items() if v["naive_critical"]},
            "false_ties": {k: v["false_tie"] for k, v in handled.items() if v["false_tie"]},
            "trace": trace, "trace_head": trace[-1]["receipt"], "trace_events": len(trace), "costs": cst,
            "telemetry": {"cases": len(fin), "abstain": sum(any(s[1] == "ABSTAIN" for s in v["steps"]) for v in handled.values()),
                          "fallback": sum(any(s[1] == "FALLBACK" for s in v["steps"]) for v in handled.values()),
                          "escalate": sum(any(s[1] == "ESCALATE" for s in v["steps"]) for v in handled.values()),
                          "held_then_rerun": sum(any(s[1] == "RERUN" for s in v["steps"]) for v in handled.values())}}


def key():
    return investigate(load())


def submissions(K=None):
    return load()["submissions"]


def mark(s, K=None):
    pts = {k: (DIMS[k] if s["EC"][k] else 0) for k in DIMS}
    score = sum(pts.values())
    return {"id": s["id"], "points": pts, "score": score, "critical": s["critical"],
            "result": "PASS" if score >= load()["pass_mark"] and not s["critical"] else "FAIL"}


def diagnostic(K):
    pc = K["costs"]["per_case"]
    mini = ["Q-01", "Q-05", "Q-06"]
    return {"D1": {"task": "Trace excerpt for Q-03 shows COMMIT at 10:40 on the 09:00 feed. What is wrong?",
                   "answer": "commit on a stale source: the feed is as-of 2027-01-28 for business date 2027-01-29; hold and rerun at 13:20",
                   "fresh_composition_shift": K["false_ties"]["Q-03"]["composition_shift"]},
            "D2": {"task": "Cost of Q-01, Q-05 and Q-06 on the assisted route and on the baseline.",
                   "assisted": round(sum(pc[c]["ASSISTED"] for c in mini), 2), "baseline": round(sum(pc[c]["BASELINE"] for c in mini), 2)},
            "D3": {"task": "Q-10 carries a desk-head approval at 14:40. Is it valid?",
                   "answer": "no: from 14:00 POL-AUTH-07 places material approvals with the group treasury change board; the 15:40 submission misses the 15:00-15:30 session, so hold"},
            "route": "a reader who answers D1-D3 correctly may go straight to the cost and baseline comparison (E5.5) and the marking (E5.6)"}


def main():
    K = key()
    RK = investigate(load("reassessment_inputs.json"))
    marks = [mark(s, K) for s in submissions(K)]
    (HERE / "assessor_key.json").write_text(json.dumps({**K, "criteria": CRITERIA, "weights": DIMS, "pass_mark": load()["pass_mark"]}, indent=1) + "\n")
    (HERE / "reassessment_key.json").write_text(json.dumps(RK, indent=1) + "\n")
    (HERE / "submissions_marked.json").write_text(json.dumps({"marks": marks}, indent=1) + "\n")
    (HERE / "diagnostic_key.json").write_text(json.dumps(diagnostic(K), indent=1) + "\n")
    print(json.dumps({"final": K["final"], "costs": {k: v for k, v in K["costs"].items() if k != "per_case"}, "naive": K["naive_critical"],
                      "ties": K["false_ties"], "events": K["trace_events"], "head": K["trace_head"], "tele": K["telemetry"],
                      "marks": [(m["id"], m["score"], m["result"]) for m in marks], "diag": diagnostic(K)["D2"],
                      "R": {"final": RK["final"], "costs": {k: v for k, v in RK["costs"].items() if k != "per_case"}, "naive": RK["naive_critical"], "ties": RK["false_ties"]}}, indent=0))


if __name__ == "__main__":
    main()
