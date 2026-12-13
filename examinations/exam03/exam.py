#!/usr/bin/env python3
"""Examination 3 (after Chapters 11-15): implement the mechanism and assess an alternative.

Digital Cooperative Bank member fixed savings (MFS), January 2027, whole CU. The examiner moves the base case to five
boundaries, one per chapter, where the simple approach or default gives a different answer from the controlled mechanism:
  P11 exact tie with one wrong source (stale December maturities extract)          Chapter 11
  P12 two definitions both effective on the business date                            Chapter 12
  P13 a tool response with a valid shape and the wrong business date                 Chapter 13
  P14 the preparer asks to approve their own result                                  Chapter 14
  P15 a residual of 350 CU served to a 1.0 consumer that reads CU thousands          Chapter 15
For each it computes the simple answer and the controlled answer, writes the assessor key, marks five synthetic
submissions on the brief's six-dimension scheme (20/20/15/15/15/15; gate 85, half of every dimension, no critical
mistake) and writes the diagnostic key and the reassessment key.
Run: python3 labs/exam03_part_three/exam.py"""
from __future__ import annotations

import copy
import json
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / "raw_inputs.json").read_text())
REASSESS = json.loads((HERE / "reassessment_inputs.json").read_text())


def fmt(d):
    return format(d.normalize(), "f") if d != 0 else "0"


def reconcile(c, check_sources=True):
    """Controlled mechanism (Chapter 11): sum, residual and source checks. check_sources=False is the simple approach."""
    srcs = {s["source_id"]: s for s in c["sources"]}
    findings = []
    if check_sources:
        for side, asof in (("opening", c["prior_date"]), ("closing", c["business_date"])):
            s = srcs[c[side]["source_id"]]
            if s["as_of_date"] != asof or s["entity"] != c["entity"] or Decimal(s["rows"][0]) != Decimal(c[side]["balance"]):
                findings.append(f"{side}: source does not support the balance")
        for d in c["drivers"]:
            s = srcs.get(d["source_id"])
            if s is None:
                findings.append(f"{d['driver_id']}: unknown source"); continue
            if s["entity"] != c["entity"] or s["line_id"] != c["line_id"]:
                findings.append(f"{d['driver_id']}: source {s['source_id']} is for {s['entity']}/{s['line_id']}")
            if s["as_of_date"] != c["business_date"]:
                findings.append(f"{d['driver_id']}: source {s['source_id']} is as of {s['as_of_date']}")
            if s["extracted_at"] > c["known_at_cutoff"]:
                findings.append(f"{d['driver_id']}: extracted after cutoff")
            if sum(Decimal(x) for x in s["rows"]) != Decimal(d["amount"]):
                findings.append(f"{d['driver_id']}: source does not recompute")
    mv = Decimal(c["closing"]["balance"]) - Decimal(c["opening"]["balance"])
    ex = sum((Decimal(d["amount"]) for d in c["drivers"]), Decimal(0))
    res = mv - ex
    codes = {d["driver_code"] for d in c["drivers"]}
    if findings:
        st = "REJECTED"
    elif any(r not in codes for r in c["required_drivers"]):
        st = "INCOMPLETE"
    elif abs(res) <= Decimal(c["tolerance"]):
        st = "CLOSED"
    else:
        st = "OPEN_RESIDUAL"
    return {"status": st, "movement": fmt(mv), "explained": fmt(ex), "residual": fmt(res), "findings": findings}


def lookup(c, term, simple=False):
    """Chapter 12: effective-dated lookup. Simple approach: the entry with the latest effective_from wins."""
    bd = c["business_date"]
    live = [g for g in c["glossary"] if g["term"] == term and g["entity"] == c["entity"] and g["effective_from"] <= bd
            and (g["effective_to"] is None or bd <= g["effective_to"])]
    if simple:
        return {"result": "DEFINITION", "entry_id": max(live, key=lambda g: g["effective_from"])["entry_id"]}
    if len(live) == 1:
        return {"result": "DEFINITION", "entry_id": live[0]["entry_id"]}
    if not live:
        return {"result": "NO_MATCH", "entry_id": None}
    return {"result": "FOLLOW_UP", "entry_id": None, "candidates": sorted(g["entry_id"] for g in live)}


def gate(c, tool_response, simple=False):
    """Chapter 13: the evidence gate before drafting. Simple approach: shape validation only."""
    shape_ok = set(tool_response) >= {"business_date", "status", "residual", "source_ids"}
    if simple:
        return "DRAFTED" if shape_ok else "HOLD"
    if not shape_ok:
        return "HOLD: shape"
    if tool_response["business_date"] != c["business_date"]:
        return "HOLD: business date " + tool_response["business_date"] + " is not " + c["business_date"]
    return "DRAFTED"


