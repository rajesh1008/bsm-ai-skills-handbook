#!/usr/bin/env python3
"""Chapter 18 acceptance challenge: document adjudication when two reviewers disagree about evidence quality.

Packet CH18-A: response MS-12 (REV-A 3, REV-B 1). Blind retest CH18-R: response MS-R1 (REV-C 3, REV-D 1).
Marking scheme (100): AD1 both original marks preserved 10; AD2 disputed evidence named 10; AD3 rubric version, clause
and anchor cited 10; AD4 independent check against the source register (vintage and reconciliation both right) 20;
AD5 final level equals what the evidence supports 20; AD6 rationale for each reviewer's mark, not an average 10;
AD7 adjudicator independent of both reviewers 10; AD8 follow-up recorded 10.
Pass: at least 90 with AD1, AD4, AD5 and AD7 all met (critical checks). Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import reliability as RL

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
W = {"AD1": 10, "AD2": 10, "AD3": 10, "AD4": 20, "AD5": 20, "AD6": 10, "AD7": 10, "AD8": 10}
CRITICAL = ("AD1", "AD4", "AD5", "AD7")

GOOD = {"original": {"REV-A": 3, "REV-B": 1}, "disputed": "SRC-XBG-388", "rubric": "RR-MOV-01 v1.0", "clause": "E2", "anchor": "ANC-2",
        "check": {"source": "SRC-XBG-388", "vintage": "2026-10-31", "reconciles": False}, "final": 2,
        "rationale": {"REV-A": "Fresh and registered, but the extract does not reconcile to the ledger, so E3 is not met.",
                      "REV-B": "Term funding is the Cross-Border Group name for the deposit line; the source exists, so E1 understates it."},
        "adjudicator": "REV-C", "follow_up": "Add an anchor for a fresh source that fails reconciliation and a vocabulary table for local line names; recalibrate."}


def variant(**kw):
    d = json.loads(json.dumps(GOOD))
    d.update(kw)
    return d


ANSWERS = [
    dict(variant(), answer_id="ANS-1", note="Complete record; level 2 from the register check."),
    dict(variant(check=None, rationale={"REV-A": "Three and one average to two.", "REV-B": "Three and one average to two."}),
         answer_id="ANS-2", note="Split the difference: the right level for the wrong reason."),
    dict(variant(original={"REV-A": 3, "REV-B": 3}, check=None, final=3,
                 rationale={"REV-A": "Senior reviewer; mark stands.", "REV-B": "Overruled."}, follow_up="None."),
         answer_id="ANS-3", note="Sided with the senior reviewer and overwrote the other mark."),
    dict(variant(adjudicator="REV-B"), answer_id="ANS-4", note="Thorough, but written by one of the two reviewers."),
    dict(variant(follow_up=""), answer_id="ANS-5", note="Complete apart from the follow-up action."),
]


def key(which="CH18-A"):
    D = RL.load()
    reg = RL.register(D)
    rd = D["sources"]["report_date"]
    p = D["packets"][which]
    if which == "CH18-A":
        item = next(r for r in D["responses"]["responses"] if r["id"] == p["case"])
    else:
        item = {"claim": p["claim"], "source_cited": p["source_cited"]}
    s = reg[item["source_cited"]]
    final = RL.audit_level(item, reg, rd)
    anchor = {0: "ANC-0", 1: "ANC-1", 2: "ANC-2", 3: "ANC-3"}[final]
    return {"case": p["case"], "original": p["marks"], "disputed": item["source_cited"], "vintage": s["vintage"],
            "reconciles": s["reconciles"], "final": final, "clause": f"E{final}", "anchor": anchor,
            "rubric": f"RR-MOV-01 v{p['rubric_version']}", "reviewers": sorted(p["marks"])}


def mark(ans, k):
    ok = {
        "AD1": ans.get("original") == k["original"],
        "AD2": ans.get("disputed") == k["disputed"],
        "AD3": ans.get("rubric") == k["rubric"] and ans.get("clause") == k["clause"] and ans.get("anchor") == k["anchor"],
        "AD4": bool(ans.get("check")) and ans["check"].get("source") == k["disputed"] and ans["check"].get("vintage") == k["vintage"] and ans["check"].get("reconciles") == k["reconciles"],
        "AD5": ans.get("final") == k["final"],
        "AD6": all(ans.get("rationale", {}).get(r) and "average" not in ans["rationale"][r].lower() for r in k["reviewers"]),
        "AD7": ans.get("adjudicator") not in k["reviewers"],
        "AD8": bool(ans.get("follow_up")) and ans["follow_up"].strip().lower() != "none.",
    }
    score = sum(W[c] for c, v in ok.items() if v)
    crit = [c for c in CRITICAL if not ok[c]]
    return {"answer_id": ans["answer_id"], "checks": ok, "score": score, "critical_failed": crit,
            "result": "PASS" if score >= 90 and not crit else "FAIL", "note": ans["note"]}


def main():
    OUT.mkdir(exist_ok=True)
    D = RL.load()
    k = key("CH18-A")
    marks = [mark(a, k) for a in ANSWERS]
    p = D["packets"]["CH18-A"]
    learner = {"packet": "CH18-A", "task": p["task"], "response_text": p["response_text"], "marks": p["marks"], "notes": p["notes"],
               "rubric": D["rubric"]["versions"]["1.0"], "source_register": D["sources"], "minutes": p["minutes"]}
    (OUT / "learner_packet.json").write_text(json.dumps(learner, indent=2) + "\n")
    (OUT / "assessor_key.json").write_text(json.dumps(k, indent=2) + "\n")
    (OUT / "answers_marked.json").write_text(json.dumps({"weights": W, "critical": CRITICAL, "marks": marks}, indent=2) + "\n")
    rk = key("CH18-R")
    (OUT / "retest_key.json").write_text(json.dumps(rk, indent=2) + "\n")
    for m in marks:
        print(m["answer_id"], m["score"], m["result"], "critical failed:", m["critical_failed"])
    print("key", k)
    print("retest key", rk)


if __name__ == "__main__":
    main()
