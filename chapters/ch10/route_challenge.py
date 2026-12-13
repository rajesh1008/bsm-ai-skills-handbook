#!/usr/bin/env python3
"""Chapter 10 acceptance challenge: test two learning routes using the same performance objective.

Four proposed evaluation designs (D1-D4) for comparing ROUTE-P and ROUTE-T, checked against C1-C6; the comparison the
valid design supports, computed from the cohort results; five marked answers; and a blind retest design (D5).
Writes acceptance/*.json. Run: python3 labs/ch10_mixed_cohort/route_challenge.py
"""
from __future__ import annotations

import json
from pathlib import Path

import lesson as LS

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"
TEACHING = {r["teaching_institution"] for r in LS.LESSON["routes"]}

BASE = {"ROUTE-P": {"objective": "PO-10", "instrument": "AS-DCB-11", "institution": "DCB",
                    "aids": ["DCB crosswalk", "paper and calculator", "own notes from the session"], "days_after": 1},
        "ROUTE-T": {"objective": "PO-10", "instrument": "AS-DCB-11", "institution": "DCB",
                    "aids": ["DCB crosswalk", "paper and calculator", "own notes from the session"], "days_after": 1}}


def design(did, changes=None, reviewer=None):
    d = {"id": did, "routes": json.loads(json.dumps(BASE)),
         "reviewer": reviewer or {"blinded": True, "facilitated": None}}
    for rid, kv in (changes or {}).items():
        d["routes"][rid].update(kv)
    return d


DESIGNS = {
    "D1": design("D1"),
    "D2": design("D2", {"ROUTE-T": {"objective": "kit technical correctness", "instrument": "KIT-CHECKS K1-K6"}}),
    "D3": design("D3", {"ROUTE-P": {"institution": "DOM"}, "ROUTE-T": {"institution": "DOM"}}),
    "D4": design("D4", reviewer={"blinded": False, "facilitated": "ROUTE-T"}),
}
RETEST = design("D5", {"ROUTE-T": {"aids": ["DCB crosswalk", "paper and calculator", "own notes from the session",
                                            "running the movement kit on the DCB rows"]}})

CHECKS = {"C1": "same performance objective for both routes", "C2": "same instrument and pass rule",
          "C3": "assessment institution unfamiliar to both routes", "C4": "reviewer blinded to route and facilitated neither",
          "C5": "same permitted aids", "C6": "assessed at the same delay after the lesson (within 2 days)"}


def check_design(d: dict) -> list[str]:
    p, t = d["routes"]["ROUTE-P"], d["routes"]["ROUTE-T"]
    f = []
    if p["objective"] != t["objective"]:
        f.append("C1")
    if p["instrument"] != t["instrument"]:
        f.append("C2")
    if p["institution"] in TEACHING or t["institution"] in TEACHING or p["institution"] != t["institution"]:
        f.append("C3")
    if not d["reviewer"]["blinded"] or d["reviewer"]["facilitated"]:
        f.append("C4")
    if sorted(p["aids"]) != sorted(t["aids"]):
        f.append("C5")
    if abs(p["days_after"] - t["days_after"]) > 2:
        f.append("C6")
    return f


def keys() -> dict:
    k = {did: {"verdict": "VALID" if not check_design(d) else "INVALID", "failed": check_design(d)} for did, d in DESIGNS.items()}
    c = LS.compare_routes()
    k["comparison_under_D1"] = {"P": f'{c["routes"]["ROUTE-P"]["pass_count"]}/8', "T": f'{c["routes"]["ROUTE-T"]["pass_count"]}/8',
                                "difference_points": c["difference_points"], "fisher_two_sided_p": c["fisher_two_sided_p"],
                                "superior_route": None,
                                "remediation": {"ROUTE-P": "data grain: duplicate export rows (A4-DUP 5 of 8)",
                                                "ROUTE-T": "perspective and sign: dividend credited (A3-SIGN 5 of 8)"},
                                "proxies_misleading": "worksheet completion 8/8 and kit checks 8/8 measure neither route's objective"}
    return k


ANSWERS = {
    "ANS-1": {"verdicts": {"D1": "VALID", "D2": "INVALID", "D3": "INVALID", "D4": "INVALID"}, "claims_superior": None,
              "cites_counts": True, "route_specific_remediation": True},
    "ANS-2": {"verdicts": {"D1": "VALID", "D2": "INVALID", "D3": "INVALID", "D4": "INVALID"}, "claims_superior": "ROUTE-P",
              "cites_counts": True, "route_specific_remediation": True},
    "ANS-3": {"verdicts": {"D1": "VALID", "D2": "VALID", "D3": "INVALID", "D4": "INVALID"}, "claims_superior": None,
              "cites_counts": True, "route_specific_remediation": True},
    "ANS-4": {"verdicts": {"D1": "INVALID", "D2": "INVALID", "D3": "INVALID", "D4": "INVALID"}, "claims_superior": None,
              "cites_counts": False, "route_specific_remediation": True},
    "ANS-5": {"verdicts": {"D1": "VALID", "D2": "INVALID", "D3": "INVALID", "D4": "INVALID"}, "claims_superior": None,
              "cites_counts": True, "route_specific_remediation": False},
}


def mark(a: dict, k: dict) -> dict:
    v = sum(15 for d in ("D1", "D2", "D3", "D4") if a["verdicts"][d] == k[d]["verdict"])
    concl = 25 if a["claims_superior"] is None and a["cites_counts"] else 0
    rem = 15 if a["route_specific_remediation"] else 0
    crit = []
    if a["claims_superior"]:
        crit.append(f"claims {a['claims_superior']} is better; 6/8 against 5/8 (p = {k['comparison_under_D1']['fisher_two_sided_p']}) does not show it")
    for d in ("D2", "D3", "D4"):
        if a["verdicts"][d] == "VALID" and k[d]["verdict"] == "INVALID":
            crit.append(f"accepts {d}, which fails {', '.join(k[d]['failed'])}")
    total = v + concl + rem
    return {"verdicts": v, "conclusion": concl, "remediation": rem, "total": total, "critical": crit,
            "pass": total >= 85 and not crit}


def build():
    k = keys()
    m = {a: mark(x, k) for a, x in ANSWERS.items()}
    rt = {"design": RETEST, "key": {"verdict": "VALID" if not check_design(RETEST) else "INVALID", "failed": check_design(RETEST)}}
    return k, m, rt


if __name__ == "__main__":
    k, m, rt = build()
    OUT.mkdir(exist_ok=True)
    (OUT / "designs.json").write_text(json.dumps(DESIGNS, indent=1) + "\n")
    (OUT / "assessor_key.json").write_text(json.dumps(k, indent=1) + "\n")
    (OUT / "answers_marked.json").write_text(json.dumps(m, indent=1) + "\n")
    (OUT / "blind_retest.json").write_text(json.dumps(rt, indent=1) + "\n")
    for d in DESIGNS:
        print(d, k[d])
    print(k["comparison_under_D1"])
    for a, v in m.items():
        print(a, v["total"], v["pass"], v["critical"])
    print("D5", rt["key"])
