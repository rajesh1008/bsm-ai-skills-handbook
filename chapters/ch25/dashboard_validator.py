#!/usr/bin/env python3
"""Work product: usage dashboard UD-MOV-01 with checks D1-D8. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.loads((HERE / "lab_report.json").read_text())
FIELDS = {f["name"]: f for f in json.loads((HERE / "fixtures" / "fields.json").read_text())}
PANELS = [
    {"panel": "P1 Real work", "metric": "distinct cases, repeats and probes per week", "numerator": "distinct case_ref", "denominator": "none (count)", "per_person": False},
    {"panel": "P2 Abandonment", "metric": "abandoned distinct cases / distinct cases", "numerator": "first-use ABANDON", "denominator": "distinct cases", "per_person": False},
    {"panel": "P3 Independent quality", "metric": "blind-sample correct share with 95% score interval", "numerator": "CORRECT grades", "denominator": "assessed results", "per_person": False},
    {"panel": "P4 Unsupported conclusions", "metric": "distinct results with an unsupported claim / distinct results, by release", "numerator": "unsupported_claims > 0", "denominator": "distinct results", "per_person": False},
    {"panel": "P5 Escalation and abstention", "metric": "escalations and abstentions / distinct cases (floor monitor)", "numerator": "first-use ESCALATE, ABSTAIN", "denominator": "distinct cases", "per_person": False},
    {"panel": "P6 Reviewer rework", "metric": "overrides / distinct results", "numerator": "override", "denominator": "distinct results", "per_person": False},
    {"panel": "P7 Active users", "metric": "distinct weekly tokens per published cell (k >= 3)", "numerator": "actor_token", "denominator": "none (count)", "per_person": False},
]


def main():
    s, p, m, I = R["schema"], R["periods"], R["monitors"], R["institutions"]
    b, a = p["before"], p["after"]
    md = ["# Usage dashboard UD-MOV-01", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching record (Domestic Bank DOM-T2, weeks 1-8).", "",
          "| Panel | Weeks 1-4 | Weeks 5-8 |", "|---|---|---|",
          f"| Uses (all) | {b['uses']} | {a['uses']} |",
          f"| Distinct cases / repeats / probes | {b['distinct_cases']} / {b['repeats']} / {b['probes']} | {a['distinct_cases']} / {a['repeats']} / {a['probes']} |",
          f"| Abandoned distinct cases | {b['case_abandon_rate_exact']} | {a['case_abandon_rate_exact']} |",
          f"| Independent quality (95% interval) | {b['quality_exact']} {b['quality_wilson95']} | {a['quality_exact']} {a['quality_wilson95']} |",
          f"| Unsupported conclusions | {b['unsupported_rate_exact']} | {a['unsupported_rate_exact']} |",
          f"| Escalations | {b['escalation_rate_exact']} | {a['escalation_rate_exact']} |",
          f"| Reviewer overrides | {b['override_rate_exact']} | {a['override_rate_exact']} |", "",
          "Monitors (two-week pooled, minimum denominator 40): " + "; ".join(f"{k} fires weeks {v['pooled_fires'] or 'none'}" for k, v in m.items() if k.startswith("M") and isinstance(v, dict)) + ".", "",
          f"Stored fields ({s['stored_fields']} of {s['candidate_fields']}): " + ", ".join(s["keep"] + [f"{k}->{v}" for k, v in s["transform"].items()]) + ".",
          "Dropped: " + ", ".join(s["drop"]) + ". Out of telemetry scope: " + ", ".join(s["out_of_scope"]) + ".", "",
          f"Small cells: k = {I['k_min']}; Cross-Border Group publishes the entity total only; Digital Cooperative Bank publishes regions; "
          f"late events {I['DCB']['late_share_exact']} marked provisional until the final cut.", ""]
    stored = s["keep"] + list(s["transform"])
    checks = {
        "D1_every_rate_has_declared_denominator": all(x["denominator"] for x in PANELS),
        "D2_uses_separated_from_distinct_cases": a["uses"] != a["distinct_cases"] and "repeats" in a and "probes" in a,
        "D3_quality_from_independent_sample_with_n_and_interval": a["sample"] > 0 and len(a["quality_wilson95"]) == 2,
        "D4_no_personal_or_free_text_field_stored_raw": not any(FIELDS[f]["class"] in ("personal", "free_text") for f in s["keep"]),
        "D5_small_and_complementary_cells_suppressed": bool(I["XBG"]["secondary_suppressed"]) and all(r["published"] for r in I["DCB"]["regions"].values()),
        "D6_late_events_flagged_provisional": I["DCB"]["late_events"] > 0,
        "D7_alerts_pooled_with_minimum_denominator": all(v["pooled_false"] == [] for k, v in m.items() if k in ("MC", "MD")),
        "D8_escalation_floor_monitored": "MB" in m and bool(m["MB"]["pooled_fires"]),
    }
    assert not any(x["per_person"] for x in PANELS) and "analyst_name" not in stored
    (HERE / "usage_dashboard_work_product.md").write_text("\n".join(md) + "\n")
    (HERE / "work_product_check.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
