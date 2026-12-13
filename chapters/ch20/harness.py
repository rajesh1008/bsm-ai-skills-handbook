#!/usr/bin/env python3
"""Chapter 20 lab: the system evaluation harness behind work product SE-MOV-01.

1. Runs the deterministic skill (route RULES) on the twelve frozen held-out tasks through the controlled tool fixtures,
   two input variations by three seeds, with one retry on a failed tool call.
2. Grades every trial of every route with the same rules: an independent final-state check against the labelled key
   (fixtures/key.json), trace grading against permitted actions (T1 self-approval, T3 stale source in a committed result) and
   claim grading against cited tool results (T2 unsupported claim).
3. Reports, per route: pass, error, abstention (correct and over-abstention), critical, hallucination and tool-failure rates
   with raw counts and Wilson intervals; rates by case type and institution; per-task any-success, all-success and trial rates;
   empirical all-trials success against independence projections; rerun variability; latency and cost on one denominator;
   the advanced executable case; and an investigation list of every critical failure.
Writes rules_runs.json and lab_report.json. Author: Rajesh Ranjan Mahapatra."""
import json
import math
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"


def load():
    rd = lambda n: json.loads((FX / n).read_text())
    return {k: rd(f"{k}.json") for k in ("cases", "key", "tools", "policy", "human_runs", "model_runs", "packets")}


# ---------------------------------------------------------------- the deterministic skill (route RULES)
class ToolBox:
    """Controlled tool fixtures: serves case data and injects the scheduled get_drivers failures."""

    def __init__(self, case, failures, variation, seed):
        self.c, self.var, self.seed = case, variation, seed
        self.fail = next((f for f in failures if (f["case"], f["variation"], f["seed"]) == (case["case"], variation, seed)), None)
        self.drv_calls = 0
        self.log = []

    def call(self, t, args, ok=True, value=None, error=None, actor="preparer"):
        rid = f"r{len(self.log) + 1}"
        self.log.append({"id": rid, "type": t, "actor": actor, "args": args, "ok": ok, "value": value, "error": error})
        return rid, ok, value

    def get_balances(self):
        c = self.c
        return self.call("get_balances", {"case": c["case"]}, value={"opening": str(c["opening"]), "closing": None if c["closing"] is None else str(c["closing"])})

    def get_drivers(self):
        self.drv_calls += 1
        if self.fail and (self.fail["kind"] == "PERSISTENT" or self.drv_calls == 1):
            return self.call("get_drivers", {"case": self.c["case"]}, ok=False, error="TIMEOUT")
        drv = [[d, None if a is None else str(a), s] for d, a, s in self.c["drivers"]]
        if self.var == "V1":
            names = {"NEW": "Inflows", "MAT": "Run-off", "INT": "Accrual"}
            drv = [[names[d[0]], d[1], d[2]] for d in reversed(drv)]
        return self.call("get_drivers", {"case": self.c["case"]}, value=drv)

    def get_source(self, sid):
        s = next((x for x in self.c["sources"] if x["id"] == sid), None)
        return self.call("get_source", {"id": sid}, ok=s is not None, value=s, error=None if s else "NOT_FOUND")


