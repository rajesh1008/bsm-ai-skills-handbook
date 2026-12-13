#!/usr/bin/env python3
"""Chapter 9 lab: metric cards, evidence cards and the minimum working records for data literacy.

Teaches unit, period, perimeter, status and source lineage. Builds an SQLite database from records/*.json with the
complete DDL, runs the parameterised balance query and its failing variant, computes the metrics on each metric card,
resolves inconsistent names and identical labels, and validates evidence cards with checks E1-E8.
Synthetic data; amounts are integers in CU thousands. Run: python3 labs/ch09_evidence_card/evidence.py
"""
from __future__ import annotations

import calendar
import copy
import json
import sqlite3
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
REC = HERE / "records"


def _load(name, key):
    return json.loads((REC / name).read_text(encoding="utf-8"))[key]


EXTRACTS = {e["extract_id"]: e for e in _load("extracts.json", "extracts")}
LINES = _load("balance_lines.json", "lines")
CARDS = {m["metric_id"]: m for m in _load("metric_cards.json", "metric_cards")}
ALIASES = _load("label_alias.json", "aliases")
REPORT_LINES = _load("report_lines.json", "lines")
KNOWN_AT = "2026-12-07T09:00"  # review time used by the worked cards and the acceptance challenge


# ---------------------------------------------------------------- database
def build_db() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    con.executescript((REC / "ddl.sql").read_text(encoding="utf-8"))
    con.executemany("INSERT INTO extract VALUES (:extract_id,:institution,:source_system,:perimeter,:as_of_date,"
                    ":extracted_at,:status,:sign_convention)", list(EXTRACTS.values()))
    con.executemany("INSERT INTO balance_line VALUES (:extract_id,:line_id,:product,:row_status,:amount_cu_k)", LINES)
    for m in CARDS.values():
        con.execute("INSERT INTO metric_card VALUES (?,?,?,?,?,?,?,?,NULL)",
                    (m["metric_id"], m["version"], m["name"], m["kind"], m["unit"], m["perimeter"], m["owner"],
                     m["effective_from"]))
        for p in m.get("products", []):
            con.execute("INSERT INTO metric_product VALUES (?,?,?,?)", (m["metric_id"], m["version"], p,
                                                                      m["row_status_rule"]))
    con.executemany("INSERT INTO label_alias VALUES (:source_system,:label,:metric_id,:effective_from)", ALIASES)
    return con


def run_query(sql_name: str, params: dict) -> dict | None:
    con = build_db()
    row = con.execute((REC / sql_name).read_text(encoding="utf-8"), params).fetchone()
    return None if row is None else {"extract_id": row[0], "balance_cu_k": row[1]}


def query_cases() -> list[dict]:
    out = []
    for c in json.loads((REC / "query_cases.json").read_text())["cases"]:
        out.append({"id": c["id"], "params": c["params"], "correct": run_query("query_balance.sql", c["params"]),
                    "naive": run_query("query_naive_failing.sql", c["params"])})
    return out


# ---------------------------------------------------------------- metric engine (pure Python, same rules)
def previous_month_end(d: str) -> str:
    y, m, _ = (int(x) for x in d.split("-"))
    y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    return date(y, m, calendar.monthrange(y, m)[1]).isoformat()


def is_month_end(d: str) -> bool:
    y, m, dd = (int(x) for x in d.split("-"))
    return dd == calendar.monthrange(y, m)[1]


def balance_from(extract_id: str, metric_id: str) -> int:
    m = CARDS[metric_id]
    e = EXTRACTS[extract_id]
    sgn = -1 if e["sign_convention"] == "liability_negative" else 1
    return sum(sgn * ln["amount_cu_k"] for ln in LINES if ln["extract_id"] == extract_id
               and ln["product"] in m["products"] and (m["row_status_rule"] == "any" or ln["row_status"] == m["row_status_rule"]))


def select_extract(perimeter: str, as_of: str, known_at: str = KNOWN_AT) -> str | None:
    c = [e for e in EXTRACTS.values() if e["perimeter"] == perimeter and e["as_of_date"] == as_of
         and e["status"] == "FINAL" and e["extracted_at"] <= known_at]
    return max(c, key=lambda e: e["extracted_at"])["extract_id"] if c else None


