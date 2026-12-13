#!/usr/bin/env python3
"""Independent oracle for Chapter 30. Reads fixtures JSON only and imports no lab code.

Uses its own arithmetic (integers scaled by two instead of fractions for marker means), its own depth-first closure
over a reversed edge list, and an exhaustive assignment search (each person to learner panel, system panel or
neither) for the panel separation rule."""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
J = lambda n: json.loads((FX / n).read_text())
out = {}

C = J("cohort.json")
maxes = [d[2] for d in C["dimensions"]]
dec = {}
totals = {}
for c in C["candidates"]:
    a, b = c["marks"]["M-A"], c["marks"]["M-B"]
    adj = abs(sum(a["dims"]) - sum(b["dims"])) > 10 or set(a["critical"]) != set(b["critical"])
    if adj:
        twice = [2 * x for x in c["adjudication"]["dims"]]
        crit = c["adjudication"]["critical"]
    else:
        twice = [x + y for x, y in zip(a["dims"], b["dims"])]
        crit = a["critical"] + b["critical"]
    t2 = sum(twice)
    floor_ok = all(tw >= m for tw, m in zip(twice, maxes))  # twice the mark >= max  <=>  mark >= half
    if crit or t2 < 170 or not floor_ok:
        d = "NOT_CERTIFIED"
    elif not c["novice_reproduction"]["reproduced_from_note_alone"]:
        d = "HOLD"
    else:
        d = "CERTIFY"
    dec[c["candidate"]] = d
    totals[c["candidate"]] = t2 / 2
out["learner_decisions"] = dec
out["learner_totals"] = totals
out["quiz_rule_certified"] = [c["candidate"] for c in C["candidates"] if c["quiz_assisted_score"] >= 36]
out["quiz_mean"] = round(sum(c["quiz_assisted_score"] for c in C["candidates"]) / len(C["candidates"]), 3)

S = J("system.json")
out["system"] = {}
for sid, s in S["skills"].items():
    strings = ["".join(r["trials"]) for r in s["held_out"]]
    any_p = sum("P" in x for x in strings)
    all_p = sum(x == "PPP" for x in strings)
    tp = sum(x.count("P") for x in strings)
    crit = sum("C" in x for x in strings)
    ok = all_p >= 10 and crit == 0 and all(s["compatibility"].values()) and not s["eval_item_overlap_with_quiz_bank"] \
        and s["rollback"]["documented"] and s["rollback"]["manual_fallback_rehearsed"]
    out["system"][sid] = {"any": any_p, "all": all_p, "trial": tp, "trials": 3 * len(strings), "critical": crit,
                          "decision": "RELEASE" if ok else "HOLD"}

A = J("accounts.json")
res = {}
for name, dfn in A["definitions"].items():
    cap = dfn["cap_cu"]
    o = c_ = 0
    for a in A["accounts"]:
        if a["tenure_months_at_open"] is None:
            continue
        if a["tenure_months_at_open"] >= 12 and a["open_cu"]:
            o += a["open_cu"] if cap is None else min(cap, a["open_cu"])
        if a["tenure_months_at_open"] + 1 >= 12 and a["close_cu"]:
            c_ += a["close_cu"] if cap is None else min(cap, a["close_cu"])
    res[name] = {"opening": o, "closing": c_, "movement": c_ - o}
out["definitions"] = res
out["definition_effect"] = res["DCB-SMS-v2"]["opening"] - res["DCB-SMS-v1"]["opening"]

G = J("graph.json")
edges = [(d, a["id"]) for a in G["artefacts"] for d in a["deps"]]
changed = [c["id"] for c in G["changes"]]
direct = sorted({t for s, t in edges if s in changed})
stack, seen = list(direct), set(direct)
while stack:
    x = stack.pop()
    for s, t in edges:
        if s == x and t not in seen:
            seen.add(t)
            stack.append(t)
out["impact"] = {"direct": direct, "affected": sorted(seen), "indirect": sorted(seen - set(direct))}

St = J("staff.json")
out["borrowed"] = {}
for code, inst in St["institutions"].items():
    for extra in range(0, 5):
        people = inst["staff"] + [{"id": f"EXT-{i}", "trained": False, "built": False} for i in range(extra)]
        ok = False
        for assign in itertools.product("LSN", repeat=len(people)):
            Lp = [p for p, x in zip(people, assign) if x == "L"]
            Sp = [p for p, x in zip(people, assign) if x == "S"]
            if len(Lp) >= 2 and len(Sp) >= 2 and not any(p["trained"] for p in Lp) and not any(p["built"] for p in Sp):
                ok = True
                break
        if ok:
            out["borrowed"][code] = extra
            break

(HERE / "oracle_output.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
