#!/usr/bin/env python3
"""Chapter 11 reconciliation tool: deterministic reconcile_movement with typed units, decimal amounts,
complete driver IDs, a declared missing-input policy, a labelled residual and source IDs on every component.

Statuses: CLOSED (all checks pass and residual within tolerance), OPEN_RESIDUAL (all checks pass, residual
outside tolerance and reported with its label), INCOMPLETE (a required driver is missing under the policy),
REJECTED (an input fails a type, unit, identity, permission, comparability or source check).
Only CLOSED is releasable. The tool never assigns a residual to a driver."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA_VERSION = "reconcile_movement/1.0.0"
RESIDUAL_LABEL = "UNEXPLAINED_RESIDUAL"


@dataclass(frozen=True)
class Amount:
    value: Decimal
    unit: str

    @staticmethod
    def parse(raw, unit: str) -> "Amount":
        if not isinstance(raw, str):
            raise TypeError(f"amount must be a decimal string, got {type(raw).__name__}")
        try:
            v = Decimal(raw)
        except InvalidOperation as exc:
            raise TypeError(f"amount {raw!r} is not a decimal") from exc
        if not v.is_finite():
            raise TypeError("amount must be finite")
        return Amount(v, unit)


@dataclass
class Finding:
    code: str
    subject: str
    detail: str


@dataclass
class ReconcileResult:
    schema_version: str
    case_id: str
    entity: str
    line_id: str
    status: str
    releasable: bool
    unit: str
    opening: str | None = None
    closing: str | None = None
    movement: str | None = None
    explained: str | None = None
    residual: dict | None = None
    drivers: list = field(default_factory=list)
    source_ids: list = field(default_factory=list)
    missing_drivers: list = field(default_factory=list)
    missing_input_policy: str = ""
    findings: list = field(default_factory=list)
    result_id: str = ""


def load(name):
    return json.loads((HERE / "fixtures" / name).read_text())


def _fmt(d: Decimal) -> str:
    return format(d.normalize(), "f") if d != 0 else "0"


def reconcile_movement(case: dict, sources: dict, policies: dict) -> ReconcileResult:
    pol = policies[case["entity"]]
    unit = pol["unit"]
    flip = Decimal(-1) if pol["sign_convention"] == "liability_negative" else Decimal(1)
    res = ReconcileResult(SCHEMA_VERSION, case["case_id"], case["entity"], case["line_id"], "REJECTED", False, unit,
                          missing_input_policy=pol["missing_input_policy"])
    f: list[Finding] = []

    def add(code, subject, detail):
        f.append(Finding(code, subject, detail))

    # snapshots: type, unit, comparability, source
    snaps = {}
    for side in ("opening", "closing"):
        s = case[side]
        try:
            a = Amount.parse(s["balance"], s["unit"])
        except TypeError as exc:
            add("T1", side, str(exc)); continue
        if s["unit"] != unit:
            add("U1", side, f"unit {s['unit']!r} but policy unit {unit!r}")
        if s["definition_version"] != pol["definition_version"]:
            add("C1", side, f"definition {s['definition_version']} but policy {pol['definition_version']}")
        _check_source(s["source_id"], case, s, a.value, None, sources, pol, add, expect_kind="SNAPSHOT")
        snaps[side] = a.value * flip
    if case["line_id"] != pol["line_id"]:
        add("C2", "line", f"line {case['line_id']} not governed by this policy")

    # drivers: identity, permission, type, unit, source
    seen, codes, comps = set(), set(), []
    for d in case["drivers"]:
        did = d.get("driver_id")
        if not did:
            add("D0", "driver", "driver without an ID"); continue
        if did in seen:
            add("D1", did, "duplicate driver ID")
        seen.add(did)
        if d["driver_code"] not in pol["permitted_drivers"]:
            add("D2", did, f"{d['driver_code']} is not a permitted driver for {pol['line_id']}")
        if d["driver_code"] in codes and d["driver_code"] in pol["permitted_drivers"]:
            add("D3", did, f"second driver for {d['driver_code']}")
        codes.add(d["driver_code"])
        try:
            a = Amount.parse(d["amount"], d["unit"])
        except TypeError as exc:
            add("T1", did, str(exc)); continue
        if d["unit"] != unit:
            add("U1", did, f"unit {d['unit']!r} but policy unit {unit!r}")
        _check_source(d.get("source_id"), case, d, a.value, d["driver_code"], sources, pol, add)
        comps.append({"driver_id": did, "driver_code": d["driver_code"], "amount": _fmt(a.value * flip),
                      "source_id": d.get("source_id")})
    missing = [c for c in pol["required_drivers"] if c not in codes]

    res.findings = [asdict(x) for x in f]
    res.drivers = sorted(comps, key=lambda c: c["driver_id"])
    res.missing_drivers = missing
    res.source_ids = sorted({case["opening"]["source_id"], case["closing"]["source_id"]} |
                            {c["source_id"] for c in comps if c["source_id"]})
    if len(snaps) == 2:
        res.opening, res.closing = _fmt(snaps["opening"]), _fmt(snaps["closing"])
        movement = snaps["closing"] - snaps["opening"]
        explained = sum((Decimal(c["amount"]) for c in comps), Decimal(0))
        res.movement, res.explained = _fmt(movement), _fmt(explained)
        residual = movement - explained
        res.residual = {"label": RESIDUAL_LABEL, "amount": _fmt(residual), "unit": unit,
                        "meaning": "closing minus opening minus the sum of proposed drivers; positive means the drivers explain too little of an increase",
                        "attributed_to": None,
                        "basis_source_ids": res.source_ids}
    if f:
        res.status = "REJECTED"
    elif missing:
        res.status = "INCOMPLETE"
    elif abs(Decimal(res.residual["amount"])) <= Decimal(pol["tolerance"]):
        res.status = "CLOSED"
    else:
        res.status = "OPEN_RESIDUAL"
    res.releasable = res.status == "CLOSED"
    if res.status == "REJECTED" and res.residual is not None:
        res.residual["amount_status"] = "NOT_ASSERTED: inputs failed checks"
    res.result_id = hashlib.sha256(json.dumps(_canon(res), sort_keys=True).encode()).hexdigest()[:16]
    return res


def _canon(res):
    d = asdict(res); d.pop("result_id"); return d


def _check_source(sid, case, item, value, code, sources, pol, add, expect_kind=None):
    subject = item.get("driver_id", "snapshot")
    if not sid:
        add("S0", subject, "no source ID"); return
    s = sources.get(sid)
    if s is None:
        add("S1", subject, f"source {sid} not in the register"); return
    if s["entity"] != case["entity"] or s["line_id"] != case["line_id"]:
        add("S2", subject, f"source {sid} is for {s['entity']}/{s['line_id']}")
    want = item.get("as_of_date") or case["closing"]["as_of_date"]
    if s["as_of_date"] != want:
        add("S3", subject, f"source {sid} is as of {s['as_of_date']}, needed {want}")
    if s["status"] != "FINAL":
        add("S4", subject, f"source {sid} status {s['status']}")
    if s["extracted_at"] > pol["known_at_cutoff"]:
        add("S5", subject, f"source {sid} extracted {s['extracted_at']} after cutoff {pol['known_at_cutoff']}")
    if expect_kind and s["kind"] != expect_kind:
        add("S6", subject, f"source {sid} is a {s['kind']}, not a {expect_kind}")
    if code is not None:
        if s["driver_code"] != code:
            add("S7", subject, f"source {sid} carries {s['driver_code']}, not {code}")
        if s["kind"] == "NIL_ATTESTATION":
            if pol["missing_input_policy"] != "ABSTAIN_UNLESS_NIL_ATTESTED":
                add("S8", subject, "nil attestation not accepted under this entity's policy")
            if value != 0:
                add("S9", subject, "nil attestation cited for a non-zero amount")
            return
    total = sum((Decimal(r) for r in s["rows"]), Decimal(0))
    if total != value:
        add("S9", subject, f"source {sid} recomputes to {_fmt(total)}, claimed {_fmt(value)}")


def run_all():
    sources = {s["source_id"]: s for s in load("sources.json")["sources"]}
    pols = load("policies.json")
    cs = load("cases.json")
    out = {"schema_version": SCHEMA_VERSION, "cases": {}, "retest": {}}
    for c in cs["cases"]:
        out["cases"][c["case_id"]] = asdict(reconcile_movement(c, sources, pols))
    for c in cs["retest"]:
        out["retest"][c["case_id"]] = asdict(reconcile_movement(c, sources, pols))
    return out


def diagnostics():
    """Teaching diagnostics quoted in sections 11.6 and 11.8; never part of a result."""
    sources = {s["source_id"]: s for s in load("sources.json")["sources"]}
    pols = load("policies.json")
    cs = {c["case_id"]: c for c in load("cases.json")["cases"]}
    k3 = json.loads(json.dumps(cs["K3"]))
    oct_total = sum((Decimal(r) for r in sources["SRC-DOM-MAT-1031"]["rows"]), Decimal(0))
    for d in k3["drivers"]:
        if d["source_id"] == "SRC-DOM-MAT-1031":
            d["amount"] = _fmt(oct_total)
    k3r = reconcile_movement(k3, sources, pols)
    bad = json.loads(json.dumps(pols))
    bad["XBG"]["sign_convention"] = "liability_positive"
    for s in sources.values():
        pass
    k10 = reconcile_movement(cs["K10"], sources, bad)
    return {"k3_if_october_amount": {"october_total": _fmt(oct_total), "explained": k3r.explained,
                                     "residual": k3r.residual["amount"], "codes": sorted({f["code"] for f in k3r.findings})},
            "k10_misconfigured_sign": {"status": k10.status, "movement": k10.movement, "explained": k10.explained,
                                       "residual": k10.residual["amount"], "closing": k10.closing}}


def float_demo():
    import math
    acc = 0.0
    for _ in range(10):
        acc += 0.1
    return {"float_loop_sum_tenths": repr(acc), "builtin_sum_tenths": repr(sum([0.1] * 10)), "decimal_sum_tenths": str(sum([Decimal("0.1")] * 10)),
            "float_point1_plus_point2": repr(0.1 + 0.2), "float_equal": (0.1 + 0.2) == 0.3, "math_isclose": math.isclose(0.1 + 0.2, 0.3)}


if __name__ == "__main__":
    out = run_all()
    out["float_demo"] = float_demo()
    out["diagnostics"] = diagnostics()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1))
    for k, r in {**out["cases"], **out["retest"]}.items():
        print(k, r["status"], "movement", r["movement"], "explained", r["explained"],
              "residual", (r["residual"] or {}).get("amount"), [x["code"] + ":" + x["subject"] for x in r["findings"]], r["missing_drivers"], r["result_id"])
    print(out["float_demo"])
