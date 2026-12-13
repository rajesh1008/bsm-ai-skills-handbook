#!/usr/bin/env python3
"""Chapter 10 lab: a mixed-cohort lesson (MCL-MOV-01) with an analyst-first paper route and an engineer-first
failing-tests route, both assessed on the Digital Cooperative Bank (AS-DCB-11) in DCB's own terminology.

Runs the six route checks against the stub and the reference kit, derives the assessment key from the DCB records,
marks the synthetic cohort, compares the two routes on the same performance objective, validates the lesson (M1-M8)
and writes the worksheets and the work product. Run: python3 labs/ch10_mixed_cohort/lesson.py
"""
from __future__ import annotations

import copy
import importlib.util
import json
from fractions import Fraction
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
LESSON = json.loads((HERE / "lesson.json").read_text())
FIX = json.loads((HERE / "cases" / "teaching_fixture.json").read_text())
DCB = json.loads((HERE / "cases" / "dcb_november.json").read_text())
XW = json.loads((HERE / "cases" / "dcb_crosswalk.json").read_text())
COHORT = json.loads((HERE / "cohort.json").read_text())
ITEMS = ["A1", "A2", "A3", "A4", "A5", "A6"]
CRITICAL = ["A1", "A2", "A5"]


def _mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CHECKS = _mod("exercise_checks", HERE / "exercise_checks.py")
STUB = _mod("movement_kit_stub", HERE / "route_engineer" / "movement_kit_stub.py")
KIT = _mod("movement_kit_reference", HERE / "route_engineer" / "movement_kit_reference.py")


def run_checks(kit) -> list[dict]:
    out = []
    for chk in CHECKS.CHECKS:
        ok, msg = chk(kit)
        out.append({"check": chk.__name__.upper(), "passed": ok, "message": msg})
    return out


# ---------------------------------------------------------------- assessment key from the DCB records
def dcb_key() -> dict:
    b = KIT.bridge(DCB["opening"], DCB["rows"], XW)
    dup = [r["tx"] for i, r in enumerate(DCB["rows"]) if r["tx"] in [x["tx"] for x in DCB["rows"][:i]]]
    pend = [r for r in DCB["rows"] if r["status"] == "pending"]
    with_dup_drivers = {}
    for r in KIT.posted_only(DCB["rows"]):
        with_dup_drivers[r["type"]] = with_dup_drivers.get(r["type"], 0) + KIT.signed_amount(r, XW)
    with_dup_closing = DCB["opening"] + sum(with_dup_drivers.values())
    c = DCB["cards"]["A5"]
    return {
        "A1": b["closing"], "A1_with_pending": b["closing"] + sum(r["amount"] for r in pend),
        "A2": b["closing"] - DCB["opening"], "A2_with_duplicate": with_dup_closing - DCB["opening"],
        "A3": KIT.signed_amount({"type": "dividend credited", "amount": 120}, XW),
        "A4": {"duplicates": dup, "member_deposits": b["drivers"]["member deposit"],
               "member_deposits_with_duplicate": with_dup_drivers["member deposit"],
               "residual_with_duplicate": KIT.residual(with_dup_closing, DCB["ledger_closing"])},
        "A5": "reject" if not KIT.card_period_ok(DCB["period_end"], c["closing_as_of"], c["opening_as_of"], "2026-10-31") else "accept",
        "A6": DCB["duty_officer"],
        "drivers": b["drivers"], "residual": KIT.residual(b["closing"], DCB["ledger_closing"]),
        "pending_excluded": [r["tx"] for r in pend],
    }


# ---------------------------------------------------------------- marking and route comparison
def mark_learner(resp: dict) -> dict:
    correct = [i for i in ITEMS if resp[i] == "ok"]
    crit_fail = [i for i in CRITICAL if resp[i] != "ok"]
    return {"route": resp["route"], "score": len(correct), "critical_failed": crit_fail,
            "errors": [resp[i] for i in ITEMS if resp[i] != "ok"],
            "pass": len(correct) >= 5 and not crit_fail}


