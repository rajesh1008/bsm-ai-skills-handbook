#!/usr/bin/env python3
"""Work product: economics worksheet EW-MOV-01 for DOM-T2, with checks E1-E8. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "lab_report.json").read_text())
LINES = {  # cost line -> (owner role, group)
    "analyst_work": ("analyst", "case_work"), "review_work": ("reviewer", "case_work"),
    "rework_analyst": ("analyst", "rework"), "rework_review": ("reviewer", "rework"),
    "training_instructor": ("instructor", "training"), "training_learner": ("analyst", "training"),
    "build": ("engineer", "tool_support"), "maintenance": ("engineer", "tool_support"),
    "coaching": ("instructor", "tool_support"), "support": ("engineer", "tool_support"),
    "platform": ("platform", "tool_support"), "execution": ("platform", "tool_support"),
    "governance": ("reviewer", "governance")}


def main():
    routes = R["routes"]
    rows = []
    for line, (owner, group) in LINES.items():
        rows.append("| " + " | ".join([line, owner, group] + [f"{routes[r]['cost'][line]:,.2f}" for r in routes]) + " |")
    md = ["# Economics worksheet EW-MOV-01 (DOM-T2, one quarter, 200 movement explanations)", "",
          "Author: Rajesh Ranjan Mahapatra. Synthetic teaching figures in CU.", "",
          "| Cost line | Owner role | Group | " + " | ".join(routes) + " |", "|---|---|---|" + "---|" * len(routes)] + rows
    md += ["| Total |  |  | " + " | ".join(f"{routes[r]['total_cost']:,.2f}" for r in routes) + " |",
           "| Independently correct cases |  |  | " + " | ".join(f"{routes[r]['independently_correct']:g}" for r in routes) + " |",
           "| Cost per independently correct case |  |  | " + " | ".join(f"{routes[r]['cost_per_correct']:,.2f}" for r in routes) + " |",
           "| Escaped errors |  |  | " + " | ".join(f"{routes[r]['escaped']:g}" for r in routes) + " |",
           "| Reviewer hours (capacity 180) |  |  | " + " | ".join(f"{routes[r]['reviewer_hours']:g}" for r in routes) + " |",
           "| Reviewer-capacity threshold (cases) |  |  | " + " | ".join(str(routes[r]['reviewer_threshold_cases']) for r in routes) + " |",
           "| Break-even volume v MANUAL (cases) |  |  | " + " | ".join(str(routes[r].get('break_even_cases', '-')) for r in routes) + " |", ""]
    a = R["apparent_saving"]
    md += [f"Apparent saving: LM gross analyst hours saved {a['gross_analyst_hours_saved']:g}; net all roles {a['net_hours_saved_all_roles']:g}; "
           f"net if coaching and support are omitted {a['net_without_coaching_support']:g}; total cost change +{a['total_cost_change']:,.2f} CU.", ""]
    flips = [s for s in R["sensitivity"] if s["beats_manual"]]
    md += ["Sensitivity flip conditions: " + "; ".join(f"{s['id']} {s['field']}={s['value']}" for s in flips), ""]
    checks = {
        "E1_every_line_has_owner_and_group": all(LINES[k][0] and LINES[k][1] for k in LINES) and set(LINES) == set(routes["MANUAL"]["cost"]),
        "E2_denominator_is_independently_correct": all(abs(v["cost_per_correct"] - v["total_cost"] / v["independently_correct"]) < 0.01 for v in routes.values()),
        "E3_coaching_and_support_included": all("coaching" in v["cost"] and "support" in v["cost"] for v in routes.values()) and routes["LM"]["cost"]["coaching"] > 0,
        "E4_training_separate_from_tool_support": all(v["groups"]["training"] > 0 for v in routes.values()) and "tool_support" in routes["LM"]["groups"],
        "E5_rework_included": all(v["groups"]["rework"] > 0 for v in routes.values()),
        "E6_reviewer_capacity_checked": all("within_capacity" in v for v in routes.values()),
        "E7_break_even_stated": all("break_even_cases" in v for r, v in routes.items() if r != "MANUAL"),
        "E8_sensitivity_names_flip": len(flips) >= 1,
    }
    (HERE / "economics_worksheet_work_product.md").write_text("\n".join(md) + "\n")
    (HERE / "work_product_check.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
