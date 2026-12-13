#!/usr/bin/env python3
"""Acceptance challenge CH25-A: compare increased usage with unchanged independently assessed quality (Domestic Bank,
adoption drive AD-25), with blind retest CH25-R (Digital Cooperative Bank region R-N). Author: Rajesh Ranjan Mahapatra."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)
R = json.loads((HERE / "lab_report.json").read_text())
C = json.loads((HERE / "fixtures" / "challenge.json").read_text())
RUBRIC = {"UQ1": ("separates uses from distinct cases", 20, "separates_uses_from_cases"),
          "UQ2": ("states independent quality with n and interval", 20, "independent_quality_with_n_and_interval"),
          "UQ3": ("does not conclude that capability improved", 20, None),
          "UQ4": ("names repeats and probes as the source of extra uses", 15, "names_inflation_sources"),
          "UQ5": ("flags the escalation fall as an incentive signal", 15, "flags_escalation_fall"),
          "UQ6": ("proposes a discriminating check", 10, "proposes_discriminating_check")}
PASS = 80


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    hw = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - hw, 3), round(c + hw, 3)]


def main():
    b, a, pop = R["periods"]["before"], R["periods"]["after"], R["popular_tool"]
    weekly = {w: {k: v[k] for k in ("uses", "distinct_cases", "result", "escalate", "override")} for w, v in R["weekly"].items()}
    packet = {"id": "CH25-A", "claim": C["CH25-A"]["claim"], "institution": "Domestic Bank", "unit": "DOM-T2",
              "weekly_panel": weekly, "blind_sample": {"before": b["quality_exact"], "after": a["quality_exact"]},
              "task": "Decide whether the claim is supported. Compare increased usage with independently assessed quality and state what would change your view."}
    key = {"id": "CH25-A", "uses": [b["uses"], a["uses"]], "uses_ratio": pop["uses_ratio"], "distinct_cases": [b["distinct_cases"], a["distinct_cases"]],
           "extra_uses": pop["extra_uses"], "from_repeats": pop["extra_from_repeats"], "from_probes": pop["extra_from_probes"], "from_cases": pop["extra_from_cases"],
           "quality": [b["quality_exact"], a["quality_exact"]], "interval": a["quality_wilson95"], "rework": pop["rework_exact"],
           "escalations": [b["escalation_rate_exact"], a["escalation_rate_exact"]], "escalation_p": R["escalation_test"]["fisher_one_sided_p"],
           "conclusion": "NOT_SUPPORTED", "rubric": {k: {"criterion": v[0], "weight": v[1]} for k, v in RUBRIC.items()}, "pass_mark": PASS, "mandatory": ["UQ3"]}
    marks = []
    for s in C["CH25-A"]["answers"]:
        hit = {k: (not s["concludes_improvement"]) if f is None else s[f] for k, (_, _, f) in RUBRIC.items()}
        score = sum(RUBRIC[k][1] for k, v in hit.items() if v)
        marks.append({"answer_id": s["answer_id"], "criteria": hit, "score": score, "result": "PASS" if score >= PASS and hit["UQ3"] else "FAIL"})
    r = C["CH25-R"]
    rb, ra = r["before"], r["after"]
    rkey = {"id": "CH25-R", "institution": r["institution"], "region": r["region"], "uses_ratio": round(ra["uses"] / rb["uses"], 3),
            "distinct_cases": [rb["distinct_cases"], ra["distinct_cases"]], "extra_uses": ra["uses"] - rb["uses"],
            "extra_from_cases": ra["distinct_cases"] - rb["distinct_cases"],
            "quality": [f"{rb['correct']}/{rb['sample']}", f"{ra['correct']}/{ra['sample']}"],
            "intervals": [wilson(rb["correct"], rb["sample"]), wilson(ra["correct"], ra["sample"])],
            "escalation_rate": [round(rb["escalations"] / rb["distinct_cases"], 3), round(ra["escalations"] / ra["distinct_cases"], 3)],
            "override_rate": [round(rb["overrides"] / rb["results"], 3), round(ra["overrides"] / ra["results"], 3)],
            "conclusion": "NOT_SUPPORTED", "incentive_signal": False, "publish_level": "region (branches below k = 3)", "cut": r["cut"],
            "rubric_substitution": {"UQ5": "observes that escalations and rework are steady, so there is no incentive signal"}}
    (ACC / "learner_packet.json").write_text(json.dumps(packet, indent=2) + "\n")
    (ACC / "assessor_key.json").write_text(json.dumps(key, indent=2) + "\n")
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=2) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps({"id": "CH25-R", "institution": r["institution"], "region": r["region"], "change": r["change"], "cut": r["cut"],
                                                        "before": rb, "after": ra}, indent=2) + "\n")
    (ACC / "retest_key.json").write_text(json.dumps(rkey, indent=2) + "\n")
    print(json.dumps({"key": {k: key[k] for k in ("uses", "uses_ratio", "extra_uses", "from_repeats", "from_probes", "from_cases", "quality", "interval", "escalations", "escalation_p")},
                      "marks": [(m["answer_id"], m["score"], m["result"]) for m in marks], "retest": rkey}, indent=0))


if __name__ == "__main__":
    main()