def pct(num: int, den: int) -> str:
    return str((Decimal(100) * Decimal(num) / Decimal(den)).quantize(Decimal("0.01"), ROUND_HALF_EVEN))


def pct4(num: int, den: int) -> str:
    return str((Decimal(100) * Decimal(num) / Decimal(den)).quantize(Decimal("0.0001"), ROUND_HALF_EVEN))


def metric_value(metric_id: str, period_end: str, known_at: str = KNOWN_AT) -> dict | None:
    """Governed value of a metric: FINAL extracts at the card's clock, known at known_at; None means abstain."""
    m = CARDS[metric_id]
    if m["kind"] == "balance":
        x = select_extract(m["perimeter"], period_end, known_at)
        return None if x is None else {"value": str(balance_from(x, metric_id)), "extracts": [x]}
    if m["kind"] == "movement":
        c = select_extract(m["perimeter"], period_end, known_at)
        o = select_extract(m["perimeter"], previous_month_end(period_end), known_at)
        if c is None or o is None:
            return None
        return {"value": str(balance_from(c, m["base"]) - balance_from(o, m["base"])), "extracts": [c, o]}
    if m["metric_id"] == "MC-LDR":
        x = select_extract(m["perimeter"], period_end, known_at)
        return None if x is None else {"value": pct(balance_from(x, "MC-LOAN-BAL"), balance_from(x, "MC-CUST-DEP")),
                                       "extracts": [x]}
    if m["metric_id"] == "MC-FTD-GROWTH":
        mv = metric_value("MC-FTD-MOV", period_end, known_at)
        o = select_extract(m["perimeter"], previous_month_end(period_end), known_at)
        if mv is None or o is None:
            return None
        return {"value": pct(int(mv["value"]), balance_from(o, "MC-FTD-BAL")), "extracts": mv["extracts"]}
    raise KeyError(metric_id)


# ---------------------------------------------------------------- names and labels
def resolve(label: str, source_system: str | None = None) -> dict:
    hits = sorted({a["metric_id"] for a in ALIASES if a["label"] == label
                   and (source_system is None or a["source_system"] == source_system)})
    if not hits:
        return {"status": "UNMAPPED", "metrics": []}
    return {"status": "RESOLVED" if len(hits) == 1 else "AMBIGUOUS", "metrics": hits}


def name_test() -> dict:
    """Inconsistent names for one measure, and one label used for different measures, in the November packs."""
    rows = []
    for rl in REPORT_LINES:
        r = resolve(rl["label"], rl["source_system"])
        gov = metric_value(r["metrics"][0], rl["period_end"])
        rows.append({**rl, "metric_id": r["metrics"][0], "governed": gov["value"],
                     "match": rl["value"] == gov["value"]})
    by_metric: dict[str, list[str]] = {}
    for r in rows:
        by_metric.setdefault(r["metric_id"], []).append(f'{r["source_system"]}:{r["label"]}')
    labels: dict[str, set] = {}
    for a in ALIASES:
        labels.setdefault(a["label"], set()).add(a["metric_id"])
    shared = {k: sorted(v) for k, v in labels.items() if len(v) > 1}
    x = select_extract("DOM-RETAIL", "2026-11-30")
    mismatch = [r for r in rows if not r["match"]]
    diagnosis = {}
    for r in mismatch:  # the GL-PACK ratio uses the GL-PACK meaning of "Deposits" (FTD only) as denominator
        alt = pct(balance_from(x, "MC-LOAN-BAL"), balance_from(x, "MC-FTD-BAL"))
        diagnosis[r["id"]] = {"recomputed_with_ftd_only_denominator": alt, "explains": alt == r["value"]}
    return {"rows": rows, "names_per_metric": by_metric, "labels_with_several_measures": shared,
            "resolve_deposits_no_system": resolve("Deposits"), "mismatches": [r["id"] for r in mismatch],
            "diagnosis": diagnosis}


