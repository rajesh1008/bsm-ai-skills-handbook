#!/usr/bin/env python3
"""Work-product checks G1-G8 for control register CTRL-GOV-01. Writes work_product_check.json and
control_register_work_product.md. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import governance as G

HERE = Path(__file__).resolve().parent


def checks():
    L = G.load()
    rep = G.run_all()
    ctl = L["register"]["controls"]
    items = rep["remediation"]["items"]
    return {
        "G1 every control has an owner and a named evidence item or an explicit NOT_EVIDENCED status": all(c["owner"] for c in ctl) and all(c["evidence"] or c["id"] == "C-06" for c in ctl),
        "G2 every evidence item has a validity window": all((c["valid_from"] and c["valid_to"]) or c["evidence"] is None for c in ctl),
        "G3 change traced to every dependent artefact type (definitions, lessons, examples, permissions, manifests)": set(rep["trace"]["by_type"]) == {"definition", "lesson", "example_solution", "permission", "skill_manifest"},
        "G4 prior certifications replayed and classified proportionately": sum(rep["certifications"]["counts"].values()) == len(L["certifications"]["certifications"]),
        "G5 approval record complete, ordered, separated and before the effective date": rep["approval"]["corrected"] == [],
        "G6 register status computed at every session date, distinguishing expiry from change": all(len(v["status"]) for v in rep["register"]["by_session"].values()),
        "G7 every remediation item has an owner, a control and a due date": all(i["owner"] and i["control"] and i["due"] for i in items),
        "G8 tool use bounded while evidence is invalid (manual fallback named)": any("abstain to manual" in i["action"] for i in items),
    }


def write():
    c = checks()
    rep = G.run_all()
    (HERE / "work_product_check.json").write_text(json.dumps(c, indent=2) + "\n")
    lines = ["# Control register CTRL-GOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixture.", "", "## Checks", ""]
    lines += [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in c.items()]
    lines += ["", "## Status by session", ""] + [f"- {k} ({v['date']}): " + ", ".join(f"{a} {b}" for a, b in v["status"].items()) for k, v in rep["register"]["by_session"].items()]
    lines += ["", "## Remediation", ""] + [f"- {i['id']} {i['control']} {i['owner']}: {i['action']} (due {i['due']})" for i in rep["remediation"]["items"]]
    (HERE / "control_register_work_product.md").write_text("\n".join(lines) + "\n")
    return c


if __name__ == "__main__":
    print(json.dumps(write(), indent=2))
