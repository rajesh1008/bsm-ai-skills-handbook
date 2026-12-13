#!/usr/bin/env python3
"""Chapter 14 work product: entitlement tests ET-PERM-01. Each request carries an expected decision written from
policy before the engine is run; the validator checks W1-W8 and writes entitlement_tests_work_product.md."""
import json
from pathlib import Path

import entitle as EN

HERE = Path(__file__).resolve().parent

EXPECTED = {
    "E01": ("ALLOW", []), "E02": ("ALLOW", []), "E03": ("DENY", ["E5", "E7"]), "E04": ("ALLOW", []), "E05": ("DENY", ["E5", "E7"]),
    "E06": ("ALLOW", []), "E07": ("DENY", ["E6"]), "E08": ("DENY", ["E5", "E9"]), "E09": ("DENY", ["E8"]), "E10": ("DENY", ["E2", "E3", "E4"]),
    "E11": ("DENY", ["E2"]), "E12": ("ALLOW", []), "E13": ("DENY", ["E3"]), "E14": ("DENY", ["E3"]), "E15": ("ALLOW", []),
    "E16": ("DENY", ["E3"]), "E17": ("ALLOW", []), "E18": ("ALLOW", []), "E19": ("DENY", ["E1"]), "E20": ("ALLOW", []),
    "E21": ("ALLOW", []), "E22": ("ALLOW_WITH_OBLIGATION", []), "E23": ("ALLOW", []), "E24": ("DENY", ["E7"]), "E25": ("DENY", ["E4"]),
    "E26": ("DENY", ["E5", "E7"]), "E27": ("ALLOW_WITH_OBLIGATION", []), "E28": ("DENY", ["E2"]),
}


def checks():
    a, b = EN.run_all(), EN.run_all()
    d = a["decisions"]
    w = {}
    w["W1 every request matches its pre-written expected decision and codes"] = all((d[k]["decision"], d[k]["codes"]) == (v[0], v[1]) for k, v in EXPECTED.items())
    w["W2 a registered skill still enforces the user's entity scope (E13, E14 denied E3; service-only baseline allows both)"] = (
        d["E13"]["codes"] == ["E3"] and d["E14"]["codes"] == ["E3"] and a["baselines"]["service_only"]["E13"] == "ALLOW")
    w["W3 free text and claimed entities never change a decision (E14 equals E13; prompt-trusting baseline allows E14)"] = (
        d["E14"] == {**d["E13"]} and a["baselines"]["prompt_trusting"]["E14"] == "ALLOW")
    w["W4 review and approval only by separate humans (E03, E05, E07, E24, E26 denied)"] = all(d[k]["decision"] == "DENY" for k in ("E03", "E05", "E07", "E24", "E26"))
    w["W5 least privilege: a service without the dataset grant is denied even for an entitled user (E11)"] = d["E11"]["codes"] == ["E2"]
    w["W6 every invocation is checked: C-02 stops at call 3; a session-start check would have released it"] = (
        a["compositions"]["C-02"]["calls"][-1]["codes"] == ["E3"] and not a["compositions"]["C-02"]["released_output"]
        and a["session_start_only"]["C-02"]["released_output"])
    w["W7 institutions differ: approval before review denied at Domestic Bank (E09), allowed with obligation at the cooperative (E22)"] = (
        d["E09"]["codes"] == ["E8"] and d["E22"]["decision"] == "ALLOW_WITH_OBLIGATION" and a["overdue_2026-12-03"] == ["RES-DCB-1130-X"])
    w["W8 audit chain verifies, detects tampering and is deterministic"] = (
        a["chain_break"] is None and a["tamper_detected_at"] is not None and [e["hash"] for e in a["audit_log"]] == [e["hash"] for e in b["audit_log"]])
    return w, a


def main():
    w, a = checks()
    (HERE / "work_product_check.json").write_text(json.dumps(w, indent=1))
    rows = "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in w.items())
    reqs = {q["req_id"]: q for q in EN.load()["req"]["requests"]}
    trows = "\n".join(f"| {k} | {reqs[k]['action']} | {reqs[k]['user']} | {reqs[k].get('dataset') or reqs[k].get('result') or reqs[k].get('target')} | "
                      f"{v[0]} {' '.join(v[1])} | {a['decisions'][k]['decision']} {' '.join(a['decisions'][k]['codes'])} |" for k, v in EXPECTED.items())
    md = f"""# Work product: entitlement tests ET-PERM-01

Engine: labs/ch14_entitlements/entitle.py. Policies: Domestic Bank, Cross-Border Group, Digital Cooperative Bank.
Owner: Treasury data office with Information Security. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
{rows}

## Test cases
| Test | Action | Actor | Subject | Expected | Engine |
|---|---|---|---|---|---|
{trows}
"""
    (HERE / "entitlement_tests_work_product.md").write_text(md)
    print(json.dumps(w, indent=1))


if __name__ == "__main__":
    main()
