#!/usr/bin/env python3
"""Work product CM-RT-01: the compatibility matrix for reconcile_movement, with checks W1-W8.

Writes compatibility_matrix_work_product.md and work_product_check.json.
Run: python3 labs/ch15_versioning/matrix_validator.py"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import versioning as V  # noqa: E402

DISPOSITION = {"PASS": "compatible", "REJECT": "fails loudly", "LOSSY": "loses precision", "MISREAD": "silently wrong"}


def build():
    out = V.run_all()
    oracle = json.loads(subprocess.run([sys.executable, str(HERE / "oracle.py")], capture_output=True, text=True, check=True).stdout)
    cons = V.fx("consumers.json")["consumers"]
    routes = [r for r in V.ROUTE_ENCODING if r != "R2.1"]
    vers = V.fx("versions.json")
    m = out["matrix"]
    checks = {}
    checks["W1 every registered consumer is a row and every route a column"] = len(m) == len(cons) * len(routes)
    checks["W2 every cell agrees with the independent oracle"] = all(oracle["matrix"][k] == v for k, v in m.items())
    checks["W3 every consumer's contracted cell passes"] = all(v["outcome"] == "PASS" for v in out["contracted"].values())
    served = {c: v["route"] for c, v in out["contracted"].items()}
    checks["W4 the router serves each consumer only its contracted route; unversioned requests are rejected"] = (
        all(out["unversioned"][c]["explicit"] == "REJECTED_V0" for c in served) and
        all(V.route({"contract_version": c["contracted_version"]})["route"] == served[c["consumer_id"]] for c in cons))
    checks["W5 the in-place units change (1.2.0) is withdrawn and its column shows the silent misread"] = (
        vers["versions"]["1.2.0"]["status"] == "WITHDRAWN_NEVER_RELEASED" and "R1.2" not in served.values()
        and "MISREAD" in [m[f"{c['consumer_id']}|R1.2"] for c in cons])
    f = subprocess.run([sys.executable, str(HERE / "investigation4_test.py"), "--route", "R1.2"], capture_output=True, text=True)
    p = subprocess.run([sys.executable, str(HERE / "investigation4_test.py"), "--route", "R1.0"], capture_output=True, text=True)
    checks["W6 the failing compatibility test is retained: fails on R1.2, passes on R1.0"] = f.returncode == 1 and p.returncode == 0
    rep = out["replay"]
    checks["W7 historical replay: pinned 1.0.0 identical and 2.0.0 matches for all six; rc1 drift recorded"] = (
        all(r["pinned_identical"] and r["v2"]["verdict"] == "MATCH" for r in rep.values())
        and [k for k, r in rep.items() if r["rc1"]["verdict"] == "DRIFT"] == ["H6"])
    g = out["gate_2027_03_31"]
    checks["W8 retirement on the planned date is decided by the gate, with every blocker and owner named"] = (
        g["decision"] == oracle["gate_2027_03_31"]["decision"] == "BLOCK"
        and all(any(b in x["detail"] for x in g["failures"]) for b in oracle["gate_2027_03_31"]["blockers"]))
    ok = all(checks.values())
    lines = ["# Work product CM-RT-01: compatibility matrix for reconcile_movement", "",
             "Author: Rajesh Ranjan Mahapatra. Synthetic teaching data. Contract RT-MOV-01; current version 2.0.0 (whole CU, amount objects).",
             "Each cell is the worst outcome over the December cases U1-U3 when that consumer reads that route exactly as it was built to.", "",
             "| Consumer | Contracted | " + " | ".join(routes) + " |", "|---|---|" + "---|" * len(routes)]
    for c in cons:
        row = [m[f"{c['consumer_id']}|{r}"] + ("*" if served[c["consumer_id"]] == r else "") for r in routes]
        lines.append(f"| {c['consumer_id']} | {c['contracted_version']} | " + " | ".join(row) + " |")
    lines += ["", "\\* the route the explicit-version router serves to that consumer.", "",
              "Outcomes: " + "; ".join(f"{k} = {v}" for k, v in DISPOSITION.items()) + ".", "",
              "Routes: " + "; ".join(f"{k} {vers['routes'][k]['label']}" for k in routes) + ".", "",
              "## Retirement gate, 31 March 2027", "", f"Decision: {g['decision']}."]
    lines += [f"- {x['rule']}: {x['detail']}" for x in g["failures"]]
    lines += ["", "## Checks", ""] + [f"- {'PASS' if v else 'FAIL'} {k}" for k, v in checks.items()]
    (HERE / "compatibility_matrix_work_product.md").write_text("\n".join(lines) + "\n")
    res = {"work_product": "CM-RT-01", "checks": checks, "all_pass": ok}
    (HERE / "work_product_check.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


if __name__ == "__main__":
    r = build()
    for k, v in r["checks"].items():
        print("PASS" if v else "FAIL", k)
    sys.exit(0 if r["all_pass"] else 1)
