#!/usr/bin/env python3
"""Visual-edition artefacts for Part 6 (Chapters 26-30 and Examination 6), built from tested lab outputs.

  Figure 26.1 Blind-review hours needed v independent hours available at three institutions (labs/ch26_delivery_scales)
  Figure 27.1 Familiar-form v blind-form scores for ten candidates (labs/ch27_hidden_case)
  Figure 28.1 Simpson's paradox in the PD-25 pilot: crude v within-stratum exception rates (labs/ch28_adoption_failure)
  Figure 29.1 Manual fallback minutes by practice recency at three institutions v the assisted baseline (labs/ch29_retirement_portability)
  Figure 30.1 Assisted quiz score v unaided transfer total, with the learner panel's decisions (labs/ch30_capstone_dual_certification)
  Figure 30.2 Held-out system evaluation: any-trial, all-trial and per-trial success for two skills (labs/ch30_capstone_dual_certification)
  Figure E6.1 Funding-liability movement at the Digital Cooperative Bank: familiar, corrected and restated answers (labs/exam06_part_six)

For each figure writes, under figures/part06/: <id>.svg, <id>.png (2400 px wide), <id>.csv and <id>.json.
Usage: python3 tools/make_figures_part06.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "part06"
LABS = ROOT / "labs"
plt.rcParams.update({"svg.hashsalt": "bsm-part06", "font.size": 11, "font.family": "DejaVu Sans"})


def report(lab, name="lab_report.json"):
    return json.loads((LABS / lab / name).read_text())


def save(fig, fid, rows, caption, alt, source):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{fid}.svg", format="svg", metadata={"Date": None, "Creator": "make_figures_part06.py"})
    fig.savefig(OUT / f"{fid}.png", format="png", dpi=300, metadata={"Software": "make_figures_part06.py"})
    with (OUT / f"{fid}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{fid}.json").write_text(json.dumps({"id": fid, "caption": caption, "alt": alt, "source": source, "data": f"{fid}.csv"}, indent=2) + "\n")
    plt.close(fig)


def fig_coverage():
    cov = report("ch26_delivery_scales")["coverage"]
    order = ["DOM", "XBG", "DCB"]
    rows = [{"institution": cov[k]["name"], "code": k, "learners": cov[k]["learners"], "blind_hours_needed": cov[k]["blind_hours_needed"],
             "independent_hours": cov[k]["independent_hours"], "coverage": cov[k]["coverage"]} for k in order]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(3)
    ax.bar([x - 0.2 for x in xs], [r["blind_hours_needed"] for r in rows], 0.4, color="white", edgecolor="black", hatch="//", label="Blind-review hours needed")
    ax.bar([x + 0.2 for x in xs], [r["independent_hours"] for r in rows], 0.4, color="black", label="Independent hours available")
    for i, r in enumerate(rows):
        ax.text(i, max(r["blind_hours_needed"], r["independent_hours"]) + 0.8, f"coverage {r['coverage']}", ha="center", fontsize=9)
    ax.set_xticks(list(xs), [f"{r['institution']}\n{r['learners']} learners" for r in rows], fontsize=9)
    ax.set_ylabel("Hours per certification cycle")
    ax.set_ylim(0, 26)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Coverage below 1.0 means the cycle cannot certify every learner on independent evidence", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 26.1: Blind-review coverage at the three institutions. The Domestic Bank has more than twice the independent hours it needs and "
           "the Cross-Border Group has a thin margin; the Digital Cooperative Bank, at 0.593, cannot certify all nine learners in one cycle "
           "and needs two, rather than certifying the remainder by attendance.")
    alt = ("Paired bars for three institutions. Domestic Bank: 3.75 hours needed, 8 available, coverage 2.133. Cross-Border Group: 18 needed, "
           "21 available, coverage 1.167. Digital Cooperative Bank: 6.75 needed, 4 available, coverage 0.593.")
    save(fig, "fig-26-1-review-coverage", rows, cap, alt, "labs/ch26_delivery_scales/delivery.py")


def fig_hidden():
    rep = report("ch27_hidden_case")
    sc = rep["scores"]
    imit = set(rep["template_imitators"])
    rows = [{"candidate": k, "familiar_FF_DOM": v["FF-DOM"], "blind_BX_DOM": v["BX-DOM"], "group": "template imitator" if k in imit else "independent reasoner"} for k, v in sc.items()]
    fig, ax = plt.subplots(figsize=(8, 4))
    groups = {}
    for r in rows:
        ind = r["group"] == "independent reasoner"
        mk, col, dx = ("o", "black", -0.04) if ind else ("s", "white", 0.04)
        ax.plot([0 + dx, 1 + dx], [r["familiar_FF_DOM"], r["blind_BX_DOM"]], color="#7f7f7f", lw=0.8)
        ax.scatter([0 + dx, 1 + dx], [r["familiar_FF_DOM"], r["blind_BX_DOM"]], marker=mk, facecolor=col, edgecolor="black", zorder=3, s=36)
        groups.setdefault((r["blind_BX_DOM"], ind), []).append(r["candidate"])
    for (score, ind), names in groups.items():
        both = (score, not ind) in groups
        ax.text(1.09, score + (0 if ind or not both else 3.2), ", ".join(names), fontsize=7, va="center")
    ax.scatter([], [], marker="o", facecolor="black", edgecolor="black", label="independent reasoner")
    ax.scatter([], [], marker="s", facecolor="white", edgecolor="black", label="template imitator")
    ax.axhline(80, color="black", lw=0.6, ls="--")
    ax.text(0.5, 82, "pass mark 80", ha="center", fontsize=8)
    ax.set_xticks([0, 1], ["Familiar form FF-DOM", "Blind form BX-DOM"])
    ax.set_xlim(-0.2, 1.45)
    ax.set_ylim(-5, 108)
    ax.set_ylabel("Score (of 100)")
    ax.legend(fontsize=8, loc="lower left")
    ax.set_title(f"Familiar-form mean 96 for both groups; blind-form means 20 v 75; Pearson {rep['pearson_ff_bx']}", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 27.1: Each line joins one candidate's familiar-form score to the same candidate's blind-form score. On the familiar form every "
           "candidate scores 80 or more and the two groups are indistinguishable; on the blind form the five template imitators fall to 60 or below "
           "and only C-01, C-02 and C-03 pass.")
    alt = ("Slope chart of ten candidates from familiar form to blind form. All start between 80 and 100. Independent reasoners C-01, C-02, C-03 "
           "stay at 80 or above; C-08 and C-09 fall to 60 and 55; template imitators fall to between 0 and 60.")
    save(fig, "fig-27-1-familiar-v-blind", rows, cap, alt, "labs/ch27_hidden_case/hidden_case.py")


def fig_simpson():
    s = report("ch28_adoption_failure")["DOM"]["simpson_p1"]
    rows = [{"view": "crude (all cases)", "tool_rate": s["crude_tool"]["rate"], "no_tool_rate": s["crude_no_tool"]["rate"],
             "tool_k_n": f"{s['crude_tool']['k']}/{s['crude_tool']['n']}", "no_tool_k_n": f"{s['crude_no_tool']['k']}/{s['crude_no_tool']['n']}"}]
    for st in ("EASY", "HARD"):
        w = s["within"][st]
        rows.append({"view": f"within {st}", "tool_rate": w["tool"]["rate"], "no_tool_rate": w["no_tool"]["rate"],
                     "tool_k_n": f"{w['tool']['k']}/{w['tool']['n']}", "no_tool_k_n": f"{w['no_tool']['k']}/{w['no_tool']['n']}"})
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(len(rows))
    ax.bar([x - 0.2 for x in xs], [r["tool_rate"] for r in rows], 0.4, color="black", label="With SK-MOV-2.4")
    ax.bar([x + 0.2 for x in xs], [r["no_tool_rate"] for r in rows], 0.4, color="#bdbdbd", edgecolor="black", label="Without the tool")
    for i, r in enumerate(rows):
        ax.text(i - 0.2, r["tool_rate"] + 0.01, f"{r['tool_rate']}\n{r['tool_k_n']}", ha="center", fontsize=7)
        ax.text(i + 0.2, r["no_tool_rate"] + 0.01, f"{r['no_tool_rate']}\n{r['no_tool_k_n']}", ha="center", fontsize=7)
    ax.set_xticks(list(xs), [r["view"] for r in rows], fontsize=9)
    ax.set_ylabel("Exception rate")
    ax.set_ylim(0, 0.52)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("DOM-T4, pilot phase P1: the crude comparison reverses inside each stratum", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 28.1: Simpson's paradox in the PD-25 pilot. Across all cases the tool's exception rate looks higher, 0.25 against 0.16; inside "
           "each stratum it is lower, because the tool was used mostly on hard cases. The crude bars answer a question about case mix, not about the tool.")
    alt = ("Paired bars. Crude: tool 0.25 (50 of 200), no tool 0.16 (32 of 200). Within EASY: tool 0.05, no tool 0.10. Within HARD: tool 0.30, no tool 0.40.")
    save(fig, "fig-28-1-simpson-pilot", rows, cap, alt, "labs/ch28_adoption_failure/adoption.py")


def fig_fallback():
    rep = report("ch29_retirement_portability")
    fb, bl = rep["fallback"], rep["baseline"]
    names = {"DOM": "Domestic Bank", "XBG": "Cross-Border Group", "DCB": "Digital Cooperative Bank"}
    rows = [{"institution": names[k], "recent_mean_minutes": fb[k]["recent"]["mean_minutes"], "stale_mean_minutes": fb[k]["stale"]["mean_minutes"],
             "recent_correct": f"{fb[k]['recent']['correct']}/{fb[k]['recent']['n']}", "stale_correct": f"{fb[k]['stale']['correct']}/{fb[k]['stale']['n']}",
             "assisted_baseline_minutes": bl["mean_minutes"]} for k in ("DOM", "XBG", "DCB")]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(3)
    ax.bar([x - 0.2 for x in xs], [r["recent_mean_minutes"] for r in rows], 0.4, color="black", label="Practised within 90 days")
    ax.bar([x + 0.2 for x in xs], [r["stale_mean_minutes"] for r in rows], 0.4, color="white", edgecolor="black", hatch="..", label="Not practised for 90 days")
    for i, r in enumerate(rows):
        ax.text(i - 0.2, r["recent_mean_minutes"] + 1, f"{r['recent_mean_minutes']}\n{r['recent_correct']} correct", ha="center", fontsize=7)
        ax.text(i + 0.2, r["stale_mean_minutes"] + 1, f"{r['stale_mean_minutes']}\n{r['stale_correct']} correct", ha="center", fontsize=7)
    ax.axhline(bl["mean_minutes"], color="black", ls="--", lw=0.8)
    ax.text(2.45, bl["mean_minutes"] + 1, f"assisted baseline {bl['mean_minutes']} min", ha="right", fontsize=8)
    ax.set_xticks(list(xs), [r["institution"] for r in rows], fontsize=9)
    ax.set_ylabel("Mean minutes per manual case")
    ax.set_ylim(0, 68)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Retirement of SK-MOV-3.1: manual fallback by practice recency", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 29.1: Manual fallback after SK-MOV-3.1 was retired. At every institution operators who had practised the manual method within "
           "ninety days were faster and more often correct than those who had not, and all fallback times sit well above the assisted baseline of "
           "12.0 minutes, which is why the close capacity plan rationed manual work to recent operators.")
    alt = ("Paired bars of mean minutes. Domestic Bank: 25.75 recent, 43.0 not recent. Cross-Border Group: 30.333 and 49.667. Digital Cooperative "
           "Bank: 36.5 and 54.0. A dashed line marks the assisted baseline at 12.0 minutes.")
    save(fig, "fig-29-1-fallback-recency", rows, cap, alt, "labs/ch29_retirement_portability/retirement.py")


def fig_quiz_transfer():
    lp = report("ch30_capstone_dual_certification")["learner"]
    rows = [{"candidate": k, "institution": c["institution"], "quiz_assisted": c["quiz"], "transfer_total": c["total"], "decision": c["decision"],
             "quiz_rule": c["quiz_rule"]} for k, c in lp["candidates"].items()]
    style = {"CERTIFY": ("o", "black"), "HOLD": ("D", "#bdbdbd"), "NOT_CERTIFIED": ("X", "white")}
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for d, (mk, col) in style.items():
        pts = [r for r in rows if r["decision"] == d]
        ax.scatter([r["quiz_assisted"] for r in pts], [r["transfer_total"] for r in pts], marker=mk, facecolor=col, edgecolor="black", s=60, label=d, zorder=3)
    for r in rows:
        ax.text(r["quiz_assisted"] + 0.3, r["transfer_total"] + 0.8, r["candidate"], fontsize=7)
    ax.axhline(85, color="black", lw=0.6, ls="--")
    ax.axvline(36, color="black", lw=0.6, ls=":")
    ax.text(21.2, 86, "transfer gate 85", fontsize=8)
    ax.text(36.2, 97, "quiz rule 36", fontsize=8)
    ax.set_xlabel("Assisted quiz score (of 40, tool available)")
    ax.set_ylabel("Unaided transfer total (of 100)")
    ax.set_xlim(20, 42)
    ax.set_ylim(50, 100)
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title(f"Correlation {lp['pearson_quiz_transfer']}, yet a quiz rule would wrongly certify 3 and wrongly refuse 2", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 30.1: The learner panel's evidence against the assisted quiz. The two scores are correlated, but a quiz rule would certify K-D2, "
           "K-X1 and K-X2 and refuse K-D3 and K-X3. K-X1 and K-X2 sit above the dashed transfer line and are still not certified, one for a critical "
           "mistake and one for a dimension below half marks; K-C1 is held because a novice could not reproduce the method from the teaching note.")
    alt = ("Scatter of nine candidates, assisted quiz score against unaided transfer total. Certified: K-D1 (39, 92.5), K-D3 (31, 88.5), K-X3 (34, 85), "
           "K-C2 (37, 91). Held: K-C1 (33, 87.5). Not certified: K-D2 (40, 74.5), K-X1 (38, 90), K-X2 (36, 86.5), K-C3 (22, 57).")
    save(fig, "fig-30-1-quiz-v-transfer", rows, cap, alt, "labs/ch30_capstone_dual_certification/capstone.py")


def fig_system():
    sp = report("ch30_capstone_dual_certification")["system"]["skills"]
    rows = [{"skill": k, "any_rate": s["any_rate"], "all_rate": s["all_rate"], "trial_rate": s["trial_rate"],
             "independence_projection_all3": s["independence_projection_all3"], "critical_cases": len(s["critical_cases"]), "decision": s["decision"]} for k, s in sp.items()]
    fig, ax = plt.subplots(figsize=(8, 4))
    xs = range(len(rows))
    w = 0.2
    for j, (key, col, lab) in enumerate((("any_rate", "white", "solved on at least one trial"), ("trial_rate", "#bdbdbd", "per-trial success"),
                                         ("all_rate", "black", "solved on all three trials"), ("independence_projection_all3", "#7f7f7f", "independence projection of all three"))):
        ax.bar([x + (j - 1.5) * w for x in xs], [r[key] for r in rows], w, color=col, edgecolor="black", label=lab)
        for i, r in enumerate(rows):
            ax.text(i + (j - 1.5) * w, r[key] + 0.01, f"{r[key]:.3f}", ha="center", fontsize=6.5)
    ax.axhline(10 / 12, color="black", lw=0.6, ls="--")
    ax.text(1.45, 10 / 12 + 0.01, "gate G1: 10 of 12 on all trials", ha="right", fontsize=7)
    ax.set_xticks(list(xs), [f"{r['skill']}\n{r['decision']}, {r['critical_cases']} critical" for r in rows], fontsize=9)
    ax.set_ylabel("Proportion of 12 held-out cases (or of 36 trials)")
    ax.set_ylim(0.5, 1.08)
    ax.legend(fontsize=7, loc="lower left")
    ax.set_title("System panel: both skills solve every case at least once; only one is consistent", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 30.2: The system panel's evidence. Both skills solve all twelve held-out cases at least once, so the at-least-once bar cannot "
           "separate them. SK-MOV-3.2 solves eleven on every trial and is released; SK-DEF-1.4 solves nine on every trial and served an expired "
           "definition once, and is held. The independence projection is shown beside the measured all-trials rate, not in place of it.")
    alt = ("Grouped bars for two skills. SK-MOV-3.2: at least once 1.0, per trial 0.972, all trials 0.917, projection 0.919; released. "
           "SK-DEF-1.4: at least once 1.0, per trial 0.889, all trials 0.75, projection 0.702; held with one critical case.")
    save(fig, "fig-30-2-system-evaluation", rows, cap, alt, "labs/ch30_capstone_dual_certification/capstone.py")


def fig_funding():
    f = json.loads((LABS / "exam06_part_six" / "assessor_key.json").read_text())["funding"]
    c = f["corrected"]["drivers"]
    rows = [{"step": "opening 31 March", "amount": f["corrected"]["opening"], "kind": "level"},
            {"step": "member deposits net flows", "amount": c["member_deposits_net_flows"], "kind": "flow"},
            {"step": "wholesale borrowing repaid", "amount": c["wholesale_borrowing_net_flows"], "kind": "flow"},
            {"step": "member shares reclassified 15 April", "amount": c["member_shares_reclassification"], "kind": "reclassification"},
            {"step": "member share flows after 15 April", "amount": c["member_shares_flows_after_reclassification"], "kind": "flow"},
            {"step": "closing 30 April", "amount": f["corrected"]["closing"], "kind": "level"}]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    run = 0
    for i, r in enumerate(rows):
        m = r["amount"] / 1e6
        if r["kind"] == "level":
            ax.bar(i, m, color="#d9d9d9", edgecolor="black")
            run = m
            ax.text(i, m + 0.4, f"{r['amount']:,}", ha="center", fontsize=7)
        else:
            bottom = run if m >= 0 else run + m
            ax.bar(i, abs(m), bottom=bottom, color="black" if r["kind"] == "reclassification" else ("white" if m >= 0 else "#7f7f7f"), edgecolor="black",
                   hatch="" if r["kind"] != "flow" or m < 0 else "//")
            ax.text(i, run + max(m, 0) + 0.4, f"{r['amount']:+,}", ha="center", fontsize=7)
            run += m
    ax.set_xticks(range(len(rows)), [r["step"] for r in rows], fontsize=7, rotation=12)
    ax.set_ylabel("Funding liabilities (million CU)")
    ax.set_ylim(40, 56)
    ax.set_title(f"Corrected movement {f['corrected']['movement']:+,} CU; familiar answer {f['familiar']['movement']:+,}; restated opening {f['naive_restated']['movement']:+,}", fontsize=9)
    fig.tight_layout()
    cap = ("Figure E6.1: The corrected bridge for the Digital Cooperative Bank in April 2027. Business flows net to a fall of 150,000 CU; the charter "
           "amendment adds 6,480,000 CU of member shares on 15 April, a reclassification rather than new funding, and later share flows add 5,000. "
           "Restating the opening as though the amendment had always applied would report a fall of 65,000 CU and hide the reclassification.")
    alt = ("Waterfall from an opening of 46,250,000 CU: deposits plus 850,000, wholesale minus 1,000,000, member shares reclassified plus 6,480,000, "
           "share flows after reclassification plus 5,000, closing 52,585,000 CU.")
    save(fig, "fig-e6-1-funding-bridge", rows, cap, alt, "labs/exam06_part_six/exam.py")


if __name__ == "__main__":
    for fn in (fig_coverage, fig_hidden, fig_simpson, fig_fallback, fig_quiz_transfer, fig_system, fig_funding):
        fn()
    print("Part 6 figures written to", OUT)
