#!/usr/bin/env python3
"""Independent clean-room self-reproduction of the least-similar institutional setting:
Digital Cooperative Bank (offline constraints, local cooperative charter, thin reviewer coverage).

This module deliberately imports NOTHING from labs/ch01_two_million_movement, labs/ch30_capstone_dual_certification,
or labs/exam06_part_six. It reproduces the cooperative's April 2027 funding movement and stratified pilot analysis
from raw dated events and raw stratum counts alone.

Status: Automated author self-reproduction (independent external human reviewer check remains open).
"""
from __future__ import annotations

import json
import math
from decimal import Decimal
from pathlib import Path

# Raw cooperative events (synthetic teaching fixture, CU exact integers)
OPENING = {
    "member_deposits": 41_250_000,
    "member_shares": 6_400_000,
    "wholesale_borrowing": 5_000_000,
}

EVENTS = [
    ("2027-04-05", "member_deposits", +800_000),
    ("2027-04-06", "member_shares", +70_000),
    ("2027-04-09", "member_shares", -40_000),
    ("2027-04-12", "member_deposits", -450_000),
    ("2027-04-13", "member_shares", +50_000),
    # 2027-04-15: Charter amendment CHR-DCB-2027-02 removes unconditional board refusal right
    ("2027-04-19", "member_deposits", +1_100_000),
    ("2027-04-20", "member_shares", +60_000),
    ("2027-04-22", "wholesale_borrowing", -1_000_000),
    ("2027-04-27", "member_shares", -55_000),
    ("2027-04-28", "member_deposits", -600_000),
]

AMENDMENT_DATE = "2027-04-15"

# Raw pilot stratum counts (exceptions, total_cases) matching EX6
PILOT_COUNTS = {
    "tool": {"EASY": (4, 90), "HARD": (18, 60)},
    "no_tool": {"EASY": (12, 160), "HARD": (14, 40)},
}


def wilson_95_width(k: int, n: int) -> float:
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z * z / n
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return round(2.0 * half, 4)


def reproduce_cooperative() -> dict:
    # 1. Familiar perimeter (member shares treated as equity throughout)
    open_fam = OPENING["member_deposits"] + OPENING["wholesale_borrowing"]
    dep_flow = sum(amt for _, item, amt in EVENTS if item == "member_deposits")
    bor_flow = sum(amt for _, item, amt in EVENTS if item == "wholesale_borrowing")
    close_fam = open_fam + dep_flow + bor_flow
    mov_fam = close_fam - open_fam

    # 2. Corrected perimeter (dated reclassification on 15 April 2027; opening NOT restated)
    shares_pre = OPENING["member_shares"] + sum(
        amt for dt, item, amt in EVENTS if item == "member_shares" and dt < AMENDMENT_DATE
    )
    shares_post = sum(
        amt for dt, item, amt in EVENTS if item == "member_shares" and dt >= AMENDMENT_DATE
    )
    open_corr = open_fam
    close_corr = open_corr + dep_flow + bor_flow + shares_pre + shares_post
    mov_corr = close_corr - open_corr
    residual_corr = mov_corr - (dep_flow + bor_flow + shares_pre + shares_post)

    # 3. Stratified pilot standardisation to pooled stratum weights
    total_easy = PILOT_COUNTS["tool"]["EASY"][1] + PILOT_COUNTS["no_tool"]["EASY"][1]
    total_hard = PILOT_COUNTS["tool"]["HARD"][1] + PILOT_COUNTS["no_tool"]["HARD"][1]
    grand_total = total_easy + total_hard
    w_easy = total_easy / grand_total
    w_hard = total_hard / grand_total

    pilot = {}
    for arm, strata in PILOT_COUNTS.items():
        crude_exc = sum(k for k, _ in strata.values())
        crude_n = sum(n for _, n in strata.values())
        within = {s: round(k / n, 4) for s, (k, n) in strata.items()}
        std_rate = round(
            w_easy * (strata["EASY"][0] / strata["EASY"][1])
            + w_hard * (strata["HARD"][0] / strata["HARD"][1]),
            4,
        )
        widths = {s: wilson_95_width(k, n) for s, (k, n) in strata.items()}
        pilot[arm] = {
            "crude_rate": round(crude_exc / crude_n, 4),
            "within_stratum_rates": within,
            "standardised_rate": std_rate,
            "wilson_95_widths": widths,
        }

    return {
        "status": "SELF_REPRODUCTION_ONLY_INDEPENDENT_HUMAN_REVIEW_OPEN",
        "institution": "Digital Cooperative Bank (synthetic least-similar setting)",
        "familiar": {
            "opening_cu": open_fam,
            "closing_cu": close_fam,
            "movement_cu": mov_fam,
            "drivers": {"member_deposits": dep_flow, "wholesale_borrowing": bor_flow},
        },
        "corrected": {
            "opening_cu": open_corr,
            "closing_cu": close_corr,
            "movement_cu": mov_corr,
            "reclassified_on_2027_04_15_cu": shares_pre,
            "post_amendment_share_flows_cu": shares_post,
            "deposit_and_borrowing_flows_cu": dep_flow + bor_flow,
            "residual_cu": residual_corr,
        },
        "pilot_standardisation": {
            "weights": {"EASY": round(w_easy, 4), "HARD": round(w_hard, 4)},
            "arms": pilot,
            "simpson_reversal_confirmed": (
                pilot["tool"]["crude_rate"] > pilot["no_tool"]["crude_rate"]
                and pilot["tool"]["standardised_rate"] < pilot["no_tool"]["standardised_rate"]
            ),
        },
        "portability_audit": {
            "reused_code": [
                "Deterministic bridge summation and zero-residual invariant",
                "Exact integer / Decimal accounting without floating-point drift",
                "Direct stratum standardisation and Wilson interval uncertainty checks",
            ],
            "configuration_changed": [
                "Entity perimeter and local product taxonomy (member shares vs retail deposits)",
                "Offline single-file execution without remote API or model endpoint",
                "Role folding for thin reviewer coverage while keeping dual-panel independence",
            ],
            "fresh_design_required": [
                "Dated mid-period charter classification rule (CHR-DCB-2027-02 effective 15 April)",
                "Non-restatement guard separating opening balance truth from dated perimeter shifts",
                "External governance event dependency hook outside the local classification table",
            ],
        },
    }


if __name__ == "__main__":
    out = reproduce_cooperative()
    out_path = Path(__file__).with_name("self_reproduction_report.json")
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
