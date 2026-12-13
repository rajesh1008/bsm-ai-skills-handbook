#!/usr/bin/env python3
"""Chapter 11 work product: validate the reconciliation tool against checks W1-W8 and write
reconciliation_tool_work_product.md and work_product_check.json."""
import json
from dataclasses import asdict
from pathlib import Path

import reconcile as R

HERE = Path(__file__).resolve().parent


def checks():
    a, b = R.run_all(), R.run_all()
    allr = {**a["cases"], **a["retest"]}
    res = {}
    res["W1 deterministic: two runs give identical result IDs"] = all(
        a["cases"][k]["result_id"] == b["cases"][k]["result_id"] for k in a["cases"])
    res["W2 every non-rejected component carries a registered source ID"] = all(
        all(d["source_id"] for d in r["drivers"]) for r in allr.values() if r["status"] != "REJECTED")
    res["W3 residual always labelled and never attributed"] = all(
        r["residual"]["label"] == R.RESIDUAL_LABEL and r["residual"]["attributed_to"] is None for r in allr.values() if r["residual"])
    res["W4 only CLOSED is releasable"] = all(r["releasable"] == (r["status"] == "CLOSED") for r in allr.values())
    res["W5 float amount rejected (K5)"] = any(f["code"] == "T1" for f in a["cases"]["K5"]["findings"])
    res["W6 unit mismatch rejected without conversion (K4)"] = any(f["code"] == "U1" for f in a["cases"]["K4"]["findings"])
    res["W7 exact tie with one wrong source rejected (K3)"] = (a["cases"]["K3"]["residual"]["amount"] == "0"
                                                              and a["cases"]["K3"]["status"] == "REJECTED")
    res["W8 missing required driver abstains (K6) and nil attestation accepted only where policy allows (K10)"] = (
        a["cases"]["K6"]["status"] == "INCOMPLETE" and a["cases"]["K10"]["status"] == "CLOSED")
    return res, a


def main():
    res, a = checks()
    (HERE / "work_product_check.json").write_text(json.dumps(res, indent=1))
    rows = "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in res.items())
    case_rows = "\n".join(f"| {k} | {r['status']} | {r['movement']} | {r['explained']} | {r['residual']['amount']} | "
                          f"{', '.join(x['code'] for x in r['findings']) or '-'} |" for k, r in {**a['cases'], **a['retest']}.items())
    md = f"""# Work product: reconciliation tool RT-MOV-01

Tool: labs/ch11_reconcile_movement/reconcile.py, interface reconcile_movement, schema {R.SCHEMA_VERSION}.
Owner: Treasury reporting (Domestic Bank). Author: Rajesh Ranjan Mahapatra. Amounts in CU thousands.

## Checks
| Check | Result |
|---|---|
{rows}

## Cases
| Case | Status | Movement | Explained | Residual | Findings |
|---|---|---:|---:|---:|---|
{case_rows}
"""
    (HERE / "reconciliation_tool_work_product.md").write_text(md)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