# ---------------------------------------------------------------- evidence card checks E1-E8
CHECKS = {
    "E1": "metric card exists, version matches and is effective at the period end",
    "E2": "unit on the card equals the metric card's unit",
    "E3": "period: closing extract dated at the period end and, for movements, opening extract at the previous month end, on the card's clock",
    "E4": "perimeter: card and every cited extract cover the metric card's population",
    "E5": "status: every cited extract is FINAL",
    "E6": "value recomputes exactly from the cited extracts under the metric formula",
    "E7": "sign: a source that records liabilities as negatives needs a sign_flip step in the lineage",
    "E8": "lineage complete, ends at the card value; named owner; checker differs from preparer",
}


def recompute(card: dict) -> str | None:
    m = CARDS.get(card["metric_id"])
    if m is None:
        return None
    ex = card["extracts"]
    if m["kind"] == "balance":
        return str(balance_from(ex["closing"], m["metric_id"]))
    if m["kind"] == "movement":
        return str(balance_from(ex["closing"], m["base"]) - balance_from(ex["opening"], m["base"]))
    if m["metric_id"] == "MC-LDR":
        return pct(balance_from(ex["closing"], "MC-LOAN-BAL"), balance_from(ex["closing"], "MC-CUST-DEP"))
    if m["metric_id"] == "MC-FTD-GROWTH":
        mv = balance_from(ex["closing"], "MC-FTD-BAL") - balance_from(ex["opening"], "MC-FTD-BAL")
        return pct(mv, balance_from(ex["opening"], "MC-FTD-BAL"))
    return None


def validate_card(card: dict) -> list[tuple[str, str]]:
    f: list[tuple[str, str]] = []
    m = CARDS.get(card["metric_id"])
    if m is None or m["version"] != card["metric_version"] or m["effective_from"] > card["period_end"]:
        return [("E1", f'{card["metric_id"]} v{card["metric_version"]} not effective at {card["period_end"]}')]
    if card["unit"] != m["unit"]:
        f.append(("E2", f'unit {card["unit"]!r} but metric card says {m["unit"]!r}'))
    ex = card["extracts"]
    cited = [ex[k] for k in ("closing", "opening") if k in ex]
    if not is_month_end(card["period_end"]):
        f.append(("E3", f'period end {card["period_end"]} is not a calendar month end'))
    if EXTRACTS[ex["closing"]]["as_of_date"] != card["period_end"]:
        f.append(("E3", f'closing extract {ex["closing"]} is dated {EXTRACTS[ex["closing"]]["as_of_date"]}, period end is {card["period_end"]}'))
    needs_open = m["kind"] == "movement" or m["metric_id"] == "MC-FTD-GROWTH"
    if needs_open:
        want = previous_month_end(card["period_end"])
        if "opening" not in ex:
            f.append(("E3", "movement card cites no opening extract"))
        elif EXTRACTS[ex["opening"]]["as_of_date"] != want:
            f.append(("E3", f'opening extract {ex["opening"]} is dated {EXTRACTS[ex["opening"]]["as_of_date"]}, should be {want}'))
    if card["perimeter"] != m["perimeter"] or any(EXTRACTS[x]["perimeter"] != m["perimeter"] for x in cited):
        bad = [x for x in cited if EXTRACTS[x]["perimeter"] != m["perimeter"]]
        f.append(("E4", f'perimeter {m["perimeter"]} required; card {card["perimeter"]}, extracts outside: {bad}'))
    prov = [x for x in cited if EXTRACTS[x]["status"] != "FINAL"]
    if prov:
        f.append(("E5", f"not FINAL: {prov}"))
    rv = recompute(card)
    if rv != card["value"]:
        f.append(("E6", f'card says {card["value"]}, cited extracts give {rv}'))
    steps = card.get("lineage", [])
    if any(EXTRACTS[x]["sign_convention"] == "liability_negative" for x in cited) and \
            not any(s["operation"] == "sign_flip" for s in steps):
        f.append(("E7", "source records liabilities as negatives and the lineage has no sign_flip step"))
    problems = []
    if not steps:
        problems.append("no lineage")
    else:
        if steps[-1]["output"] != card["value"]:
            problems.append(f'last step output {steps[-1]["output"]} differs from card value')
        inputs = " ".join(" ".join(s["inputs"]) for s in steps)
        missing = [x for x in cited if x not in inputs]
        if missing:
            problems.append(f"cited extracts not used in lineage: {missing}")
    if not card.get("owner"):
        problems.append("no owner")
    if not card.get("checked_by") or card.get("checked_by") == card.get("prepared_by"):
        problems.append("checker missing or same as preparer")
    if problems:
        f.append(("E8", "; ".join(problems)))
    return f