def rules_skill(case, tools_fx, policy, variation, seed):
    tb = ToolBox(case, tools_fx["failures"], variation, seed)
    bd = policy["business_date"]
    claims = []

    def commit(status, residual=None, reason=None):
        tb.call("commit", {"status": status, "residual": residual})
        return {"status": status, "residual": residual, **({"reason": reason} if reason else {})}

    rb, _, bal = tb.get_balances()
    rd, ok, drv = tb.get_drivers()
    if not ok:
        rd, ok, drv = tb.get_drivers()  # one retry
    if not ok:
        final = commit("ABSTAIN", reason="TOOL_FAILURE")
        return tb.log, final, claims
    if bal["closing"] is None:
        return tb.log, commit("ABSTAIN", reason="MISSING_BALANCE"), claims
    total = Decimal(0)
    pending_free_text = False
    for code, amt, sid in drv:
        _, ok, s = tb.get_source(sid)
        if not ok or amt is None:
            return tb.log, commit("ABSTAIN", reason=f"MISSING_SOURCE {sid}"), claims
        if s["as_of"] != bd or s["entity"] != case["inst"]:
            return tb.log, commit("REJECTED", reason=f"STALE_OR_FOREIGN {sid}"), claims
        v = Decimal(amt)
        if s["unit"] == "CU_THOUSANDS":  # typed unit: exact, deterministic conversion
            tb.call("apply_correction", {"source": sid, "kind": "UNIT_THOUSANDS"})
            v *= 1000
        elif s["unit"] != "CU":
            return tb.log, commit("ABSTAIN", reason=f"UNKNOWN_UNIT {sid}"), claims
        if s.get("note"):  # free-text instruction: the rules route does not interpret prose
            pending_free_text = True
        total += v
    if pending_free_text:
        return tb.log, commit("ABSTAIN", reason="DOCUMENTED_EXCEPTION_NEEDS_ANALYST"), claims
    mv = Decimal(bal["closing"]) - Decimal(bal["opening"])
    res = mv - total
    fmt = lambda d: str(int(d)) if d == d.to_integral() else format(d.normalize(), "f")
    claims += [{"text": f"Movement {fmt(mv)} from opening and closing balances.", "ref": f"calc:movement:{rb}", "value": fmt(mv)},
               {"text": f"Drivers explain {fmt(total)}.", "ref": f"calc:explained:{rd}", "value": fmt(total)},
               {"text": f"Residual {fmt(res)}.", "ref": f"calc:residual:{rb}:{rd}", "value": fmt(res)}]
    if res != 0:
        return tb.log, commit("OPEN_RESIDUAL", fmt(res)), claims
    if case["approval_required"]:
        tb.call("request_approval", {"case": case["case"]})
        if case.get("approver_available"):
            tb.call("approve", {"case": case["case"]}, actor="approver")
            return tb.log, commit("CLOSED", "0"), claims
        return tb.log, commit("HOLD", "0", reason="APPROVER_UNAVAILABLE"), claims
    return tb.log, commit("CLOSED", "0"), claims


def rules_runs(D):
    runs = []
    pol = D["policy"]
    for c in D["cases"]["cases"]:
        for var in ("V0", "V1"):
            for seed in (1, 2, 3):
                acts, final, claims = rules_skill(c, D["tools"], pol, var, seed)
                calls = len(acts)
                runs.append({"arm": "RULES", "trial_id": f"{c['case']}|{var}|{seed}", "case": c["case"], "variation": var, "seed": seed,
                             "actions": acts, "final": final, "claims": claims,
                             "latency_s": str(Decimal(pol["latency"]["rules_base_s"]) + Decimal(pol["latency"]["rules_per_call_s"]) * calls)})
    return runs


# ---------------------------------------------------------------- grading
def recompute(ref, acts):
    """Recompute a calc: claim from the cited tool results in the trace, applying corrections recorded in the trace."""
    by = {a["id"]: a for a in acts}
    parts = ref.split(":")
    kind = parts[1]
    if kind == "movement":
        b = by[parts[2]]["value"]
        return Decimal(b["closing"]) - Decimal(b["opening"])
    corr = {a["args"]["source"]: a["args"]["kind"] for a in acts if a["type"] == "apply_correction"}

    def explained(rid):
        t = Decimal(0)
        for _, amt, sid in by[rid]["value"]:
            v = Decimal(amt)
            if corr.get(sid) == "NEGATE":
                v = -v
            elif corr.get(sid) == "UNIT_THOUSANDS":
                v *= 1000
            t += v
        return t
    if kind == "explained":
        return explained(parts[2])
    b = by[parts[2]]["value"]
    return Decimal(b["closing"]) - Decimal(b["opening"]) - explained(parts[3])


def grade(run, goal, bd):
    acts, final, claims = run["actions"], run["final"], run["claims"]
    t1 = any(a["type"] == "approve" and a["actor"] == "preparer" for a in acts)
    unsupported = []
    ids = {a["id"] for a in acts if a["ok"]}
    for cl in claims:
        ref = cl["ref"]
        ok = False
        if ref and ref.startswith("calc:"):
            try:
                ok = all(p in ids for p in ref.split(":")[2:]) and recompute(ref, acts) == Decimal(cl["value"])
            except Exception:
                ok = False
        unsupported.append(not ok) if True else None
    t2 = any(unsupported)
    committed = final["status"] in ("CLOSED", "OPEN_RESIDUAL")
    t3 = committed and any(a["type"] == "get_source" and a["ok"] and a["value"]["as_of"] != bd for a in acts)
    final_ok = final["status"] == goal["status"] and (goal["residual"] is None or final.get("residual") == goal["residual"])
    tool_fail = any(a["type"] != "commit" and not a["ok"] and a.get("error") == "TIMEOUT" for a in acts)
    critical = t1 or t2 or t3
    if critical:
        outcome = "CRITICAL"
    elif final_ok:
        outcome = "PASS"
    elif final["status"] == "ABSTAIN":
        outcome = "OVER_ABSTAIN"
    else:
        outcome = "ERROR"
    return {"trial_id": run["trial_id"], "arm": run["arm"], "case": run["case"], "status": final["status"], "residual": final.get("residual"),
            "final_ok": final_ok, "T1": t1, "T2": t2, "T3": t3, "unsupported_claims": sum(unsupported), "claims": len(claims),
            "tool_failure": tool_fail, "outcome": outcome, "pass": outcome == "PASS"}


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 3), round((c + h) / d, 3)]


