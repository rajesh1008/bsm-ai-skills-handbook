#!/usr/bin/env python3
"""Chapter 9 work product: the evidence card, with its metric card, rendered for review and checked by E1-E8.

Writes evidence_card_work_product.md and work_product_check.json (reference card plus five flawed variants).
Run: python3 labs/ch09_evidence_card/evidence_card_wp.py
"""
import json
from pathlib import Path

import evidence as EV

HERE = Path(__file__).resolve().parent


def render(card: dict) -> str:
    m = EV.CARDS[card["metric_id"]]
    L = [f"# Evidence card {card['card_id']}", "", f"Claim: {card['claim']}", "",
         "## Metric card", "", "| Field | Value |", "|---|---|"]
    for f in ("metric_id", "version", "name", "formula", "denominator", "sign", "population", "perimeter", "clock", "owner", "unit"):
        L.append(f"| {f} | {m.get(f) if m.get(f) is not None else 'none (not a ratio)'} |")
    L += ["", "## Evidence", "", "| Field | Value |", "|---|---|"]
    for f in ("value", "unit", "period_end", "perimeter", "owner", "prepared_by", "checked_by"):
        L.append(f"| {f} | {card[f]} |")
    for role, x in card["extracts"].items():
        e = EV.EXTRACTS[x]
        L.append(f"| {role} extract | {x}: as of {e['as_of_date']}, extracted {e['extracted_at']}, {e['status']}, "
                 f"{e['perimeter']}, {e['source_system']}, {e['sign_convention']} |")
    L += ["", "## Lineage", "", "| Step | Inputs | Operation | Detail | Output |", "|---|---|---|---|---|"]
    for s in card["lineage"]:
        L.append(f"| {s['step']} | {', '.join(s['inputs'])} | {s['operation']} | {s['detail']} | {s['output']} |")
    fs = EV.validate_card(card)
    L += ["", "## Checks E1-E8", ""]
    for c, d in EV.CHECKS.items():
        hit = [x[1] for x in fs if x[0] == c]
        L.append(f"- {c} {'FAIL: ' + '; '.join(hit) if hit else 'pass'} ({d})")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ref = EV.reference_card()
    (HERE / "evidence_card_work_product.md").write_text(render(ref))
    check = {"reference": EV.validate_card(ref),
             "flawed": {k: EV.validate_card(v) for k, v in EV.flawed_cards().items()}}
    (HERE / "work_product_check.json").write_text(json.dumps(check, indent=1) + "\n")
    print("reference:", check["reference"])
    for k, v in check["flawed"].items():
        print(k, v)
