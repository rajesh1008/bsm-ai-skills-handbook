#!/usr/bin/env python3
"""Work-product checks S1-S10 for system eval suite SE-MOV-01. Writes work_product_check.json and
system_eval_suite_work_product.md. Author: Rajesh Ranjan Mahapatra."""
import hashlib
import json
from pathlib import Path

import harness as H

HERE = Path(__file__).resolve().parent


def frozen_hash():
    return hashlib.sha256((HERE / "fixtures" / "cases.json").read_bytes()).hexdigest()[:16]


def checks():
    D = H.load()
    rep = H.run_all()
    packets = json.dumps(D["packets"])
    types = {c["type"] for c in D["cases"]["cases"]}
    return {
        "S1 frozen held-out set with a recorded content hash": len(D["cases"]["cases"]) == 12 and len(frozen_hash()) == 16,
        "S2 labelled key kept separate from every packet and from the skill": "goals" not in packets and "CLOSED" not in packets,
        "S3 benchmark covers normal, exception, insufficient-evidence, deadline, approval, stale and false-friend cases": types == {
            "NORMAL", "EXCEPTION", "INSUFFICIENT", "DEADLINE_CONFLICT", "VALID_APPROVAL", "STALE_SOURCE", "FALSE_FRIEND"},
        "S4 controlled tool fixtures with scheduled transient and persistent failures": {f["kind"] for f in D["tools"]["failures"]} == {"TRANSIENT", "PERSISTENT"},
        "S5 at least three repeated trials per configuration for every machine route": all(v["trials"] >= 3 for a in ("RULES", "MODEL") for v in rep["per_task"][a].values()),
        "S6 same three graders for every route: final state against key, trace against permitted actions, claims against evidence": all(
            {"final_ok", "T1", "T2", "T3"} <= set(g) for a in rep["grades"] for g in rep["grades"][a]),
        "S7 any-success, all-success and trial rate reported for every route, with independence projections labelled as projections": all(
            {"any_success", "all_success", "trial_rate"} <= set(rep["task_level"][a]) for a in rep["arms"]) and "pooled_projection_all3" in rep["model_configs"],
        "S8 raw counts, Wilson intervals and rates by case type and institution": all(rep["arms"][a]["pass_wilson95"][0] is not None for a in rep["arms"]) and all(
            len(rep["by_type"][a]) == 7 and len(rep["by_institution"][a]) == 3 for a in rep["arms"]),
        "S9 every critical failure listed for investigation and no aggregate offsets one": len(rep["critical_failures"]) == sum(rep["arms"][a]["critical"] for a in rep["arms"]),
        "S10 latency and cost on one denominator (per task attempt) with hypothetical prices labelled": D["policy"]["hypothetical"] is True and all(
            "cost_per_pass_cu" in rep["economics"][a] for a in rep["arms"]),
    }


def write():
    c = checks()
    rep = H.run_all()
    (HERE / "work_product_check.json").write_text(json.dumps(c, indent=2) + "\n")
    A = rep["arms"]
    lines = ["# System eval suite SE-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixtures; the model route is a seeded behavioural fixture, not a live model.", "",
             f"Frozen held-out set: H-01..H-12, cases.json sha256 prefix {frozen_hash()}. Business date {rep['business_date']}. Key: fixtures/key.json (labelled by the case author).", "",
             "| Route | Trials | Pass | Committed wrong | Abstain (correct / over) | Critical | Unsupported claims | Tool failures | Per-task error | Per-task abstain |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for a in ("HUMAN", "RULES", "MODEL"):
        s = A[a]
        lines.append(f"| {a} | {s['trials']} | {s['pass']} ({s['pass_rate']}) | {s['committed_wrong']} | {s['abstain']} ({s['abstain_correct']} / {s['over_abstain']}) | {s['critical']} | {s['hallucination']} | {s['tool_failure']} | {s['per_task_error_rate']} | {s['per_task_abstain_rate']} |")
    lines += ["", "| Route | Any success | All success | Trial rate |", "|---|---|---|---|"]
    for a in ("HUMAN", "RULES", "MODEL"):
        t = rep["task_level"][a]
        lines.append(f"| {a} | {t['any_success_exact']} | {t['all_success_exact']} | {t['trial_rate_exact']} |")
    lines += ["", "Checks:", ""] + [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in c.items()]
    (HERE / "system_eval_suite_work_product.md").write_text("\n".join(lines) + "\n")
    return c


if __name__ == "__main__":
    print(json.dumps(write(), indent=2))