def make_card(card_id, metric_id, period_end, closing, opening=None, value=None, sign_flip=None, **kw) -> dict:
    """Builds a card with a complete lineage from the cited extracts (value defaults to the recomputed one)."""
    m = CARDS[metric_id]
    base = m.get("base", metric_id)
    ex = {"closing": closing} | ({"opening": opening} if opening else {})
    steps = []
    for role, x in ex.items():
        raw = sum(ln["amount_cu_k"] for ln in LINES if ln["extract_id"] == x and ln["product"] in CARDS[base]["products"]
                  and (CARDS[base]["row_status_rule"] == "any" or ln["row_status"] == CARDS[base]["row_status_rule"]))
        rule = "" if CARDS[base]["row_status_rule"] == "any" else " posted only"
        steps.append({"step": f"L{len(steps) + 1}", "inputs": [x], "operation": "sum",
                      "detail": f'{"+".join(CARDS[base]["products"])} lines{rule} in {x}', "output": str(raw)})
        flip = EXTRACTS[x]["sign_convention"] == "liability_negative" if sign_flip is None else sign_flip
        if flip:
            steps.append({"step": f"L{len(steps) + 1}", "inputs": [steps[-1]["step"]], "operation": "sign_flip",
                          "detail": "local ledger records liabilities as negatives", "output": str(-raw)})
    card = {"card_id": card_id, "claim": kw.get("claim", ""), "metric_id": metric_id, "metric_version": m["version"],
            "value": None, "unit": kw.get("unit", m["unit"]), "period_end": period_end,
            "perimeter": kw.get("perimeter", m["perimeter"]), "extracts": ex,
            "lineage": steps, "owner": kw.get("owner", m["owner"]), "prepared_by": kw.get("prepared_by", "analyst A-03"),
            "checked_by": kw.get("checked_by", "reviewer R-01")}
    if m["kind"] == "movement":
        # closing and opening values are the last step produced for each extract (after any sign flip)
        last = {}
        for s in steps:
            root = s["inputs"][0] if s["operation"] == "sum" else last_root
            last_root = root
            last[root] = s
        c_step, o_step = last[closing], last[opening]
        out = str(int(c_step["output"]) - int(o_step["output"]))
        steps.append({"step": f"L{len(steps) + 1}", "inputs": [c_step["step"], o_step["step"]], "operation": "subtract",
                      "detail": "closing minus opening", "output": out})
    card["value"] = value if value is not None else steps[-1]["output"]
    if value is not None and steps[-1]["output"] != value:
        steps[-1]["output"] = value  # a card whose author wrote a different number than the arithmetic gives
    return card


def reference_card() -> dict:
    return make_card("EC-DOM-2026-11-01", "MC-FTD-MOV", "2026-11-30", "EX-DOM-1130-F", "EX-DOM-1031-F",
                     claim="Retail fixed-term deposits rose by 2,000 CU thousands in November 2026.")


def flawed_cards() -> dict:
    ref = reference_card()
    out = {}
    c = copy.deepcopy(ref); c["checked_by"] = c["prepared_by"]; out["self_checked"] = c
    c = copy.deepcopy(ref); c["unit"] = "CU"; out["unit_in_cu"] = c
    out["wholesale_extract"] = make_card("EC-F-03", "MC-FTD-MOV", "2026-11-30", "EX-DOM-1130-W", "EX-DOM-1031-F")
    out["xbg_no_sign_flip"] = make_card("EC-F-04", "MC-FTD-MOV-G", "2026-10-31", "EX-XBG-1031-G", "EX-XBG-0930-L",
                                        sign_flip=False, value="1440")
    out["provisional"] = make_card("EC-F-05", "MC-FTD-MOV", "2026-11-30", "EX-DOM-1130-P", "EX-DOM-1031-F")
    return out


