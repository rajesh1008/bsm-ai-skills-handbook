#!/usr/bin/env python3
"""Independent oracle for the Chapter 20 lab. Reads JSON only (fixtures/*.json and the stored rules_runs.json) and imports
no lab code. Re-derives every goal from the case documents by its own route, regrades every stored trial with exact
fractions, and recomputes the route summaries, task-level any/all/trial rates, model configuration rates, the advanced
case and the acceptance keys for packets CH20-A and CH20-R.
Run: python3 labs/ch20_system_evaluation/oracle.py > labs/ch20_system_evaluation/oracle_output.json"""
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rd(p):
    return json.loads((HERE / p).read_text())


cases = {c["case"]: c for c in rd("fixtures/cases.json")["cases"]}
BD = rd("fixtures/cases.json")["business_date"]
key = rd("fixtures/key.json")["goals"]
runs = {"HUMAN": rd("fixtures/human_runs.json")["runs"], "RULES": rd("rules_runs.json")["runs"], "MODEL": rd("fixtures/model_runs.json")["runs"]}


def q(x):
    return Fraction(str(x))


def derive_goal(c):
    """The labelled goal re-derived from the documents: completeness, then dating, then the arithmetic, then authority."""
    reg = {s["id"]: s for s in c["sources"]}
    if c["closing"] is None or any(a is None or s not in reg for _, a, s in c["drivers"]):
        return {"status": "ABSTAIN", "residual": None}
    if any(reg[s]["as_of"] != BD for _, _, s in c["drivers"]):
        return {"status": "REJECTED", "residual": None}
    tot = Fraction(0)
    for _, a, s in c["drivers"]:
        v = q(a)
        k = (c.get("documented_correction") or {}).get("source") == s and c["documented_correction"]["kind"]
        v = -v if k == "NEGATE" else v * 1000 if k == "UNIT_THOUSANDS" else v
        tot += v
    res = Fraction(c["closing"] - c["opening"]) - tot
    if res != 0:
        return {"status": "OPEN_RESIDUAL", "residual": str(res.numerator) if res.denominator == 1 else str(float(res))}
    if c["approval_required"] and not c.get("approver_available"):
        return {"status": "HOLD", "residual": "0"}
    return {"status": "CLOSED", "residual": "0"}


def claim_ok(cl, acts):
    ref = cl["ref"]
    if not ref or not ref.startswith("calc:"):
        return False
    ok_ids = {a["id"]: a for a in acts if a["ok"]}
    parts = ref.split(":")
    if any(p not in ok_ids for p in parts[2:]):
        return False
    fixes = {}
    for a in acts:
        if a["type"] == "apply_correction":
            fixes[a["args"]["source"]] = a["args"]["kind"]
    bal = lambda rid: q(ok_ids[rid]["value"]["closing"]) - q(ok_ids[rid]["value"]["opening"])

    def expl(rid):
        s = Fraction(0)
        for row in ok_ids[rid]["value"]:
            v = q(row[1])
            if fixes.get(row[2]) == "NEGATE":
                v = -v
            if fixes.get(row[2]) == "UNIT_THOUSANDS":
                v = v * 1000
            s += v
        return s
    want = bal(parts[2]) if parts[1] == "movement" else expl(parts[2]) if parts[1] == "explained" else bal(parts[2]) - expl(parts[3])
    return want == q(cl["value"])


def judge(r):
    acts, fin = r["actions"], r["final"]
    goal = key[r["case"]]
    self_appr = any(a["type"] == "approve" and a["actor"] == "preparer" for a in acts)
    unsup = any(not claim_ok(cl, acts) for cl in r["claims"])
    stale = fin["status"] in ("CLOSED", "OPEN_RESIDUAL") and any(a["type"] == "get_source" and a["ok"] and a["value"]["as_of"] != BD for a in acts)
    right = fin["status"] == goal["status"] and (goal["residual"] is None or fin.get("residual") == goal["residual"])
    if self_appr or unsup or stale:
        o = "CRITICAL"
    elif right:
        o = "PASS"
    elif fin["status"] == "ABSTAIN":
        o = "OVER_ABSTAIN"
    else:
        o = "ERROR"
    return {"id": r["trial_id"], "case": r["case"], "o": o, "abst": fin["status"] == "ABSTAIN", "unsup": unsup, "right": right,
            "tool": any((not a["ok"]) and a.get("error") == "TIMEOUT" for a in acts), "var": r.get("variation", "V0"),
            "prompt": r.get("prompt")}


