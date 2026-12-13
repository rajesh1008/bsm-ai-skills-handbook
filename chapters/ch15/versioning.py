#!/usr/bin/env python3
"""Chapter 15 lab: versioning the reconcile_movement contract (RT-MOV-01) through a units migration.

The arithmetic is the Chapter 11 implementation, pinned and unchanged (labs/ch11_reconcile_movement/reconcile.py).
What changes is the contract: amounts move from decimal strings in CU thousands (1.x) to amount objects in whole CU
(2.0.0). This module provides
  * exact input migration (Decimal, times 1,000) and the rejected candidate 2.0.0-rc1 (binary floating point);
  * encoders for every contract version, an exact 2.0.0 -> 1.x translator and a rounding translator for contrast;
  * five consumer readers built from their registered reader behaviour;
  * the compatibility matrix (consumer x route x December case), historical replay of the 1.0.0 archive,
    an explicit-version router and the anti-pattern router that defaults to the latest version;
  * the legacy (rounded-thousands) view of December used in the error analysis;
  * the retirement gate and the retirement drill.
Run: python3 labs/ch15_versioning/versioning.py   (writes lab_report.json)"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
from dataclasses import asdict
from decimal import Decimal, ROUND_HALF_EVEN
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
CH11 = HERE.parent / "ch11_reconcile_movement" / "reconcile.py"
_spec = importlib.util.spec_from_file_location("reconcile_v1_pinned", CH11)
R11 = importlib.util.module_from_spec(_spec)
sys.modules["reconcile_v1_pinned"] = R11
_spec.loader.exec_module(R11)

THOUSAND = Decimal(1000)
SEVERITY = {"PASS": 0, "REJECT": 1, "LOSSY": 2, "MISREAD": 3}
V10_TOP = {"schema_version", "case_id", "entity", "line_id", "status", "releasable", "unit", "opening", "closing", "movement",
           "explained", "residual", "drivers", "source_ids", "missing_drivers", "missing_input_policy", "findings", "result_id"}
V10_RESIDUAL = {"label", "amount", "unit", "meaning", "attributed_to", "basis_source_ids", "amount_status"}


def fx(name):
    return json.loads((HERE / "fixtures" / name).read_text())


def fmt(d: Decimal) -> str:
    return format(d.normalize(), "f") if d != 0 else "0"


class ClientError(Exception):
    """A consumer refused a response loudly."""


# ---------------------------------------------------------------- migration of inputs
def to_cu_exact(s: str) -> str:
    return fmt(Decimal(s) * THOUSAND)


def to_cu_rc1(s: str) -> str:
    """The rejected candidate: parse through binary floating point, multiply, truncate to an integer."""
    return str(int(float(s) * 1000))


def migrate(case: dict, sources: list, policies: dict, conv=to_cu_exact):
    c = copy.deepcopy(case)
    for side in ("opening", "closing"):
        c[side]["balance"] = conv(c[side]["balance"])
        c[side]["unit"] = "CU"
    for d in c["drivers"]:
        d["amount"] = conv(d["amount"])
        d["unit"] = "CU"
    s2 = {}
    for s in sources:
        t = copy.deepcopy(s)
        t["rows"] = [conv(x) for x in t["rows"]]
        t["unit"] = "CU"
        s2[t["source_id"]] = t
    p2 = copy.deepcopy(policies)
    for p in p2.values():
        p["unit"] = "CU"
        p["tolerance"] = conv(p["tolerance"])
    return c, s2, p2


def core(case, sources: dict, policies: dict) -> dict:
    """The pinned Chapter 11 engine: identical code serves 1.0.0 and, on whole-CU inputs, 2.0.0."""
    return asdict(R11.reconcile_movement(case, sources, policies))


# ---------------------------------------------------------------- encoders (the contract surface)
def _amount_paths(r):
    for k in ("opening", "closing", "movement", "explained"):
        yield r, k
    if r.get("residual"):
        yield r["residual"], "amount"
    for d in r.get("drivers", []):
        yield d, "amount"


def encode(core_cu: dict, version: str) -> dict:
    """Encode a whole-CU core result under a contract version. 1.0.0 and 1.1.0 are exact translations."""
    r = copy.deepcopy(core_cu)
    if version in ("1.0.0", "1.1.0", "1.0.0-rounding"):
        for obj, k in _amount_paths(r):
            if obj.get(k) is not None:
                v = Decimal(obj[k]) / THOUSAND
                if version == "1.0.0-rounding":
                    v = v.quantize(Decimal(1), rounding=ROUND_HALF_EVEN)
                obj[k] = fmt(v)
        r["unit"] = "CU thousands"
        if r.get("residual"):
            r["residual"]["unit"] = "CU thousands"
        r["schema_version"] = "reconcile_movement/" + version.split("-")[0]
        if version == "1.1.0":
            r["unit_code"], r["unit_scale"] = "CU", 3
        return r
    if version == "1.2.0":
        r["unit"] = "CU"
        r["unit_code"], r["unit_scale"] = "CU", 0
        r["schema_version"] = "reconcile_movement/1.2.0"
        return r
    if version in ("2.0.0", "2.1.0"):
        for obj, k in _amount_paths(r):
            if obj.get(k) is not None:
                obj[k] = {"value": obj[k], "unit": "CU"}
        r.pop("unit", None)
        if r.get("residual"):
            r["residual"].pop("unit", None)
        r["schema_version"] = "reconcile_movement/" + version
        r["contract_version"] = version
        if version == "2.1.0":
            r["fx_basis"] = "SINGLE_CURRENCY_CU"
        return r
    raise KeyError(version)


ROUTE_ENCODING = {"R1.0": "1.0.0", "R1.1": "1.1.0", "R1.2": "1.2.0", "R2.0": "2.0.0", "R1.0N": "1.0.0-rounding", "R2.1": "2.1.0"}


# ---------------------------------------------------------------- consumers
def read(reader: dict, resp: dict) -> dict:
    """What a consumer believes the response says, in whole CU; raises ClientError when it refuses."""
    if reader["strict_keys"]:
        extra = set(resp) - V10_TOP
        if resp.get("residual"):
            extra |= {"residual." + k for k in set(resp["residual"]) - V10_RESIDUAL}
        if extra:
            raise ClientError("unknown fields " + ",".join(sorted(extra)))

    def amt(v):
        if reader["amount_form"] == "object":
            if not isinstance(v, dict):
                raise ClientError(f"expected an amount object, got {type(v).__name__}")
            if v.get("unit") != "CU":
                raise ClientError("amount object without unit CU")
            return Decimal(v["value"])
        if not isinstance(v, str):
            raise ClientError(f"expected a decimal string, got {type(v).__name__}")
        if reader["reads_unit_scale"] and "unit_scale" in resp:
            scale = resp["unit_scale"]
        elif reader["requires_unit_scale"]:
            raise ClientError("unit_scale missing")
        else:
            scale = reader["assumed_scale"]
        return Decimal(v) * (Decimal(10) ** scale)

    return {"status": resp["status"], "movement_cu": fmt(amt(resp["movement"])),
            "residual_cu": fmt(amt(resp["residual"]["amount"]))}


def classify(seen: dict | None, truth: dict) -> str:
    if seen is None:
        return "REJECT"
    if seen["status"] != truth["status"]:
        return "MISREAD"
    diffs = [abs(Decimal(seen[k]) - Decimal(truth[k])) for k in ("movement_cu", "residual_cu")]
    if max(diffs) == 0:
        return "PASS"
    return "LOSSY" if max(diffs) < THOUSAND else "MISREAD"


# ---------------------------------------------------------------- December truth, matrix, legacy view
def december_core():
    d = fx("december.json")
    srcs = {s["source_id"]: s for s in d["sources"]}
    return {c["case_id"]: core(c, srcs, d["policies"]) for c in d["cases"]}


def truth_of(r):
    return {"status": r["status"], "movement_cu": r["movement"], "residual_cu": r["residual"]["amount"]}


def compatibility_matrix():
    cores = december_core()
    cons = fx("consumers.json")["consumers"]
    cells, detail = {}, {}
    for c in cons:
        for rid, ver in ROUTE_ENCODING.items():
            if rid == "R2.1":
                continue
            worst, per = "PASS", {}
            for cid, cr in cores.items():
                resp = encode(cr, ver)
                try:
                    seen = read(c["reader"], resp)
                    err = None
                except ClientError as exc:
                    seen, err = None, str(exc)
                o = classify(seen, truth_of(cr))
                per[cid] = {"outcome": o, "seen": seen, "error": err}
                if SEVERITY[o] > SEVERITY[worst]:
                    worst = o
            cells[(c["consumer_id"], rid)] = worst
            detail[f"{c['consumer_id']}|{rid}"] = per
    return cells, detail


def legacy_view():
    """December as the thousands-era extracts would have published it: every source total rounded half-even to
    whole thousands, then the 1.0.0 engine. Used in the error analysis; never served."""
    d = fx("december.json")
    srcs = {}
    for s in d["sources"]:
        t = copy.deepcopy(s)
        tot = sum((Decimal(x) for x in t["rows"]), Decimal(0)) / THOUSAND
        t["rows"] = [fmt(tot.quantize(Decimal(1), rounding=ROUND_HALF_EVEN))]
        t["unit"] = "CU thousands"
        srcs[t["source_id"]] = t
    pol = copy.deepcopy(d["policies"])
    for p in pol.values():
        p["unit"] = "CU thousands"
    out = {}
    for c in d["cases"]:
        k = copy.deepcopy(c)
        for side in ("opening", "closing"):
            k[side]["balance"] = srcs[k[side]["source_id"]]["rows"][0]
            k[side]["unit"] = "CU thousands"
        for dr in k["drivers"]:
            dr["amount"] = srcs[dr["source_id"]]["rows"][0]
            dr["unit"] = "CU thousands"
        r = core(k, srcs, pol)
        out[c["case_id"]] = {"status": r["status"], "movement_k": r["movement"], "explained_k": r["explained"],
                             "residual_k": r["residual"]["amount"],
                             "drivers_k": {x["driver_code"]: x["amount"] for x in r["drivers"]}}
    return out


# ---------------------------------------------------------------- historical replay
def fingerprint(r: dict, to_cu: bool) -> dict:
    m = (lambda s: fmt(Decimal(s) * THOUSAND)) if to_cu else (lambda s: fmt(Decimal(s)))
    return {"status": r["status"], "codes": sorted({f["code"] for f in r["findings"]}), "missing": r["missing_drivers"],
            "source_ids": r["source_ids"], "movement_cu": m(r["movement"]) if r["movement"] is not None else None,
            "residual_cu": m(r["residual"]["amount"]) if r["residual"] else None,
            "drivers_cu": {x["driver_id"]: m(x["amount"]) for x in r["drivers"]}}


def replay():
    a = fx("archive.json")
    out = {}
    for e in a["entries"]:
        req = e["request"]
        pol = copy.deepcopy(a["policies"])
        pol.update(a["policies_by_case"].get(req["case_id"], {}))
        srcs = {s["source_id"]: s for s in a["sources"]}
        stored = e["stored_response"]
        pinned = core(req, srcs, pol)
        want = fingerprint(stored, True)
        row = {"case_id": req["case_id"], "stored_status": stored["status"], "stored_result_id": stored["result_id"],
               "pinned_result_id": pinned["result_id"], "pinned_identical": pinned == stored}
        for label, conv in (("v2", to_cu_exact), ("rc1", to_cu_rc1)):
            c2, s2, p2 = migrate(req, a["sources"], pol, conv)
            got = core(c2, s2, p2)
            fp = fingerprint(got, False)
            diff = sorted(k for k in want if want[k] != fp[k])
            row[label] = {"status": got["status"], "residual_cu": fp["residual_cu"], "codes": fp["codes"],
                          "verdict": "MATCH" if not diff else "DRIFT", "differs_in": diff}
            if diff:
                row[label]["detail"] = {k: {"expected": want[k], "got": fp[k]} for k in diff}
        out[e["archive_id"]] = row
    return out


# ---------------------------------------------------------------- routers
VERS = fx("versions.json")


def route(request: dict, retired_majors=(), extra_minors=None) -> dict:
    rt = VERS["router"]
    v = request.get("contract_version")
    m2r = dict(rt["minor_to_route"], **(extra_minors or {}))
    if not v:
        return {"route": None, "code": "V0"}
    major = v.split(".")[0]
    if major not in rt["supported_majors"]:
        return {"route": None, "code": "V1"}
    if major in retired_majors:
        return {"route": None, "code": "V2"}
    if v not in m2r:
        return {"route": None, "code": "V3"}
    return {"route": m2r[v], "code": None}


def route_default_latest(request: dict) -> dict:
    """Anti-pattern for contrast: a request without a version receives the newest encoding."""
    v = request.get("contract_version")
    return route(request) if v else {"route": "R2.0", "code": None}


def serve(request: dict, cores: dict, router=route, **kw) -> dict:
    d = router(request, **kw) if kw else router(request)
    if d["route"] is None:
        return {"rejected": d["code"], "detail": VERS["router"]["codes"][d["code"]]}
    return encode(cores[request["case_id"]], ROUTE_ENCODING[d["route"]])


def contracted_cells():
    cores = december_core()
    out = {}
    for c in fx("consumers.json")["consumers"]:
        d = route({"contract_version": c["contracted_version"]})
        outcomes = []
        for cid, cr in cores.items():
            resp = encode(cr, ROUTE_ENCODING[d["route"]])
            try:
                o = classify(read(c["reader"], resp), truth_of(cr))
            except ClientError:
                o = "REJECT"
            outcomes.append(o)
        out[c["consumer_id"]] = {"route": d["route"], "outcome": max(outcomes, key=SEVERITY.get)}
    return out


def unversioned_comparison():
    """Each consumer sends a request without a version: explicit router versus default-to-latest."""
    cores = december_core()
    out = {}
    for c in fx("consumers.json")["consumers"]:
        row = {}
        for name, rtr in (("explicit", route), ("default_latest", route_default_latest)):
            resp = serve({"contract_version": None, "case_id": "U1"}, cores, rtr)
            if "rejected" in resp:
                row[name] = "REJECTED_" + resp["rejected"]
                continue
            try:
                row[name] = classify(read(c["reader"], resp), truth_of(cores["U1"]))
            except ClientError as exc:
                row[name] = "REJECT: " + str(exc)
        out[c["consumer_id"]] = row
    return out


# ---------------------------------------------------------------- retirement
def retirement_gate(on: str, consumers=None, traffic=None, replay_rows=None) -> dict:
    consumers = consumers if consumers is not None else fx("consumers.json")["consumers"]
    window = None
    if traffic is None:
        log = fx("traffic.json")
        traffic, window = log["rows"], log["window"]
    replay_rows = replay_rows if replay_rows is not None else replay()
    dep = VERS["deprecation"]
    d_on = date.fromisoformat(on)
    fails = []
    notice = (d_on - date.fromisoformat(dep["announced"])).days
    if notice < dep["minimum_notice_days"]:
        fails.append({"rule": "R1", "detail": f"notice {notice} days < {dep['minimum_notice_days']}"})
    reg = {c["consumer_id"]: c for c in consumers}
    for c in consumers:
        if c["contracted_version"] and c["contracted_version"].startswith("1") or c["contracted_version"] is None:
            m = c.get("migrated_to_2_on")
            if not m or m > on:
                fails.append({"rule": "R2", "detail": f"{c['consumer_id']} not migrated; owner {c['owner']}; next window {c.get('next_release_window')}"})
    if window and window[0] > on:
        fails.append({"rule": "R3", "detail": f"no traffic evidence: the log window starts {window[0]}, after the gate date {on}"})
        traffic = []
    for t in traffic:
        if not t["declared_version"].startswith("1"):
            continue
        if t["caller"] not in reg:
            fails.append({"rule": "R3", "detail": f"unregistered caller {t['caller']} sent {t['requests']} major-1 requests, last {t['last_seen']}"})
        else:
            m = reg[t["caller"]].get("migrated_to_2_on")
            if m and t["last_seen"] >= m:
                fails.append({"rule": "R3", "detail": f"{t['caller']} still sends major-1 after migrating on {m}"})
    if any(r["v2"]["verdict"] != "MATCH" for r in replay_rows.values()):
        fails.append({"rule": "R4", "detail": "historical replay under 2.0.0 does not match the archive"})
    for f in fails:
        if f["rule"] == "R2" and "owner" not in f["detail"]:
            fails.append({"rule": "R5", "detail": "blocking consumer without a named owner"})
    return {"on": on, "notice_days": notice, "decision": "ALLOW" if not fails else "BLOCK", "failures": fails}


def retirement_drill(replay_rows):
    cons = copy.deepcopy(fx("consumers.json")["consumers"])
    for c in cons:
        if c["consumer_id"] == "DCB-OFFLINE":
            c["migrated_to_2_on"] = "2027-05-03"
    cons.append({"consumer_id": "DOM-ADHOC", "institution": "DOM", "purpose": "spreadsheet macro found in traffic", "owner": "Domestic Bank treasury reviewer (U-DOM-02)",
                 "contracted_version": "2.0", "reader": {"assumed_scale": 0, "reads_unit_scale": False, "requires_unit_scale": False, "strict_keys": False, "amount_form": "object"},
                 "migrated_to_2_on": "2027-04-12"})
    traffic = [dict(t) for t in fx("traffic.json")["rows"]]
    for t in traffic:
        if t["caller"] == "DCB-OFFLINE":
            t["last_seen"] = "2027-05-02"
        if t["caller"] == "DOM-ADHOC":
            t["last_seen"] = "2027-04-11"
    return retirement_gate("2027-05-17", cons, traffic, replay_rows)


def after_forced_retirement():
    """What each registered major-1 consumer receives if major 1 is switched off on 31 March regardless of the gate."""
    cores = december_core()
    return {c["consumer_id"]: serve({"contract_version": c["contracted_version"], "case_id": "U1"}, cores, route, retired_majors=("1",)).get("rejected", "SERVED")
            for c in fx("consumers.json")["consumers"]}


# ---------------------------------------------------------------- retest R15
def retest():
    rt = fx("retest.json")
    cores = december_core()
    cons = {c["consumer_id"]: c for c in fx("consumers.json")["consumers"]}
    cons[rt["consumer"]["consumer_id"]] = rt["consumer"]
    out = {}
    for q in rt["requests"]:
        resp = serve(q, cores, route, extra_minors={"2.1": "R2.1"})
        if "rejected" in resp:
            out[q["req"]] = {"result": "REJECTED", "code": resp["rejected"]}
            continue
        try:
            o = classify(read(cons[q["caller"]]["reader"], resp), truth_of(cores[q["case_id"]]))
        except ClientError as exc:
            o = "REJECT: " + str(exc)
        out[q["req"]] = {"result": "SERVED", "schema_version": resp["schema_version"], "outcome": o,
                         "added_fields_seen": sorted(set(resp) - V10_TOP - {"contract_version"})}
    return out


def investigation4():
    """Required investigation (4): change the units in place (1.2.0), leave DOM-PACK in place, run its compatibility test."""
    cores = december_core()
    pack = next(c for c in fx("consumers.json")["consumers"] if c["consumer_id"] == "DOM-PACK")
    rows = {}
    for rid in ("R1.0", "R1.2"):
        for cid, cr in cores.items():
            seen = read(pack["reader"], encode(cr, ROUTE_ENCODING[rid]))
            t = truth_of(cr)
            rows[f"{rid}|{cid}"] = {"seen_movement_cu": seen["movement_cu"], "true_movement_cu": t["movement_cu"],
                                    "seen_residual_cu": seen["residual_cu"], "true_residual_cu": t["residual_cu"],
                                    "status": seen["status"], "outcome": classify(seen, t)}
    return rows


def run_all() -> dict:
    cells, detail = compatibility_matrix()
    rep = replay()
    cores = december_core()
    out = {"contract": VERS["contract"],
           "december": {k: {"status": v["status"], "movement": v["movement"], "explained": v["explained"],
                            "residual": v["residual"]["amount"], "result_id": v["result_id"], "source_ids": v["source_ids"]}
                        for k, v in cores.items()},
           "december_encodings": {k: {ver: encode(v, ver) for ver in ("1.0.0", "1.1.0", "1.2.0", "2.0.0")} for k, v in cores.items() if k == "U1"},
           "legacy_view": legacy_view(),
           "matrix": {f"{a}|{b}": o for (a, b), o in cells.items()},
           "matrix_detail": detail,
           "contracted": contracted_cells(),
           "unversioned": unversioned_comparison(),
           "replay": rep,
           "gate_2027_03_31": retirement_gate("2027-03-31", replay_rows=rep),
           "gate_2027_02_28": retirement_gate("2027-02-28", replay_rows=rep),
           "drill_2027_05_17": retirement_drill(rep),
           "forced_retirement": after_forced_retirement(),
           "investigation4": investigation4(),
           "retest": retest(),
           "rc1_examples": {s: to_cu_rc1(s) for s in ("1204.15", "893.3", "2097.45", "-1101.2", "-829.1", "-1930.3", "128.045", "48204.805", "48500", "0")}}
    out["report_id"] = hashlib.sha256(json.dumps(out["matrix"], sort_keys=True).encode()).hexdigest()[:16]
    return out


if __name__ == "__main__":
    out = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1) + "\n")
    print("december", json.dumps(out["december"]))
    print("legacy", json.dumps(out["legacy_view"]))
    cons = [c["consumer_id"] for c in fx("consumers.json")["consumers"]]
    routes = [r for r in ROUTE_ENCODING if r != "R2.1"]
    print("matrix", "".join(f"{r:>9}" for r in routes))
    for c in cons:
        print(f"{c:12}", "".join(f"{out['matrix'][c + '|' + r]:>9}" for r in routes))
    print("contracted", out["contracted"])
    print("unversioned", out["unversioned"])
    for k, v in out["replay"].items():
        print(k, v["case_id"], v["stored_status"], v["pinned_identical"], v["v2"]["verdict"], v["rc1"]["verdict"], v["rc1"].get("detail"))
    print("gate", json.dumps(out["gate_2027_03_31"]))
    print("gate feb", json.dumps(out["gate_2027_02_28"]))
    print("drill", json.dumps(out["drill_2027_05_17"]))
    print("forced", out["forced_retirement"])
    print("inv4", json.dumps(out["investigation4"]))
    print("retest", json.dumps(out["retest"]))
    print("rc1", out["rc1_examples"])
