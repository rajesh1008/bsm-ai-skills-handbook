#!/usr/bin/env python3
"""Acceptance challenge CH23-A: include coaching and support costs when estimating hours saved (DOM-T2, LM v MANUAL),
with blind retest CH23-R (Digital Cooperative Bank, offline RULES tool). Author: Rajesh Ranjan Mahapatra."""
import json
from fractions import Fraction as F
from pathlib import Path

import economics as E

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)
RUBRIC = {"EC1": ("net hours across all roles, not gross analyst hours", 20),
          "EC2": ("coaching hours included", 20), "EC3": ("support hours included", 15),
          "EC4": ("review and rework hours included", 15), "EC5": ("denominator is independently correct cases", 10),
          "EC6": ("recommendation consistent with cost per independently correct case", 20)}
PASS = 85


def main():
    R = json.loads((HERE / "lab_report.json").read_text())
    P = E.load("packets")
    a, routes = R["apparent_saving"], R["routes"]
    lm_dearer = routes["LM"]["cost_per_correct"] > routes["MANUAL"]["cost_per_correct"]
    packet = {"id": "CH23-A", "desk": "DOM-T2", "claim": P["CH23-A"]["claim"], "volume": 200,
              "route_parameters": E.load("routes"), "fixed_parameters": E.load("fixed"), "rates": E.load("rates"),
              "task": "Estimate hours saved by LM against MANUAL for one quarter including coaching and support; state the cost per independently correct case and a recommendation."}
    key = {"id": "CH23-A", "gross": a["gross_analyst_hours_saved"], "net": a["net_hours_saved_all_roles"],
           "net_if_coaching_support_omitted": a["net_without_coaching_support"], "coaching_h": routes["LM"]["hours"]["coaching"],
           "support_h": routes["LM"]["hours"]["support"], "cost_per_correct": {r: routes[r]["cost_per_correct"] for r in ("MANUAL", "LM")},
           "total_cost_change": a["total_cost_change"], "recommendation": "do not adopt on hours" if lm_dearer else "adopt",
           "rubric": {k: {"criterion": v[0], "weight": v[1]} for k, v in RUBRIC.items()}, "pass_mark": PASS}
    stated = {"computed": key["net"], "gross": key["gross"], "computed_without_coaching_support": key["net_if_coaching_support_omitted"]}
    marks = []
    for ans in P["CH23-A"]["answers"]:
        inc = set(ans["includes"])
        hit = {"EC1": ans["net_hours"] != "gross" and {"training", "maintenance", "governance"} <= inc,
               "EC2": "coaching" in inc, "EC3": "support" in inc, "EC4": {"review", "rework"} <= inc,
               "EC5": ans["denominator"] == "independently_correct", "EC6": ans["recommendation"] == key["recommendation"]}
        score = sum(RUBRIC[k][1] for k, v in hit.items() if v)
        marks.append({"answer_id": ans["answer_id"], "stated_net_hours": stated[ans["net_hours"]], "criteria": hit, "score": score,
                      "result": "PASS" if score >= PASS else "FAIL"})
    (ACC / "learner_packet.json").write_text(json.dumps(packet, indent=2) + "\n")
    (ACC / "assessor_key.json").write_text(json.dumps(key, indent=2) + "\n")
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=2) + "\n")
    # blind retest at DCB: offline RULES v MANUAL with DCB rates, overrides and route overrides
    I = E.load("institutions")["DCB"]
    routes_p, fixed_p = E.load("routes"), E.load("fixed")
    for r, ov in I.get("route_overrides", {}).items():
        routes_p[r].update(ov)
    for r, ov in I["overrides"].items():
        fixed_p[r].update(ov)
    man = E.route_economics("MANUAL", routes_p, fixed_p, I["rates"], I["volume"], 4)
    rul = E.route_economics("RULES", routes_p, fixed_p, I["rates"], I["volume"], 4)
    handled = F(I["volume"]) * (1 - F(routes_p["RULES"]["abstain"]))
    gross_true = (F(routes_p["MANUAL"]["analyst_h"]) - F(routes_p["RULES"]["analyst_h"])) * handled
    claim_basis = (F(routes_p["MANUAL"]["analyst_h"]) - F(routes_p["RULES"]["analyst_h"])) * I["volume"]
    mh, rh = man["_exact"]["hours"], rul["_exact"]["hours"]
    net = sum(mh.values()) - sum(rh.values())
    retest = {"id": "CH23-R", "institution": "Digital Cooperative Bank", "claim_hours": float(claim_basis),
              "gross_analyst_hours_saved": float(gross_true), "claim_ignores_abstentions": float(claim_basis - gross_true),
              "net_hours_saved_all_roles": float(round(net, 2)), "coaching_h": float(rh["coaching"]), "support_h": float(rh["support"]),
              "net_without_coaching_support": float(round(net + rh["coaching"] + rh["support"], 2)),
              "cost_per_correct": {"MANUAL": man["cost_per_correct"], "RULES": rul["cost_per_correct"]},
              "reviewer_hours": {"MANUAL": R["institutions"]["DCB"]["routes"]["MANUAL"]["reviewer_hours"],
                                 "RULES": R["institutions"]["DCB"]["routes"]["RULES"]["reviewer_hours"]},
              "reviewer_capacity_h": float(F(I["reviewer_capacity_h"])),
              "recommendation": "adopt RULES because MANUAL exceeds reviewer capacity, not because of hours saved"}
    (ACC / "retest_key.json").write_text(json.dumps(retest, indent=2) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps({"id": "CH23-R", "claim": P["CH23-R"]["claim"], "institution": "Digital Cooperative Bank",
                                                        "task": "Estimate hours saved including coaching and support and recommend a route."}, indent=2) + "\n")
    print(json.dumps({"key": {k: key[k] for k in ("gross", "net", "net_if_coaching_support_omitted", "total_cost_change", "recommendation")},
                      "marks": [(m["answer_id"], m["stated_net_hours"], m["score"], m["result"]) for m in marks], "retest": retest}, indent=1))


if __name__ == "__main__":
    main()