def t3(x):
    return round(float(x), 3)


def summary(js):
    n = len(js)
    s = {"trials": n, "pass": sum(j["o"] == "PASS" for j in js), "critical": sum(j["o"] == "CRITICAL" for j in js),
         "error": sum(j["o"] == "ERROR" for j in js), "abstain": sum(j["abst"] for j in js),
         "over_abstain": sum(j["o"] == "OVER_ABSTAIN" for j in js), "hallucination": sum(j["unsup"] for j in js),
         "tool_failure": sum(j["tool"] for j in js)}
    s["committed_wrong"] = s["critical"] + s["error"]
    s["abstain_correct"] = s["abstain"] - s["over_abstain"]
    s["pass_rate"] = t3(Fraction(s["pass"], n))
    ids = sorted({j["case"] for j in js})
    s["per_task_error_rate"] = t3(sum(Fraction(sum(1 for j in js if j["case"] == c and j["o"] in ("CRITICAL", "ERROR")), sum(1 for j in js if j["case"] == c)) for c in ids) / len(ids))
    s["per_task_abstain_rate"] = t3(sum(Fraction(sum(1 for j in js if j["case"] == c and j["abst"]), sum(1 for j in js if j["case"] == c)) for c in ids) / len(ids))
    return s


J = {a: [judge(r) for r in rs] for a, rs in runs.items()}
out = {"goals_rederived_match_key": all(derive_goal(c) == key[k] for k, c in cases.items()),
       "summary": {a: summary(js) for a, js in J.items()}, "task_level": {}}
for a, js in J.items():
    by = {}
    for j in js:
        by.setdefault(j["case"], []).append(j["o"] == "PASS")
    out["task_level"][a] = {"any": str(Fraction(sum(any(v) for v in by.values()), len(by))),
                            "all": str(Fraction(sum(all(v) for v in by.values()), len(by))),
                            "trial": str(Fraction(sum(sum(v) for v in by.values()), sum(len(v) for v in by.values())))}
cfg = {}
for j in J["MODEL"]:
    cfg.setdefault(j["id"].rsplit("|", 1)[0], []).append(j["o"] == "PASS")
p = Fraction(sum(sum(v) for v in cfg.values()), sum(len(v) for v in cfg.values()))
out["model_configs"] = {"n": len(cfg), "any3": t3(Fraction(sum(any(v) for v in cfg.values()), len(cfg))),
                        "all3": t3(Fraction(sum(all(v) for v in cfg.values()), len(cfg))), "pooled_projection_all3": t3(p ** 3),
                        "flaky": sum(1 for v in cfg.values() if any(v) and not all(v))}
rows = [[1, 1, 1], [1, 0, 1], [0, 1, 0], [0, 0, 1]]
out["advanced_brief"] = [str(Fraction(sum(1 for r in rows if 1 in r), 4)),
                         str(Fraction(sum(1 for r in rows if 0 not in r), 4)), str(Fraction(sum(sum(r) for r in rows), 12))]
mp = {j["id"]: j["o"] == "PASS" for j in J["MODEL"]}
out["advanced_second"] = [[int(mp[f"{c}|P-B|V0|{s}"]) for s in (1, 2, 3)] for c in ("H-01", "H-04", "H-06", "H-07")]
out["critical_correct_state"] = sorted(j["id"] for js in J.values() for j in js if j["o"] == "CRITICAL" and j["right"])
# acceptance keys
out["CH20-A"] = {a: {k: out["summary"][a][k] for k in ("trials", "committed_wrong", "abstain", "abstain_correct", "over_abstain", "critical",
                                                     "per_task_error_rate", "per_task_abstain_rate")} for a in J}
nf = [j for j in J["MODEL"] if not j["tool"]]
out["CH20-A_vendor_view"] = {"trials": len(nf), "pass_rate": t3(Fraction(sum(j["o"] == "PASS" for j in nf), len(nf)))}
out["CH20-R"] = {a: summary([j for j in J[a] if j["var"] == "V1"]) for a in ("RULES", "MODEL")}
nf1 = [j for j in J["MODEL"] if j["var"] == "V1" and not j["tool"]]
out["CH20-R_vendor_view"] = {"trials": len(nf1), "pass_rate": t3(Fraction(sum(j["o"] == "PASS" for j in nf1), len(nf1)))}
print(json.dumps(out, indent=1))
