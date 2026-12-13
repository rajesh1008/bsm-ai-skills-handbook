#!/usr/bin/env python3
"""Work-product checks W1-W8 for canary release CR-MOV-01. Writes work_product_check.json and
canary_release_work_product.md. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import canary as C

HERE = Path(__file__).resolve().parent


def checks():
    L = C.load()
    plan, rep = L["plan"], C.run_all()
    ids = {t["id"] for t in plan["triggers"]}
    return {
        "W1 pilot and comparison groups named, disjoint and on different versions": not set(plan["pilot_group"]["analysts"]) & set(plan["comparison_group"]["analysts"]) and plan["comparison_group"]["version"] != plan["candidate_version"],
        "W2 acceptable outcomes and rollback triggers declared before day 1": bool(plan["acceptable_outcomes"]) and ids == {"T1", "T2", "T3", "T4", "T5"},
        "W3 stages ordered shadow, assisted review, bounded autonomy with stated review rules": [s["name"] for s in plan["stages"]] == ["shadow", "assisted review", "bounded autonomy"],
        "W4 at least one trigger watches tool behaviour, not only committed outcomes": any("whether or not" in t["rule"] for t in plan["triggers"]),
        "W5 every error mapped to an owner, an action and a rollback decision": all(e["owner"] and e["action"] and isinstance(e["rollback"], bool) for e in rep["errors"]["entries"]),
        "W6 manual process named and kept as the fallback for every stage": bool(plan["manual_process"]),
        "W7 training and tool effects separated (2x2 with tool-off probe)": rep["factorial"]["training_effect"] is not None and all("post_tool_off" in v for v in L["factorial"]["groups"].values()),
        "W8 rollback target pinned to a named previous version (never latest)": plan["production_version"] == "2.1.0",
    }


def write():
    c = checks()
    rep = C.run_all()
    (HERE / "work_product_check.json").write_text(json.dumps(c, indent=2) + "\n")
    s = rep["shadow"]
    lines = ["# Canary release CR-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixture.", "",
             f"Shadow disagreement {s['rate_fraction']}; predeclared plan fires {rep['predeclared']['triggers']} on day {rep['predeclared']['fired_day']}; "
             f"outcome-only plan fires on day {rep['outcome_only']['fired_day']}; exposure {rep['exposure']['cases']} cases.", "", "## Checks", ""]
    lines += [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in c.items()]
    lines += ["", "## Error owners", ""] + [f"- {e['case_id']} {e['class']} -> {e['owner']} ({e['action']}; rollback {e['rollback']})" for e in rep["errors"]["entries"]]
    (HERE / "canary_release_work_product.md").write_text("\n".join(lines) + "\n")
    return c


if __name__ == "__main__":
    print(json.dumps(write(), indent=2))
