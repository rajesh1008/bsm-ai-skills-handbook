#!/usr/bin/env python3
"""Chapter 13 work product: validate the composition traces against checks W1-W8 and write
composition_trace_work_product.md and work_product_check.json."""
import json
from pathlib import Path

import compose as CP

HERE = Path(__file__).resolve().parent


def checks():
    a, b = CP.run_all(), CP.run_all()
    t = a["traces"]
    done = [x for x in list(t.values()) + list(a["retest"].values()) if x["final_state"] in ("READY_FOR_REVIEW", "DRAFT_WITH_RESIDUAL")]
    w = {}
    w["W1 deterministic: two runs give identical trace IDs"] = all(a["traces"][k]["trace_id"] == b["traces"][k]["trace_id"] for k in t)
    w["W2 every completed trace carries identical source IDs at tool, packet and narrative layers"] = bool(done) and all(x["same_ids_all_layers"] for x in done)
    w["W3 wrong business date halts at the gate (T3 G3, T4 G4) while the ungated chain drafts 3,660"] = (
        "G3" in t["T3"]["gate_codes"] and t["T4"]["gate_codes"] == ["G4"] and all(a["naive"][k]["movement"] == "3660" for k in ("T3", "T4")))
    w["W4 a rejected reconciliation produces no draft (T5)"] = t["T5"]["final_state"] == "HALTED" and t["T5"]["draft"] is None
    w["W5 an ambiguous lookup halts before reconciliation is invoked (T6)"] = t["T6"]["halted_at"] == "lookup_definition" and len(t["T6"]["steps"]) == 1
    w["W6 bounded drafts pass the draft check; the unbounded draft fails it (T9)"] = (
        all(not x["draft_findings"] for x in done) and set(t["T9"]["draft_codes"]) == {"N1", "N2", "N3", "N4"})
    w["W7 the residual is drafted with its label and never attributed (T2)"] = (
        t["T2"]["final_state"] == "DRAFT_WITH_RESIDUAL" and any("unexplained residual of 860" in s["text"] and "not assigned" in s["text"] for s in t["T2"]["draft"]))
    w["W8 only legal state transitions appear in any trace"] = all(
        s["to"] in CP.TRANSITIONS[s["from"]] for x in list(t.values()) + list(a["retest"].values()) for s in x["steps"])
    return w, a


def main():
    w, a = checks()
    (HERE / "work_product_check.json").write_text(json.dumps(w, indent=1))
    rows = "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in w.items())
    trows = "\n".join(f"| {k} | {x['final_state']} | {x['halted_at'] or '-'} | {', '.join(x['gate_codes'] + x['draft_codes']) or '-'} | "
                      f"{len(x['layers']['tool'])} / {len(x['layers']['packet'])} / {len(x['layers']['narrative'])} |"
                      for k, x in list(a["traces"].items()) + list(a["retest"].items()))
    t1 = a["traces"]["T1"]
    srows = "\n".join(f"| {s['n']} | {s['step']} | {s['from']} -> {s['to']} | {s['business_date']} | {len(s['source_ids_in'])} | {len(s['source_ids_out'])} |" for s in t1["steps"])
    md = f"""# Work product: composition trace CT-COMP-01

Workflow: labs/ch13_composition_trace/compose.py (lookup_definition -> reconcile_movement -> validate_evidence ->
draft_commentary -> check_draft -> route_to_reviewer). Owner: Treasury data office. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
{rows}

## Traces
| Task | Final state | Halted at | Codes | IDs tool / packet / narrative |
|---|---|---|---|---|
{trows}

## Trace T1 step by step (trace {t1['trace_id']})
| Step | Name | Transition | Business date | IDs in | IDs out |
|---|---|---|---|---|---|
{srows}
"""
    (HERE / "composition_trace_work_product.md").write_text(md)
    print(json.dumps(w, indent=1))


if __name__ == "__main__":
    main()
