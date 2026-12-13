#!/usr/bin/env python3
"""Visual-edition artefacts for Part 2 (Chapters 9, 10 and Examination 2), built from tested lab outputs.

  Figure 9.1  One label, two measures: "Deposits" in two November packs and the ratio each produces (labs/ch09_evidence_card)
  Figure 9.2  Extract timeline: as-of date against known-at time, and what each balance query returns (labs/ch09_evidence_card)
  Figure 10.1 Error profiles of the two routes on the same DCB assessment (labs/ch10_mixed_cohort)
  Figure E2.1 Residual against the control total under each examiner change, with and without the contract (labs/exam02_part_two)

For each figure writes, under figures/part02/: <id>.svg, <id>.png (2400 px wide), <id>.csv and <id>.json.
Usage: python3 tools/make_figures_part02.py
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "part02"
plt.rcParams.update({"svg.hashsalt": "bsm-part02", "font.size": 11, "font.family": "DejaVu Sans"})


def load(name: str, path: Path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def save(fig, fid, rows, caption, alt, source):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{fid}.svg", format="svg", metadata={"Date": None, "Creator": "make_figures_part02.py"})
    fig.savefig(OUT / f"{fid}.png", format="png", dpi=300, metadata={"Software": "make_figures_part02.py"})
    with (OUT / f"{fid}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{fid}.json").write_text(json.dumps({"id": fid, "caption": caption, "alt": alt, "source": source,
                                                  "data": f"{fid}.csv"}, indent=2) + "\n")
    plt.close(fig)


EV = load("evidence", ROOT / "labs" / "ch09_evidence_card" / "evidence.py")


def fig_labels():
    nt = EV.name_test()
    rows = [{"line": r["id"], "system": r["source_system"], "label": r["label"], "metric": r["metric_id"],
             "reported": r["value"], "governed": r["governed"], "match": r["match"]} for r in nt["rows"]]
    dep = [r for r in rows if r["label"] == "Deposits"]
    ldr = [r for r in rows if r["label"] == "Loan-to-deposit ratio"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 4.2))
    for i, r in enumerate(dep):
        a1.bar(i, int(r["reported"]), color="white" if i == 0 else "#9e9e9e", edgecolor="black", hatch="//" if i == 0 else "")
        a1.text(i, int(r["reported"]) + 8000, f"{int(r['reported']):,}\n{r['metric']}", ha="center", fontsize=8)
    a1.set_xticks(range(len(dep)), [f"{r['system']}\n\"Deposits\"" for r in dep], fontsize=9)
    a1.set_ylim(0, 760000)
    a1.set_ylabel("CU thousands, 30 Nov 2026")
    a1.set_title("Same label, two measures", fontsize=10)
    for i, r in enumerate(ldr):
        a2.bar(i, float(r["reported"]), color="white" if i == 1 else "#9e9e9e", edgecolor="black", hatch="//" if i == 1 else "")
        a2.text(i, float(r["reported"]) + 3, f"{r['reported']}%\n{'matches card' if r['match'] else 'denominator: FTD only'}",
                ha="center", fontsize=8)
    a2.set_xticks(range(len(ldr)), [f"{r['system']}\n\"Loan-to-deposit\"" for r in ldr], fontsize=9)
    a2.set_ylim(0, 150)
    a2.set_ylabel("Per cent")
    a2.set_title("The ratio each meaning produces", fontsize=10)
    fig.tight_layout()
    cap = ("Figure 9.1: One label, two measures. Left: the label Deposits in the finance pack (hatched) means fixed-term "
           "deposits only; in the treasury pack it means customer deposits. Right: the loan-to-deposit ratio computed with each meaning. "
           "Only the treasury figure matches metric card MC-LDR.")
    alt = ("Two bar charts. Left: GL-PACK Deposits 414,640 and TMI Deposits 638,140 CU thousands. Right: TMI loan-to-deposit ratio "
           "81.48 per cent, matching the card, and GL-PACK 125.40 per cent, computed with fixed-term deposits only as denominator.")
    save(fig, "fig-9-1-one-label-two-measures", rows, cap, alt, "labs/ch09_evidence_card/evidence.py")
    return rows


def fig_timeline():
    qs = EV.query_cases()
    dom = [e for e in EV.EXTRACTS.values() if e["perimeter"] == "DOM-RETAIL"]
    rows = [{"extract": e["extract_id"], "as_of": e["as_of_date"], "extracted_at": e["extracted_at"], "status": e["status"],
             "ftd_balance": EV.balance_from(e["extract_id"], "MC-FTD-BAL")} for e in sorted(dom, key=lambda e: e["extracted_at"])]
    ev = [("x", r) for r in rows] + [("q", q) for q in qs if q["id"] in ("Q1", "Q2", "Q3")]
    ev.sort(key=lambda e: e[1]["extracted_at"] if e[0] == "x" else e[1]["params"]["known_at"])
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ylab = {"2026-09-30": 0, "2026-10-31": 1, "2026-11-30": 2}
    ticks = []
    for i, (kind, r) in enumerate(ev):
        if kind == "x":
            y = ylab[r["as_of"]]
            final = r["status"] == "FINAL"
            ax.plot(i, y, "o" if final else "s", markersize=11, markerfacecolor="black" if final else "white", markeredgecolor="black")
            ax.text(i, y - 0.32, f"{r['extract']}\n{r['ftd_balance']:,} ({r['status'].lower()})", fontsize=7, ha="center")
            ticks.append(r["extracted_at"].replace("T", "\n"))
        else:
            ax.axvline(i, color="black", linestyle=":", linewidth=1)
            c = "abstain" if r["correct"] is None else f"{r['correct']['balance_cu_k']:,}"
            ax.text(i, 2.45, f"{r['id']} (Nov balance)\ngoverned: {c}\nnaive: {r['naive']['balance_cu_k']:,}", fontsize=7, ha="center",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
            ticks.append(r["params"]["known_at"].replace("T", "\n"))
    rows += [{"extract": q["id"], "as_of": q["params"]["period_end"], "extracted_at": q["params"]["known_at"], "status": "query",
              "ftd_balance": "" if q["correct"] is None else q["correct"]["balance_cu_k"]} for _, q in [e for e in ev if e[0] == "q"]]
    ax.set_xticks(range(len(ev)), ticks, fontsize=7)
    ax.set_xlim(-0.6, len(ev) - 0.4)
    ax.set_xlabel("Known-at time, in time order (not to scale)")
    ax.set_title("Domestic Bank retail extracts: effective date against known-at time", fontsize=10)
    fig.tight_layout()
    ax.set_yticks([0, 1, 2], ["as of 30 Sep", "as of 31 Oct", "as of 30 Nov"])
    ax.set_ylim(-0.7, 3.1)
    fig.tight_layout()
    cap = ("Figure 9.2: Each marker is one extract, placed by when it existed (horizontal, in time order, not to scale) and which "
           "month-end it describes (vertical); the hollow square is provisional. Dotted lines are three query times for the November balance: the governed "
           "query abstains until the final extract exists, while the naive query always answers.")
    alt = ("Timeline. Extracts: 30 Sep final 410,790 (1 Oct); 31 Oct final 412,640 (2 Nov); 30 Nov provisional 414,100 (1 Dec); "
           "30 Nov final 414,640 (2 Dec). At 15 Nov the governed query abstains and the naive query returns 412,640; at 1 Dec 12:00 "
           "governed abstains, naive returns 414,100; at 3 Dec both return 414,640.")
    save(fig, "fig-9-2-extract-timeline", rows, cap, alt, "labs/ch09_evidence_card/evidence.py")
    return rows


def fig_routes():
    LS = load("lesson", ROOT / "labs" / "ch10_mixed_cohort" / "lesson.py")
    c = LS.compare_routes()
    codes = ["A1-PEND", "A2-DUP", "A3-SIGN", "A4-DUP", "A5-PERIOD", "A6-AUTH"]
    rows = [{"error": k, "ROUTE-P": c["routes"]["ROUTE-P"]["item_errors"].get(k, 0),
             "ROUTE-T": c["routes"]["ROUTE-T"]["item_errors"].get(k, 0)} for k in codes]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    w = 0.38
    for i, r in enumerate(rows):
        ax.bar(i - w / 2, r["ROUTE-P"], w, color="white", edgecolor="black", hatch="//", label="Analyst-first (paper)" if i == 0 else None)
        ax.bar(i + w / 2, r["ROUTE-T"], w, color="#8c8c8c", edgecolor="black", label="Engineer-first (failing tests)" if i == 0 else None)
        for dx, v in ((-w / 2, r["ROUTE-P"]), (w / 2, r["ROUTE-T"])):
            ax.text(i + dx, v + 0.1, str(v), ha="center", fontsize=9)
    ax.set_xticks(range(len(rows)), [r["error"] for r in rows], fontsize=9)
    ax.set_ylabel("Learners making the error (of 8 per route)")
    ax.set_ylim(0, 8)
    ax.legend(fontsize=9, loc="upper right")
    ax.set_title(f"AS-DCB-11: passes {c['routes']['ROUTE-P']['pass_count']}/8 and {c['routes']['ROUTE-T']['pass_count']}/8; "
                 f"two-sided exact p = {c['fisher_two_sided_p']}", fontsize=10)
    fig.tight_layout()
    cap = ("Figure 10.1: Errors on the same Digital Cooperative Bank assessment by route. The pass counts barely differ; the error "
           "profiles do. Paper-route learners mostly missed the repeated export row; test-route learners mostly reversed the sign of "
           "the dividend credited.")
    alt = ("Grouped bar chart of six error codes. Analyst-first: A2-DUP 1, A4-DUP 5, A6-AUTH 1, others 0. Engineer-first: A1-PEND 1, "
           "A3-SIGN 5, A5-PERIOD 1, A6-AUTH 1, others 0. Passes 6 of 8 and 5 of 8; exact two-sided p-value 1.000.")
    save(fig, "fig-10-1-route-error-profiles", rows, cap, alt, "labs/ch10_mixed_cohort/lesson.py")
    return rows


def fig_exam():
    EX = load("exam02", ROOT / "labs" / "exam02_part_two" / "exam.py")
    k = EX.assessor_key()
    rows = [{"variant": v, "closing": k[v]["closing"], "control": k[v]["control"], "residual": k[v]["residual"],
             "disposition": k[v]["disposition"], "naive_closing": k["naive"][v]["closing"], "naive_residual": k["naive"][v]["residual"],
             "exceptions": " ".join(e["row"] + ":" + e["code"] for e in k[v]["exceptions"])} for v in ("BASE", "V-LABEL", "V-LATE", "V-UNIT")]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, r in enumerate(rows):
        ax.bar(i, r["residual"], color="white", edgecolor="black", hatch="//")
        ax.text(i, r["residual"] + 60, f"{r['residual']:,}\n{r['disposition'].split(' WITH')[0].replace('RELEASE AS AT CUTOFF', 'release as at')}",
                ha="center", fontsize=8)
        nv = "relaxed: 0" if r["naive_residual"] == 0 else f"relaxed: {r['naive_residual']:,}"
        ax.text(i, -420, nv, ha="center", fontsize=8)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(range(len(rows)), ["Base", "Ambiguous label\n(R03)", "Late observation\n(R09)", "Missing unit\n(R01)"], fontsize=9)
    ax.set_ylim(-700, 3300)
    ax.set_ylabel("Control closing minus rebuilt closing\n(CU thousands)")
    ax.set_title("Examination 2, XBG-South January 2027: the contract makes each change visible", fontsize=10)
    fig.tight_layout()
    cap = ("Figure E2.1: Residual against the ledger control under each examiner change when the data contract is applied. "
           "Each residual equals a preserved exception, or cannot be explained and forces a hold. Below the axis: the residual if "
           "the contract is relaxed, which hides the label and late-row changes and turns the missing unit into a residual of millions.")
    alt = ("Bar chart of residuals: base 0, release; ambiguous label 1,250, hold; late observation 500, release as at cutoff with a "
           "restatement note; missing unit 2,400, hold. With the contract relaxed the residuals are 0, 0, 0 and -2,397,600.")
    save(fig, "fig-e2-1-exam-residuals", rows, cap, alt, "labs/exam02_part_two/exam.py")
    return rows


if __name__ == "__main__":
    for f in (fig_labels, fig_timeline, fig_routes, fig_exam):
        print(f.__name__, f())
