#!/usr/bin/env python3
"""Independent oracle for the Chapter 15 lab. Reads the fixtures JSON only and imports no lab code.

It recomputes, with Fraction arithmetic and its own checks:
  * the true December results in whole CU (status, movement, explained, residual);
  * every archived 1.0.0 result in CU thousands and its exact whole-CU equivalent;
  * the legacy rounded-thousands view of December;
  * the compatibility outcome of every consumer x route cell from the declared reader and route behaviour;
  * the route the explicit-version router gives each consumer, and the retirement-gate decision on 31 March 2027.
Prints JSON. Run: python3 labs/ch15_versioning/oracle.py > labs/ch15_versioning/oracle_output.json"""
import json
from datetime import date
from fractions import Fraction
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"


def load(n):
    return json.loads((FX / n).read_text())


def F(s):
    return Fraction(s)


def show(q):
    if q.denominator == 1:
        return str(q.numerator)
    # finite decimal for denominators of 2s and 5s only
    n, d, k = q.numerator, q.denominator, 0
    while d % 10 and k < 12:
        n, k = n * 10, k + 1
        if (n % d) == 0:
            break
    s = str(abs(n // d)).rjust(k + 1, "0")
    out = s[:-k] + "." + s[-k:] if k else s
    return ("-" if q < 0 else "") + out.rstrip("0").rstrip(".")


def round_half_even(q):
    fl = q.numerator // q.denominator
    rem = q - fl
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and fl % 2 == 1):
        return Fraction(fl + 1)
    return Fraction(fl)


def evaluate(case, sources, pol):
    p = pol[case["entity"]]
    sign = -1 if p["sign_convention"] == "liability_negative" else 1
    problems = []

    def check(sid, as_of, claimed, code):
        s = sources.get(sid)
        if s is None:
            problems.append("unknown source"); return
        if (s["entity"], s["line_id"]) != (case["entity"], case["line_id"]):
            problems.append("wrong entity or line")
        if s["as_of_date"] != as_of:
            problems.append("stale as-of")
        if s["status"] != "FINAL" or s["extracted_at"] > p["known_at_cutoff"]:
            problems.append("not final or after cutoff")
        if code is not None and s["driver_code"] != code:
            problems.append("driver code mismatch")
        if s["kind"] == "NIL_ATTESTATION":
            if F(claimed) != 0 or p["missing_input_policy"] != "ABSTAIN_UNLESS_NIL_ATTESTED":
                problems.append("nil attestation misuse")
            return
        if sum((F(x) for x in s["rows"]), Fraction(0)) != F(claimed):
            problems.append("does not recompute")

    for side in ("opening", "closing"):
        x = case[side]
        if x["unit"] != p["unit"] or x["definition_version"] != p["definition_version"]:
            problems.append("snapshot unit or definition")
        check(x["source_id"], x["as_of_date"], x["balance"], None)
    codes = []
    for d in case["drivers"]:
        if d["unit"] != p["unit"] or d["driver_code"] not in p["permitted_drivers"] or d["driver_code"] in codes:
            problems.append("driver unit, permission or duplicate")
        codes.append(d["driver_code"])
        check(d["source_id"], case["closing"]["as_of_date"], d["amount"], d["driver_code"])
    movement = sign * (F(case["closing"]["balance"]) - F(case["opening"]["balance"]))
    explained = sum((sign * F(d["amount"]) for d in case["drivers"]), Fraction(0))
    residual = movement - explained
    if problems:
        status = "REJECTED"
    elif any(c not in codes for c in p["required_drivers"]):
        status = "INCOMPLETE"
    elif abs(residual) <= F(p["tolerance"]):
        status = "CLOSED"
    else:
        status = "OPEN_RESIDUAL"
    return {"status": status, "movement": movement, "explained": explained, "residual": residual, "problems": sorted(set(problems))}


def main():
    dec = load("december.json")
    dsrc = {s["source_id"]: s for s in dec["sources"]}
    truth = {c["case_id"]: evaluate(c, dsrc, dec["policies"]) for c in dec["cases"]}

    arch = load("archive.json")
    asrc = {s["source_id"]: s for s in arch["sources"]}
    archive = {}
    for e in arch["entries"]:
        pol = dict(arch["policies"])
        pol.update(arch["policies_by_case"].get(e["request"]["case_id"], {}))
        r = evaluate(e["request"], asrc, pol)
        st = e["stored_response"]
        archive[e["archive_id"]] = {"case_id": e["request"]["case_id"], "status": r["status"],
                                     "residual_k": show(r["residual"]), "residual_cu": show(r["residual"] * 1000),
                                     "movement_cu": show(r["movement"] * 1000),
                                     "stored_agrees": st["status"] == r["status"] and F(st["movement"]) == r["movement"]}

    # legacy: each source total rounded half-even to whole thousands
    rsrc = {}
    for sid, s in dsrc.items():
        t = dict(s)
        t["rows"] = [str(round_half_even(sum((F(x) for x in s["rows"]), Fraction(0)) / 1000))]
        t["unit"] = "CU thousands"
        rsrc[sid] = t
    rpol = {k: dict(v, unit="CU thousands") for k, v in dec["policies"].items()}
    legacy = {}
    for c in dec["cases"]:
        k = json.loads(json.dumps(c))
        for side in ("opening", "closing"):
            k[side]["balance"], k[side]["unit"] = rsrc[k[side]["source_id"]]["rows"][0], "CU thousands"
        for d in k["drivers"]:
            d["amount"], d["unit"] = rsrc[d["source_id"]]["rows"][0], "CU thousands"
        r = evaluate(k, rsrc, rpol)
        legacy[c["case_id"]] = {"status": r["status"], "residual_k": show(r["residual"]), "movement_k": show(r["movement"])}

    vers = load("versions.json")
    routes = vers["routes"]
    cons = load("consumers.json")["consumers"]
    sev = {"PASS": 0, "REJECT": 1, "LOSSY": 2, "MISREAD": 3}

    def predict(reader, rid):
        spec = vers["versions"][routes[rid]["encoding_of"]]
        added = spec["added_fields"]
        if reader["strict_keys"] and added:
            return "REJECT"
        if reader["amount_form"] != spec["amount_encoding"]:
            return "REJECT"
        if spec["amount_encoding"] == "object":
            return "PASS"
        has_scale = "unit_scale" in added
        if reader["reads_unit_scale"] and has_scale:
            used = spec["scale"]
        elif reader["requires_unit_scale"]:
            return "REJECT"
        else:
            used = reader["assumed_scale"]
        if used != spec["scale"]:
            return "MISREAD"
        worst = "PASS"
        if routes[rid]["translation"].startswith("round"):
            for t in truth.values():
                for q in (t["movement"], t["residual"]):
                    if round_half_even(q / 1000) * 1000 != q:
                        worst = "LOSSY"
        return worst

    matrix = {f"{c['consumer_id']}|{rid}": predict(c["reader"], rid) for c in cons for rid in routes}
    m2r = vers["router"]["minor_to_route"]
    contracted = {c["consumer_id"]: {"route": m2r.get(c["contracted_version"]), "outcome": matrix[f"{c['consumer_id']}|{m2r[c['contracted_version']]}"]}
                  for c in cons}

    dep = vers["deprecation"]
    on = date(2027, 3, 31)
    blockers = []
    if (on - date.fromisoformat(dep["announced"])).days < dep["minimum_notice_days"]:
        blockers.append("notice")
    reg = {c["consumer_id"]: c for c in cons}
    for c in cons:
        if c["contracted_version"].startswith("1") and (not c["migrated_to_2_on"] or c["migrated_to_2_on"] > on.isoformat()):
            blockers.append(c["consumer_id"])
    for t in load("traffic.json")["rows"]:
        if t["declared_version"].startswith("1") and t["caller"] not in reg:
            blockers.append(t["caller"])
    print(json.dumps({
        "december_truth": {k: {"status": v["status"], "movement": show(v["movement"]), "explained": show(v["explained"]),
                               "residual": show(v["residual"])} for k, v in truth.items()},
        "archive": archive, "legacy": legacy, "matrix": matrix, "contracted": contracted,
        "gate_2027_03_31": {"decision": "BLOCK" if blockers else "ALLOW", "blockers": blockers}}, indent=1))


if __name__ == "__main__":
    main()
