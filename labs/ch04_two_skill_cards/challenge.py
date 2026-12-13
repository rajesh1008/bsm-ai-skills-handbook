#!/usr/bin/env python3
"""Chapter 4 acceptance challenge: change a software schema without changing the human learning objective.

The change requested: move the contract from 1.x (integer CU thousands, "findings") to a representation
in whole CU with an explicit unit and "evidence_exceptions" (contract.py, 2.0.0). Four submissions are
assessed against five gates:
  G1 the new contract card passes K1-K6, with the change class agreeing with the compatibility test
  G2 regression: every Chapter 1 case gives the same verdict, the same amounts (after unit conversion)
     and the same exceptions as 1.0.0, and the same verdict as the Chapter 1 independent oracle
  G3 every postcondition of the new version holds on every case
  G4 the competency card is byte-for-byte unchanged (same digest) and still passes C1-C6
  G5 the link map still passes L1-L5

Usage: python3 challenge.py   (writes acceptance/assessor_key.json and acceptance/submissions_marked.json)
"""
from __future__ import annotations

import copy
import json
from dataclasses import asdict
from pathlib import Path

import cards as C
import contract as K

HERE = Path(__file__).resolve().parent
ORACLE = json.loads((K.CH01 / "oracle_output.json").read_text())["cases"]


def regression(drop_rules: frozenset[str] = frozenset()) -> dict:
    rows = {}
    for case in K.CASES:
        req = K.request_for(case)
        v1, v2 = K.operate_v1(req), K.operate_v2(req, drop_rules)
        rows[case] = {"same_as_v1": asdict(K.adapt_v2_to_v1(v2)) == asdict(v1),
                      "same_as_oracle": v2.verdict == ORACLE[case]["verdict"],
                      "post_v2": all(K.check_post(v2, K.POST_V2).values()), "verdict_v2": v2.verdict}
    return rows


def submissions() -> dict[str, dict]:
    base = C.load_competency()
    collapsed = copy.deepcopy(base)
    collapsed["standard"][0]["text"] = ("The response field movement_k is exact: an integer in CU thousands equal to "
                                        "closing_balance_k minus opening_balance_k.")
    card_v2 = C.contract_card("2.0.0")
    mislabelled = copy.deepcopy(card_v2)
    mislabelled["version"] = "1.2.0"
    mislabelled["changelog"][-1] = {**mislabelled["changelog"][-1], "version": "1.2.0", "class": "minor"}
    return {
        "X-31_clean_major": {"competency": base, "card": card_v2, "drop_rules": frozenset()},
        "X-32_collapsed_objective": {"competency": collapsed, "card": card_v2, "drop_rules": frozenset()},
        "X-33_breaking_as_minor": {"competency": base, "card": mislabelled, "drop_rules": frozenset()},
        "X-34_silent_semantic_drift": {"competency": base, "card": card_v2, "drop_rules": frozenset({"F3"})},
    }


def assess(sub: dict) -> dict:
    original = C.competency_digest(C.load_competency())
    reg = regression(sub["drop_rules"])
    comp_fails = C.validate_competency(sub["competency"])
    k_fails = C.validate_contract(sub["card"], breaking_from_previous=True)
    digests = {"1.0.0": original, "1.1.0": original, sub["card"]["version"]: C.competency_digest(sub["competency"])}
    l_fails = C.validate_links(sub["competency"], {"1.0.0": C.contract_card("1.0.0"), sub["card"]["version"]: sub["card"]}, digests)
    gates = {"G1": not k_fails,
             "G2": all(r["same_as_v1"] and r["same_as_oracle"] for r in reg.values()),
             "G3": all(r["post_v2"] for r in reg.values()),
             "G4": C.competency_digest(sub["competency"]) == original and not comp_fails,
             "G5": not l_fails}
    return {"gates": gates, "failed_gates": [g for g, ok in gates.items() if not ok],
            "contract_failures": k_fails, "competency_failures": comp_fails, "link_failures": l_fails,
            "regression_breaks": sorted(c for c, r in reg.items() if not (r["same_as_v1"] and r["same_as_oracle"])),
            "verdict": "PASS" if all(gates.values()) else "FAIL"}


def report() -> dict:
    return {name: assess(sub) for name, sub in submissions().items()}


def main() -> None:
    r = report()
    out = HERE / "acceptance"
    out.mkdir(exist_ok=True)
    (out / "assessor_key.json").write_text(json.dumps({
        "requested_change": "1.x integer CU thousands -> 2.0.0 whole-CU decimal strings with unit; findings -> evidence_exceptions",
        "required_change_class": "major", "competency_digest": C.competency_digest(C.load_competency()),
        "gates": ["G1", "G2", "G3", "G4", "G5"], "cases": K.CASES}, indent=2) + "\n")
    (out / "submissions_marked.json").write_text(json.dumps(r, indent=2) + "\n")
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    main()
