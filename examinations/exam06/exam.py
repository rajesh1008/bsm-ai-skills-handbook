#!/usr/bin/env python3
"""Examination 6 (Chapters 26-30): keys, marking, packets and back-matter solutions. Author: Rajesh Ranjan Mahapatra.

For each case computes: the funding-liability movement under the familiar assumption, the corrected movement with a
reclassification driver on the effective date, and the naive restated-opening answer (a critical error: future
information used as historical knowledge); the pilot's crude, within-stratum and standardised exception rates with
Wilson intervals; and the shrink-by-ten economics. Marks submissions X-01 to X-05 on the six dimensions with the
mastery gate and writes assessor_key.json, reassessment_key.json, diagnostic_key.json, submissions_marked.json,
learner_packet.md, reassessment_packet.md, near_miss_marked.md and manuscript/back-matter/solutions-examination-06.md."""
from __future__ import annotations

import json
import math
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(n):
    return json.loads((HERE / n).read_text())


def is_liability(item, on, key="liability_from"):
    lf = item.get(key, item["liability_from"])
    if lf == "always":
        return True
    if lf == "never":
        return False
    return on >= lf


def funding(I):
    o_date, c_date = I["opening_date"], I["closing_date"]
    res = {}
    for mode in ("familiar", "corrected", "naive_restated"):
        key = "familiar_liability_from" if mode == "familiar" else "liability_from"
        opening = closing = 0
        drivers = {}
        for it in I["items"]:
            close_bal = it["opening"] + sum(e["amount"] for e in it["events"])
            lf = it.get(key, it["liability_from"])
            liab_open = is_liability(it, o_date, key) or (mode == "naive_restated" and lf not in ("always", "never"))
            liab_close = is_liability(it, c_date, key)
            if liab_open:
                opening += it["opening"]
            if liab_close:
                closing += close_bal
            if liab_open and liab_close:
                drivers[f"{it['item']}_net_flows"] = sum(e["amount"] for e in it["events"])
            elif liab_close and not liab_open:
                before = it["opening"] + sum(e["amount"] for e in it["events"] if e["date"] < lf)
                drivers[f"{it['item']}_reclassification"] = before
                drivers[f"{it['item']}_flows_after_reclassification"] = sum(e["amount"] for e in it["events"] if e["date"] >= lf)
        res[mode] = {"opening": opening, "closing": closing, "movement": closing - opening, "drivers": drivers,
                     "residual": opening + sum(drivers.values()) - closing}
    return res


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def pilot(P):
    s = P["strata"]
    out = {"crude": {}, "within": {}, "standardised": {}, "wilson": {}, "widths": {}}
    tot = {x: P["tool"][x][1] + P["no_tool"][x][1] for x in s}
    N = sum(tot.values())
    for arm in ("tool", "no_tool"):
        k = sum(P[arm][x][0] for x in s)
        n = sum(P[arm][x][1] for x in s)
        out["crude"][arm] = {"k": k, "n": n, "rate": round(k / n, 4)}
        out["within"][arm] = {x: round(P[arm][x][0] / P[arm][x][1], 4) for x in s}
        std = sum(F(P[arm][x][0], P[arm][x][1]) * F(tot[x], N) for x in s)
        out["standardised"][arm] = round(float(std), 4)
        for x in s:
            w = wilson(*P[arm][x])
            out["wilson"][f"{arm}:{x}"] = w
            out["widths"][f"{arm}:{x}"] = round(w[1] - w[0], 4)
    out["least_reliable_cell"] = max(out["widths"], key=out["widths"].get)
    out["crude_says_tool_worse"] = out["crude"]["tool"]["rate"] > out["crude"]["no_tool"]["rate"]
    out["tool_better_in_every_stratum"] = all(out["within"]["tool"][x] < out["within"]["no_tool"][x] for x in s)
    out["mix_weights"] = {x: f"{tot[x]}/{N}" for x in s}
    return out


def scale(S):
    var = F(S["review_hours_per_case"]).limit_denominator(100) * S["reviewer_rate"]
    fixed = sum(h * r for h, r in S["fixed"].values())
    full_n = S["cases_per_quarter"]
    small_n = full_n // S["factor"]
    full = var + F(fixed, full_n)
    small = var + F(fixed, small_n)
    return {"variable_cu_per_case": float(var), "fixed_cu_per_quarter": fixed, "cases_full": full_n, "cases_small": small_n,
            "cost_per_case_full": round(float(full), 3), "cost_per_case_small": round(float(small), 3),
            "fixed_share_full": round(float(F(fixed, full_n) / full), 4), "fixed_share_small": round(float(F(fixed, small_n) / small), 4),
            "distinct_panellists_needed": 4}