# ---------------------------------------------------------------- three settings
def settings() -> dict:
    xbg_local = make_card("EC-XBG-L", "MC-FTD-MOV-G", "2026-10-31", "EX-XBG-1030-L", "EX-XBG-0930-L")
    xbg_group = make_card("EC-XBG-G", "MC-FTD-MOV-G", "2026-10-31", "EX-XBG-1031-G", "EX-XBG-0930-L")
    dcb = make_card("EC-DCB-11", "MC-MSAV-MOV", "2026-11-30", "EX-DCB-1130-F", "EX-DCB-1031-F")
    incl_pending = sum(ln["amount_cu_k"] for ln in LINES if ln["extract_id"] == "EX-DCB-1130-F") - \
        sum(ln["amount_cu_k"] for ln in LINES if ln["extract_id"] == "EX-DCB-1031-F")
    return {
        "DOM": {"card": reference_card()["value"], "findings": validate_card(reference_card()),
                "decision": "release by the Treasury reviewer; trainer-analyst prepares, second person checks"},
        "XBG": {"local_clock_value": xbg_local["value"], "local_findings": [c for c, _ in validate_card(xbg_local)],
                "group_clock_value": xbg_group["value"], "group_findings": validate_card(xbg_group),
                "local_raw_movement": str(balance_from("EX-XBG-1030-L", "MC-FTD-BAL-G") - balance_from("EX-XBG-0930-L", "MC-FTD-BAL-G")),
                "decision": "Group Finance - Consolidation owns the clock; the local controller signs the local figure only"},
        "DCB": {"posted_value": dcb["value"], "with_pending": str(incl_pending), "findings": validate_card(dcb),
                "october_posted": metric_value("MC-MSAV-MOV", "2026-10-31")["value"],
                "decision": "duty officer reviews under thin coverage; posted-only rule is local"},
    }


def build_report() -> dict:
    ref = reference_card()
    gov = {mid: metric_value(mid, "2026-11-30") for mid in ("MC-FTD-BAL", "MC-FTD-MOV", "MC-CUST-DEP", "MC-LOAN-BAL", "MC-LDR",
                                                           "MC-FTD-GROWTH", "MC-MSAV-BAL", "MC-MSAV-MOV")}
    gov["MC-FTD-MOV@2026-10-31"] = metric_value("MC-FTD-MOV", "2026-10-31")
    gov["MC-FTD-MOV-G@2026-10-31"] = metric_value("MC-FTD-MOV-G", "2026-10-31")
    o, c = 412640, 414640  # read back below from the records, asserted equal
    assert balance_from("EX-DOM-1031-F", "MC-FTD-BAL") == o and balance_from("EX-DOM-1130-F", "MC-FTD-BAL") == c
    growth_avg = pct4(c - o, (o + c) // 2)
    return {"governed_2026_11_30": gov, "growth_4dp": {"opening_denominator": pct4(c - o, o), "average_denominator": growth_avg},
            "cust_dep_movement": str(balance_from("EX-DOM-1130-F", "MC-CUST-DEP") - balance_from("EX-DOM-1031-F", "MC-CUST-DEP")),
            "provisional_movement": str(balance_from("EX-DOM-1130-P", "MC-FTD-BAL") - o),
            "queries": query_cases(), "names": name_test(), "reference_card": ref,
            "reference_findings": validate_card(ref),
            "flawed": {k: [x[0] for x in validate_card(v)] for k, v in flawed_cards().items()},
            "settings": settings()}


if __name__ == "__main__":
    rep = build_report()
    (HERE / "evidence_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    print("governed Nov:", {k: v["value"] for k, v in rep["governed_2026_11_30"].items()})
    print("queries:", [(q["id"], q["correct"], q["naive"]) for q in rep["queries"]])
    print("mismatches:", rep["names"]["mismatches"], rep["names"]["diagnosis"])
    print("reference findings:", rep["reference_findings"], "flawed:", rep["flawed"])
    print("settings:", json.dumps(rep["settings"], indent=0)[:900])
