#!/usr/bin/env python3
"""Chapter 15 fixtures: the reconcile_movement contract across a units migration (CU thousands -> whole CU).

Writes fixtures/:
  archive.json      six historical 1.0.0 requests (H1-H6) with their sources, policies and stored 1.0.0 responses
  december.json     three whole-CU December requests (U1 DOM, U2 XBG, U3 DCB) with sources and January policies
  versions.json     contract versions 1.0.0, 1.1.0, 1.2.0 (the in-place units change, withdrawn) and 2.0.0, and the routes
  consumers.json    five registered consumers with contracted version, reader behaviour, owner and migration date
  traffic.json      30 days of request counts by consumer and declared version, before the retirement gate
  retest.json       blind retest R15: a new consumer and an additive 2.1.0 field
All data are synthetic. Run: python3 labs/ch15_versioning/make_fixtures.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CH11 = HERE.parent / "ch11_reconcile_movement"
OUT = HERE / "fixtures"


def j(p):
    return json.loads(Path(p).read_text())


def src(sid, entity, line, code, asof, extracted, kind, unit, sign, rows):
    return {"source_id": sid, "entity": entity, "line_id": line, "driver_code": code, "as_of_date": asof,
            "extracted_at": extracted, "status": "FINAL", "kind": kind, "unit": unit, "sign_convention": sign, "rows": rows}


def drv(did, code, amount, unit, sid):
    return {"driver_id": did, "driver_code": code, "amount": amount, "unit": unit, "source_id": sid}


def snap(sid, asof, bal, unit, dv):
    return {"source_id": sid, "as_of_date": asof, "balance": bal, "unit": unit, "definition_version": dv}


def build():
    sys.path.insert(0, str(CH11))
    import reconcile as R11  # the 1.0.0 implementation, pinned
    from dataclasses import asdict
    s11 = {s["source_id"]: s for s in j(CH11 / "fixtures" / "sources.json")["sources"]}
    p11 = j(CH11 / "fixtures" / "policies.json")
    c11 = {c["case_id"]: c for c in j(CH11 / "fixtures" / "cases.json")["cases"]}
    T = "CU thousands"
    # H6: Digital Cooperative Bank, October 2026, fractional thousands (branch-level sources carry pence-like precision)
    s11["SNAP-DCB-0930"] = src("SNAP-DCB-0930", "DCB", "MSAV-P", None, "2026-09-30", "2026-10-01T05:00", "SNAPSHOT", T, "liability_positive", ["48204.805"])
    s11["SRC-DCB-DEP-1031"] = src("SRC-DCB-DEP-1031", "DCB", "MSAV-P", "MEMBER_DEPOSITS", "2026-10-31", "2026-11-01T05:20", "EXTRACT", T, "liability_positive", ["1204.15", "893.3"])
    s11["SRC-DCB-WDR-1031"] = src("SRC-DCB-WDR-1031", "DCB", "MSAV-P", "MEMBER_WITHDRAWALS", "2026-10-31", "2026-11-01T05:20", "EXTRACT", T, "liability_positive", ["-1101.2", "-829.1"])
    s11["SRC-DCB-DIV-1031"] = src("SRC-DCB-DIV-1031", "DCB", "MSAV-P", "DIVIDEND_CREDIT", "2026-10-31", "2026-11-01T05:20", "EXTRACT", T, "liability_positive", ["128.045"])
    h6 = {"case_id": "K12", "title": "Digital Cooperative Bank member savings, October, fractional thousands", "entity": "DCB", "line_id": "MSAV-P",
          "opening": snap("SNAP-DCB-0930", "2026-09-30", "48204.805", T, "M-1.4"),
          "closing": snap("SNAP-DCB-1031", "2026-10-31", "48500", T, "M-1.4"),
          "drivers": [drv("M1", "MEMBER_DEPOSITS", "2097.45", T, "SRC-DCB-DEP-1031"),
                      drv("M2", "MEMBER_WITHDRAWALS", "-1930.3", T, "SRC-DCB-WDR-1031"),
                      drv("M3", "DIVIDEND_CREDIT", "128.045", T, "SRC-DCB-DIV-1031")]}
    picks = [("H1", c11["K1"], "2026-12-03"), ("H2", c11["K2"], "2026-12-03"), ("H3", c11["K3"], "2026-12-03"),
             ("H4", c11["K10"], "2026-12-02"), ("H5", c11["K11"], "2026-12-01"), ("H6", h6, "2026-11-02")]
    used = set()
    archive = []
    for hid, case, served in picks:
        res = asdict(R11.reconcile_movement(case, s11, p11))
        for side in ("opening", "closing"):
            used.add(case[side]["source_id"])
        for d in case["drivers"]:
            used.add(d["source_id"])
        archive.append({"archive_id": hid, "served_on": served, "contract_version": "1.0.0", "request": case,
                        "stored_response": res})
    # the archive keeps each period's policy; October DCB uses its own cutoff
    p_oct = json.loads(json.dumps(p11["DCB"]))
    p_oct["known_at_cutoff"] = "2026-11-02T12:00"
    archive_doc = {"unit": T, "sources": [s11[k] for k in sorted(used)], "policies": p11, "policies_by_case": {"K12": {"DCB": p_oct}},
                   "entries": archive}
    # re-run H6 with its own period policy so the stored response is the one the desk received
    pp = json.loads(json.dumps(p11)); pp["DCB"] = p_oct
    archive[5]["stored_response"] = asdict(R11.reconcile_movement(h6, s11, pp))

    # December 2026 in whole CU (served on 2.0.0 in January 2027)
    C = "CU"
    ds = [src("SNAP-DOM-1130-CU", "DOM", "DEP_RET_FTD", None, "2026-11-30", "2026-12-02T07:00", "SNAPSHOT", C, "liability_positive", ["414640000"]),
          src("SNAP-DOM-1231-CU", "DOM", "DEP_RET_FTD", None, "2026-12-31", "2027-01-04T07:00", "SNAPSHOT", C, "liability_positive", ["417590800"]),
          src("SRC-DOM-NP-1231", "DOM", "DEP_RET_FTD", "NEW_PLACEMENTS", "2026-12-31", "2027-01-04T07:30", "EXTRACT", C, "liability_positive", ["9812430", "7406215"]),
          src("SRC-DOM-MAT-1231", "DOM", "DEP_RET_FTD", "MATURITIES", "2026-12-31", "2027-01-04T07:30", "EXTRACT", C, "liability_positive", ["-12604880", "-6115390"]),
          src("SRC-DOM-ROLL-1231", "DOM", "DEP_RET_FTD", "ROLLOVERS", "2026-12-31", "2027-01-04T07:30", "EXTRACT", C, "liability_positive", ["3950120"]),
          src("SRC-DOM-INT-1231", "DOM", "DEP_RET_FTD", "INT_CAP", "2026-12-31", "2027-01-04T07:30", "EXTRACT", C, "liability_positive", ["1204355"]),
          src("SRC-DOM-EB-1231", "DOM", "DEP_RET_FTD", "EARLY_BREAK", "2026-12-31", "2027-01-04T07:30", "EXTRACT", C, "liability_positive", ["-702450"]),
          src("SNAP-XBG-1130-G-CU", "XBG", "TD-N", None, "2026-11-30", "2026-12-01T06:00", "SNAPSHOT", C, "liability_negative", ["-187020000"]),
          src("SNAP-XBG-1231-G-CU", "XBG", "TD-N", None, "2026-12-31", "2027-01-03T06:00", "SNAPSHOT", C, "liability_negative", ["-187608500"]),
          src("SRC-XBG-INF-1231", "XBG", "TD-N", "NEW_PLACEMENTS", "2026-12-31", "2027-01-03T06:30", "EXTRACT", C, "liability_negative", ["-6240500", "-3118250"]),
          src("SRC-XBG-OUT-1231", "XBG", "TD-N", "MATURITIES", "2026-12-31", "2027-01-03T06:30", "EXTRACT", C, "liability_negative", ["5402000", "4011500"]),
          src("SRC-XBG-ROLL-1231", "XBG", "TD-N", "ROLLOVERS", "2026-12-31", "2027-01-03T06:30", "EXTRACT", C, "liability_negative", ["-512250"]),
          src("SRC-XBG-INT-1231", "XBG", "TD-N", "INT_CAP", "2026-12-31", "2027-01-03T06:30", "EXTRACT", C, "liability_negative", ["-251000"]),
          src("SRC-XBG-EB-1231", "XBG", "TD-N", "EARLY_BREAK", "2026-12-31", "2027-01-03T06:30", "EXTRACT", C, "liability_negative", ["120000"]),
          src("SNAP-DCB-1130-CU", "DCB", "MSAV-P", None, "2026-11-30", "2026-12-01T05:00", "SNAPSHOT", C, "liability_positive", ["48800000"]),
          src("SNAP-DCB-1231-CU", "DCB", "MSAV-P", None, "2026-12-31", "2027-01-02T05:00", "SNAPSHOT", C, "liability_positive", ["49100725"]),
          src("SRC-DCB-DEP-1231", "DCB", "MSAV-P", "MEMBER_DEPOSITS", "2026-12-31", "2027-01-02T05:20", "EXTRACT", C, "liability_positive", ["1402150", "918640"]),
          src("SRC-DCB-WDR-1231", "DCB", "MSAV-P", "MEMBER_WITHDRAWALS", "2026-12-31", "2027-01-02T05:20", "EXTRACT", C, "liability_positive", ["-1250330", "-901215"]),
          src("SRC-DCB-DIV-1231", "DCB", "MSAV-P", "DIVIDEND_CREDIT", "2026-12-31", "2027-01-02T05:20", "EXTRACT", C, "liability_positive", ["131480"])]
    pol = json.loads(json.dumps(p11))
    for k, cut in (("DOM", "2027-01-05T12:00"), ("XBG", "2027-01-04T18:00"), ("DCB", "2027-01-04T12:00")):
        pol[k]["unit"] = C
        pol[k]["tolerance"] = "0"
        pol[k]["known_at_cutoff"] = cut
    dec = [
        {"case_id": "U1", "title": "Domestic Bank fixed-term deposits, December, whole CU", "entity": "DOM", "line_id": "DEP_RET_FTD",
         "opening": snap("SNAP-DOM-1130-CU", "2026-11-30", "414640000", C, "v3.2"), "closing": snap("SNAP-DOM-1231-CU", "2026-12-31", "417590800", C, "v3.2"),
         "drivers": [drv("D1", "NEW_PLACEMENTS", "17218645", C, "SRC-DOM-NP-1231"), drv("D2", "MATURITIES", "-18720270", C, "SRC-DOM-MAT-1231"),
                     drv("D3", "ROLLOVERS", "3950120", C, "SRC-DOM-ROLL-1231"), drv("D4", "INT_CAP", "1204355", C, "SRC-DOM-INT-1231"),
                     drv("D5", "EARLY_BREAK", "-702450", C, "SRC-DOM-EB-1231")]},
        {"case_id": "U2", "title": "Cross-Border Group TD-N, December, group clock, whole CU", "entity": "XBG", "line_id": "TD-N",
         "opening": snap("SNAP-XBG-1130-G-CU", "2026-11-30", "-187020000", C, "G-2.1"), "closing": snap("SNAP-XBG-1231-G-CU", "2026-12-31", "-187608500", C, "G-2.1"),
         "drivers": [drv("X1", "NEW_PLACEMENTS", "-9358750", C, "SRC-XBG-INF-1231"), drv("X2", "MATURITIES", "9413500", C, "SRC-XBG-OUT-1231"),
                     drv("X3", "ROLLOVERS", "-512250", C, "SRC-XBG-ROLL-1231"), drv("X4", "INT_CAP", "-251000", C, "SRC-XBG-INT-1231"),
                     drv("X5", "EARLY_BREAK", "120000", C, "SRC-XBG-EB-1231")]},
        {"case_id": "U3", "title": "Digital Cooperative Bank member savings, December, whole CU", "entity": "DCB", "line_id": "MSAV-P",
         "opening": snap("SNAP-DCB-1130-CU", "2026-11-30", "48800000", C, "M-1.4"), "closing": snap("SNAP-DCB-1231-CU", "2026-12-31", "49100725", C, "M-1.4"),
         "drivers": [drv("M1", "MEMBER_DEPOSITS", "2320790", C, "SRC-DCB-DEP-1231"), drv("M2", "MEMBER_WITHDRAWALS", "-2151545", C, "SRC-DCB-WDR-1231"),
                     drv("M3", "DIVIDEND_CREDIT", "131480", C, "SRC-DCB-DIV-1231")]},
    ]
    december = {"unit": C, "sources": ds, "policies": pol, "cases": dec}

    versions = {
        "contract": "RT-MOV-01 reconcile_movement",
        "versions": {
            "1.0.0": {"released": "2026-09-14", "status": "SUPPORTED_UNTIL_RETIREMENT", "amount_encoding": "string", "scale": 3, "unit_label": "CU thousands",
                       "added_fields": [], "change": "Chapter 11 contract: decimal strings in CU thousands; unit stated once at the top level."},
            "1.1.0": {"released": "2026-12-07", "status": "SUPPORTED_UNTIL_RETIREMENT", "amount_encoding": "string", "scale": 3, "unit_label": "CU thousands",
                       "added_fields": ["unit_code", "unit_scale"], "change": "Additive: unit_code 'CU' and unit_scale 3 state the unit as data, in preparation for whole CU."},
            "1.2.0": {"released": None, "status": "WITHDRAWN_NEVER_RELEASED", "amount_encoding": "string", "scale": 0, "unit_label": "CU",
                       "added_fields": ["unit_code", "unit_scale"], "change": "Proposed in place: same fields, amounts now whole CU, unit_scale 0, labelled a minor version because the shape did not change."},
            "2.0.0": {"released": "2027-01-11", "status": "CURRENT", "amount_encoding": "object", "scale": 0, "unit_label": "CU",
                       "added_fields": ["contract_version"], "removed_fields": ["unit", "residual.unit"], "change": "Breaking: every amount is an object {value, unit}; whole CU; tolerance in CU; contract_version required on every request."}},
        "routes": {
            "R1.0": {"label": "1.0.0 (translated from 2.0.0)", "encoding_of": "1.0.0", "translation": "exact"},
            "R1.1": {"label": "1.1.0 (translated from 2.0.0)", "encoding_of": "1.1.0", "translation": "exact"},
            "R1.2": {"label": "1.2.0 in-place units change", "encoding_of": "1.2.0", "translation": "none"},
            "R2.0": {"label": "2.0.0 native", "encoding_of": "2.0.0", "translation": "none"},
            "R1.0N": {"label": "1.0.0 with a rounding translator", "encoding_of": "1.0.0", "translation": "round_half_even_to_whole_thousands"}},
        "router": {"requires_explicit_version": True, "supported_majors": {"1": ["1.0", "1.1"], "2": ["2.0"]},
                   "minor_to_route": {"1.0": "R1.0", "1.1": "R1.1", "2.0": "R2.0"},
                   "codes": {"V0": "no contract_version on the request", "V1": "unknown major version", "V2": "major version retired",
                             "V3": "unknown minor within a supported major"}},
        "deprecation": {"major": "1", "announced": "2027-01-11", "planned_retirement": "2027-03-31", "minimum_notice_days": 60}}

    consumers = {"consumers": [
        {"consumer_id": "DOM-PACK", "institution": "DOM", "purpose": "monthly commentary pack generator", "owner": "Domestic Bank trainer-analyst (U-DOM-01)",
         "contracted_version": "1.0", "reader": {"assumed_scale": 3, "reads_unit_scale": False, "requires_unit_scale": False, "strict_keys": False, "amount_form": "string"},
         "migrated_to_2_on": "2027-02-15"},
        {"consumer_id": "DOM-REVIEW", "institution": "DOM", "purpose": "second-person review sheet", "owner": "Domestic Bank treasury reviewer (U-DOM-02)",
         "contracted_version": "1.1", "reader": {"assumed_scale": 3, "reads_unit_scale": True, "requires_unit_scale": False, "strict_keys": False, "amount_form": "string"},
         "migrated_to_2_on": "2027-02-15"},
        {"consumer_id": "XBG-CONSOL", "institution": "XBG", "purpose": "group consolidation bridge", "owner": "Group Finance consolidation reviewer (U-XGF-01)",
         "contracted_version": "2.0", "reader": {"assumed_scale": 0, "reads_unit_scale": False, "requires_unit_scale": False, "strict_keys": False, "amount_form": "object"},
         "migrated_to_2_on": "2027-01-11"},
        {"consumer_id": "XBG-NORTH", "institution": "XBG", "purpose": "northern subsidiary desk dashboard", "owner": "XBG-North treasury lead (U-XBN-02)",
         "contracted_version": "1.1", "reader": {"assumed_scale": None, "reads_unit_scale": True, "requires_unit_scale": True, "strict_keys": False, "amount_form": "string"},
         "migrated_to_2_on": "2027-03-10"},
        {"consumer_id": "DCB-OFFLINE", "institution": "DCB", "purpose": "offline branch reconciliation tool (14 branches)", "owner": "Digital Cooperative Bank finance lead (U-DCB-02)",
         "contracted_version": "1.0", "reader": {"assumed_scale": 3, "reads_unit_scale": False, "requires_unit_scale": False, "strict_keys": True, "amount_form": "string"},
         "migrated_to_2_on": None, "next_release_window": "2027-05-03"}]}
    traffic = {"window": ["2027-03-01", "2027-03-30"], "rows": [
        {"caller": "DOM-PACK", "declared_version": "2.0", "requests": 42, "last_seen": "2027-03-30"},
        {"caller": "DOM-REVIEW", "declared_version": "2.0", "requests": 40, "last_seen": "2027-03-30"},
        {"caller": "XBG-CONSOL", "declared_version": "2.0", "requests": 118, "last_seen": "2027-03-30"},
        {"caller": "XBG-NORTH", "declared_version": "1.1", "requests": 31, "last_seen": "2027-03-09"},
        {"caller": "XBG-NORTH", "declared_version": "2.0", "requests": 57, "last_seen": "2027-03-30"},
        {"caller": "DCB-OFFLINE", "declared_version": "1.0", "requests": 210, "last_seen": "2027-03-30"},
        {"caller": "DOM-ADHOC", "declared_version": "1.0", "requests": 6, "last_seen": "2027-03-26"}]}
    retest = {"retest_id": "R15", "consumer": {"consumer_id": "XBG-SOUTH", "institution": "XBG", "purpose": "southern subsidiary liquidity desk",
               "vocabulary": {"UNEXPLAINED_RESIDUAL": "unreconciled difference", "movement": "net change"},
               "owner": "XBG-South treasury lead (U-XBS-02)", "contracted_version": None,
               "reader": {"assumed_scale": 0, "reads_unit_scale": False, "requires_unit_scale": False, "strict_keys": False, "amount_form": "object"}},
              "planned_change": {"version": "2.1.0", "added_fields": ["fx_basis"], "applies_to_major": "2"},
              "requests": [{"req": "Q1", "caller": "XBG-SOUTH", "contract_version": None, "case_id": "U2"},
                           {"req": "Q2", "caller": "XBG-SOUTH", "contract_version": "2.0", "case_id": "U2"},
                           {"req": "Q3", "caller": "DCB-OFFLINE", "contract_version": "1.0", "case_id": "U3"},
                           {"req": "Q4", "caller": "XBG-SOUTH", "contract_version": "2.1", "case_id": "U2"}]}
    OUT.mkdir(exist_ok=True)
    for name, doc in (("archive.json", archive_doc), ("december.json", december), ("versions.json", versions),
                      ("consumers.json", consumers), ("traffic.json", traffic), ("retest.json", retest)):
        (OUT / name).write_text(json.dumps(doc, indent=1) + "\n")
    print("fixtures written:", sorted(p.name for p in OUT.glob("*.json")))
    for e in archive:
        r = e["stored_response"]
        print(e["archive_id"], r["case_id"], r["status"], r["movement"], (r["residual"] or {}).get("amount"), [f["code"] for f in r["findings"]], r["result_id"])


if __name__ == "__main__":
    build()
