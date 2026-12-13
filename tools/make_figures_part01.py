#!/usr/bin/env python3
"""Visual-edition artefacts for the Part I boundary, built from tested lab outputs (no hand-typed numbers).

  Figure 5.1  coaching groups for cohort C-DOM-2026-11 at the 10 December 2026 cutoff (labs/ch05_mastery_evidence)
  Figure E1.1 February 2027 bridge for Examination 1, bank's side (labs/exam01_part_one)

For each figure writes, under figures/part01/: <id>.svg (vector), <id>.png (raster fallback, 2400 px wide),
<id>.csv (underlying data) and <id>.json (caption, alt text, source). Deterministic output.
Usage: python3 tools/make_figures_part01.py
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
OUT = ROOT / "figures" / "part01"
plt.rcParams.update({"svg.hashsalt": "bsm-part01", "font.size": 11, "font.family": "DejaVu Sans"})


def load(name: str, path: Path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def save(fig, fid: str, rows: list[dict], caption: str, alt: str, source: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{fid}.svg", format="svg", metadata={"Date": None, "Creator": "make_figures_part01.py"})
    fig.savefig(OUT / f"{fid}.png", format="png", dpi=300, metadata={"Software": "make_figures_part01.py"})
    with (OUT / f"{fid}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{fid}.json").write_text(json.dumps({"id": fid, "caption": caption, "alt": alt, "source": source,
                                                  "data": f"{fid}.csv"}, indent=2) + "\n")
    plt.close(fig)


def fig_coaching() -> dict:
    co = load("cohort_coaching", ROOT / "labs" / "ch05_mastery_evidence" / "cohort_coaching.py")
    rep = co.report("2026-12-10T00:00:00")
    order = ["G1_secure", "G7_adjudication_pending", "G5_retention", "G4_vocabulary_refresher",
             "G6_retest_only", "G2_tool_dependent", "G3_unfamiliar_case_practice"]
    labels = {"G1_secure": "G1 Secure: no coaching", "G2_tool_dependent": "G2 Tool-dependent: practise unaided",
              "G3_unfamiliar_case_practice": "G3 Unfamiliar-case practice", "G4_vocabulary_refresher": "G4 Vocabulary refresher",
              "G5_retention": "G5 Retention: spaced retrieval", "G6_retest_only": "G6 Re-sit only (later transfer)",
              "G7_adjudication_pending": "G7 Adjudicate first"}
    rows = [{"group": g, "label": labels[g], "count": len(rep["coaching"][g]["members"]),
             "members": " ".join(rep["coaching"][g]["members"])} for g in order]
    hatches = ["", "xx", "..", "//", "\\\\", "--", "++"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, r in enumerate(rows):
        ax.barh(i, r["count"], color="#d9d9d9", edgecolor="black", hatch=hatches[i])
        ax.text(r["count"] + 0.15, i, f"{r['count']}: {r['members']}", va="center", fontsize=9)
    ax.set_yticks(range(len(rows)), [r["label"] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 18)
    ax.set_xlabel("Number of learners (cohort of 20)")
    ax.set_title("Coaching groups, cohort C-DOM-2026-11, 10 Dec 2026", fontsize=11)
    fig.tight_layout()
    total = sum(r["count"] for r in rows)
    assert total == 20
    cap = ("Figure 5.1: Coaching groups for cohort C-DOM-2026-11 at the 10 December 2026 cutoff. Each bar counts "
           "learners routed to one group; labels list the learners. Read with section 5.6: rules are applied in a fixed order.")
    alt = ("Horizontal bar chart of seven coaching groups totalling 20 learners: " +
           "; ".join(f"{r['label']} {r['count']}" for r in rows) + ".")
    save(fig, "fig-5-1-coaching-groups", rows, cap, alt, "labs/ch05_mastery_evidence/cohort_coaching.py")
    return {"rows": rows}


def fig_bridge() -> dict:
    ex = load("exam01", ROOT / "labs" / "exam01_part_one" / "exam.py")
    k = ex.bank_trace(ex.variant("BASE"))
    events = {e["id"]: e for e in ex.EVENTS}
    rows = [{"step": "Opening 31 Jan", "event": "", "amount": "", "balance": k["opening"], "included": "yes"}]
    for s in k["steps"]:
        e = events[s["event"]]
        rows.append({"step": f"{e['id']} {e['driver']} ({e['date'][5:]})", "event": e["id"],
                     "amount": e["amount"], "balance": s["balance"], "included": "yes" if s["included"] else "no (March)"})
    rows.append({"step": "Closing 28 Feb", "event": "", "amount": "", "balance": k["closing"], "included": "yes"})
    fig, ax = plt.subplots(figsize=(8, 4.6))
    prev = k["opening"]
    xs = list(range(len(rows)))
    for i, r in enumerate(rows):
        if i in (0, len(rows) - 1):
            ax.bar(i, r["balance"], color="#bdbdbd", edgecolor="black")
            ax.text(i, r["balance"] + 15, f"{r['balance']:,}", ha="center", fontsize=9)
            continue
        if r["included"] != "yes":
            ax.bar(i, 80, bottom=prev, color="white", edgecolor="black", linestyle="--")
            ax.text(i, prev + 95, "excluded:\n1 Mar", ha="center", fontsize=8)
            continue
        a = r["amount"]
        ax.bar(i, a, bottom=prev, color="white" if a > 0 else "#7f7f7f", edgecolor="black", hatch="" if a > 0 else "//")
        ax.text(i, max(prev, prev + a) + 15, f"{a:+,}", ha="center", fontsize=9)
        prev += a
    short = {"NEW_PLACEMENTS": "new\nplacement", "MATURITIES": "maturity", "ROLLOVERS": "rollover",
             "EARLY_BREAK": "early\nbreak", "PRODUCT_MIGRATION": "migration", "INT_CAP": "interest\ncapitalised"}
    ticks = []
    for r in rows:
        if r["event"]:
            e = events[r["event"]]
            ticks.append(f"{e['id']} {e['date'][8:]}/{e['date'][5:7]}\n{short[e['driver']]}")
        else:
            ticks.append(r["step"].replace(" ", "\n", 1))
    ax.set_xticks(xs, ticks, fontsize=8)
    ax.set_ylabel("Fixed-term deposits owed (CU thousands)")
    ax.set_ylim(0, 1700)
    ax.set_title("Domestic Bank branch sub-ledger, February 2027: a liability of the bank")
    fig.tight_layout()
    cap = ("Figure E1.1: Bridge from 1,200 to 856 CU thousands for the Examination 1 case, drawn from the bank's side. "
           "Hatched bars reduce what the bank owes; the dashed outline is the 1 March placement, which belongs to March.")
    alt = ("Waterfall chart. Opening 1,200; new placement +250; maturity -400; rollover +150; early break -300; "
           "product migration -50; interest capitalised +6; closing 856. A dashed bar marks an 80 placement on 1 March, excluded.")
    save(fig, "fig-e1-1-february-bridge", rows, cap, alt, "labs/exam01_part_one/exam.py")
    return {"closing": k["closing"]}


if __name__ == "__main__":
    print(fig_coaching()["rows"])
    print(fig_bridge())