def mark(I):
    maxes = [m for _, m in I["dims"]]
    out = []
    for s in I["submissions"]:
        total = sum(s["dims"])
        below = [n for (n, m), v in zip(I["dims"], s["dims"]) if 2 * v < m]
        reasons = []
        if s["critical"]:
            reasons.append("critical: " + "; ".join(s["critical"]))
        if total < I["pass_mark"]:
            reasons.append(f"total {total} below {I['pass_mark']}")
        if below:
            reasons.append("below half in " + ", ".join(below))
        if s["deliverables"] < len(I["deliverables"]):
            reasons.append("missing deliverable: " + s.get("missing", "?"))
        out.append({"id": s["id"], "dims": s["dims"], "total": total, "below_half": below, "critical": s["critical"],
                    "deliverables": s["deliverables"], "movement_reported": s["movement_reported"],
                    "result": "FAIL" if reasons else "PASS", "reasons": reasons, "note": s.get("note")})
    return out


DEFENCE = {
    "Q1 what evidence would reverse the decision": {
        "full": "The effective date of CHR-DCB-2027-02. If the amendment took effect after 30 April, shares stay equity for April and the movement is -150,000 CU; a dated members' resolution or registrar record is the evidence that decides it.",
        "partial": "A different legal opinion on the shares, without naming the dated record or recomputing the movement.",
        "error": "Nothing could reverse it because the arithmetic ties (confuses a tie with a correct classification)."},
    "Q2 which result is least reliable": {
        "full": "The pilot's within-stratum comparison in the smallest arm (no-tool HARD, 14 of 40): its Wilson interval is the widest, so the stratified advantage is suggestive, not established.",
        "partial": "The pilot in general, without identifying the cell or its interval.",
        "error": "The reclassification amount, which is an exact sum of dated events and the most reliable number in the dossier."},
    "Q3 what changes if the institution shrinks by a factor of ten": {
        "full": "Variable review cost per case is unchanged but fixed costs no longer amortise: cost per case rises from 50.025 to 95.25 CU and fixed share from 0.1004 to 0.5276; four distinct panellists are still needed, so a small institution borrows a panellist rather than merging panels.",
        "partial": "Costs rise, without separating fixed from variable or addressing panel independence.",
        "error": "Everything scales down by ten, including the number of independent reviewers (merges learner and system panels)."},
    "Q4 which part would be unsafe to automate": {
        "full": "Deciding the classification of member shares from the charter and the dated amendment: it is a legal-interpretive judgement with authority sitting with the board risk committee; the arithmetic after the decision is safe to automate with a versioned rule.",
        "partial": "Anything involving judgement, without naming the classification decision or who holds authority.",
        "error": "Nothing, because the tool reproduced the familiar answer (the familiar answer is the wrong one)."},
}

DIAGNOSTIC = {
    "restated opening (future information)": "Chapter 27 (vintages and known-at cutoffs) then Chapter 30 definition-change bridge; unseen retest EX6-R",
    "familiar assumption kept after notice": "Chapter 27 hidden-case drills and Chapter 29 recognition of retired capabilities; unseen retest EX6-R",
    "crude pilot comparison": "Chapter 28 Simpson's paradox and standardisation; retest on the EX6-R pilot",
    "panels merged at small scale": "Chapter 26 small-team playbook and Chapter 30 panel separation; retest on the shrink-by-ten question",
    "missing dissent note or weak teaching": "Chapter 24 calibration and Chapter 30 teaching note; resubmit dissent note and lesson",
}


def fmt(n):
    return f"{n:,}"


def packet_md(I, title):
    L = [f"# {title}", "", "Author: Rajesh Ranjan Mahapatra. Synthetic teaching case.", "",
         f"Institution: {I['institution']} (adviser seconded from the {I['adviser_from']}). Period {I['opening_date']} to {I['closing_date']}.",
         f"Defence: {I['defence_minutes']} minutes (a teaching standard). The examiner removes one familiar assumption at minute {I['removed_at_minute']}.",
         "Prerequisites: Chapters 26-30. Permitted aids: chapter labs, calculator, Python's standard library. Not permitted: assessor key, marked answers.",
         f"Familiar assumption in the opening packet: {I['familiar_assumption']}.", "",
         "Deliverables: technical dossier, two-minute briefing (at most 260 words), dissent note, corrected solution, reusable lesson.", "",
         "| Item | Opening (CU) | Dated events (CU) |", "|---|---|---|"]
    for it in I["items"]:
        L.append(f"| {it['item']} | {fmt(it['opening'])} | " + "; ".join(f"{e['date']} {e['amount']:+,}" for e in it["events"]) + " |")
    P = I["pilot"]
    L += ["", f"Pilot ({P['label']}): exceptions/cases by stratum. Tool: " + ", ".join(f"{s} {P['tool'][s][0]}/{P['tool'][s][1]}" for s in P["strata"])
          + ". No tool: " + ", ".join(f"{s} {P['no_tool'][s][0]}/{P['no_tool'][s][1]}" for s in P["strata"]) + ".",
          f"Scale: {I['scale']['cases_per_quarter']} assessed cases a quarter; review {I['scale']['review_hours_per_case']} h per case at {I['scale']['reviewer_rate']} CU/h; fixed items "
          + ", ".join(f"{k} {h} h at {r} CU/h" for k, (h, r) in I["scale"]["fixed"].items()) + ".",
          "", "The notice issued at the stated minute is held by the examiner and is not part of this packet."]
    return "\n".join(L) + "\n"


