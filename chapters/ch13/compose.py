#!/usr/bin/env python3
"""Chapter 13 tool composition: definition lookup (Chapter 12 retriever) -> deterministic reconciliation
(Chapter 11 reconcile_movement) -> evidence gate -> bounded drafting -> draft check, as a finite-state workflow
that writes a composition trace.

States: RECEIVED -> LOOKED_UP -> RECONCILED -> VALIDATED -> DRAFTED -> CHECKED -> READY_FOR_REVIEW | DRAFT_WITH_RESIDUAL,
with HALTED reachable from every working state. Nothing reaches the drafter except facts in the evidence packet.

Gate codes: G1 lookup not RESOLVED; G2 definition version differs from the entity policy or the snapshots;
G3 tool envelope business date differs from the request; G4 a cited source's own as-of date differs from the date
the request needs; G5 reconciliation REJECTED or INCOMPLETE; G6 cited source not in the register; G7 envelope
shape invalid.
Draft codes: N1 number not in the packet; N2 sentence cites no source or a source outside the packet;
N3 causal language; N4 residual attributed to a driver."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABS = HERE.parent
sys.path.insert(0, str(LABS / "ch11_reconcile_movement"))
sys.path.insert(0, str(LABS / "ch12_definition_retriever"))
import reconcile as RC  # noqa: E402
import retriever as RT  # noqa: E402

SCHEMA = "composition_trace/1.0.0"
ENVELOPE_KEYS = {"tool": str, "schema": str, "business_date": str, "status": str, "payload": dict, "source_ids": list}
TRANSITIONS = {"RECEIVED": {"LOOKED_UP", "HALTED"}, "LOOKED_UP": {"RECONCILED", "HALTED"}, "RECONCILED": {"VALIDATED", "HALTED"},
               "VALIDATED": {"DRAFTED"}, "DRAFTED": {"CHECKED", "HALTED"}, "CHECKED": {"READY_FOR_REVIEW", "DRAFT_WITH_RESIDUAL"}}
CAUSAL = ("because", "due to", "driven by", "caused", "reflects", "attributable", "as a result")
DRIVER_WORDS = {"NEW_PLACEMENTS": "new placements", "MATURITIES": "maturities", "ROLLOVERS": "rollovers", "INT_CAP": "capitalised interest",
                "EARLY_BREAK": "early withdrawals", "PRODUCT_MIGRATION": "product migration", "MEMBER_DEPOSITS": "member deposits",
                "MEMBER_WITHDRAWALS": "member withdrawals", "DIVIDEND_CREDIT": "dividend credits"}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:12]


def load_world():
    sources = {s["source_id"]: s for s in RC.load("sources.json")["sources"]}
    for s in json.loads((HERE / "fixtures" / "october_sources.json").read_text())["sources"]:
        sources[s["source_id"]] = s
    policies = RC.load("policies.json")
    cs = RC.load("cases.json")
    cases = {c["case_id"]: c for c in cs["cases"] + cs["retest"]}
    cases["K-OCT"] = json.loads((HERE / "fixtures" / "october_case.json").read_text())
    g = json.loads((HERE / "fixtures" / "glossary.json").read_text())
    docs = {d["doc_id"]: d for d in g["documents"]}
    reqs = json.loads((HERE / "fixtures" / "requests.json").read_text())
    return {"sources": sources, "policies": policies, "cases": cases, "docs": docs, "entries": g["entries"], "requests": reqs}


# ---- tools: each returns an envelope ----------------------------------------------------------------------------
def tool_lookup(req, w):
    q = {"query_id": req["task_id"], "term": req["term"], "entity": req["entity"], "purpose": req["purpose"],
         "as_of": req["business_date"], "text": req["term"] + " movement analysis"}
    t = RT.retrieve(q, w["docs"], w["entries"])
    sids = [t["answer"]["doc_id"]] if t["answer"] else []
    return {"tool": "lookup_definition", "schema": "definition_lookup/1.0.0", "business_date": req["business_date"],
            "status": t["decision"], "payload": t, "source_ids": sids}


def tool_reconcile(req, w):
    mode = req["recon_tool"]
    case = w["cases"][req["recon_case"]]
    r = asdict(RC.reconcile_movement(case, w["sources"], w["policies"]))
    bd = {"live": case["closing"]["as_of_date"], "cached_honest": case["closing"]["as_of_date"], "cached_mislabelled": req["business_date"]}[mode]
    return {"tool": "reconcile_movement" if mode == "live" else "reconcile_movement_cache", "schema": RC.SCHEMA_VERSION,
            "business_date": bd, "status": r["status"], "payload": r, "source_ids": list(r["source_ids"])}


def shape_ok(env):
    return all(isinstance(env.get(k), t) for k, t in ENVELOPE_KEYS.items())


# ---- evidence gate --------------------------------------------------------------------------------------------
def gate(req, lk, rc, w):
    codes = []
    pol = w["policies"][req["entity"]]
    for env in (lk, rc):
        if not shape_ok(env):
            codes.append("G7")
    ans = lk["payload"]["answer"]
    if lk["status"] != "RESOLVED":
        codes.append("G1")
    else:
        snaps = {w["cases"][req["recon_case"]][s]["definition_version"] for s in ("opening", "closing")}
        if ans["measure"]["definition_version"] != pol["definition_version"] or snaps != {pol["definition_version"]}:
            codes.append("G2")
    if rc["business_date"] != req["business_date"]:
        codes.append("G3")
    case = w["cases"][req["recon_case"]]
    need = {case["opening"]["source_id"]: req["prior_date"], case["closing"]["source_id"]: req["business_date"]}
    for d in case["drivers"]:
        if d.get("source_id"):
            need[d["source_id"]] = req["business_date"]
    for sid in rc["source_ids"]:
        s = w["sources"].get(sid)
        if s is None:
            codes.append("G6")
        elif s["as_of_date"] != need.get(sid):
            codes.append("G4")
    if rc["status"] in ("REJECTED", "INCOMPLETE"):
        codes.append("G5")
    return sorted(set(codes))


def date_mismatches(req, rc, w):
    case = w["cases"][req["recon_case"]]
    need = {case["opening"]["source_id"]: req["prior_date"], case["closing"]["source_id"]: req["business_date"]}
    for d in case["drivers"]:
        if d.get("source_id"):
            need[d["source_id"]] = req["business_date"]
    return [{"source_id": sid, "as_of": w["sources"][sid]["as_of_date"], "needed": need.get(sid)}
            for sid in rc["source_ids"] if sid in w["sources"] and w["sources"][sid]["as_of_date"] != need.get(sid)]


def evidence_packet(req, lk, rc, w):
    ans, r = lk["payload"]["answer"], rc["payload"]
    unit = r["unit"]
    facts = [{"fact_id": "F-DEF", "kind": "definition", "value": ans["def_id"], "version": ans["measure"]["definition_version"],
              "unit": None, "source_ids": [ans["doc_id"]]},
             {"fact_id": "F-OPEN", "kind": "opening", "value": r["opening"], "unit": unit, "source_ids": [w["cases"][req["recon_case"]]["opening"]["source_id"]]},
             {"fact_id": "F-CLOSE", "kind": "closing", "value": r["closing"], "unit": unit, "source_ids": [w["cases"][req["recon_case"]]["closing"]["source_id"]]},
             {"fact_id": "F-MOVE", "kind": "movement", "value": r["movement"], "unit": unit,
              "source_ids": sorted({w["cases"][req["recon_case"]][s]["source_id"] for s in ("opening", "closing")})}]
    for d in r["drivers"]:
        facts.append({"fact_id": f"F-DRV-{d['driver_id']}", "kind": "driver", "driver_code": d["driver_code"], "value": d["amount"], "unit": unit,
                      "source_ids": [d["source_id"]], "source_kind": w["sources"][d["source_id"]]["kind"]})
    facts.append({"fact_id": "F-RES", "kind": "residual", "label": r["residual"]["label"], "value": r["residual"]["amount"], "unit": unit,
                  "attributed_to": None, "source_ids": list(r["residual"]["basis_source_ids"])})
    facts.append({"fact_id": "F-STATUS", "kind": "status", "value": r["status"], "unit": None, "source_ids": [], "result_id": r["result_id"]})
    sids = sorted({s for f in facts for s in f["source_ids"]})
    return {"task_id": req["task_id"], "entity": req["entity"], "business_date": req["business_date"], "facts": facts, "source_ids": sids}


def fmt(v):
    d = Decimal(v)
    s = f"{abs(d):,.0f}" if d == d.to_integral() else f"{abs(d):,}"
    return s


# ---- bounded drafter -------------------------------------------------------------------------------------------
def draft_bounded(packet, w):
    f = {x["fact_id"]: x for x in packet["facts"]}
    name = w["policies"][packet["entity"]]["entity_name"]
    mv = Decimal(f["F-MOVE"]["value"])
    s = [{"text": f"{name}, line {w['cases'][_case_of(packet, w)]['line_id']}, is measured under definition {f['F-DEF']['value']} "
                  f"(version {f['F-DEF']['version']}).", "fact_ids": ["F-DEF"], "source_ids": f["F-DEF"]["source_ids"]},
         {"text": f"The balance moved from {fmt(f['F-OPEN']['value'])} to {fmt(f['F-CLOSE']['value'])} {f['F-MOVE']['unit']}, "
                  f"{'an increase' if mv >= 0 else 'a decrease'} of {fmt(f['F-MOVE']['value'])}.", "fact_ids": ["F-OPEN", "F-CLOSE", "F-MOVE"],
          "source_ids": sorted(set(f["F-OPEN"]["source_ids"] + f["F-CLOSE"]["source_ids"]))}]
    for k in sorted(x for x in f if x.startswith("F-DRV-")):
        d = f[k]
        word = DRIVER_WORDS[d["driver_code"]]
        if d["source_kind"] == "NIL_ATTESTATION":
            txt = f"No {word} were recorded; the source is a nil attestation, not an extract."
        else:
            txt = f"{word[0].upper() + word[1:]} contributed {'+' if Decimal(d['value']) >= 0 else '-'}{fmt(d['value'])}."
        s.append({"text": txt, "fact_ids": [k], "source_ids": d["source_ids"]})
    res = f["F-RES"]
    if Decimal(res["value"]) == 0:
        s.append({"text": "The proposed drivers close the movement with no unexplained residual.", "fact_ids": ["F-RES"], "source_ids": res["source_ids"]})
    else:
        s.append({"text": f"An {res['label'].lower().replace('_', ' ')} of {fmt(res['value'])} remains; it is reported as found and not assigned to any driver.",
                  "fact_ids": ["F-RES"], "source_ids": res["source_ids"]})
    return s


def _case_of(packet, w):
    return w["_task_case"][packet["task_id"]]


def numbers_in(text):
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def check_draft(sentences, packet):
    allowed = set()
    for x in packet["facts"]:
        if x["kind"] in ("opening", "closing", "movement", "driver", "residual"):
            allowed.add(format(abs(Decimal(x["value"])).normalize(), "f"))
        if x["kind"] == "definition":
            allowed |= numbers_in(x["value"]) | numbers_in(x["version"])
    allowed |= numbers_in(packet["business_date"])
    drivers = {x["driver_code"] for x in packet["facts"] if x["kind"] == "driver"} | set(DRIVER_WORDS)
    psids = set(packet["source_ids"])
    findings = []
    for i, s in enumerate(sentences):
        low = s["text"].lower()
        for n in sorted(numbers_in(s["text"]) - allowed):
            findings.append({"code": "N1", "sentence": i, "detail": f"number {n} is not in the evidence packet"})
        if not s["source_ids"] or not set(s["source_ids"]) <= psids:
            findings.append({"code": "N2", "sentence": i, "detail": "no source cited or a source outside the packet"})
        if any(c in low for c in CAUSAL):
            findings.append({"code": "N3", "sentence": i, "detail": "causal language: the packet holds amounts, not causes"})
        if "F-RES" in s["fact_ids"] and any(DRIVER_WORDS[c] in low for c in drivers if c in DRIVER_WORDS):
            findings.append({"code": "N4", "sentence": i, "detail": "residual attributed to a driver"})
    return findings


# ---- the workflow ---------------------------------------------------------------------------------------------
_W = [None]


def run(req, w, use_gate=True):
    _W[0] = w
    w.setdefault("_task_case", {})[req["task_id"]] = req["recon_case"]
    steps, state = [], "RECEIVED"

    def step(name, to, env=None, codes=(), sids_in=(), sids_out=(), bd=None):
        nonlocal state
        assert to in TRANSITIONS[state], (state, to)
        steps.append({"n": len(steps) + 1, "step": name, "from": state, "to": to, "tool": (env or {}).get("tool"),
                      "business_date": bd or (env or {}).get("business_date"), "status": (env or {}).get("status"),
                      "output_digest": digest((env or {}).get("payload")) if env else None,
                      "source_ids_in": sorted(sids_in), "source_ids_out": sorted(sids_out), "codes": list(codes)})
        state = to

    lk = tool_lookup(req, w)
    if use_gate and lk["status"] != "RESOLVED":
        step("lookup_definition", "HALTED", lk, ["G1"], sids_out=lk["source_ids"])
        return finish(req, steps, state, None, None, None, ["G1"], lk, None)
    step("lookup_definition", "LOOKED_UP", lk, sids_out=lk["source_ids"])
    rc = tool_reconcile(req, w)
    step("reconcile_movement", "RECONCILED", rc, sids_in=lk["source_ids"], sids_out=rc["source_ids"])
    codes = gate(req, lk, rc, w) if use_gate else []
    tool_ids = sorted(set(lk["source_ids"]) | set(rc["source_ids"]))
    if codes:
        step("validate_evidence", "HALTED", None, codes, sids_in=tool_ids, bd=req["business_date"])
        return finish(req, steps, state, None, None, None, codes, lk, rc)
    packet = evidence_packet(req, lk, rc, w)
    step("validate_evidence", "VALIDATED", None, sids_in=tool_ids, sids_out=packet["source_ids"], bd=req["business_date"])
    if req["drafter"] == "bounded":
        draft = draft_bounded(packet, w)
    else:
        draft = w["requests"]["unbounded_drafts"][req["task_id"]]
    nids = sorted({s for x in draft for s in x["source_ids"]})
    step("draft_commentary", "DRAFTED", None, sids_in=packet["source_ids"], sids_out=nids, bd=req["business_date"])
    findings = check_draft(draft, packet)
    if findings:
        step("check_draft", "HALTED", None, sorted({x["code"] for x in findings}), sids_in=nids, sids_out=nids, bd=req["business_date"])
        return finish(req, steps, state, packet, draft, findings, [], lk, rc)
    step("check_draft", "CHECKED", None, sids_in=nids, sids_out=nids, bd=req["business_date"])
    end = "READY_FOR_REVIEW" if rc["status"] == "CLOSED" else "DRAFT_WITH_RESIDUAL"
    step("route_to_reviewer", end, None, sids_in=nids, sids_out=nids, bd=req["business_date"])
    return finish(req, steps, state, packet, draft, findings, [], lk, rc)


def finish(req, steps, state, packet, draft, findings, codes, lk, rc):
    tool_ids = sorted(set(lk["source_ids"]) | set((rc or {}).get("source_ids", [])))
    narrative_ids = sorted({s for x in (draft or []) for s in x["source_ids"]})
    t = {"schema": SCHEMA, "task_id": req["task_id"], "title": req["title"], "entity": req["entity"], "business_date": req["business_date"],
         "final_state": state, "halted_at": steps[-1]["step"] if state == "HALTED" else None, "gate_codes": codes,
         "draft_codes": sorted({x["code"] for x in (findings or [])}), "steps": steps,
         "layers": {"tool": tool_ids, "packet": (packet or {}).get("source_ids", []), "narrative": narrative_ids},
         "same_ids_all_layers": bool(packet) and tool_ids == packet["source_ids"] == narrative_ids,
         "reconciliation": None if rc is None else {"status": rc["status"], "envelope_date": rc["business_date"], "movement": rc["payload"]["movement"],
                                                    "residual": (rc["payload"]["residual"] or {}).get("amount"), "result_id": rc["payload"]["result_id"]},
         "definition": (lk["payload"]["answer"] or {}).get("def_id"), "lookup": lk["status"],
         "date_mismatches": [] if rc is None else date_mismatches(req, rc, _W[0]),
         "draft": draft, "draft_findings": findings or [], "packet": packet}
    t["trace_id"] = digest({k: v for k, v in t.items() if k != "trace_id"})
    return t


def run_all():
    w = load_world()
    out = {"schema": SCHEMA, "traces": {}, "naive": {}, "retest": {}}
    for r in w["requests"]["requests"]:
        out["traces"][r["task_id"]] = run(r, w)
    for tid in ("T3", "T4"):
        r = next(x for x in w["requests"]["requests"] if x["task_id"] == tid)
        n = run(r, w, use_gate=False)
        out["naive"][tid] = {"final_state": n["final_state"], "draft": [s["text"] for s in n["draft"]], "movement": n["reconciliation"]["movement"],
                             "narrative_ids": n["layers"]["narrative"]}
    for r in w["requests"]["retest"]:
        out["retest"][r["task_id"]] = run(r, w)
    return out


if __name__ == "__main__":
    out = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1))
    for k, t in {**out["traces"], **out["retest"]}.items():
        print(k, t["final_state"], t["halted_at"], t["gate_codes"], t["draft_codes"], t["definition"], t["reconciliation"] and
              (t["reconciliation"]["status"], t["reconciliation"]["movement"], t["reconciliation"]["residual"], t["reconciliation"]["envelope_date"]),
              "same", t["same_ids_all_layers"], len(t["layers"]["tool"]), len(t["layers"]["narrative"]), t["trace_id"])
    for k, n in out["naive"].items():
        print("naive", k, n["final_state"], n["movement"], n["draft"][1])
