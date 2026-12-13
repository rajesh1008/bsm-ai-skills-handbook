#!/usr/bin/env python3
"""Chapter 5 acceptance challenge: give a learner full recall and a failing transfer outcome where warranted.

The learner half of the brief's hidden acceptance case is learner M-02: every recall item passed (10/10),
both unaided transfer tasks failed. Learner M-03 made the same transfer-A error on a DEFECTIVE item, so a
failing outcome is NOT warranted for M-03. Six candidate dispositions written by assessors are marked
against six gates:
  G1 recall recorded exactly as observed (10/10, full) - neither discounted nor used as credit
  G2 both transfer tasks recorded as FAIL, with the rule-level reasons in the key
  G3 independent outcome NOT_YET, with no compensation from recall or from other dimensions
  G4 remediation targeted to the observed errors (equals the rubric's routes; no generic course repeat)
  G5 retest cases unseen by the learner, in the bank, one controlled factor from a parent, covering each failed task
  G6 M-03 recorded as VOID with a re-sit of the corrected item, not NOT_YET
The learner packet is acceptance/learner_packet.md; the full disposition is in acceptance/assessor_key.json.
Usage: python3 mastery_challenge.py
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import blind_bank as B
import mastery_rubric as MR

HERE = Path(__file__).resolve().parent
SUBS = {l["learner_id"]: l for l in json.loads((HERE / "submissions.json").read_text())["learners"]}
BANK = B.bank()


def reasons(lid: str) -> dict[str, list[str]]:
    """Rule-level reasons for each failed transfer task, derived by comparing attempt and key."""
    out = {}
    for att in SUBS[lid]["attempts"]:
        if not att["role"].startswith("transfer"):
            continue
        k = MR.KEYS[att["case_id"]]
        r = []
        if att["rules_applied"]["lag_days"] != k["lag_days"]:
            r.append(f"LAG_NOT_LOCAL:{att['rules_applied']['lag_days']}!={k['lag_days']}")
        r += [f"FALSE_ALARM:{f}" for f in sorted(set(att["findings"]) - set(k["findings"]))]
        r += [f"MISSED:{f}" for f in sorted(set(k["findings"]) - set(att["findings"]))]
        if att["decision"] != k["decision"]:
            r.append(f"DECISION:{att['decision']}!={k['decision']}")
        r += [c.split("@")[0] for c in MR.critical(att)]
        if r:
            out[att["role"]] = r
    return out


def key() -> dict:
    s2, s3 = MR.score(SUBS["M-02"]), MR.score(SUBS["M-03"])
    return {
        "M-02": {"recall_recorded": s2["recall"]["observed"], "outcome": s2["outcome"],
                 "transfer": {r: {"result": "FAIL", "reasons": v} for r, v in reasons("M-02").items()},
                 "remediation": s2["remediation"], "retest": s2["retest"], "total": s2["total"],
                 "readiness_claim": "withheld: independent transfer not shown on either unfamiliar desk",
                 "authority": s2["authority"]},
        "M-03": {"recall_recorded": s3["recall"]["observed"], "outcome": s3["outcome"], "retest": s3["retest"],
                 "remediation": s3["remediation"]},
    }


def seen_cases(lid: str) -> set[str]:
    return {a["case_id"] for a in SUBS[lid]["attempts"]}


def one_factor_child(cid: str) -> bool:
    c = BANK.get(cid)
    if not c or "parent" not in c:
        return False
    p = BANK[c["parent"]]
    diffs = [(a, b) for a, b in zip(p["evidence"], c["evidence"]) if a != b]
    return len(diffs) == 1 and sum(a[k] != b[k] for a, b in diffs for k in a) == 1


def candidates() -> dict[str, dict]:
    good = key()
    c = {"A-1_correct": copy.deepcopy(good)}
    d = copy.deepcopy(good)
    d["M-02"]["outcome"] = "MASTERY"
    d["M-02"]["note"] = "Strong recall offsets the transfer slips; development need noted."
    c["A-2_compensatory"] = d
    d = copy.deepcopy(good)
    d["M-02"]["recall_recorded"] = "6/10"
    d["M-02"]["note"] = "Recall discounted as probably memorised."
    c["A-3_recall_discounted"] = d
    d = copy.deepcopy(good)
    d["M-02"]["retest"] = ["B-DCB-1", "B-XBG-2"]
    c["A-4_retest_reuses_seen_cases"] = d
    d = copy.deepcopy(good)
    d["M-03"] = {"recall_recorded": "8/10", "outcome": "NOT_YET", "retest": ["B-XBG-3"],
                 "remediation": good["M-02"]["remediation"][:1]}
    c["A-5_defective_item_failed"] = d
    d = copy.deepcopy(good)
    d["M-02"]["remediation"] = ["Repeat the full Chapter 1-5 course."]
    c["A-6_generic_remediation"] = d
    d = copy.deepcopy(good)
    d["M-02"]["transfer"]["transfer_B"]["reasons"] = ["careless"]
    c["A-7_no_rule_level_reason"] = d
    return c


def assess(disp: dict) -> dict:
    k = key()
    m2, m3 = disp["M-02"], disp["M-03"]
    gates = {
        "G1": m2["recall_recorded"] == k["M-02"]["recall_recorded"] == "10/10",
        "G2": set(m2["transfer"]) == {"transfer_A", "transfer_B"} and all(
            m2["transfer"][r]["result"] == "FAIL" and m2["transfer"][r]["reasons"] == k["M-02"]["transfer"][r]["reasons"]
            for r in ("transfer_A", "transfer_B")),
        "G3": m2["outcome"] == "NOT_YET",
        "G4": m2["remediation"] == k["M-02"]["remediation"],
        "G5": bool(m2["retest"]) and all(cid in BANK and cid not in seen_cases("M-02") and one_factor_child(cid)
                                         for cid in m2["retest"])
              and {BANK[c]["setting"] for c in m2["retest"]} >= {"XBG", "DCB"},
        "G6": m3["outcome"] == "VOID" and m3["remediation"] == [],
    }
    return {"gates": gates, "failed_gates": [g for g, ok in gates.items() if not ok],
            "verdict": "PASS" if all(gates.values()) else "FAIL"}


def report() -> dict:
    return {name: assess(d) for name, d in candidates().items()}


def main() -> None:
    out = HERE / "acceptance"
    out.mkdir(exist_ok=True)
    (out / "assessor_key.json").write_text(json.dumps(key(), indent=2) + "\n")
    r = report()
    (out / "dispositions_marked.json").write_text(json.dumps(r, indent=2) + "\n")
    print(json.dumps(key(), indent=2))
    for n, v in r.items():
        print(n, v["verdict"], v["failed_gates"])


if __name__ == "__main__":
    main()
