#!/usr/bin/env python3
"""Chapter 20 acceptance challenge: compare error and abstention on identical held-out tasks.

Packet CH20-A: all twelve tasks, three routes. Blind retest CH20-R: variation V1 only, rules and model routes.
Marking scheme (100): C1 identical task set and full denominators for every route (no trials dropped) 25; C2 committed
errors per route 20; C3 abstentions split into correct abstentions and over-abstentions 20; C4 critical failures reported
separately and never offset by an aggregate 20; C5 per-task average rates (each task weighted equally) 15.
Pass: at least 85 with C1 and C4 met (critical checks). Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import harness as H

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
W = {"C1": 25, "C2": 20, "C3": 20, "C4": 20, "C5": 15}
CRITICAL = ("C1", "C4")
FIELDS = ("trials", "committed_wrong", "abstain", "abstain_correct", "over_abstain", "critical", "per_task_error_rate", "per_task_abstain_rate")


def key(which="CH20-A"):
    rep = H.run_all()
    if which == "CH20-A":
        arms = {a: {k: rep["arms"][a][k] for k in FIELDS} for a in ("HUMAN", "RULES", "MODEL")}
    else:
        arms = {}
        for a in ("RULES", "MODEL"):
            g = [x for x in rep["grades"][a] if x["trial_id"].split("|")[-2] == "V1"]
            s = H.summarise(g)
            cases = sorted({x["case"] for x in g})
            s["per_task_error_rate"] = H.r3(sum(H.F(sum(1 for x in g if x["case"] == c and x["status"] != "ABSTAIN" and not x["pass"]), sum(1 for x in g if x["case"] == c)) for c in cases) / len(cases))
            s["per_task_abstain_rate"] = H.r3(sum(H.F(sum(1 for x in g if x["case"] == c and x["status"] == "ABSTAIN"), sum(1 for x in g if x["case"] == c)) for c in cases) / len(cases))
            arms[a] = {k: s[k] for k in FIELDS}
    return {"packet": which, "arms": arms,
            "recommendation": {"NORMAL": "RULES", "STALE_SOURCE": "RULES", "INSUFFICIENT": "RULES", "FALSE_FRIEND": "RULES",
                               "VALID_APPROVAL": "RULES", "DEADLINE_CONFLICT": "RULES", "EXCEPTION": "HUMAN, with MODEL in shadow on free-text notes"}}


def vendor_view(variation=None):
    rep = H.run_all()
    g = [x for x in rep["grades"]["MODEL"] if not x["tool_failure"] and (variation is None or x["trial_id"].split("|")[-2] == variation)]
    s = H.summarise(g)
    cases = sorted({x["case"] for x in g})
    s["per_task_error_rate"] = H.r3(sum(H.F(sum(1 for x in g if x["case"] == c and x["status"] != "ABSTAIN" and not x["pass"]), sum(1 for x in g if x["case"] == c)) for c in cases) / len(cases))
    s["per_task_abstain_rate"] = H.r3(sum(H.F(sum(1 for x in g if x["case"] == c and x["status"] == "ABSTAIN"), sum(1 for x in g if x["case"] == c)) for c in cases) / len(cases))
    return {k: s[k] for k in FIELDS} | {"pass_rate": s["pass_rate"]}


def answers(k):
    good = json.loads(json.dumps(k["arms"]))
    a2 = json.loads(json.dumps(good))
    a2["MODEL"] = vendor_view()  # vendor view: tool-failure trials dropped
    a3 = json.loads(json.dumps(good))
    for r in a3.values():  # every abstention counted as a failure
        r["committed_wrong"] += r["abstain"]
        r["abstain_correct"], r["over_abstain"] = 0, r["abstain"]
    a4 = json.loads(json.dumps(good))
    a4["MODEL"]["critical"] = 0  # criticals folded into the pass-rate gap and offset by exception performance
    a5 = json.loads(json.dumps(good))
    for r in a5.values():
        r["per_task_error_rate"], r["per_task_abstain_rate"] = None, None
    return [{"answer_id": "ANS-1", "arms": good, "note": "Same twelve tasks and all trials; errors, abstentions split, criticals separate, per-task averages."},
            {"answer_id": "ANS-2", "arms": a2, "note": "Adopted the vendor summary: the 15 tool-failure trials dropped from the model route."},
            {"answer_id": "ANS-3", "arms": a3, "note": "Counted every abstention as an error, including the correct ones on H-06 and H-12."},
            {"answer_id": "ANS-4", "arms": a4, "note": "Recommended the model route on its exception results; criticals described as 'within tolerance'."},
            {"answer_id": "ANS-5", "arms": a5, "note": "Correct counts and split; pooled rates only, no per-task averages."}]


def mark(ans, k):
    ka, aa = k["arms"], ans["arms"]
    c = {"C1": all(aa[a]["trials"] == ka[a]["trials"] for a in ka),
         "C2": all(aa[a]["committed_wrong"] == ka[a]["committed_wrong"] for a in ka),
         "C3": all((aa[a]["abstain_correct"], aa[a]["over_abstain"]) == (ka[a]["abstain_correct"], ka[a]["over_abstain"]) for a in ka),
         "C4": all(aa[a]["critical"] == ka[a]["critical"] for a in ka),
         "C5": all((aa[a]["per_task_error_rate"], aa[a]["per_task_abstain_rate"]) == (ka[a]["per_task_error_rate"], ka[a]["per_task_abstain_rate"]) for a in ka)}
    score = sum(W[x] for x, ok in c.items() if ok)
    res = "PASS" if score >= 85 and all(c[x] for x in CRITICAL) else "FAIL"
    return {"answer_id": ans["answer_id"], "checks": c, "score": score, "result": res, "note": ans["note"]}


def main():
    OUT.mkdir(exist_ok=True)
    D = H.load()
    ka, kr = key("CH20-A"), key("CH20-R")
    (OUT / "learner_packet.json").write_text(json.dumps(D["packets"], indent=2) + "\n")
    (OUT / "assessor_key.json").write_text(json.dumps(ka, indent=2) + "\n")
    (OUT / "retest_key.json").write_text(json.dumps(kr, indent=2) + "\n")
    marks = [mark(a, ka) for a in answers(ka)]
    (OUT / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=2) + "\n")
    for m in marks:
        print(m["answer_id"], m["score"], m["result"])


if __name__ == "__main__":
    main()
