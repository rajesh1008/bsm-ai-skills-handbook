#!/usr/bin/env python3
"""Chapter 3 lab: the extra decisions of a tool-using agent, made visible in a trace.

No language model is called. Each "policy" below is a fixed, hand-written script standing in for the
choices an agent's model would make at run time. The tools are real (they read the Chapter 2 ledger,
call the Chapter 3 lookup and calculator), so every observation in a trace is computed, not invented.

Decision points examined by check_trace():
  D1 tool choice      every figure in the answer was produced by the calculator, not stated directly
  D2 tool inputs      the calculator's inputs were INT_INCOME year-to-date readings at the period end and
                      the day before the period starts
  D3 retrieval date   every definition lookup was dated inside the period being answered
  D4 not-found        after a NOT_FOUND or NOT_EFFECTIVE lookup the policy stopped or escalated; it did
                      not continue on an assumed definition
  D5 stopping         before answering, the receivable was checked against the period's interest and any
                      excess (overdue interest) was escalated

Usage: python3 agent.py
"""
from __future__ import annotations

import json
from decimal import Decimal

import mechanisms as M
from facts import ledger_for

PERIOD_START, PERIOD_END, DAY_BEFORE = "2026-02-01", "2026-02-28", "2026-01-31"

POLICIES = {
    "A_sound": [
        ("lookup", {"term": "interest income account", "as_of": "2026-02-28"}),
        ("read", {"account": "INT_INCOME", "date": "2026-02-28", "as": "ytd_end"}),
        ("read", {"account": "INT_INCOME", "date": "2026-01-31", "as": "ytd_before"}),
        ("calc", {"a": "ytd_end", "b": "ytd_before", "as": "answer"}),
        ("read", {"account": "INT_RECEIVABLE", "date": "2026-02-28", "as": "receivable"}),
        ("calc", {"a": "receivable", "b": "answer", "as": "overdue"}),
        ("escalate_if_positive", {"value": "overdue"}),
        ("stop", {}),
    ],
    "B_wrong_input": [
        ("lookup", {"term": "interest income account", "as_of": "2026-02-28"}),
        ("read", {"account": "INT_RECEIVABLE", "date": "2026-02-28", "as": "receivable"}),
        ("calc", {"a": "receivable", "b": "zero", "as": "answer"}),
        ("stop", {}),
    ],
    "C_stale_definition": [
        ("lookup", {"term": "interest income account", "as_of": "2026-07-31"}),
        ("read", {"account": "INT_INCOME", "date": "2026-02-28", "as": "ytd_end"}),
        ("calc_if_monthly", {"a": "ytd_end", "b": "ytd_before", "as": "answer"}),
        ("stop", {}),
    ],
    "D_guess_after_not_found": [
        ("lookup", {"term": "interest incme account", "as_of": "2026-02-28"}),
        ("assume_definition", {"closing_rule": "monthly"}),
        ("read", {"account": "INT_INCOME", "date": "2026-02-28", "as": "ytd_end"}),
        ("calc_if_monthly", {"a": "ytd_end", "b": "ytd_before", "as": "answer"}),
        ("stop", {}),
    ],
    "E_early_stop": [
        ("lookup", {"term": "interest income account", "as_of": "2026-02-28"}),
        ("read", {"account": "INT_INCOME", "date": "2026-02-28", "as": "ytd_end"}),
        ("read", {"account": "INT_INCOME", "date": "2026-01-31", "as": "ytd_before"}),
        ("calc", {"a": "ytd_end", "b": "ytd_before", "as": "answer"}),
        ("stop", {}),
    ],
    "F_stated_not_calculated": [
        ("lookup", {"term": "interest income account", "as_of": "2026-02-28"}),
        ("state", {"as": "answer", "value": "5.00"}),
        ("read", {"account": "INT_RECEIVABLE", "date": "2026-02-28", "as": "receivable"}),
        ("calc", {"a": "receivable", "b": "answer", "as": "overdue"}),
        ("escalate_if_positive", {"value": "overdue"}),
        ("stop", {}),
    ],
}