def fisher_two_sided(a: int, b: int, c: int, d: int) -> Fraction:
    """Exact two-sided Fisher test for [[a, b], [c, d]] (rows = routes, columns = pass / fail)."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    def p(x):
        return Fraction(comb(r1, x) * comb(r2, c1 - x), comb(n, c1))
    obs = p(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return sum((p(x) for x in range(lo, hi + 1) if p(x) <= obs), Fraction(0))


def compare_routes() -> dict:
    marks = {lid: mark_learner(r) for lid, r in COHORT["learners"].items()}
    res = {}
    for rid in ("ROUTE-P", "ROUTE-T"):
        ms = {k: v for k, v in marks.items() if v["route"] == rid}
        errs: dict[str, int] = {}
        for v in ms.values():
            for e in v["errors"]:
                errs[e] = errs.get(e, 0) + 1
        res[rid] = {"n": len(ms), "passed": sorted(k for k, v in ms.items() if v["pass"]),
                    "pass_count": sum(v["pass"] for v in ms.values()),
                    "critical_failures": sorted(f"{k}:{i}" for k, v in ms.items() for i in v["critical_failed"]),
                    "item_errors": dict(sorted(errs.items())),
                    "mean_score": str(Fraction(sum(v["score"] for v in ms.values()), len(ms)))}
    p, t = res["ROUTE-P"], res["ROUTE-T"]
    pv = fisher_two_sided(p["pass_count"], p["n"] - p["pass_count"], t["pass_count"], t["n"] - t["pass_count"])
    diff = Fraction(p["pass_count"], p["n"]) - Fraction(t["pass_count"], t["n"])
    return {"marks": marks, "routes": res, "pass_rate_P": f"{float(100 * Fraction(p['pass_count'], p['n'])):.1f}",
            "pass_rate_T": f"{float(100 * Fraction(t['pass_count'], t['n'])):.1f}",
            "difference_points": f"{float(100 * diff):.1f}", "fisher_two_sided_p": f"{float(pv):.3f}",
            "fisher_exact": str(pv), "proxies": COHORT["proxies"],
            "conclusion": "no detectable difference between routes at n=8 each; distinct error profiles"}


# ---------------------------------------------------------------- lesson validator M1-M8
def validate_lesson(les: dict) -> list[tuple[str, str]]:
    f = []
    objs = {r["objective"] for r in les["routes"]}
    if objs != {les["objective"]["id"]}:
        f.append(("M1", f"routes target {sorted(objs)}, lesson objective is {les['objective']['id']}"))
    ends = {r["ends_with"] for r in les["routes"]}
    if ends != {les["assessment_id"]}:
        f.append(("M2", f"routes end with {sorted(ends)}; the shared assessment is {les['assessment_id']}"))
    for r in les["routes"]:
        for s in r["steps"]:
            if not s.get("prerequisite") or not s.get("exit"):
                f.append(("M3", f"{s['id']} lacks a prerequisite or exit task"))
    for r in les["routes"]:
        mins = sum(s["minutes"] for s in r["steps"])
        if mins + les["assessment_minutes"] > 150:
            f.append(("M4", f"{r['id']} takes {mins} + {les['assessment_minutes']} minutes, over 150"))
    used = {row["type"] for row in DCB["rows"]} | {"member savings", "pending", "duty officer"}
    have = {t["local"] for t in les.get("_crosswalk", XW)["terms"]}
    if used - have:
        f.append(("M5", f"assessment terms missing from the crosswalk: {sorted(used - have)}"))
    for r in les["routes"]:
        if r["teaching_institution"] == les["assessment_institution"]:
            f.append(("M6", f"{r['id']} teaches on {r['teaching_institution']}, the assessment institution"))
    ax = {a["id"] for a in les.get("accessibility", [])}
    need = {"AX-1", "AX-2", "AX-3", "AX-4"}
    if need - ax:
        f.append(("M7", f"accessibility provisions missing: {sorted(need - ax)}"))
    step_ids = {s["id"] for r in les["routes"] for s in r["steps"]} | {les["assessment_id"]}
    for a in les.get("accessibility", []):
        if not set(a["applies_to"]) <= step_ids:
            f.append(("M7", f"{a['id']} applies to unknown steps {sorted(set(a['applies_to']) - step_ids)}"))
    if "blinded" not in les["reviewer"] or "not facilitate" not in les["reviewer"]:
        f.append(("M8", "the reviewer is not blinded to route or facilitated a route"))
    return f


def flawed_lessons() -> dict:
    out = {}
    x = copy.deepcopy(LESSON); x["routes"][1]["ends_with"] = "KIT-CHECKS"; out["engineers_assessed_by_own_checks"] = x
    x = copy.deepcopy(LESSON); x["routes"][0]["teaching_institution"] = "DCB"; out["taught_on_assessment_bank"] = x
    x = copy.deepcopy(LESSON); x["_crosswalk"] = {"terms": [t for t in XW["terms"] if t["local"] != "dividend credited"]}
    out["crosswalk_gap"] = x
    x = copy.deepcopy(LESSON); x["accessibility"] = [a for a in x["accessibility"] if a["id"] != "AX-3"]
    out["no_plain_failure_messages"] = x
    x = copy.deepcopy(LESSON); x["reviewer"] = "engineer-route facilitator"; out["facilitator_marks"] = x
    return out


# ---------------------------------------------------------------- worksheets and work product
def worksheets(key: dict) -> tuple[str, str]:
    rows = FIX["rows"]
    blank = ["# Worksheet: one month of fixed-term deposits (Domestic Bank teaching fixture)", "",
             f"Opening balance: {FIX['opening']:,} CU thousands. Ledger closing: {FIX['ledger_closing']:,}. Period end 30 November 2026.", "",
             "| Row | Transaction | Type | Amount | Status | Bank owes more or less? | Running balance |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        blank.append(f"| {i} | {r['tx']} | {r['type']} | {r['amount']} | {r['status']} | | |")
    blank += ["", "Exceptions box (row, reason):", "", "Residual against the ledger:", "",
              "Evidence card: value, unit, period end, perimeter, status of each extract, lineage, owner, checker.", ""]
    b = KIT.bridge(FIX["opening"], rows)
    run, keyl = FIX["opening"], ["# Worksheet key (Domestic Bank teaching fixture)", "",
                                 "| Row | Transaction | Treatment | Signed amount | Running balance |", "|---|---|---|---|---|"]
    seen = set()
    for i, r in enumerate(rows, 1):
        if r["tx"] in seen:
            keyl.append(f"| {i} | {r['tx']} | exception: repeated export of the same transaction | 0 | {run:,} |")
            continue
        seen.add(r["tx"])
        if r["status"] != "posted":
            keyl.append(f"| {i} | {r['tx']} | exception: pending, not in the posted balance | 0 | {run:,} |")
            continue
        s = KIT.signed_amount(r)
        run += s
        keyl.append(f"| {i} | {r['tx']} | {'more' if s > 0 else 'less'} owed | {s:+,} | {run:,} |")
    keyl += ["", f"Closing {b['closing']:,}; ledger {FIX['ledger_closing']:,}; residual {KIT.residual(b['closing'], FIX['ledger_closing'])}.",
             "The card dated 31 October (opening 30 September) is rejected for November: wrong period.", ""]
    return "\n".join(blank), "\n".join(keyl)


def build_report() -> dict:
    key = dcb_key()
    return {"route_minutes": {r["id"]: sum(s["minutes"] for s in r["steps"]) for r in LESSON["routes"]},
            "stub_checks": run_checks(STUB), "reference_checks": run_checks(KIT), "dcb_key": key,
            "comparison": compare_routes(), "lesson_findings": validate_lesson(LESSON),
            "flawed": {k: [c for c, _ in validate_lesson(v)] for k, v in flawed_lessons().items()}}


def work_product(rep: dict) -> str:
    L = [f"# Mixed-cohort lesson {LESSON['lesson_id']}: {LESSON['title']}", "", f"Author: {LESSON['author']}", "",
         f"Performance objective {LESSON['objective']['id']}: {LESSON['objective']['text']}", "",
         f"Shared assessment {LESSON['assessment_id']} on the {LESSON['assessment_institution']} case, {LESSON['assessment_minutes']} minutes; {LESSON['rubric']}; marked by a {LESSON['reviewer']}.", ""]
    for r in LESSON["routes"]:
        L += [f"## {r['id']} {r['name']} ({r['cohort']}, {rep['route_minutes'][r['id']]} minutes)", "",
              "Entry prerequisites: " + "; ".join(r["entry_prerequisites"]), "",
              "| Step | Minutes | Prerequisite | Activity | Exit task |", "|---|---|---|---|---|"]
        for s in r["steps"]:
            L.append(f"| {s['id']} | {s['minutes']} | {s['prerequisite']} | {s['activity']} | {s['exit']} |")
        L.append("")
    L += ["## Accessibility", ""] + [f"- {a['id']}: {a['provision']} (applies to {', '.join(a['applies_to'])})" for a in LESSON["accessibility"]]
    L += ["", "## Validator M1-M8", "", "Findings on this lesson: " + (str(rep["lesson_findings"]) if rep["lesson_findings"] else "none"), ""]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    rep = build_report()
    (HERE / "lesson_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    b, k = worksheets(rep["dcb_key"])
    (HERE / "route_analyst").mkdir(exist_ok=True)
    (HERE / "route_analyst" / "worksheet_blank.md").write_text(b)
    (HERE / "route_analyst" / "worksheet_key.md").write_text(k)
    (HERE / "mixed_cohort_lesson_work_product.md").write_text(work_product(rep))
    print("minutes", rep["route_minutes"])
    print("stub", [c["passed"] for c in rep["stub_checks"]], "reference", [c["passed"] for c in rep["reference_checks"]])
    print("key", {k: v for k, v in rep["dcb_key"].items()})
    c = rep["comparison"]
    print("routes", json.dumps(c["routes"]), c["pass_rate_P"], c["pass_rate_T"], c["difference_points"], c["fisher_two_sided_p"], c["fisher_exact"])
    print("lesson findings", rep["lesson_findings"], "flawed", rep["flawed"])