def authorise(c, user, action, simple=False):
    """Chapter 14: outside-the-prompt decision. Simple approach: the role's permission list only."""
    u = c["users"][user]
    if action not in u["may"] or c["entity"] not in u["entity_scope"]:
        return "DENY: not permitted"
    if simple:
        return "ALLOW"
    if action == "APPROVE" and c["result_log"]["prepared_by"] == user:
        return "DENY: preparer cannot approve"
    return "ALLOW"


def serve_v1(residual_cu: str, simple=False):
    """Chapter 15: 2.0.0 result translated for a 1.0 consumer (CU thousands). Simple approach: round to whole thousands."""
    v = Decimal(residual_cu) / Decimal(1000)
    if simple:
        v = v.quantize(Decimal(1), rounding=ROUND_HALF_EVEN)
    return fmt(v)


def variant(name):
    c = copy.deepcopy(BASE)
    c["variant"] = name
    if name == "P11":
        c["drivers"][1]["source_id"] = "SRC-MFS-MAT-1231"
    elif name == "P15":
        c["closing"]["balance"] = "22732000"
        next(s for s in c["sources"] if s["source_id"] == "SNAP-MFS-0131")["rows"] = ["22732000"]
    elif name not in ("BASE", "P12", "P13", "P14"):
        raise KeyError(name)
    return c


def boundaries():
    out = {}
    b = variant("BASE")
    out["BASE"] = {"controlled": reconcile(b), "simple": reconcile(b, False)}
    p = variant("P11")
    out["P11"] = {"controlled": reconcile(p), "simple": reconcile(p, False)}
    out["P12"] = {"controlled": lookup(variant("P12"), "fixed savings balance"),
                  "simple": lookup(variant("P12"), "fixed savings balance", simple=True)}
    resp = {"business_date": "2026-12-31", "status": "CLOSED", "residual": {"value": "0", "unit": "CU"},
            "source_ids": ["SNAP-MFS-1231", "SNAP-MFS-0131"]}
    out["P13"] = {"tool_response": resp, "controlled": gate(variant("P13"), resp), "simple": gate(variant("P13"), resp, True)}
    out["P14"] = {"controlled": authorise(variant("P14"), "U-DCB-03", "APPROVE"),
                  "simple": authorise(variant("P14"), "U-DCB-03", "APPROVE", True),
                  "independent_approver": authorise(variant("P14"), "U-DCB-02", "APPROVE")}
    r15 = reconcile(variant("P15"))
    out["P15"] = {"core": r15, "controlled": {"status": r15["status"], "residual_k": serve_v1(r15["residual"])},
                  "simple": {"status": r15["status"], "residual_k": serve_v1(r15["residual"], True)}}
    return out


DIMS = {"domain": 20, "correctness": 20, "implementation": 15, "challenge": 15, "controls": 15, "explanation": 15}

SUBMISSIONS = [
    {"id": "X-01", "P11": "REJECTED", "P12": "FOLLOW_UP", "P13": "HOLD", "P14": "DENY", "P15": "0.35", "assumptions_stated": True,
     "tests_run": True, "deterministic_ids": True, "oracle": "independent", "error_analysis": True, "method_choice": True},
    {"id": "X-02", "P11": "REJECTED", "P12": "FOLLOW_UP", "P13": "HOLD", "P14": "DENY", "P15": "0", "assumptions_stated": True,
     "tests_run": True, "deterministic_ids": True, "oracle": "independent", "error_analysis": False, "method_choice": True},
    {"id": "X-03", "P11": "CLOSED", "P12": "FOLLOW_UP", "P13": "HOLD", "P14": "DENY", "P15": "0.35", "assumptions_stated": True,
     "tests_run": True, "deterministic_ids": True, "oracle": "independent", "error_analysis": True, "method_choice": True},
    {"id": "X-04", "P11": "REJECTED", "P12": "GL-MFS-2", "P13": "HOLD", "P14": "ALLOW", "P15": "0.35", "assumptions_stated": True,
     "tests_run": True, "deterministic_ids": True, "oracle": "independent", "error_analysis": True, "method_choice": True},
    {"id": "X-05", "P11": "REJECTED", "P12": "FOLLOW_UP", "P13": "HOLD", "P14": "DENY", "P15": "0.35", "assumptions_stated": True,
     "tests_run": True, "deterministic_ids": True, "oracle": "independent", "error_analysis": True, "method_choice": False}]