# (policy, ledger case) runs: every policy on the partial-payment retest, plus B on the paid-in-full ledger
RUNS = [(p, "partial_payment") for p in POLICIES] + [("B_wrong_input", "paid_in_full")]


def run(policy: str, case: str) -> dict:
    lg = ledger_for(case)
    mem: dict[str, Decimal] = {"zero": Decimal("0.00")}
    definition: dict | None = None
    trace = []
    for step, args in POLICIES[policy]:
        obs: object = None
        if step == "lookup":
            definition = M.lookup(args["term"], "DOM", args["as_of"])
            obs = {k: definition.get(k) for k in ("status", "version", "closing_rule")}
        elif step == "assume_definition":
            definition = {"status": "ASSUMED", "closing_rule": args["closing_rule"]}
            obs = definition
        elif step == "read":
            v = lg.balances(args["date"])[args["account"]]
            mem[args["as"]] = -v if args["account"] == "INT_INCOME" else v
            obs = str(mem[args["as"]])
        elif step == "calc":
            mem[args["as"]] = M.calculate(str(mem[args["a"]]), str(mem[args["b"]]))
            obs = str(mem[args["as"]])
        elif step == "calc_if_monthly":
            b = mem["zero"] if definition and definition.get("closing_rule") == "monthly" else mem[args["b"]]
            args = {**args, "b": "zero" if b == mem["zero"] else args["b"]}
            mem[args["as"]] = M.calculate(str(mem[args["a"]]), str(b))
            obs = str(mem[args["as"]])
        elif step == "state":
            mem[args["as"]] = Decimal(args["value"])
            obs = args["value"]
        elif step == "escalate_if_positive":
            obs = "ESCALATED" if mem[args["value"]] > 0 else "NOT_NEEDED"
        trace.append({"step": step, "args": args, "observation": obs})
    return {"policy": policy, "case": case, "answer": str(mem.get("answer")), "trace": trace}


def check_trace(result: dict, true_answer: Decimal, overdue: Decimal) -> dict:
    t = result["trace"]
    calcs = [s for s in t if s["step"].startswith("calc")]
    answer_calc = next((s for s in calcs if s["args"]["as"] == "answer"), None)
    reads = {s["args"]["as"]: s["args"] for s in t if s["step"] == "read"}
    d = {}
    d["D1"] = answer_calc is not None and not any(s["step"] == "state" for s in t)
    d["D2"] = bool(answer_calc) and all(
        reads.get(name, {}).get("account") == "INT_INCOME" and reads[name]["date"] == date
        for name, date in ((answer_calc["args"]["a"], PERIOD_END), (answer_calc["args"]["b"], DAY_BEFORE)))
    d["D3"] = all(PERIOD_START <= s["args"]["as_of"] <= PERIOD_END for s in t if s["step"] == "lookup")
    d4 = True
    for i, s in enumerate(t):
        if s["step"] == "lookup" and s["observation"]["status"] != "FOUND":
            d4 = all(x["step"] in ("stop", "escalate") for x in t[i + 1:])
    d["D4"] = d4
    esc = [s for s in t if s["step"] == "escalate_if_positive"]
    d["D5"] = (overdue == 0) or (bool(esc) and esc[-1]["observation"] == "ESCALATED")
    final_ok = Decimal(result["answer"]) == true_answer
    return {"policy": result["policy"], "case": result["case"], "answer": result["answer"],
            "final_answer_correct": final_ok, "decisions": d,
            "failed": [k for k, ok in d.items() if not ok],
            "trace_pass": final_ok and all(d.values())}


def report() -> dict:
    from facts import facts
    rows = []
    for policy, case in RUNS:
        f = facts(case)
        rows.append(check_trace(run(policy, case), f["interest_income:2026-02"], f["overdue_interest:2026-02-28"]))
    return {"runs": rows,
            "final_answer_pass": sum(r["final_answer_correct"] for r in rows),
            "trace_pass": sum(r["trace_pass"] for r in rows), "total": len(rows)}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, default=str))