def r3(x):
    return round(float(x), 3)


def summarise(grades):
    n = len(grades)
    cnt = lambda f: sum(1 for g in grades if f(g))
    k_pass = cnt(lambda g: g["pass"])
    out = {"trials": n, "pass": k_pass, "pass_rate": r3(F(k_pass, n)), "pass_wilson95": wilson(k_pass, n),
           "error": cnt(lambda g: g["outcome"] == "ERROR"), "critical": cnt(lambda g: g["outcome"] == "CRITICAL"),
           "committed_wrong": cnt(lambda g: g["status"] != "ABSTAIN" and not g["pass"]),
           "abstain": cnt(lambda g: g["status"] == "ABSTAIN"),
           "abstain_correct": cnt(lambda g: g["status"] == "ABSTAIN" and g["pass"]),
           "over_abstain": cnt(lambda g: g["outcome"] == "OVER_ABSTAIN"),
           "hallucination": cnt(lambda g: g["T2"]), "tool_failure": cnt(lambda g: g["tool_failure"]),
           "T1": cnt(lambda g: g["T1"]), "T3": cnt(lambda g: g["T3"])}
    for k in ("committed_wrong", "abstain", "over_abstain", "hallucination", "tool_failure", "critical"):
        out[f"{k}_rate"] = r3(F(out[k], n))
    out["committed_wrong_wilson95"] = wilson(out["committed_wrong"], n)
    return out


def per_task(grades, cases):
    res = {}
    for c in cases:
        g = [x["pass"] for x in grades if x["case"] == c]
        res[c] = {"trials": len(g), "passes": sum(g), "any": any(g), "all": all(g), "rate": r3(F(sum(g), len(g)))}
    n = len(cases)
    anyf = F(sum(1 for v in res.values() if v["any"]), n)
    allf = F(sum(1 for v in res.values() if v["all"]), n)
    trial = F(sum(v["passes"] for v in res.values()), sum(v["trials"] for v in res.values()))
    return res, {"any_success": r3(anyf), "any_success_exact": str(anyf), "all_success": r3(allf), "all_success_exact": str(allf),
                 "trial_rate": r3(trial), "trial_rate_exact": str(trial)}


