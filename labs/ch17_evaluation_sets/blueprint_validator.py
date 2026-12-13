#!/usr/bin/env python3
"""Work-product checks B1-B8 for the Chapter 17 assessment blueprint AB-MOV-01, and the blueprint itself.

Writes work_product_check.json and assessment_blueprint_work_product.md. Run: python3 labs/ch17_evaluation_sets/blueprint_validator.py"""
import json
from pathlib import Path

import blueprint as BP

HERE = Path(__file__).resolve().parent
CH16 = HERE.parent / "ch16_curriculum_design" / "fixtures" / "curriculum.json"


def checks():
    a = BP.run_all()
    D = BP.load()
    bp = D["blueprint"]
    items = {i["id"]: i for i in D["items"]["items"]}
    reserved = {f["id"] for f in D["families"]["families"] if f["reserved"]}
    exposed_ids = {x["id"] for x in D["exposure"]["artefacts"]}
    v1 = bp["transfer_v1"]
    w = {}
    w["B1 five components with weights summing to 100"] = set(bp["weights"]) == {"RECALL", "IMPLEMENTATION", "FAILURE_DIAGNOSIS", "TRANSFER", "COACHING"} and sum(bp["weights"].values()) == 100
    w["B2 every component has at least two items and each item's component matches its slot"] = all(len(v) >= 2 and all(items[x]["component"] == k for x in v) for k, v in dict(bp["fixed"], TRANSFER=v1).items())
    w["B3 every transfer item comes from a reserved family that no exposed artefact uses"] = all(items[x]["family"] in reserved for x in v1) and not any(x["family"] in reserved for x in D["exposure"]["artefacts"])
    w["B4 the transfer set has zero leaks under L1-L4"] = a["transfer_leaks"]["v1"] == {}
    w["B5 every transfer and diagnosis item carries a hidden perturbation and the transfer set covers all six"] = (
        all(items[x]["hidden"] for x in v1 + bp["fixed"]["FAILURE_DIAGNOSIS"]) and a["coverage"]["v1"] == sorted(bp["required_perturbations"]))
    w["B6 workflow quality is scored separately and gates grades A and B"] = all("workflow" in r for r in bp["grade_rules"]["generalisation"][:2]) and "workflow" not in bp["weights"]
    g = a["grid"]["v1|generalisation"]
    w["B7 no candidate earns A without at least 80% on unexposed transfer, and memorisers cannot reach B"] = all(
        a["candidates"][k]["v1"]["transfer_pct"] >= 80 for k, v in g.items() if v == "A") and all(g[k] in ("C", "NOT_YET") for k, c in
        ((c["id"], c) for c in D["candidates"]["candidates"]) if c["memorises"])
    ch16 = json.loads(CH16.read_text())
    taught = [ch16["worked_example"]["case_id"], ch16["blind_diagnosis"]["case_id"]] + [x["case_id"] for x in ch16["guided_repair"] + ch16["independent_variants"]]
    w["B8 every Chapter 16 teaching case is in the exposure register"] = set(taught) <= exposed_ids
    return w, a, D


def main():
    w, a, D = checks()
    (HERE / "work_product_check.json").write_text(json.dumps(w, indent=1))
    bp = D["blueprint"]
    items = {i["id"]: i for i in D["items"]["items"]}
    rows = "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in w.items())
    comp = "\n".join(f"| {k} | {bp['weights'][k]} | {', '.join(v)} |" for k, v in dict(bp["fixed"], TRANSFER=bp["transfer_v1"]).items())
    tr = "\n".join(f"| {x} | {items[x]['family']} | {', '.join(items[x]['hidden'])} | {', '.join(a['leaks'][x]['rules']) or 'none'} |" for x in bp["transfer_v0"] + [y for y in bp["transfer_v1"] if y not in bp["transfer_v0"]])
    cand = "\n".join(f"| {k} | {v['profile']} | {v['quiz_correct']}/{v['quiz_of']} | {v['v0']['total']} ({v['v0']['grade_naive']}) | {v['v1']['total']}, transfer {v['v1']['transfer_pct']}%, workflow {v['v1']['workflow']}/5 ({v['v1']['grade_generalisation']}) |"
                     for k, v in a["candidates"].items())
    md = f"""# Work product: assessment blueprint AB-MOV-01

Skill: explain and release a balance movement. Components: recall, implementation, failure diagnosis, independent transfer
and coaching, with workflow quality reported separately. Reserved families: F6 and F8. Owner: assessment lead for treasury
analytics. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
{rows}

## Components (v1, {a['minutes']['v1']} minutes)
| Component | Weight | Items |
|---|---:|---|
{comp}

## Transfer candidates: draft v0 and replacements
| Item | Family | Hidden perturbations | Leak rules |
|---|---|---|---|
{tr}

## Candidates
| Candidate | Profile | Ten quizzes | Draft v0, naive rule | Clean v1, generalisation rule |
|---|---|---|---|---|
{cand}

Grade A requires a total of at least 85, at least 80% on the unexposed transfer set and four of five workflow checks.
"""
    (HERE / "assessment_blueprint_work_product.md").write_text(md)
    print(json.dumps(w, indent=1))


if __name__ == "__main__":
    main()