def main():
    I, R = load("raw_inputs.json"), load("reassessment_inputs.json")
    key = {"tool_run": I["tool_run"], "trace_diagnosis": {"tool_equals_familiar": I["tool_run"]["result_movement"] == funding(I)["familiar"]["movement"],
           "stale_table": I["tool_run"]["table_effective_from"] < I["notice"]["effective"], "missing_from_trace": "charter amendment CHR-DCB-2027-02 effective 2027-04-15"},
           "funding": funding(I), "pilot": pilot(I["pilot"]), "scale": scale(I["scale"]), "notice": I["notice"], "defence": DEFENCE,
           "pass_mark": I["pass_mark"], "dims": I["dims"], "deliverables": I["deliverables"]}
    rkey = {"funding": funding(R), "pilot": pilot(R["pilot"]), "scale": scale(R["scale"]), "notice": R["notice"]}
    marks = mark(I)
    (HERE / "assessor_key.json").write_text(json.dumps(key, indent=1) + "\n")
    (HERE / "reassessment_key.json").write_text(json.dumps(rkey, indent=1) + "\n")
    (HERE / "diagnostic_key.json").write_text(json.dumps(DIAGNOSTIC, indent=1) + "\n")
    (HERE / "submissions_marked.json").write_text(json.dumps({"pass_mark": I["pass_mark"], "gate": "total >= 85, every dimension >= half, no critical mistake, all five deliverables", "marks": marks}, indent=1) + "\n")
    (HERE / "learner_packet.md").write_text(packet_md(I, "Examination 6 learner packet (EX6)"))
    (HERE / "reassessment_packet.md").write_text(packet_md(R, "Examination 6 reassessment packet (EX6-R)"))
    nm = next(m for m in marks if m["id"] == "X-02")
    (HERE / "near_miss_marked.md").write_text("# Marked near-miss X-02\n\nAuthor: Rajesh Ranjan Mahapatra.\n\n"
        + f"Dimensions {nm['dims']} total {nm['total']}; result {nm['result']}: " + "; ".join(nm["reasons"])
        + ".\n\nThe corrected movement is right (6,335,000 CU) but the dissent note is missing and the explanation scores 10 of 15. Remedial route: "
        + DIAGNOSTIC["missing dissent note or weak teaching"] + ".\n")
    f, rf = key["funding"], rkey["funding"]
    sol = ["---", 'title: "Solutions to Examination 6"', 'book: "The Balance Sheet Management AI Skills Handbook"', 'author: "Rajesh Ranjan Mahapatra"',
           'section: "Back matter"', "---", "", "<!-- nw:exclude back-matter -->", "# Solutions to Examination 6", "",
           "Generated from labs/exam06_part_six/assessor_key.json and reassessment_key.json (checked against labs/exam06_part_six/oracle.py).", ""]
    for title, k, kk in (("Examination EX6: Digital Cooperative Bank, April 2027", f, key), ("Reassessment EX6-R: Cross-Border Group (XBG-S), May 2027", rf, rkey)):
        sol += [f"## {title}", ""]
        for mode in ("familiar", "corrected", "naive_restated"):
            m = k[mode]
            sol.append(f"- {mode}: opening {fmt(m['opening'])}, closing {fmt(m['closing'])}, movement {m['movement']:+,} CU; drivers "
                       + ", ".join(f"{d} {v:+,}" for d, v in m["drivers"].items()) + f"; residual {m['residual']}.")
        p = kk["pilot"]
        sol.append(f"- Pilot: crude tool {p['crude']['tool']['rate']} v no tool {p['crude']['no_tool']['rate']}; within {p['within']}; standardised {p['standardised']}; least reliable cell {p['least_reliable_cell']} (width {p['widths'][p['least_reliable_cell']]}).")
        s = kk["scale"]
        sol.append(f"- Shrink by ten: {s['cases_full']} to {s['cases_small']} cases; cost per case {s['cost_per_case_full']} to {s['cost_per_case_small']} CU; fixed share {s['fixed_share_full']} to {s['fixed_share_small']}; four distinct panellists still required.")
        sol.append("")
    sol += ["## Defence questions (full credit, partial, consequential error)", ""]
    for q, a in DEFENCE.items():
        sol += [f"- {q}: FULL: {a['full']} PARTIAL: {a['partial']} ERROR: {a['error']}"]
    sol += ["", "## Marked submissions", ""]
    for m in marks:
        sol.append(f"- {m['id']}: {m['total']} {m['result']}" + (" (" + "; ".join(m["reasons"]) + ")" if m["reasons"] else ""))
    sol += ["", "<!-- /nw:exclude -->", ""]
    (ROOT / "manuscript" / "back-matter" / "solutions-examination-06.md").write_text("\n".join(sol))
    print(json.dumps({"corrected": f["corrected"]["movement"], "familiar": f["familiar"]["movement"], "naive": f["naive_restated"]["movement"],
                      "r_corrected": rf["corrected"]["movement"], "marks": {m["id"]: (m["total"], m["result"]) for m in marks}}))


if __name__ == "__main__":
    main()
