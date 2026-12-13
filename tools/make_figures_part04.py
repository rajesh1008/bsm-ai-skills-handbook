#!/usr/bin/env python3
"""Visual-edition artefacts for Part 4 (Chapters 16-20 and Examination 4), built from tested lab outputs.

  Figure 16.1 Passing learners as hints fade, then on the independent variant (labs/ch16_curriculum_design)
  Figure 17.1 Grades for eight candidates under two transfer sets and two grading rules (labs/ch17_evaluation_sets)
  Figure 18.1 Same raw agreement, falling kappa: the prevalence experiment (labs/ch18_rubric_reliability)
  Figure 19.1 Three phases, one claim: baseline, assisted and delayed transfer with bounds for missing follow-up (labs/ch19_learning_measurement)
  Figure 20.1 Any-success, trial rate and all-success for three routes on the same twelve tasks (labs/ch20_system_evaluation)
  Figure 20.2 Committed errors and abstentions on identical held-out tasks (labs/ch20_system_evaluation)
  Figure E4.1 Two interacting drivers: pass counts with exposed items and rubric version switched (labs/exam04_part_four)

For each figure writes, under figures/part04/: <id>.svg, <id>.png (2400 px wide), <id>.csv and <id>.json.
Usage: python3 tools/make_figures_part04.py
"""
from __future__ import annotations

import csv
import importlib.util
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "part04"
LABS = ROOT / "labs"
plt.rcParams.update({"svg.hashsalt": "bsm-part04", "font.size": 11, "font.family": "DejaVu Sans"})


def report(lab):
    return json.loads((LABS / lab / "lab_report.json").read_text())


def save(fig, fid, rows, caption, alt, source):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{fid}.svg", format="svg", metadata={"Date": None, "Creator": "make_figures_part04.py"})
    fig.savefig(OUT / f"{fid}.png", format="png", dpi=300, metadata={"Software": "make_figures_part04.py"})
    with (OUT / f"{fid}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{fid}.json").write_text(json.dumps({"id": fid, "caption": caption, "alt": alt, "source": source, "data": f"{fid}.csv"}, indent=2) + "\n")
    plt.close(fig)


def fig_stages():
    st = report("ch16_curriculum_design")["stages"]
    order = ["GR-1", "GR-2", "GR-3", "GR-4", "GR-5", "IV-XBG-01"]
    rows = [{"stage": s, "hints": len(st[s]["hints"]), "passing": st[s]["pass_count"], "of": 12, "mean_pct": st[s]["mean_pct"]} for s in order]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(len(rows))
    ax.bar(xs, [r["passing"] for r in rows], color=["#bdbdbd"] * 5 + ["black"], edgecolor="black")
    for i, r in enumerate(rows):
        ax.text(i, r["passing"] + 0.25, f"{r['passing']} of 12", ha="center", fontsize=8)
    ax.set_xticks(list(xs), [f"{r['stage']}\n{r['hints']} hint{'s' if r['hints'] != 1 else ''}" for r in rows], fontsize=8)
    ax.set_ylim(0, 13.5)
    ax.set_ylabel("Learners passing (of 12)")
    ax.set_title("Hints fade from seven to none; the black bar is the unscaffolded variant", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 16.1: Passing learners at each stage of the curriculum. While hints remain, all twelve pass; with one hint, eight; with none, "
           "seven; on the independent variant at another institution, five. The drop is the measurement the scaffolding had concealed.")
    alt = ("Bar chart of learners passing out of twelve: GR-1 with seven hints 12, GR-2 with five hints 12, GR-3 with three hints 12, GR-4 with one hint 8, "
           "GR-5 with no hints 7, and the independent variant IV-XBG-01, drawn in black, 5.")
    save(fig, "fig-16-1-passing-by-stage", rows, cap, alt, "labs/ch16_curriculum_design/curriculum.py")


