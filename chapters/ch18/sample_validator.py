#!/usr/bin/env python3
"""Work-product checks M1-M8 for marked sample MS-MOV-01. Writes work_product_check.json and
marked_sample_work_product.md. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

import reliability as RL

HERE = Path(__file__).resolve().parent


def checks():
    D = RL.load()
    rep = RL.run_all()
    marks = D["marks"]
    ids = [r["id"] for r in D["responses"]["responses"]]
    names = set(D["custody"]["key"].values())
    texts = " ".join(r["text"] for r in D["responses"]["responses"])
    levels_anchored = {a["level"] for a in D["rubric"]["versions"]["1.0"]["anchors"]}
    log = marks["log"]
    adj_ids = {a["response"] for a in rep["adjudications"]}
    return {
        "M1 every response double-marked by two named reviewers": all(m["REV-A"] is not None and m["REV-B"] is not None for m in marks["marks"]) and len(marks["marks"]) == len(ids),
        "M2 marking blind (no reviewer saw the other's mark; orders differ)": all(not e["saw_other_mark"] for e in log) and [e["response"] for e in log if e["reviewer"] == "REV-A" and e["order"] == 1] != [e["response"] for e in log if e["reviewer"] == "REV-B" and e["order"] == 1],
        "M3 responses anonymised (no learner identifier in the reviewer packet)": not any(n in texts for n in names),
        "M4 anchors cover every level of the scale": levels_anchored == {0, 1, 2, 3},
        "M5 agreement matrix sums to the sample size": sum(map(sum, rep["overall"]["matrix"])) == len(ids),
        "M6 raw and chance-adjusted agreement reported with expected agreement and skew": all(rep["overall"][k] is not None for k in ("po", "pe", "kappa")) and all("prevalence_index" in rep["binary"][i] for i in ("DOM", "XBG", "DCB")),
        "M7 every meaningful disagreement adjudicated with original marks retained": adj_ids == {d["response"] for d in rep["disagreements"] if d["meaningful"]} and all(set(a["original"]) == {"REV-A", "REV-B"} for a in rep["adjudications"]),
        "M8 rubric version recorded on every mark": all(e["rubric_version"] == marks["rubric_version"] for e in log),
    }


def write():
    c = checks()
    rep = RL.run_all()
    (HERE / "work_product_check.json").write_text(json.dumps(c, indent=2) + "\n")
    o = rep["overall"]
    lines = ["# Marked sample MS-MOV-01 (rubric RR-MOV-01 v1.0)", "",
             "Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixture.", "",
             f"Responses: {o['n']} anonymised (eight each from Domestic Bank, Cross-Border Group and Digital Cooperative Bank). Reviewers REV-A and REV-B, blind. Adjudicator REV-C.", "",
             f"Exact agreement {o['agreements']}/{o['n']} (po {o['po']}); expected {o['pe']}; kappa {o['kappa']}; linear weighted {o['kappa_linear']}; quadratic weighted {o['kappa_quadratic']}.", "",
             "| Institution | Agreements | po | pe | kappa | adequacy kappa | prevalence index |", "|---|---|---|---|---|---|---|"]
    for i in ("DOM", "XBG", "DCB"):
        b = rep["by_institution"][i]
        lines.append(f"| {i} | {b['agreements']}/{b['n']} | {b['po']} | {b['pe']} | {b['kappa']} | {rep['binary'][i]['kappa'] if rep['binary'][i]['kappa'] is not None else 'undefined'} | {rep['binary'][i]['prevalence_index']} |")
    lines += ["", "| Adjudication | Response | Original A/B | Evidence check | Final | Verdict A / B |", "|---|---|---|---|---|---|"]
    for a in rep["adjudications"]:
        ch = a["check"]
        lines.append(f"| {a['id']} | {a['response']} | {a['original']['REV-A']}/{a['original']['REV-B']} | {a['disputed_evidence']}: registered {ch['in_register']}, fresh {ch['fresh']}, reconciles {ch['reconciles']} | {a['final']} ({a['clause']}) | {a['verdict']['REV-A']} / {a['verdict']['REV-B']} |")
    lines += ["", "Checks:"] + [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in c.items()]
    (HERE / "marked_sample_work_product.md").write_text("\n".join(lines) + "\n")
    return c


if __name__ == "__main__":
    c = write()
    print(sum(c.values()), "of", len(c), "checks pass")
    raise SystemExit(0 if all(c.values()) else 1)
