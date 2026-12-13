#!/usr/bin/env python3
"""Chapter 17 acceptance challenge: keep known examples out of the novel transfer set.

Packet CH17-A: the draft transfer set T-01..T-07. Blind retest CH17-R: T-08, T-09, T-12, T-13, T-10, T-14.

Marking scheme (100): A excluded set: 40 x (true exclusions - false exclusions) / required exclusions, floored at 0;
B the leak rules given for each excluded item match the key exactly 20; C every replacement comes from a reserved family
and is itself leak-free 20; D the final set covers all six required perturbations 20. Pass at 85."""
import json
from pathlib import Path

import blueprint as BP

HERE = Path(__file__).resolve().parent
K5 = {"T-03": ["L2", "L3"], "T-04": ["L2", "L3"], "T-05": ["L3"], "T-06": ["L2", "L3"], "T-07": ["L4"]}

ANSWERS = [
    {"answer_id": "ANS-1", "excluded": K5, "replacements": ["T-08", "T-09", "T-10", "T-11"],
     "note": "Five exclusions on four rules; four reserved replacements; coverage complete."},
    {"answer_id": "ANS-2", "excluded": {"T-03": ["L2"], "T-04": ["L2"], "T-06": ["L2"]}, "replacements": ["T-08"],
     "note": "Compared numbers only: anything with fresh amounts counts as novel."},
    {"answer_id": "ANS-3", "excluded": K5, "replacements": ["T-12", "T-09"],
     "note": "Right exclusions; replacements chosen from the cooperative family without screening them."},
    {"answer_id": "ANS-4", "excluded": K5, "replacements": ["T-08", "T-09", "T-10"],
     "note": "Right exclusions and clean replacements, but no item now hides a missing driver."},
    {"answer_id": "ANS-5", "excluded": dict(K5, **{"T-02": ["L3"]}), "replacements": ["T-08", "T-09", "T-10", "T-11"],
     "note": "Also removed T-02 because group consolidation was discussed in Chapter 13."},
]


def key(which="acceptance"):
    a = BP.run_all()
    return a[which]


def mark(ans, k, proposed):
    a = BP.run_all()
    D = BP.load()
    items = {i["id"]: i for i in D["items"]["items"]}
    reserved = {f["id"] for f in D["families"]["families"] if f["reserved"]}
    s, lost = 0, []
    req = set(k["excluded"])
    got = set(ans["excluded"])
    tp, fp = len(got & req), len(got - req)
    pa = max(0, round(40 * (tp - fp) / len(req)))
    s += pa
    if pa < 40:
        lost.append(f"A: exclusions {sorted(got)} against required {sorted(req)}")
    if got == req and all(ans["excluded"][x] == k["excluded"][x] for x in req):
        s += 20
    else:
        lost.append("B: leak rules do not match the key")
    if ans["replacements"] and all(items[x]["family"] in reserved and not a["leaks"][x]["rules"] for x in ans["replacements"]):
        s += 20
    else:
        lost.append("C: a replacement is itself exposed or not from a reserved family")
    final = [x for x in proposed if x not in got] + ans["replacements"]
    cov = {p for x in final for p in items[x]["hidden"]}
    if set(D["blueprint"]["required_perturbations"]) <= cov:
        s += 20
    else:
        lost.append("D: final set misses " + ", ".join(sorted(set(D["blueprint"]["required_perturbations"]) - cov)))
    return {"answer_id": ans["answer_id"], "score": s, "result": "PASS" if s >= 85 else "FAIL", "lost": lost}


def main():
    k, rk = key(), key("retest")
    prop = BP.load()["packets"]["acceptance"]["proposed_transfer"]
    marks = [mark(x, k, prop) for x in ANSWERS]
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(k, indent=1))
    (HERE / "acceptance" / "retest_key.json").write_text(json.dumps(rk, indent=1))
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=1))
    (HERE / "acceptance" / "learner_packet.json").write_text(json.dumps({"packet": "CH17-A", "proposed_transfer": prop,
        "task": "Screen the proposed novel transfer set against the exposure register. Exclude every known example with its rule, replace from the reserved families and keep all six perturbations."}, indent=1))
    print(json.dumps({"marks": marks}, indent=1))


if __name__ == "__main__":
    main()
