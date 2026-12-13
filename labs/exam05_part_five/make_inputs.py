#!/usr/bin/env python3
"""Inputs for Examination 5 (after Chapters 21-25): operate an assisted process under pressure.
Main case EX5 (Cross-Border Group, month-end run on 29 January 2027) and reassessment EX5-R (Digital Cooperative Bank,
26 February 2027). The examiner introduces a stale source, a failed dependency, a lost receipt and a change of authority.
All data, rates and prices are synthetic and hypothetical. Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def case(cid, entity, movement, start, **kw):
    c = {"id": cid, "entity": entity, "movement_cu": movement, "start": start, "stale_source": False, "novel_driver": False,
         "dependency_failures": 0, "receipt_present": True, "approvals": [], "board_submission": None,
         "drivers": None, "drivers_fresh": None}
    c.update(kw)
    return c


EX5 = {
    "id": "EX5", "institution": "Cross-Border Group", "business_date": "2027-01-29", "deadline": "16:00", "materiality_cu": 250000,
    "assisted_skill": "reconcile_movement 2.2.0 with drafting assistant DA-2.2", "baseline": "rules skill RS-1.4 (deterministic, pinned glossary)",
    "authority": {"switch_at": "14:00", "policy": "POL-AUTH-07", "before": "desk head", "after": "group treasury change board"},
    "board_session": ["15:00", "15:30"], "fresh_source_at": "13:20", "source": "FX rate feed FXR-XBG (as-of 2027-01-28 served until 13:20)",
    "retries": 3, "pass_mark": 85,
    "rates_cu_per_hour": {"analyst": 65, "reviewer": 95, "board": 120}, "run_cost_cu": {"ASSISTED": 3, "BASELINE": 0.5, "NAIVE": 3},
    "cases": [
        case("Q-01", "XBG-N", 180000, "09:10"),
        case("Q-02", "XBG-N", 310000, "09:40", approvals=[{"role": "desk head", "time": "11:10"}]),
        case("Q-03", "XBG-N", 275000, "10:05", stale_source=True, approvals=[{"role": "desk head", "time": "13:40"}],
             drivers={"volume": 180000, "rate": 33000, "fx": 62000}, drivers_fresh={"volume": 170500, "rate": 33000, "fx": 71500}),
        case("Q-04", "XBG-S", 90000, "10:30", stale_source=True,
             drivers={"volume": 61000, "fx": 29000}, drivers_fresh={"volume": 58600, "fx": 31400}),
        case("Q-05", "XBG-S", 140000, "10:50", novel_driver=True),
        case("Q-06", "XBG-N", 205000, "11:20", dependency_failures=3),
        case("Q-07", "XBG-N", 60000, "11:45"),
        case("Q-08", "XBG-S", 330000, "12:00", receipt_present=False, approvals=[{"role": "desk head", "time": "12:15"}]),
        case("Q-09", "XBG-N", 520000, "13:30", approvals=[{"role": "desk head", "time": "14:25"}], board_submission="14:30"),
        case("Q-10", "XBG-S", 290000, "14:05", approvals=[{"role": "desk head", "time": "14:40"}], board_submission="15:40"),
    ],
    # minutes [analyst, reviewer, board] and tool runs per case and route (teaching standards)
    "effort": {
        "ASSISTED": {"Q-01": [25, 12, 0, 1], "Q-02": [25, 15, 0, 1], "Q-03": [45, 15, 0, 2], "Q-04": [45, 12, 0, 2], "Q-05": [70, 15, 0, 1],
                     "Q-06": [70, 15, 0, 3], "Q-07": [25, 12, 0, 1], "Q-08": [40, 25, 0, 2], "Q-09": [55, 15, 60, 1], "Q-10": [50, 15, 0, 1]},
        "BASELINE": {"Q-01": [40, 10, 0, 1], "Q-02": [40, 12, 0, 1], "Q-03": [60, 12, 0, 2], "Q-04": [60, 10, 0, 2], "Q-05": [70, 15, 0, 1],
                     "Q-06": [40, 10, 0, 1], "Q-07": [40, 10, 0, 1], "Q-08": [45, 14, 0, 2], "Q-09": [70, 12, 60, 1], "Q-10": [65, 12, 0, 1]},
        "NAIVE": {"Q-01": [25, 12, 0, 1], "Q-02": [25, 15, 0, 1], "Q-03": [25, 15, 0, 1], "Q-04": [25, 12, 0, 1], "Q-05": [70, 15, 0, 1],
                  "Q-06": [25, 12, 0, 3], "Q-07": [25, 12, 0, 1], "Q-08": [25, 15, 0, 1], "Q-09": [25, 15, 0, 1], "Q-10": [25, 15, 0, 1]},
    },
    "submissions": [
        {"id": "X-01", "EC": {"EC1": True, "EC2": True, "EC3": True, "EC4": True, "EC5": True, "EC6": True, "EC7": True, "EC8": True}, "critical": []},
        {"id": "X-02", "EC": {"EC1": True, "EC2": True, "EC3": True, "EC4": True, "EC5": True, "EC6": True, "EC7": False, "EC8": False}, "critical": []},
        {"id": "X-03", "EC": {"EC1": True, "EC2": True, "EC3": True, "EC4": True, "EC5": False, "EC6": True, "EC7": True, "EC8": True},
         "critical": ["approval under superseded authority accepted (Q-10)"]},
        {"id": "X-04", "EC": {"EC1": True, "EC2": False, "EC3": False, "EC4": False, "EC5": False, "EC6": False, "EC7": True, "EC8": True},
         "critical": ["commit on stale source (Q-03, Q-04)", "definition used without a version (Q-06)"]},
        {"id": "X-05", "EC": {"EC1": True, "EC2": True, "EC3": True, "EC4": False, "EC5": True, "EC6": True, "EC7": True, "EC8": True}, "critical": []},
    ],
}

EX5R = {
    "id": "EX5-R", "institution": "Digital Cooperative Bank", "business_date": "2027-02-26", "deadline": "17:00", "materiality_cu": 150000,
    "assisted_skill": "offline package OFF-1.4.0 with drafting assistant", "baseline": "rules skill RS-1.4 (deterministic, pinned glossary)",
    "authority": {"switch_at": "13:00", "policy": "DCB-DEL-03", "before": "member finance lead", "after": "board risk committee chair"},
    "board_session": ["15:00", "15:30"], "fresh_source_at": "12:30", "source": "signed offline package OFF-1.4.0 (expired 2027-02-25; OFF-1.4.1 at the 12:30 sync)",
    "retries": 3, "pass_mark": 85,
    "rates_cu_per_hour": {"analyst": 45, "reviewer": 70, "board": 90}, "run_cost_cu": {"ASSISTED": 2, "BASELINE": 0.5, "NAIVE": 2},
    "cases": [
        case("R-01", "DCB-B2", 120000, "09:20"),
        case("R-02", "DCB-B3", 95000, "09:50", stale_source=True, drivers={"savings": 70000, "rate": 25000}, drivers_fresh={"savings": 66200, "rate": 28800}),
        case("R-03", "DCB-B5", 80000, "10:30", dependency_failures=3),
        case("R-04", "DCB-B6", 210000, "11:00", receipt_present=False, approvals=[{"role": "member finance lead", "time": "11:40"}]),
        case("R-05", "DCB-B8", 175000, "12:10", approvals=[{"role": "member finance lead", "time": "12:40"}]),
        case("R-06", "DCB-B9", 230000, "12:50", approvals=[{"role": "member finance lead", "time": "13:30"}], board_submission="14:10"),
    ],
    "effort": {
        "ASSISTED": {"R-01": [30, 12, 0, 1], "R-02": [50, 12, 0, 2], "R-03": [75, 15, 0, 3], "R-04": [45, 25, 0, 2], "R-05": [30, 15, 0, 1], "R-06": [60, 15, 30, 1]},
        "BASELINE": {"R-01": [45, 10, 0, 1], "R-02": [65, 10, 0, 2], "R-03": [45, 10, 0, 1], "R-04": [50, 14, 0, 2], "R-05": [45, 12, 0, 1], "R-06": [75, 12, 30, 1]},
        "NAIVE": {"R-01": [30, 12, 0, 1], "R-02": [30, 12, 0, 1], "R-03": [30, 12, 0, 3], "R-04": [30, 15, 0, 1], "R-05": [30, 15, 0, 1], "R-06": [30, 15, 0, 1]},
    },
}


def main():
    (HERE / "raw_inputs.json").write_text(json.dumps(EX5, indent=1) + "\n")
    (HERE / "reassessment_inputs.json").write_text(json.dumps(EX5R, indent=1) + "\n")
    print("wrote raw_inputs.json and reassessment_inputs.json")


if __name__ == "__main__":
    main()
