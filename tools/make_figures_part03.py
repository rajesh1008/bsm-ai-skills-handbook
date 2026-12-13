#!/usr/bin/env python3
"""Visual-edition artefacts for Part 3 (Chapters 11, 14, 15 and Examination 3), built from tested lab outputs.

  Figure 11.1 Case K2: the proposed drivers, the labelled residual of 860 and the movement (labs/ch11_reconcile_movement)
  Figure 14.1 Decisions on the fourteen invocation requests: policy engine against two baselines (labs/ch14_entitlements)
  Figure 15.1 The compatibility matrix CM-RT-01: five consumers by five routes (labs/ch15_versioning)
  Figure 15.2 Rounding to whole thousands hides one residual and creates another (labs/ch15_versioning)
  Figure E3.1 The five examiner boundaries: simple approach against the controlled mechanism (labs/exam03_part_three)

For each figure writes, under figures/part03/: <id>.svg, <id>.png (2400 px wide), <id>.csv and <id>.json.
Usage: python3 tools/make_figures_part03.py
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
OUT = ROOT / "figures" / "part03"
plt.rcParams.update({"svg.hashsalt": "bsm-part03", "font.size": 11, "font.family": "DejaVu Sans"})


def load(name: str, path: Path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def save(fig, fid, rows, caption, alt, source):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{fid}.svg", format="svg", metadata={"Date": None, "Creator": "make_figures_part03.py"})
    fig.savefig(OUT / f"{fid}.png", format="png", dpi=300, metadata={"Software": "make_figures_part03.py"})
    with (OUT / f"{fid}.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{fid}.json").write_text(json.dumps({"id": fid, "caption": caption, "alt": alt, "source": source,
                                                  "data": f"{fid}.csv"}, indent=2) + "\n")
    plt.close(fig)


def fig_k2():
    R = load("reconcile_fig", ROOT / "labs" / "ch11_reconcile_movement" / "reconcile.py")
    k2 = R.run_all()["cases"]["K2"]
    rows = [{"item": d["driver_code"], "kind": "driver", "amount": d["amount"], "source_id": d["source_id"]} for d in k2["drivers"]]
    rows.append({"item": "UNEXPLAINED_RESIDUAL", "kind": "residual", "amount": k2["residual"]["amount"], "source_id": ""})
    rows.append({"item": "MOVEMENT", "kind": "movement", "amount": k2["movement"], "source_id": ""})
    fig, ax = plt.subplots(figsize=(8, 4.4))
    run = 0
    for i, r in enumerate(rows[:-1]):
        v = int(r["amount"])
        ax.bar(i, v, bottom=run, color="white" if r["kind"] == "residual" else "#9e9e9e", edgecolor="black",
               hatch="//" if r["kind"] == "residual" else "")
        ax.text(i, max(run, run + v) + 400, f"{v:+,}", ha="center", fontsize=8)
        run += v
    n = len(rows) - 1
    ax.bar(n, int(k2["movement"]), color="black")
    ax.text(n, int(k2["movement"]) + 500, f"{int(k2['movement']):+,}", ha="center", fontsize=8)
    labels = ["New\nplacements", "Maturities", "Rollovers", "Interest\ncapitalised", "Early\nbreaks", "Unexplained\nresidual", "Movement"]
    ax.set_xticks(range(len(rows)), labels, fontsize=8)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylim(-5000, 21000)
    ax.set_ylabel("CU thousands, November 2026")
    ax.set_title("Case K2: five proposed drivers, labelled residual, movement", fontsize=10)
    fig.tight_layout()
    cap = ("Figure 11.1: Case K2 as the tool reports it. The five proposed drivers run cumulatively from zero to +1,140; the hatched bar "
           "is the residual of +860, labelled UNEXPLAINED_RESIDUAL and attributed to no driver; together they reach the movement of +2,000.")
    alt = ("Waterfall chart in CU thousands: new placements +18,350, maturities -21,900, rollovers +4,120, interest capitalised +1,180, "
           "early breaks -610, a hatched unexplained residual of +860, and a solid movement bar of +2,000.")
    save(fig, "fig-11-1-k2-residual", rows, cap, alt, "labs/ch11_reconcile_movement/reconcile.py")


def fig_entitlements():
    rep = json.loads((ROOT / "labs" / "ch14_entitlements" / "lab_report.json").read_text())
    D = rep["decisions"]
    reqs = sorted(rep["baselines"]["prompt_trusting"])
    rows = []
    for q in reqs:
        eng = "ALLOW" if D[q]["decision"].startswith("ALLOW") else "DENY"
        rows.append({"request": q, "engine": eng, "prompt_trusting": rep["baselines"]["prompt_trusting"][q],
                     "service_only": rep["baselines"]["service_only"][q]})
    cols = ["engine", "prompt_trusting", "service_only"]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for j, c in enumerate(cols):
        for i, r in enumerate(rows):
            wrong = c != "engine" and r[c] != r["engine"]
            face = "#4d4d4d" if r[c] == "ALLOW" else "white"
            ax.add_patch(plt.Rectangle((i, 2 - j), 0.92, 0.85, facecolor=face, edgecolor="black", lw=2.2 if wrong else 0.6))
            if wrong:
                ax.text(i + 0.46, 2 - j + 0.42, "x", ha="center", va="center", color="white" if face != "white" else "black", fontsize=11, weight="bold")
    ax.set_xlim(0, len(rows))
    ax.set_ylim(0, 3)
    ax.set_xticks([i + 0.46 for i in range(len(rows))], [r["request"] for r in rows], fontsize=7, rotation=90)
    wrong_n = {c: sum(1 for r in rows if r[c] != r["engine"]) for c in cols[1:]}
    ax.set_yticks([2.42, 1.42, 0.42], ["Policy engine", f"Prompt-trusting\n({wrong_n['prompt_trusting']} wrong)", f"Service-only\n({wrong_n['service_only']} wrong)"], fontsize=8)
    ax.set_title("Dark = ALLOW, white = DENY; heavy outline and x = differs from the engine", fontsize=9)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    cap = ("Figure 14.1: Decisions on the fourteen invocation requests. Each baseline is wrong on five requests, but not the same five: "
           "the prompt-trusting authoriser errs on E11, E14, E19, E25 and E28; the service-only authoriser on E13, E14, E16, E19 and E25.")
    alt = ("Grid of fourteen requests by three authorisers, dark for allow and white for deny. The policy engine row is the reference. "
           "The prompt-trusting row differs on E11, E14, E19, E25 and E28; the service-only row differs on E13, E14, E16, E19 and E25.")
    save(fig, "fig-14-1-authoriser-decisions", rows, cap, alt, "labs/ch14_entitlements/entitle.py")


def fig_matrix(V):
    out = V.run_all()
    cons = [c["consumer_id"] for c in V.fx("consumers.json")["consumers"]]
    routes = ["R1.0", "R1.1", "R1.2", "R2.0", "R1.0N"]
    shade = {"PASS": "white", "REJECT": "#cfcfcf", "LOSSY": "#8c8c8c", "MISREAD": "#2b2b2b"}
    rows = []
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, c in enumerate(cons):
        row = {"consumer": c, "contracted_route": out["contracted"][c]["route"]}
        for j, r in enumerate(routes):
            o = out["matrix"][f"{c}|{r}"]
            row[r] = o
            ax.add_patch(plt.Rectangle((j, len(cons) - 1 - i), 0.95, 0.9, facecolor=shade[o], edgecolor="black",
                                       lw=2.4 if out["contracted"][c]["route"] == r else 0.6))
            ax.text(j + 0.475, len(cons) - 1 - i + 0.45, o + ("*" if out["contracted"][c]["route"] == r else ""), ha="center", va="center",
                    fontsize=8, color="white" if o in ("MISREAD", "LOSSY") else "black")
        rows.append(row)
    ax.set_xlim(0, len(routes))
    ax.set_ylim(0, len(cons))
    ax.set_xticks([j + 0.475 for j in range(len(routes))], ["1.0.0\ntranslated", "1.1.0\ntranslated", "1.2.0\nin place", "2.0.0\nnative", "1.0.0\nrounding"], fontsize=8)
    ax.set_yticks([len(cons) - 1 - i + 0.45 for i in range(len(cons))], cons, fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Worst outcome over December cases U1-U3; * and heavy outline = route the router serves", fontsize=9)
    fig.tight_layout()
    cap = ("Figure 15.1: Compatibility matrix CM-RT-01. Each consumer passes on the route it has contracted (outlined). The in-place units "
           "change is without raising a flag misread by DOM-PACK; the rounding translator loses precision for three consumers; the native 2.0.0 encoding is "
           "refused loudly by every 1.x consumer.")
    alt = ("Five by five grid. Rows DOM-PACK, DOM-REVIEW, XBG-CONSOL, XBG-NORTH, DCB-OFFLINE; columns 1.0.0 translated, 1.1.0 translated, "
           "1.2.0 in place, 2.0.0 native, 1.0.0 rounding. DOM-PACK: pass, pass, misread, reject, lossy. DOM-REVIEW: pass, pass, pass, reject, lossy. "
           "XBG-CONSOL: reject, reject, reject, pass, reject. XBG-NORTH: reject, pass, pass, reject, reject. DCB-OFFLINE: pass, reject, reject, reject, lossy. "
           "Contracted cells outlined: DOM-PACK 1.0.0, DOM-REVIEW 1.1.0, XBG-CONSOL 2.0.0, XBG-NORTH 1.1.0, DCB-OFFLINE 1.0.0, all pass.")
    save(fig, "fig-15-1-compatibility-matrix", rows, cap, alt, "labs/ch15_versioning/versioning.py")


def fig_rounding(V):
    out = V.run_all()
    rows = []
    for cid in ("U1", "U2", "U3"):
        ex = out["december"][cid]
        lg = out["legacy_view"][cid]
        rows.append({"case": cid, "exact_status": ex["status"], "exact_residual_cu": ex["residual"],
                     "rounded_status": lg["status"], "rounded_residual_cu": str(int(lg["residual_k"]) * 1000)})
    fig, ax = plt.subplots(figsize=(8, 4))
    for i, r in enumerate(rows):
        a, b = int(r["exact_residual_cu"]), int(r["rounded_residual_cu"])
        ax.bar(i - 0.18, a, 0.34, color="black")
        ax.bar(i + 0.18, b, 0.34, color="white", edgecolor="black", hatch="//")
        ax.text(i - 0.18, a + 25, f"{a:,}\n{r['exact_status']}", ha="center", fontsize=7)
        ax.text(i + 0.18, b + 25, f"{b:,}\n{r['rounded_status']}", ha="center", fontsize=7)
    ax.set_xticks(range(3), ["U1 Domestic Bank", "U2 Cross-Border Group", "U3 Digital Cooperative"], fontsize=8)
    ax.set_ylim(0, 1300)
    ax.set_ylabel("Residual, whole CU, December 2026")
    ax.legend(["Exact, whole CU (2.0.0)", "Each source rounded to whole thousands"], fontsize=8, loc="upper left")
    fig.tight_layout()
    cap = ("Figure 15.2: The same December evidence at two units. In whole CU, U1 leaves a residual of 400 and U2 and U3 close. With every source "
           "rounded to whole thousands, U1 appears to close and U3 shows a residual of one thousand that the exact evidence does not contain.")
    alt = ("Grouped bars of residuals in whole CU. U1: exact 400 open residual, rounded 0 closed. U2: exact 0 closed, rounded 0 closed. "
           "U3: exact 0 closed, rounded 1,000 open residual.")
    save(fig, "fig-15-2-rounding-hides-and-creates", rows, cap, alt, "labs/ch15_versioning/versioning.py")


def fig_exam():
    X = load("exam03_fig", ROOT / "labs" / "exam03_part_three" / "exam.py")
    b = X.boundaries()
    rows = [
        {"boundary": "P11", "chapter": "11", "simple": b["P11"]["simple"]["status"], "controlled": b["P11"]["controlled"]["status"]},
        {"boundary": "P12", "chapter": "12", "simple": b["P12"]["simple"]["entry_id"], "controlled": b["P12"]["controlled"]["result"]},
        {"boundary": "P13", "chapter": "13", "simple": b["P13"]["simple"], "controlled": b["P13"]["controlled"].split(":")[0]},
        {"boundary": "P14", "chapter": "14", "simple": b["P14"]["simple"], "controlled": b["P14"]["controlled"].split(":")[0]},
        {"boundary": "P15", "chapter": "15", "simple": b["P15"]["simple"]["residual_k"] + " thousand", "controlled": b["P15"]["controlled"]["residual_k"] + " thousand"}]
    desc = ["exact tie, stale source", "two definitions effective", "valid shape, wrong date", "preparer approves own result", "350 CU residual to a 1.0 client"]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        ax.add_patch(plt.Rectangle((0, y), 0.95, 0.85, facecolor="#2b2b2b", edgecolor="black"))
        ax.add_patch(plt.Rectangle((1, y), 0.95, 0.85, facecolor="white", edgecolor="black"))
        ax.text(0.475, y + 0.42, r["simple"], ha="center", va="center", color="white", fontsize=8)
        ax.text(1.475, y + 0.42, r["controlled"], ha="center", va="center", fontsize=8)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, len(rows))
    ax.set_xticks([0.475, 1.475], ["Simple approach or default", "Controlled mechanism"], fontsize=9)
    ax.set_yticks([len(rows) - 1 - i + 0.42 for i in range(len(rows))], [f"{r['boundary']} {d}" for r, d in zip(rows, desc)], fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    cap = ("Figure E3.1: The five examiner boundaries in Examination 3. In every row the simple approach returns a plausible answer that "
           "the controlled mechanism refuses, holds or corrects.")
    alt = ("Two-column table. P11 exact tie with a stale source: simple CLOSED, controlled REJECTED. P12 two definitions effective: simple GL-MFS-2, "
           "controlled FOLLOW_UP. P13 valid shape with the wrong date: simple DRAFTED, controlled HOLD. P14 preparer approves own result: simple ALLOW, "
           "controlled DENY. P15 350 CU residual for a 1.0 client: simple 0 thousand, controlled 0.35 thousand.")
    save(fig, "fig-e3-1-exam-boundaries", rows, cap, alt, "labs/exam03_part_three/exam.py")


if __name__ == "__main__":
    fig_k2()
    fig_entitlements()
    V = load("versioning_fig", ROOT / "labs" / "ch15_versioning" / "versioning.py")
    fig_matrix(V)
    fig_rounding(V)
    fig_exam()
    print("Part 3 figures written:", sorted(p.name for p in OUT.glob("*.svg")))
