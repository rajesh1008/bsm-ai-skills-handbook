#!/usr/bin/env python3
"""Chapter 12 work product: validate the definition retriever against checks W1-W8 and write
definition_retriever_work_product.md and work_product_check.json."""
import json
from pathlib import Path

import retriever as RT

HERE = Path(__file__).resolve().parent


def checks():
    a, b = RT.run_all(), RT.run_all()
    q = a["queries"]
    answers = [t["answer"] for t in q.values() if t["answer"]]
    docs, _ = RT.load_corpus(include_setting=True)
    w = {}
    w["W1 every answer cites definition ID, document ID and version"] = all(x["def_id"] and x["doc_id"] and x["version"] for x in answers)
    w["W2 a superseded version is returned only for a date inside its effective range (Q2)"] = (
        q["Q2"]["answer"]["def_id"] == "DEF-DOM-EXP-v3" and all(x["def_id"] != "DEF-DOM-EXP-v3" for k, t in q.items() if k != "Q2" for x in [t["answer"] or {"def_id": ""}]))
    w["W3 another entity's definition is never returned (Q6 abstains)"] = q["Q6"]["decision"] == "NO_MATCH" and all(
        t["answer"]["entity"] == k_ent for t, k_ent in [(q[k], e) for k, e in (("Q1", "DOM"), ("Q4", "XBG-N"), ("Q9", "DCB"))])
    w["W4 the numerical report is never returned as a definition (Q8)"] = all(x["def_id"] != "TXT-DOM-RPT-11" for x in answers)
    w["W5 the informational note is surfaced only as a warning (Q7)"] = (
        q["Q7"]["answer"]["def_id"] == "DEF-DOM-EXP-v4" and any(x["def_id"] == "NOTE-DOM-17" for x in q["Q7"]["warnings"]))
    w["W6 equally applicable definitions require a follow-up (Q3)"] = q["Q3"]["decision"] == "FOLLOW_UP"
    w["W7 no effective definition gives NO_MATCH (Q5)"] = q["Q5"]["decision"] == "NO_MATCH"
    w["W8 deterministic: two runs give identical traces"] = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    return w, a


def main():
    w, a = checks()
    (HERE / "work_product_check.json").write_text(json.dumps(w, indent=1))
    rows = "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in w.items())
    qrows = "\n".join(f"| {k} | {t['decision']} | {(t['answer'] or {}).get('def_id', '-')} | {a['naive'][k]['def_id']} |" for k, t in a["queries"].items())
    md = f"""# Work product: definition retriever DR-EXP-01

Tool: labs/ch12_definition_retriever/retriever.py. Corpus: five documents (DOC-1 to DOC-5) plus the cooperative
bank's offline glossary. Owner: Treasury data office. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
{rows}

## Queries
| Query | Decision | Answer | Similarity-only baseline |
|---|---|---|---|
{qrows}
"""
    (HERE / "definition_retriever_work_product.md").write_text(md)
    print(json.dumps(w, indent=1))


if __name__ == "__main__":
    main()
