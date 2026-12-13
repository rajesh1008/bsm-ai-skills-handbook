#!/usr/bin/env python3
"""Visual-edition artefacts for Part 5 (Chapters 21-25 and Examination 5), built from tested lab outputs.

  Figure 21.1 Training and tool effects in the 2x2 design, aided and with the tool switched off (labs/ch21_deployment_pathways)
  Figure 22.1 Dependency trace v keyword search over the artefacts the policy change touches (labs/ch22_governance_change)
  Figure 23.1 Cost per independently correct case for four routes at DOM-T2 (labs/ch23_operating_economics)
  Figure 24.1 Trainer accuracy against the rule-derived reference before and after calibration (labs/ch24_trainer_calibration)
  Figure 25.1 Uses, distinct cases and independently assessed quality over eight weeks (labs/ch25_platform_observability)
  Figure 25.2 Unsupported-conclusion monitor: weekly rule v two-week pooled rule (labs/ch25_platform_observability)
  Figure E5.1 Cost per case on the assisted route and the deterministic baseline under disruption (labs/exam05_part_five)

For each figure writes, under figures/part05/: <id>.svg, <id>.png (2400 px wide), <id>.csv and <id>.json.
Usage: python3 tools/make_figures_part05.py
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "part05"
LABS = ROOT / "labs"
plt.rcParams.update({"svg.hashsalt": "bsm-part05", "font.size": 11, "font.family": "DejaVu Sans"})


def report(lab, name="lab_report.json"):
    return json.loads((LABS / lab / name).read_text())


def save(fig, fid, rows, caption, alt, source):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{fid}.svg", format="svg", metadata={"Date": None, "Creator": "make_figures_part05.py"})
    fig.savefig(OUT / f"{fid}.png", format="png", dpi=300, metadata={"Software": "make_figures_part05.py"})
    with (OUT / f"{fid}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{fid}.json").write_text(json.dumps({"id": fid, "caption": caption, "alt": alt, "source": source, "data": f"{fid}.csv"}, indent=2) + "\n")
    plt.close(fig)


def fig_factorial():
    f = report("ch21_deployment_pathways")["factorial"]
    g = json.loads((LABS / "ch21_deployment_pathways" / "fixtures" / "factorial.json").read_text())["groups"]
    lab = {k: ("trained" if v["training"] else "untrained") + " + " + ("tool" if v["tool"] else "no tool") for k, v in g.items()}
    order = ["G1", "G2", "G3", "G4"]
    rows = [{"group": k, "design": lab[k], "change_aided": f["change"][k], "change_tool_off": f["tool_off_change"][k]} for k in order]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(len(order))
    ax.bar([x - 0.2 for x in xs], [r["change_aided"] for r in rows], 0.4, color="black", label="Change, post-test as delivered")
    ax.bar([x + 0.2 for x in xs], [r["change_tool_off"] for r in rows], 0.4, color="#bdbdbd", edgecolor="black", label="Change, tool switched off")
    for i, r in enumerate(rows):
        ax.text(i - 0.2, r["change_aided"] + 0.3, str(r["change_aided"]), ha="center", fontsize=8)
        ax.text(i + 0.2, max(r["change_tool_off"], 0) + 0.3, str(r["change_tool_off"]), ha="center", fontsize=8)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(list(xs), [f"{k}\n{lab[k]}" for k in order], fontsize=8)
    ax.set_ylabel("Change in correct decisions (of 48)")
    ax.set_ylim(-2.5, 16.5)
    ax.legend(fontsize=8, loc="upper right")
    ax.set_title(f"Training effect {f['training_effect']}, tool effect {f['tool_effect']}, interaction {f['interaction']} (of 48)", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 21.1: The two-by-two design at the Domestic Bank. As delivered, the trained group with the tool gains fourteen correct decisions; "
           "with the tool switched off it keeps five, while the trained group without the tool keeps all eight. The tool-off probe separates what "
           "the analysts learned from what the tool was doing for them.")
    alt = ("Paired bars for four groups. G1 trained with tool: 14 as delivered, 5 with the tool off. G2 trained without tool: 8 and 8. "
           "G3 untrained with tool: 9 and minus 1. G4 untrained without tool: 2 and 2.")
    save(fig, "fig-21-1-training-and-tool", rows, cap, alt, "labs/ch21_deployment_pathways/canary.py")


def fig_trace():
    t = report("ch22_governance_change")["trace"]
    affected = len(t["affected"])
    rows = [{"method": "dependency trace", "true_found": affected, "false_found": 0, "missed": 0},
            {"method": "keyword search", "true_found": len(t["keyword_true"]), "false_found": len(t["keyword_false"]), "missed": len(t["keyword_missed"])}]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for i, r in enumerate(rows):
        left = 0
        for k, col, lab in (("true_found", "black", "affected and found"), ("missed", "white", "affected but missed"), ("false_found", "#bdbdbd", "found but not affected")):
            ax.barh(i, r[k], left=left, color=col, edgecolor="black", label=lab if i == 1 else None)
            if r[k]:
                ax.text(left + r[k] / 2, i, str(r[k]), ha="center", va="center", fontsize=9, color="white" if col == "black" else "black")
            left += r[k]
    ax.set_yticks([0, 1], ["Dependency trace", "Keyword search"], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Artefacts")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title(f"POL-LIQ-04 v3 to v4 touches {affected} artefacts, {len(t['indirect'])} of them only indirectly", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 22.1: Two ways of finding what a policy change touches. The dependency trace finds all nine affected artefacts and nothing else; "
           "the keyword search finds three of them, misses six, including both indirect lessons, and returns four artefacts that the change does not touch.")
    alt = ("Two stacked horizontal bars. Dependency trace: 9 affected and found. Keyword search: 3 affected and found, 6 affected but missed, "
           "4 found but not affected.")
    save(fig, "fig-22-1-trace-v-keyword", rows, cap, alt, "labs/ch22_governance_change/governance.py")


def fig_costs():
    R = report("ch23_operating_economics")["routes"]
    order = ["MANUAL", "RULES", "STAT", "LM"]
    rows = [{"route": k, "total_cost_cu": R[k]["total_cost"], "independently_correct": R[k]["independently_correct"], "escaped": R[k]["escaped"],
             "cost_per_correct": R[k]["cost_per_correct"], "reviewer_hours": R[k]["reviewer_hours"]} for k in order]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(4), [r["cost_per_correct"] for r in rows], color=["#bdbdbd", "black", "#7f7f7f", "#d9d9d9"], edgecolor="black")
    for i, r in enumerate(rows):
        ax.text(i, r["cost_per_correct"] + 5, f"{r['cost_per_correct']} CU", ha="center", fontsize=8)
    ax.set_xticks(range(4), [f"{r['route']}\n{r['independently_correct']} correct, {r['escaped']} escaped" for r in rows], fontsize=8)
    ax.set_ylabel("CU per independently correct case")
    ax.set_ylim(0, 400)
    ax.set_title("DOM-T2, 200 cases a quarter; every cost line on one denominator", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 23.1: Cost per independently correct case for the four routes at DOM-T2. The rules route is cheapest at 240.11 CU; the language-model "
           "route, despite the largest analyst saving, is dearest at 352.61 CU, because review, rework, coaching and support absorb the saving and "
           "fifteen errors escape.")
    alt = ("Bar chart of cost per independently correct case: MANUAL 312.36 CU with 197 correct and 3 escaped; RULES 240.11 with 198.8 and 1.2; "
           "STAT 264.32 with 195.58 and 4.42; LM 352.61 with 185 and 15.")
    save(fig, "fig-23-1-cost-per-correct", rows, cap, alt, "labs/ch23_operating_economics/economics.py")


def fig_calibration():
    R = report("ch24_trainer_calibration")
    tr = sorted(R["pre"]["accuracy"])
    rows = [{"trainer": t, "accuracy_before": R["pre"]["accuracy"][t], "accuracy_after": R["post"]["accuracy"][t]} for t in tr]
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, r in enumerate(rows):
        ax.plot([i, i], [r["accuracy_before"], r["accuracy_after"]], color="#7f7f7f", lw=1)
    ax.scatter(range(len(rows)), [r["accuracy_before"] for r in rows], color="white", edgecolor="black", zorder=3, label="Before (calibration set, 12 items)")
    ax.scatter(range(len(rows)), [r["accuracy_after"] for r in rows], color="black", zorder=3, label="After (fresh set, 10 items)")
    for i, r in enumerate(rows):
        ax.text(i + 0.08, r["accuracy_before"] - 0.02, f"{r['accuracy_before']}", fontsize=8)
        ax.text(i + 0.08, r["accuracy_after"] + 0.01, f"{r['accuracy_after']}", fontsize=8)
    ax.set_xticks(range(len(rows)), tr)
    ax.set_ylim(0.4, 1.08)
    ax.set_ylabel("Agreement with the rule-derived reference")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title(f"Fleiss' kappa {R['pre']['fleiss_kappa']} before, {R['post']['fleiss_kappa']} after", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 24.1: Each trainer's agreement with the reference derived from rules CR1 to CR5, before the meeting on the calibration set and after it on "
           "fresh items. Mean accuracy rises from 0.6 to 0.94; T-D and T-E still drift, which is why the record names them for follow-up.")
    alt = ("Dumbbell chart for five trainers. T-A 0.667 to 1.0; T-B 0.583 to 1.0; T-C 0.667 to 1.0; T-D 0.5 to 0.8; T-E 0.583 to 0.9. "
           "Kappa 0.217 before and 0.831 after.")
    save(fig, "fig-24-1-calibration-accuracy", rows, cap, alt, "labs/ch24_trainer_calibration/calibration.py")


def fig_usage():
    R = report("ch25_platform_observability")
    W = R["weekly"]
    P = R["periods"]
    weeks = sorted(W, key=int)
    rows = [{"week": w, "uses": W[w]["uses"], "distinct_cases": W[w]["distinct_cases"], "repeats": W[w]["repeats"], "probes": W[w]["probes"]} for w in weeks]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8, 4), gridspec_kw={"width_ratios": [3, 1.2]})
    xs = [int(w) for w in weeks]
    ax.bar(xs, [r["distinct_cases"] for r in rows], color="black", label="Distinct cases")
    ax.bar(xs, [r["repeats"] for r in rows], bottom=[r["distinct_cases"] for r in rows], color="#7f7f7f", label="Repeat runs")
    ax.bar(xs, [r["probes"] for r in rows], bottom=[r["distinct_cases"] + r["repeats"] for r in rows], color="white", edgecolor="black", label="Probes (no case)")
    ax.axvline(4.5, color="black", ls=":", lw=1)
    ax.text(4.6, 63, "adoption drive AD-25", fontsize=8)
    ax.set_xticks(xs)
    ax.set_xlabel("Week")
    ax.set_ylabel("Uses")
    ax.set_ylim(0, 68)
    ax.legend(fontsize=8, loc="upper left")
    for i, k in enumerate(("before", "after")):
        lo, hi = P[k]["quality_wilson95"]
        bx.plot([i, i], [lo, hi], color="black")
        bx.scatter([i], [P[k]["quality"]], color="black", zorder=3)
        bx.text(i + 0.08, P[k]["quality"], P[k]["quality_exact"], fontsize=8)
    bx.set_xticks([0, 1], ["Weeks 1-4", "Weeks 5-8"], fontsize=8)
    bx.set_xlim(-0.5, 1.6)
    bx.set_ylim(0, 1)
    bx.set_ylabel("Independently correct (95% interval)", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 25.1: Usage at DOM-T2 more than doubles after the adoption drive, from 102 uses to 222, but distinct cases move only from 100 to 104; "
           "the growth is repeat runs and probes. The blind sample is 26 of 32 correct in both periods, with the same interval.")
    alt = ("Stacked weekly bars of uses for weeks 1 to 8: distinct cases 24, 26, 25, 25, 26, 26, 26, 26; repeat runs zero before week 5 then 6, 10, 11, 13; "
           "probes 0, 0, 0, 2, then 16, 19, 21, 22. A side panel shows independently correct share 26 of 32 in both periods, interval 0.647 to 0.911.")
    save(fig, "fig-25-1-usage-v-quality", rows, cap, alt, "labs/ch25_platform_observability/observability.py")


def fig_monitor():
    R = report("ch25_platform_observability")
    W, M = R["weekly"], R["monitors"]["MC"]
    weeks = sorted(W, key=int)
    def pv(w):
        v = M["pooled_values"][w]
        if v == "INSUFFICIENT":
            return ""
        a, b = v.split("/")
        return round(int(a) / int(b), 3)
    rows = [{"week": w, "weekly_rate": W[w]["unsupported_rate"], "weekly_exact": W[w]["unsupported_rate_exact"], "pooled_rate": pv(w),
             "pooled_exact": M["pooled_values"][w], "weekly_fires": int(w) in M["raw_fires"], "pooled_fires": int(w) in M["pooled_fires"]} for w in weeks]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = [int(w) for w in weeks]
    ax.plot(xs, [r["weekly_rate"] for r in rows], marker="o", color="black", label="Weekly rule")
    px = [int(r["week"]) for r in rows if r["pooled_rate"] != ""]
    ax.plot(px, [r["pooled_rate"] for r in rows if r["pooled_rate"] != ""], marker="s", color="#7f7f7f", ls="--", label="Two-week pooled rule")
    ax.axhline(0.08, color="black", ls=":", lw=1)
    ax.text(1, 0.083, "threshold 0.08", fontsize=8)
    ax.axvspan(6.5, 8.5, color="#e6e6e6", zorder=0)
    ax.text(6.6, 0.185, "skill 2.2.1", fontsize=8)
    ax.annotate("false alarm", (2, rows[1]["weekly_rate"]), (2.4, 0.15), fontsize=8, arrowprops={"arrowstyle": "->", "lw": 0.6})
    ax.set_xticks(xs)
    ax.set_xlim(0.5, 8.5)
    ax.set_ylim(0, 0.2)
    ax.set_xlabel("Week")
    ax.set_ylabel("Distinct results with an unsupported claim")
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    cap = ("Figure 25.2: The unsupported-conclusion monitor under two rules. The weekly rule fires in week 2 on two results out of twenty-one, a false "
           "alarm, and again in weeks 7 and 8. The two-week pooled rule with a minimum denominator of 40 stays quiet in week 2 and fires in the same "
           "week as the weekly rule when release 2.2.1 arrives.")
    alt = ("Line chart over weeks 1 to 8 with threshold 0.08. Weekly rate: 0.05, 0.095, 0.048, 0.05, 0.043, 0.043, 0.13, 0.174. Pooled rate from week 2: "
           "0.073, 0.071, 0.049, 0.047, 0.043, 0.087, 0.152. Weeks 7 and 8 shaded for skill 2.2.1.")
    save(fig, "fig-25-2-monitor-rules", rows, cap, alt, "labs/ch25_platform_observability/observability.py")


def fig_exam():
    K = report("exam05_part_five", "assessor_key.json")
    pc = K["costs"]["per_case"]
    cases = list(pc)
    rows = [{"case": c, "final": K["final"][c], "assisted_cu": pc[c]["ASSISTED"], "baseline_cu": pc[c]["BASELINE"]} for c in cases]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(len(cases))
    ax.bar([x - 0.2 for x in xs], [r["assisted_cu"] for r in rows], 0.4, color="black", label="Assisted route")
    ax.bar([x + 0.2 for x in xs], [r["baseline_cu"] for r in rows], 0.4, color="#bdbdbd", edgecolor="black", label="Deterministic baseline")
    ax.set_xticks(list(xs), [f"{c}\n{K['final'][c].replace('COMMIT_AFTER_RECOVERY', 'RECOVERED')}" for c in cases], fontsize=7)
    ax.set_ylabel("CU per case")
    ax.set_ylim(0, 240)
    C = K["costs"]
    ax.set_title(f"Per independently correct case: assisted {C['ASSISTED']['cost_per_correct']} CU, baseline {C['BASELINE']['cost_per_correct']} CU, "
                 f"naive {C['NAIVE']['cost_per_correct']} CU with {C['NAIVE']['critical_errors']} critical errors", fontsize=8)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    cap = ("Figure E5.1: Cost per case on the two safe routes during the disrupted run. The assisted route is cheaper on seven of ten cases, but the "
           "baseline wins where the dependency failed, the receipt was lost and the tool abstained, and over the run the baseline is marginally "
           "cheaper per independently correct case, 98.44 CU against 99.06 CU.")
    alt = ("Paired bars for cases Q-01 to Q-10. Assisted and baseline costs in CU: Q-01 49.08 and 59.67; Q-02 53.83 and 62.83; Q-03 78.5 and 85.0; "
           "Q-04 73.75 and 81.83; Q-05 102.58 and 100.08; Q-06 108.58 and 59.67; Q-07 49.08 and 59.67; Q-08 88.92 and 71.92; Q-09 206.33 and 215.33; "
           "Q-10 80.92 and 89.92.")
    save(fig, "fig-e5-1-cost-by-route", rows, cap, alt, "labs/exam05_part_five/exam.py")


if __name__ == "__main__":
    for lab, cmds in (("ch25_platform_observability", ["make_fixtures.py", "observability.py"]), ("exam05_part_five", ["make_inputs.py", "exam.py"])):
        for c in cmds:
            subprocess.run([sys.executable, str(LABS / lab / c)], check=True, capture_output=True, cwd=str(LABS / lab))
    fig_factorial()
    fig_trace()
    fig_costs()
    fig_calibration()
    fig_usage()
    fig_monitor()
    fig_exam()
    print("Part 5 figures written:", sorted(p.name for p in OUT.glob("*.svg")))