def fig_grid():
    g = report("ch17_evaluation_sets")["grid"]
    cols = ["v0|naive", "v0|generalisation", "v1|naive", "v1|generalisation"]
    cands = sorted(g["v0|naive"])
    shade = {"A": "#2b2b2b", "B": "#8c8c8c", "C": "#d9d9d9", "NOT_YET": "white"}
    rows = [{"candidate": c, **{k: g[k][c] for k in cols}} for c in cands]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for j, k in enumerate(cols):
        for i, c in enumerate(cands):
            v = g[k][c]
            ax.add_patch(plt.Rectangle((j, len(cands) - 1 - i), 0.95, 0.9, facecolor=shade[v], edgecolor="black", lw=0.6))
            ax.text(j + 0.475, len(cands) - 1 - i + 0.45, v.replace("_", " "), ha="center", va="center", fontsize=8, color="white" if v in ("A", "B") else "black")
    ax.set_xlim(0, 4)
    ax.set_ylim(0, len(cands))
    counts = {k: sum(1 for c in cands if g[k][c] == "A") for k in cols}
    ax.set_xticks([j + 0.475 for j in range(4)], [f"Set v0, naive\n{counts[cols[0]]} A", f"Set v0, generalisation\n{counts[cols[1]]} A",
                                                  f"Set v1, naive\n{counts[cols[2]]} A", f"Set v1, generalisation\n{counts[cols[3]]} A"], fontsize=8)
    ax.set_yticks([len(cands) - 1 - i + 0.45 for i in range(len(cands))], cands, fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("All eight candidates scored 40 of 40 on the ten quizzes", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 17.1: Grades for the eight candidates under the leaky draft set v0 and the clean set v1, each with the naive and the generalisation "
           "rule. The naive rule on the leaky set awards four A grades; the generalisation rule on the clean set awards one, to A-02.")
    alt = ("Grid of eight candidates by four grading conditions with shading from A dark to not yet white. Counts of A: v0 naive 4, v0 generalisation 2, "
           "v1 naive 3, v1 generalisation 1. A-02 is A in every column; A-04 moves from A to C; A-06 from A to C; A-08 from A to B.")
    save(fig, "fig-17-1-grade-grid", rows, cap, alt, "labs/ch17_evaluation_sets/blueprint.py")


def fig_prevalence():
    p = report("ch18_rubric_reliability")["prevalence"]
    order = ["P50", "P20", "P10", "P05", "P00"]
    rows = [{"scenario": k, "fail_prevalence": p[k]["fail_prevalence_A"], "po": p[k]["po"], "pe": p[k]["pe"],
             "kappa": "" if p[k]["kappa"] is None else p[k]["kappa"], "pabak": p[k]["pabak"]} for k in order]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = list(range(len(order)))
    ax.plot(xs, [r["po"] for r in rows], marker="s", color="black", label="Observed agreement po")
    kx = [i for i, r in enumerate(rows) if r["kappa"] != ""]
    ax.plot(kx, [rows[i]["kappa"] for i in kx], marker="o", color="black", ls="--", label="Cohen's kappa")
    ax.plot(xs, [r["pabak"] for r in rows], marker="^", color="#7f7f7f", ls=":", label="PABAK")
    ax.annotate("kappa undefined\n(pe = 1)", (4, 0.15), ha="center", fontsize=8)
    for i in kx:
        ax.text(i + 0.08, rows[i]["kappa"] - 0.08, f"{rows[i]['kappa']}", fontsize=8)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_xticks(xs, [f"{k}\nfail rate {p[k]['fail_prevalence_A']:.2f}" for k in order], fontsize=8)
    ax.set_ylim(-0.2, 1.1)
    ax.set_ylabel("Agreement statistic")
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    cap = ("Figure 18.1: Forty responses, two reviewers, the same two disagreements in every scenario. As serious failures become rarer, observed agreement "
           "stays at 0.9 while kappa falls from 0.8 to below zero, and with no failures at all kappa is undefined. Read kappa beside the prevalence.")
    alt = ("Line chart over five scenarios with failure prevalence 0.5, 0.2, 0.1, 0.05 and 0. Observed agreement is 0.9, 0.9, 0.9, 0.9 and 1.0. Kappa is 0.8, "
           "0.688, 0.444 and -0.053, and undefined in the last scenario. PABAK is 0.8 in the first four and 1.0 in the last.")
    save(fig, "fig-18-1-prevalence-kappa", rows, cap, alt, "labs/ch18_rubric_reliability/reliability.py")


def fig_phases():
    ph = report("ch19_learning_measurement")["phases"]
    d = ph["delayed"]
    rows = [{"phase": "baseline (unaided)", "n": ph["baseline"]["n"], "mean": ph["baseline"]["mean"], "low": "", "high": ""},
            {"phase": "assisted immediate", "n": ph["assisted"]["n"], "mean": ph["assisted"]["mean"], "low": "", "high": ""},
            {"phase": "delayed transfer, observed", "n": d["observed"], "mean": d["mean_observed"], "low": d["mean_bound_low"], "high": d["mean_bound_high"]},
            {"phase": "delayed transfer, assumption bounds", "n": d["scheduled"], "mean": "", "low": d["assumption_bounds"]["mean_low"], "high": d["assumption_bounds"]["mean_high"]}]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(0, rows[0]["mean"], color="white", edgecolor="black", hatch="..")
    ax.bar(1, rows[1]["mean"], color="#bdbdbd", edgecolor="black")
    ax.bar(2, rows[2]["mean"], color="black")
    ax.errorbar(2.25, (rows[2]["low"] + rows[2]["high"]) / 2, yerr=(rows[2]["high"] - rows[2]["low"]) / 2, color="black", capsize=6, lw=1.4)
    ax.errorbar(2.45, (rows[3]["low"] + rows[3]["high"]) / 2, yerr=(rows[3]["high"] - rows[3]["low"]) / 2, color="#7f7f7f", capsize=6, lw=1.4, ls="--")
    ax.text(0, rows[0]["mean"] + 2, f"{rows[0]['mean']}\n(n=18)", ha="center", fontsize=8)
    ax.text(1, rows[1]["mean"] + 2, f"{rows[1]['mean']}\n(n=18)", ha="center", fontsize=8)
    ax.text(1.85, rows[2]["mean"] + 2, f"{rows[2]['mean']}\n(13 of 18)", ha="center", fontsize=8)
    ax.text(2.62, rows[2]["high"], f"widest {rows[2]['low']}-{rows[2]['high']}\nassumed {rows[3]['low']}-{rows[3]['high']}", fontsize=7, va="top")
    ax.axhline(70, color="black", lw=0.6, ls=":")
    ax.text(-0.45, 71, "pass mark 70", fontsize=7)
    ax.set_xticks([0, 1, 2], ["Baseline\nunaided, B0", "Assisted\nimmediate, A1", "Delayed day 28\nunaided, changed T2"], fontsize=8)
    ax.set_xlim(-0.6, 3.3)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Mean score, per cent")
    fig.tight_layout()
    cap = ("Figure 19.1: The three phases of retention exercise RE-MOV-01. The assisted bar is the highest and measures help, not learning. The delayed bar "
           "covers thirteen of eighteen learners; the solid interval assumes nothing about the five missing, the dashed one assumes each would score "
           "between their own baseline and assisted results, as every completer did.")
    alt = ("Bar chart of mean scores: baseline unaided 46.7 for 18 learners, assisted immediate 83.9 for 18, delayed changed task at day 28 67.7 for the 13 observed. "
           "Beside the delayed bar, a solid interval from 48.9 to 76.7 and a dashed interval from 57.2 to 68.3. A dotted line marks the pass mark of 70.")
    save(fig, "fig-19-1-phases-and-bounds", rows, cap, alt, "labs/ch19_learning_measurement/measurement.py")


def fig_any_all():
    tl = report("ch20_system_evaluation")["task_level"]
    arms = ["HUMAN", "RULES", "MODEL"]
    names = {"HUMAN": "Human only\n(3 analysts)", "RULES": "Rules skill\n(6 runs)", "MODEL": "Model-assisted\n(18 runs)"}
    rows = [{"route": a, "any_success": tl[a]["any_success_exact"], "trial_rate": tl[a]["trial_rate_exact"], "all_success": tl[a]["all_success_exact"]} for a in arms]
    fig, ax = plt.subplots(figsize=(8, 4))
    w = 0.26
    for i, a in enumerate(arms):
        vals = [float(Fraction(rows[i][k])) for k in ("any_success", "trial_rate", "all_success")]
        for j, (v, face, hatch) in enumerate(zip(vals, ["white", "#9e9e9e", "black"], ["//", "", ""])):
            ax.bar(i + (j - 1) * w, v, w * 0.95, color=face, edgecolor="black", hatch=hatch)
            ax.text(i + (j - 1) * w, v + 0.02, [rows[i]["any_success"], rows[i]["trial_rate"], rows[i]["all_success"]][j], ha="center", fontsize=7)
    ax.set_xticks(range(3), [names[a] for a in arms], fontsize=8)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Fraction of the twelve tasks / of trials")
    ax.legend(["Solved at least once", "Trial pass rate", "Solved on every trial"], fontsize=8, loc="upper right", ncol=3)
    fig.tight_layout()
    cap = ("Figure 20.1: The same twelve held-out tasks under three routes. The model-assisted route solves every task at least once but only one task on all "
           "eighteen trials; the rules skill solves eleven at least once and nine every time; the human analysts solve all twelve at least once and eight every time.")
    alt = ("Grouped bars for three routes. Human only: any-success 1, trial rate 8/9, all-success 2/3. Rules skill: any-success 11/12, trial rate 8/9, all-success 3/4. "
           "Model-assisted: any-success 1, trial rate 161/216, all-success 1/12.")
    save(fig, "fig-20-1-any-all-trial", rows, cap, alt, "labs/ch20_system_evaluation/harness.py")


def fig_error_abstain():
    A = report("ch20_system_evaluation")["arms"]
    arms = ["HUMAN", "RULES", "MODEL"]
    rows = [{"route": a, "trials": A[a]["trials"], "pass": A[a]["pass"], "critical": A[a]["critical"], "error_noncritical": A[a]["error"],
             "abstain_correct": A[a]["abstain_correct"], "over_abstain": A[a]["over_abstain"]} for a in arms]
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, r in enumerate(rows):
        n = r["trials"]
        segs = [(r["critical"] / n, "black", "", "critical"), (r["error_noncritical"] / n, "#595959", "", "error"),
                (r["over_abstain"] / n, "white", "xx", "over-abstain"), (r["abstain_correct"] / n, "white", "..", "correct abstain")]
        left = 0.0
        for v, face, hatch, _ in segs:
            ax.barh(2 - i, v, left=left, color=face, edgecolor="black", hatch=hatch, height=0.6)
            left += v
        ax.text(left + 0.01, 2 - i, f"critical {r['critical']}, error {r['error_noncritical']}, over-abstain {r['over_abstain']}, correct abstain {r['abstain_correct']} (of {n})", va="center", fontsize=7)
    ax.set_yticks([2, 1, 0], ["Human only", "Rules skill", "Model-assisted"], fontsize=8)
    ax.set_xlim(0, 0.9)
    ax.set_xlabel("Share of trials on the same twelve tasks (all trials kept)")
    fig.legend(["Committed: critical", "Committed: other error", "Abstained: task needed completion", "Abstained: correctly"], fontsize=7, loc="lower center", ncol=4)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    cap = ("Figure 20.2: Error and abstention on identical held-out tasks. The rules skill commits no wrong result and abstains more, eight times where the task "
           "needed completion; the model-assisted route abstains less and commits forty-nine wrong results, forty-five of them critical.")
    alt = ("Stacked horizontal bars as shares of trials. Human only, 36 trials: 3 critical, 0 other errors, 1 over-abstention, 6 correct abstentions. Rules skill, 72 trials: "
           "0 critical, 0 errors, 8 over-abstentions, 12 correct abstentions. Model-assisted, 216 trials: 45 critical, 4 other errors, 6 over-abstentions, 26 correct abstentions.")
    save(fig, "fig-20-2-error-and-abstention", rows, cap, alt, "labs/ch20_system_evaluation/harness.py")


def fig_exam():
    K = json.loads((LABS / "exam04_part_four" / "assessor_key.json").read_text())
    pc = K["decomposition"]["pass_counts"]
    rows = [{"exposed_items": "included", "rubric": "v1.1", "passes": pc["reported"]}, {"exposed_items": "included", "rubric": "v1.0", "passes": pc["rubric_reverted_only"]},
            {"exposed_items": "excluded", "rubric": "v1.1", "passes": pc["leak_removed_only"]}, {"exposed_items": "excluded", "rubric": "v1.0", "passes": pc["both"]}]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot([0, 1], [pc["reported"], pc["rubric_reverted_only"]], marker="o", color="black", label="Exposed items included")
    ax.plot([0, 1], [pc["leak_removed_only"], pc["both"]], marker="s", color="black", ls="--", label="Exposed items excluded")
    for x, y in ((0, pc["reported"]), (1, pc["rubric_reverted_only"]), (0, pc["leak_removed_only"]), (1, pc["both"])):
        ax.text(x + 0.03, y + 0.25, str(y), fontsize=9)
    rr = K["rerun"]["pass_n"]
    ax.axhline(rr, color="#7f7f7f", ls=":", lw=1.2)
    ax.text(-0.27, rr + 0.25, f"fresh rerun R-F8-01: {rr} pass", fontsize=8, color="#4d4d4d", ha="left")
    ax.set_xticks([0, 1], ["Rubric v1.1 (as reported)", "Rubric v1.0 (as at baseline)"], fontsize=9)
    ax.set_xlim(-0.3, 1.3)
    ax.set_ylim(0, 13)
    ax.set_ylabel("Completers passing (of 13)")
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    cap = ("Figure E4.1: The two drivers the examiner changed. Reverting the rubric alone moves no learner; removing the exposed items alone moves three; doing both "
           "moves seven. The lines are not parallel, so the effects interact, and the fresh rerun lands close to the corner where both are removed.")
    alt = ("Two lines over rubric v1.1 and v1.0. With exposed items included, passes are 11 and 11. With exposed items excluded, passes are 8 and 4. "
           "A dotted horizontal line marks the fresh rerun at 5 passes.")
    save(fig, "fig-e4-1-interacting-drivers", rows, cap, alt, "labs/exam04_part_four/exam.py")


if __name__ == "__main__":
    for lab, cmds in (("ch20_system_evaluation", ["make_fixtures.py", "harness.py"]), ("exam04_part_four", ["make_inputs.py", "exam.py"])):
        for c in cmds:
            subprocess.run([sys.executable, str(LABS / lab / c)], check=True, capture_output=True, cwd=str(LABS / lab))
    fig_stages()
    fig_grid()
    fig_prevalence()
    fig_phases()
    fig_any_all()
    fig_error_abstain()
    fig_exam()
    print("Part 4 figures written:", sorted(p.name for p in OUT.glob("*.svg")))