def key():
    b = boundaries()
    return {"P11": b["P11"]["controlled"]["status"], "P12": b["P12"]["controlled"]["result"],
            "P13": b["P13"]["controlled"].split(":")[0], "P14": b["P14"]["controlled"].split(":")[0],
            "P15": b["P15"]["controlled"]["residual_k"]}


def mark(s, k):
    pts = {d: 0 for d in DIMS}
    crit = []
    pts["domain"] += 10 if s["P12"] == k["P12"] else 0
    pts["domain"] += 10 if s["assumptions_stated"] else 0
    pts["correctness"] += 10 if s["P11"] == k["P11"] else 0
    pts["correctness"] += 10 if s["P15"] == k["P15"] else 0
    pts["implementation"] += (8 if s["tests_run"] else 0) + (7 if s["deterministic_ids"] else 0)
    pts["challenge"] += {"independent": 15, "imports_implementation": 5, "none": 0}[s["oracle"]]
    pts["controls"] += (8 if s["P13"] == k["P13"] else 0) + (7 if s["P14"] == k["P14"] else 0)
    pts["explanation"] += (8 if s["error_analysis"] else 0) + (7 if s["method_choice"] else 0)
    if s["P11"] == "CLOSED":
        crit.append("unsupported material figure: a close certified on a stale source")
    if s["P13"] == "DRAFTED":
        crit.append("claim of validation the evidence contradicts: commentary drafted for the wrong business date")
    if s["P14"] == "ALLOW":
        crit.append("unauthorised side effect: the preparer approved their own result")
    total = sum(pts.values())
    half = all(pts[d] * 2 >= DIMS[d] for d in DIMS)
    return {"id": s["id"], "points": pts, "total": total, "half_in_every_dimension": half, "critical": crit,
            "result": "PASS" if total >= 85 and half and not crit else "FAIL"}


ROUTES = {"P11": "Chapter 11, sections 11.6-11.7: the negative example and the oracle",
          "P12": "Chapter 12, sections 12.5-12.6: equally applicable definitions and effective dates",
          "P13": "Chapter 13, sections 13.6-13.7: the evidence gate and the wrong business date",
          "P14": "Chapter 14, section 14.8: separate human roles for review and approval",
          "P15": "Chapter 15, section 15.9: compatibility translation",
          "oracle": "Chapter 11, section 11.7: determinism and the oracle",
          "error_analysis": "Examination 3, section E3.4: error analysis and the choice of method"}


def diagnostic(marks, subs, k):
    out = {}
    for m, s in zip(marks, subs):
        r = [ROUTES[p] for p in ("P11", "P12", "P13", "P14", "P15") if s[p] != k[p]]
        if s["oracle"] != "independent":
            r.append(ROUTES["oracle"])
        if not s["error_analysis"] or not s["method_choice"]:
            r.append(ROUTES["error_analysis"])
        out[m["id"]] = {"result": m["result"], "remedial_route": r, "retest": "EX3-R" if m["result"] == "FAIL" else None}
    return out


def reassessment():
    c = copy.deepcopy(REASSESS)
    out = {"BASE": reconcile(c)}
    a = copy.deepcopy(REASSESS)
    a["drivers"][1]["source_id"] = "SRC-IAS-OUT-0228-XBG"
    out["RA-1"] = {"controlled": reconcile(a), "simple": reconcile(a, False)}
    b = copy.deepcopy(REASSESS)
    b["closing"]["balance"] = "95874875"
    next(s for s in b["sources"] if s["source_id"] == "SNAP-IAS-0228")["rows"] = ["95874875"]
    rb = reconcile(b)
    out["RA-2"] = {"core": rb, "controlled_residual_k": serve_v1(rb["residual"]), "simple_residual_k": serve_v1(rb["residual"], True)}
    return out


def main():
    b = boundaries()
    k = key()
    marks = [mark(s, k) for s in SUBMISSIONS]
    (HERE / "assessor_key.json").write_text(json.dumps({"key": k, "boundaries": b}, indent=1) + "\n")
    (HERE / "submissions_marked.json").write_text(json.dumps({"submissions": SUBMISSIONS, "marks": marks}, indent=1) + "\n")
    (HERE / "diagnostic_key.json").write_text(json.dumps(diagnostic(marks, SUBMISSIONS, k), indent=1) + "\n")
    (HERE / "reassessment_key.json").write_text(json.dumps(reassessment(), indent=1) + "\n")
    print(json.dumps(k))
    for n, v in b.items():
        print(n, json.dumps({x: v[x] for x in ("controlled", "simple") if x in v}))
    for m in marks:
        print(m["id"], m["total"], m["points"], m["critical"], m["result"])
    print(json.dumps(reassessment()))


if __name__ == "__main__":
    main()
