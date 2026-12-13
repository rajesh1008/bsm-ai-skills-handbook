#!/usr/bin/env python3
"""Work-product checks G1-G8 for the Chapter 16 instructor guide IG-MOV-01, and the guide itself.

Writes work_product_check.json and instructor_guide_work_product.md from lab_report.json and the fixtures.
Run: python3 labs/ch16_curriculum_design/guide_validator.py"""
import json
from pathlib import Path

import curriculum as CU

HERE = Path(__file__).resolve().parent


def checks():
    a = CU.run_all()
    D = CU.load()
    c = D["curriculum"]
    gr = a["guided_repair"]
    w = {}
    w["G1 worked example shows D1-D7, each with the rejected alternative, the reason and the evidence"] = a["worked_example"]["all_visible"]
    w["G2 worked example closes exactly and is released only on fresh sources"] = a["worked_example"]["closes"] and a["worked_example"]["decision"] == "RELEASE"
    counts = [g["hint_count"] for g in gr]
    w["G3 hints fade strictly at every guided repair and end at zero"] = all(x > y for x, y in zip(counts, counts[1:])) and counts[-1] == 0
    w["G4 every planted defect is visible as shown and repaired to a zero residual; the stale case holds"] = all(
        (g["residual_as_shown"] != 0 or g["planted"] == "STALE") and g["residual_repaired"] == 0 for g in gr) and [g["case_id"] for g in gr if g["decision"] == "HOLD"] == ["GR-4"]
    iv = c["independent_variants"][0]
    w["G5 the independent test changes entity, side and unit and carries no hints"] = {"entity", "side", "unit"} <= set(iv["changes"]) and iv["hints"] == [] and a["variants"]["IV-XBG-01"]["residual"] == 0
    dom = a["settings"]["DOM"]["schedule"]
    per_mod = {}
    for r in dom["rows"]:
        if r["status"] in ("OK", "STRETCHED"):
            per_mod.setdefault(r["module"], []).append(r["actual"])
    w["G6 Domestic Bank retrieval is cumulative with expanding delays for every module"] = all(len(v) == 3 and v == sorted(v) and len(set(v)) == 3 for v in per_mod.values()) and len(per_mod) == 5 and any(len(m) > 1 for m in dom["quizzes"].values())
    s = c["remediation"]["sign"]
    w["G7 the sign-error route covers SIGN-P, SIGN-O and SIGN-D, ends on a fresh variant and a delayed check"] = (
        set(s["codes"]) == {"SIGN-P", "SIGN-O", "SIGN-D"} and set(s["contrast"]) == set(s["codes"]) and [x["step"] for x in s["steps"]][-2:] == ["R4", "R5"]
        and all(r["routes"][0]["route"] == "SIGN" for r in a["remediation"].values() if "D2" in r["missed"]))
    w["G8 every institution fits its time budget after recorded adjustments"] = all(v["budget_adjusted"]["fits"] for v in a["settings"].values())
    return w, a, c


def main():
    w, a, c = checks()
    (HERE / "work_product_check.json").write_text(json.dumps(w, indent=1))
    rows = "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in w.items())
    steps = "\n".join(f"| {s['decision']} | {s['chosen']} | {s['rejected']} | {s['evidence']} |" for s in c["worked_example"]["steps"])
    fades = "\n".join(f"| {g['case_id']} | {g['planted']} ({g['planted_decision']}) | {', '.join(g['hints']) or 'none'} | {g['residual_as_shown']:,} | {g['residual_repaired']:,} | {g['decision']} |" for g in a["guided_repair"])
    st = "\n".join(f"| {k} | {', '.join(v['hints']) or 'none'} | {v['mean_pct']} | {v['pass_count']} of 12 |" for k, v in a["stages"].items() if k != "BD-1")
    sett = "\n".join(f"| {v['name']} | {v['budget']['needed']} / {v['budget']['available']} | {v['min_panels_to_fit']} | {v['budget_adjusted']['slack']} | "
                     f"{v['schedule']['counts']['OK']} OK, {v['schedule']['counts']['STRETCHED']} stretched, {v['schedule']['counts']['MERGED']} merged |" for v in a["settings"].values())
    rem = "\n".join(f"| {k} | {', '.join(v['missed'])} | {'; '.join((r['route'] + ' ' + (r.get('code') or '')).strip() for r in v['routes'])} |" for k, v in a["remediation"].items())
    md = f"""# Work product: instructor guide IG-MOV-01

Skill: explain and release a balance movement. Sequence: worked example, guided repair with fading hints, blind diagnosis,
independent variant with no scaffolding, case defence. Institutions: Domestic Bank, Cross-Border Group, Digital Cooperative Bank.
Owner: learning lead for treasury analytics. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
{rows}

## Worked example WE-DOM-01 (CU thousands; movement {a['worked_example']['movement']:,}, residual {a['worked_example']['residual']})
| Decision | Chosen | Rejected | Evidence |
|---|---|---|---|
{steps}

## Guided repair and fading
| Case | Planted defect | Hints | Residual as shown | Residual repaired | Decision |
|---|---|---|---:|---:|---|
{fades}

## Cohort DOM-2027-Q1 by stage (pass rule: 6 of 7 with D2 and D7 correct)
| Stage | Hints | Mean % | Passing |
|---|---|---:|---:|
{st}

## Remediation after the independent test
| Learner | Missed | Routes |
|---|---|---|
{rem}

## Institutions
| Institution | Minutes needed / available | Panels needed | Slack after adjustment | Retrieval slots |
|---|---|---:|---:|---|
{sett}

Rule for the instructor: certify only on the independent variant, with every hint card collected and the surface changed.
"""
    (HERE / "instructor_guide_work_product.md").write_text(md)
    print(json.dumps(w, indent=1))


if __name__ == "__main__":
    main()