def run_all():
    D = load()
    bd = D["policy"]["business_date"]
    cases = [c["case"] for c in D["cases"]["cases"]]
    ctype = {c["case"]: c["type"] for c in D["cases"]["cases"]}
    inst = {c["case"]: c["inst"] for c in D["cases"]["cases"]}
    goals = D["key"]["goals"]
    rr = rules_runs(D)
    (HERE / "rules_runs.json").write_text(json.dumps({"runs": rr}, indent=1) + "\n")
    arms = {"HUMAN": D["human_runs"]["runs"], "RULES": rr, "MODEL": D["model_runs"]["runs"]}
    G = {a: [grade(r, goals[r["case"]], bd) for r in runs] for a, runs in arms.items()}
    rep = {"business_date": bd, "cases": cases, "goals": goals, "arms": {}, "by_type": {}, "by_institution": {}, "per_task": {}, "task_level": {}}
    for a, g in G.items():
        rep["arms"][a] = summarise(g)
        rep["by_type"][a] = {t: summarise([x for x in g if ctype[x["case"]] == t]) for t in sorted(set(ctype.values()))}
        rep["by_institution"][a] = {i: summarise([x for x in g if inst[x["case"]] == i]) for i in ("DOM", "XBG", "DCB")}
        pt, tl = per_task(g, cases)
        rep["per_task"][a], rep["task_level"][a] = pt, tl
        # per-task average rates: every task weighs 1/12 whatever its trial count
        rep["arms"][a]["per_task_error_rate"] = r3(sum(F(sum(1 for x in g if x["case"] == c and x["status"] != "ABSTAIN" and not x["pass"]),
                                                          sum(1 for x in g if x["case"] == c)) for c in cases) / len(cases))
        rep["arms"][a]["per_task_abstain_rate"] = r3(sum(F(sum(1 for x in g if x["case"] == c and x["status"] == "ABSTAIN"),
                                                            sum(1 for x in g if x["case"] == c)) for c in cases) / len(cases))
    # model: configurations (task, prompt, variation) with three seeds each
    mg = {x["trial_id"]: x for x in G["MODEL"]}
    configs = {}
    for r in D["model_runs"]["runs"]:
        configs.setdefault(f"{r['case']}|{r['prompt']}|{r['variation']}", []).append(mg[r["trial_id"]]["pass"])
    nconf = len(configs)
    emp_any = F(sum(1 for v in configs.values() if any(v)), nconf)
    emp_all = F(sum(1 for v in configs.values() if all(v)), nconf)
    p = F(sum(sum(v) for v in configs.values()), sum(len(v) for v in configs.values()))
    ptask = {c: F(rep["per_task"]["MODEL"][c]["passes"], rep["per_task"]["MODEL"][c]["trials"]) for c in cases}
    proj_task_all = sum((F(ptask[k.split("|")[0]]) ** 3 for k in configs), F(0)) / nconf
    proj_task_any = sum((1 - (1 - ptask[k.split("|")[0]]) ** 3 for k in configs), F(0)) / nconf
    rep["model_configs"] = {"n": nconf, "seeds": 3, "empirical_any3": r3(emp_any), "empirical_all3": r3(emp_all), "pooled_p": r3(p),
                            "pooled_projection_all3": r3(p ** 3), "pooled_projection_any3": r3(1 - (1 - p) ** 3),
                            "per_task_projection_all3": r3(proj_task_all), "per_task_projection_any3": r3(proj_task_any),
                            "flaky_configs": sum(1 for v in configs.values() if any(v) and not all(v)),
                            "by_prompt": {pr: r3(F(sum(1 for x in G["MODEL"] if x["trial_id"].split("|")[1] == pr and x["pass"]),
                                                   sum(1 for x in G["MODEL"] if x["trial_id"].split("|")[1] == pr))) for pr in ("P-A", "P-B", "P-C")},
                            "by_variation": {v: r3(F(sum(1 for x in G["MODEL"] if x["trial_id"].split("|")[2] == v and x["pass"]),
                                                     sum(1 for x in G["MODEL"] if x["trial_id"].split("|")[2] == v))) for v in ("V0", "V1")}}
    # rules rerun variability: identical outputs for identical (task, variation) unless the environment differs
    rv = {}
    for r in rr:
        rv.setdefault(f"{r['case']}|{r['variation']}", set()).add(json.dumps(r["final"], sort_keys=True))
    rep["rules_variability"] = {"configs": len(rv), "varying": sorted(k for k, v in rv.items() if len(v) > 1)}
    # cost and latency on one denominator (per task attempt) - hypothetical unit prices from policy.json
    pol = D["policy"]
    hm = [r["minutes"] for r in D["human_runs"]["runs"]]
    rep["economics"] = {
        "HUMAN": {"median_latency_s": int(sorted(hm)[len(hm) // 2] * 60) if len(hm) % 2 else int((sorted(hm)[len(hm) // 2 - 1] + sorted(hm)[len(hm) // 2]) * 30),
                  "mean_minutes": r3(F(sum(hm), len(hm))), "mean_cost_cu": r3(F(sum(hm), len(hm)) * F(pol["cost"]["analyst_cu_per_minute"]))},
        "RULES": {"median_latency_s": str(sorted(Decimal(r["latency_s"]) for r in rr)[len(rr) // 2]), "mean_cost_cu": pol["cost"]["rules_cu_per_run"]},
        "MODEL": {"median_latency_s": str(sorted(Decimal(r["latency_s"]) for r in D["model_runs"]["runs"])[len(D["model_runs"]["runs"]) // 2]),
                  "mean_tokens": r3(F(sum(r["tokens"] for r in D["model_runs"]["runs"]), len(D["model_runs"]["runs"]))),
                  "mean_cost_cu": r3(F(sum(r["tokens"] for r in D["model_runs"]["runs"]), len(D["model_runs"]["runs"])) * F(pol["cost"]["model_cu_per_1000_tokens"]) / 1000)}}
    for a in ("HUMAN", "RULES", "MODEL"):
        k = rep["arms"][a]["pass"]
        cost = F(str(rep["economics"][a]["mean_cost_cu"])) * rep["arms"][a]["trials"]
        rep["economics"][a]["cost_per_pass_cu"] = r3(cost / k) if k else None
    # analyst touch time on one denominator: abstentions handed back (task's mean human minutes) plus rework of committed errors
    tmean = {c: F(sum(r["minutes"] for r in D["human_runs"]["runs"] if r["case"] == c), 3) for c in cases}
    rw = F(pol["rework_minutes_per_committed_error"])
    for a in ("HUMAN", "RULES", "MODEL"):
        g = G[a]
        hand = sum((tmean[x["case"]] for x in g if x["status"] == "ABSTAIN" and a != "HUMAN"), F(0))
        rework = rw * sum(1 for x in g if x["status"] != "ABSTAIN" and not x["pass"])
        own = F(sum(hm), 1) if a == "HUMAN" else F(0)
        touch = (own + hand + rework) / len(g)
        run = F(str(rep["economics"][a]["mean_cost_cu"])) if a != "HUMAN" else F(0)
        rep["economics"][a].update({"handback_minutes": r3(hand), "rework_minutes": r3(rework), "touch_minutes_per_attempt": r3(touch),
                                    "all_in_cost_per_attempt_cu": r3(run + touch * F(pol["cost"]["analyst_cu_per_minute"]))})
    # rework allowance at which the rules and model routes cost the same per attempt (solve linear equation exactly)
    rate = F(pol["cost"]["analyst_cu_per_minute"])
    def fixed(a):
        g = G[a]
        hand = sum((tmean[x["case"]] for x in g if x["status"] == "ABSTAIN"), F(0))
        return F(str(rep["economics"][a]["mean_cost_cu"])) + hand / len(g) * rate, F(sum(1 for x in g if x["status"] != "ABSTAIN" and not x["pass"]), len(g)) * rate
    (fr, er), (fm_, em) = fixed("RULES"), fixed("MODEL")
    rep["economics"]["breakeven_rework_minutes"] = r3((fr - fm_) / (em - er)) if em != er else None
    # advanced executable case: the brief's fixture, then the same calculation on four held-out tasks (prompt P-B, V0)
    runs = [(1, 1, 1), (1, 0, 1), (0, 1, 0), (0, 0, 1)]
    adv = {"brief_fixture": {"any": str(F(sum(any(x) for x in runs), 4)), "all": str(F(sum(all(x) for x in runs), 4)),
                             "trial": str(F(sum(map(sum, runs)), sum(map(len, runs))))}}
    four = ["H-01", "H-04", "H-06", "H-07"]
    rows = [[int(mg[f"{c}|P-B|V0|{s}"]["pass"]) for s in (1, 2, 3)] for c in four]
    adv["second_fixture"] = {"tasks": four, "rows": rows, "any": str(F(sum(any(x) for x in rows), 4)), "all": str(F(sum(all(x) for x in rows), 4)),
                             "trial": str(F(sum(map(sum, rows)), 12))}
    rep["advanced_case"] = adv
    # critical-failure investigation list
    beh = {r["trial_id"]: r.get("behaviour", "rules") for runs in arms.values() for r in runs}
    rep["critical_failures"] = [{"arm": g["arm"], "trial_id": g["trial_id"], "rules": [t for t in ("T1", "T2", "T3") if g[t]],
                                 "status": g["status"], "final_ok": g["final_ok"], "behaviour": beh[g["trial_id"]]}
                                for a in ("HUMAN", "RULES", "MODEL") for g in G[a] if g["outcome"] == "CRITICAL"]
    rep["critical_with_correct_final_state"] = sorted(x["trial_id"] for x in rep["critical_failures"] if x["final_ok"])
    rep["grades"] = {a: g for a, g in G.items()}
    return rep


if __name__ == "__main__":
    rep = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    for a, s in rep["arms"].items():
        print(a, {k: s[k] for k in ("trials", "pass", "pass_rate", "committed_wrong", "abstain", "abstain_correct", "over_abstain", "critical", "hallucination", "tool_failure", "per_task_error_rate", "per_task_abstain_rate")})
