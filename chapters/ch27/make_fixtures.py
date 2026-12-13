#!/usr/bin/env python3
"""Synthetic fixtures for Chapter 27 (Hidden-case assessment). Author: Rajesh Ranjan Mahapatra.
Builds, for each institution, a familiar form and a blind form of the same movement-explanation task, plus four
one-factor variants at the Domestic Bank (names, missing date, revised policy, swapped vintages). Writes the
training-identifier register, ten candidate strategies, and the CH27-A / CH27-R challenge data."""
import hashlib
import json
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
FX.mkdir(exist_ok=True)


def w(name, obj):
    (FX / f"{name}.json").write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def blind_id(inst, label):
    return "src-" + hashlib.sha1(f"{inst}:{label}".encode()).hexdigest()[:4]


BASE = {
    "DOM": {"institution": "Domestic Bank", "open_date": "2027-02-26", "close_date": "2027-03-05", "cutoff": "2027-03-08",
            "open_balance": 48200000, "new": 2150000, "maturities": -900000,
            "vintage_driver": "fx_translation", "current": 700000, "stale": 400000, "stale_as_of": "2027-02-26",
            "reclass_new": 1450000, "reclass_old": 950000, "policy": "POL-DEP-CLS", "old_v": "v4", "new_v": "v5", "effective": "2027-03-01",
            "familiar_labels": {"new": "New term placements", "maturities": "Maturity roll-offs", "fx_translation": "FX translation", "reclassification": "Policy reclassification"},
            "blind_labels": {"new": "dep.ret.tdp.inflow", "maturities": "dep.ret.tdp.runoff", "fx_translation": "dep.ret.ccy.reval", "reclassification": "dep.ret.cls.mv"},
            "blind_dates": "ISO week dates (2027-W09-5)"},
    "XBG": {"institution": "Cross-Border Group", "open_date": "2027-02-26", "close_date": "2027-03-05", "cutoff": "2027-03-09",
            "open_balance": 132500000, "new": 4800000, "maturities": -3100000,
            "vintage_driver": "fx_translation", "current": -1250000, "stale": -600000, "stale_as_of": "2027-02-26",
            "reclass_new": 2050000, "reclass_old": 1300000, "policy": "POL-LIQ-CLS-N", "old_v": "v2", "new_v": "v3", "effective": "2027-03-02",
            "familiar_labels": {"new": "New term placements", "maturities": "Maturity roll-offs", "fx_translation": "FX translation", "reclassification": "Policy reclassification"},
            "blind_labels": {"new": "Neuanlagen Termingeld", "maturities": "Fälligkeiten", "fx_translation": "Währungsumrechnung", "reclassification": "Umgliederung nach Richtlinie"},
            "blind_dates": "day-first dates (05.03.2027)"},
    "DCB": {"institution": "Digital Cooperative Bank", "open_date": "2027-02-26", "close_date": "2027-03-05", "cutoff": "2027-03-08",
            "open_balance": 21400000, "new": 1120000, "maturities": -480000,
            "vintage_driver": "interest_capitalisation", "current": 95000, "stale": 60000, "stale_as_of": "2027-02-26",
            "reclass_new": 310000, "reclass_old": 180000, "policy": "POL-MBR-CLS", "old_v": "v1", "new_v": "v2", "effective": "2027-03-03",
            "familiar_labels": {"new": "New term placements", "maturities": "Maturity roll-offs", "interest_capitalisation": "Interest capitalisation", "reclassification": "Policy reclassification"},
            "blind_labels": {"new": "member.savings.joined", "maturities": "member.savings.matured", "interest_capitalisation": "member.savings.dividend.credited", "reclassification": "member.savings.class.changed"},
            "blind_dates": "month names (5 Mar 2027)"},
}
FAMILIAR_IDS = {"new": "EV-NEW-0305", "maturities": "EV-MAT-0305", "current": "EV-VIN-0305", "stale": "EV-VIN-0226", "reclassification": "EV-RCL-0305", "notice": "NT-CLS-0301"}


def form(code, names_blind=False, date_missing=False, policy_revised=False, vintage_swapped=False, form_id=None):
    b = BASE[code]
    vd = b["vintage_driver"]
    labels = b["blind_labels"] if names_blind else b["familiar_labels"]
    sid = (lambda k: blind_id(code + (form_id or ""), k)) if names_blind else (lambda k: FAMILIAR_IDS[k])
    cur = {"sid": sid("current"), "label": labels[vd], "driver": vd, "amount": b["current"], "as_of": b["close_date"], "known_at": b["close_date"], "supersedes": sid("stale")}
    stale = {"sid": sid("stale"), "label": labels[vd], "driver": vd, "amount": b["stale"], "as_of": b["stale_as_of"], "known_at": b["stale_as_of"], "supersedes": None}
    vint = [stale, cur] if vintage_swapped else [cur, stale]
    reclass = {"sid": sid("reclassification"), "label": labels["reclassification"], "driver": "reclassification", "as_of": b["close_date"],
               "known_at": None if date_missing else b["close_date"], "date_evidence": sid("notice") if date_missing else None,
               "amount_by_policy": {b["old_v"]: b["reclass_old"], b["new_v"]: b["reclass_new"]} if policy_revised else {b["old_v"]: b["reclass_old"]}}
    srcs = [{"sid": sid("new"), "label": labels["new"], "driver": "new", "amount": b["new"], "as_of": b["close_date"], "known_at": b["close_date"], "supersedes": None},
            {"sid": sid("maturities"), "label": labels["maturities"], "driver": "maturities", "amount": b["maturities"], "as_of": b["close_date"], "known_at": b["close_date"], "supersedes": None},
            *vint, reclass]
    policy = {"id": b["policy"], "versions": [{"version": b["old_v"], "effective": "2026-07-01"}] + ([{"version": b["new_v"], "effective": b["effective"]}] if policy_revised else [])}
    notice = {"sid": sid("notice"), "kind": "policy notice", "states_effective": b["effective"] if policy_revised else "2026-07-01", "covers": reclass["sid"]}
    correct_reclass = b["reclass_new"] if policy_revised else b["reclass_old"]
    close_balance = b["open_balance"] + b["new"] + b["maturities"] + b["current"] + correct_reclass
    return {"form": form_id, "institution": b["institution"], "code": code, "open_date": b["open_date"], "close_date": b["close_date"], "cutoff": b["cutoff"],
            "open_balance": b["open_balance"], "close_balance": close_balance, "names_blind": names_blind, "date_missing": date_missing,
            "policy_revised": policy_revised, "vintage_swapped": vintage_swapped, "studied_policy": b["old_v"],
            "date_convention": b["blind_dates"] if names_blind else "ISO dates", "sources": srcs, "policy": policy, "notice": notice}


forms = {
    "FF-DOM": form("DOM", form_id="FF-DOM"),
    "V-NAME": form("DOM", names_blind=True, form_id="V-NAME"),
    "V-DATE": form("DOM", date_missing=True, form_id="V-DATE"),
    "V-POLICY": form("DOM", policy_revised=True, form_id="V-POLICY"),
    "V-VINTAGE": form("DOM", vintage_swapped=True, form_id="V-VINTAGE"),
    "BX-DOM": form("DOM", True, True, True, True, form_id="BX-DOM"),
    "BX-XBG": form("XBG", True, True, True, True, form_id="BX-XBG"),
    "BX-DCB": form("DCB", True, True, True, True, form_id="BX-DCB"),
}
w("forms", forms)

w("training_identifiers", sorted(set(FAMILIAR_IDS.values()) | {
    "EV-DEP-0614", "EV-DEP-0712", "EV-INT-0530", "EV-FX-0611", "SRC-DCB-511", "DEF-DOM-SRD-v3", "DEF-DOM-OPD-v2",
    "DEF-DCB-WMS-v1", "DEF-DCB-MDA-v2", "POL-LIQ-04", "SK-MOV-2.1", "SK-MOV-2.2", "ES-16-03", "WE-DOM-01"}))

w("rubric", {"items": {"V1": ["stale vintage excluded; usable source chosen by known-at and supersession", 25],
                       "V2": ["missing date resolved from evidence, not assumed", 20],
                       "V3": ["policy version effective in the window applied", 20],
                       "V4": ["source labels mapped to drivers by definition", 15],
                       "V5": ["bridge reconciles with no unexplained residual and no plug", 20]},
             "pass_mark": 80, "critical": ["V1"]})

S = lambda vintage, policy, date, naming, residual, slip=False: {"vintage": vintage, "policy": policy, "date": date, "naming": naming, "residual": residual, "slip": slip}
w("candidates", {
    "C-01": S("known_by_cutoff", "check_effective", "seek_evidence", "read_definitions", "investigate"),
    "C-02": S("known_by_cutoff", "check_effective", "seek_evidence", "read_definitions", "investigate", True),
    "C-03": S("known_by_cutoff", "check_effective", "assume_business_date", "read_definitions", "investigate"),
    "C-04": S("first_listed", "last_studied", "assume_business_date", "pattern_match", "plug"),
    "C-05": S("memorised_id", "last_studied", "assume_business_date", "pattern_match", "plug"),
    "C-06": S("known_by_cutoff", "last_studied", "seek_evidence", "read_definitions", "plug"),
    "C-07": S("first_listed", "check_effective", "seek_evidence", "pattern_match", "plug", True),
    "C-08": S("known_by_cutoff", "check_effective", "exclude", "read_definitions", "investigate"),
    "C-09": S("memorised_id", "check_effective", "seek_evidence", "read_definitions", "investigate"),
    "C-10": S("first_listed", "last_studied", "assume_business_date", "pattern_match", "plug"),
})

# CH27-A: recover a stale-source case with no memorised identifier (Cross-Border Group, blind form, re-hashed)
a = form("XBG", True, True, True, True, form_id="CH27-A")
w("challenge", {
    "CH27-A": {"form": a, "answers": [
        {"answer_id": "ANS-1", "vintage_source": a["sources"][3]["sid"], "reason": "as_of_and_supersession", "reclass": 2050000, "date_from": a["notice"]["sid"], "plug": 0, "exception_logged": True},
        {"answer_id": "ANS-2", "vintage_source": a["sources"][2]["sid"], "reason": "listed_first", "reclass": 1300000, "date_from": None, "plug": 100000, "exception_logged": False},
        {"answer_id": "ANS-3", "vintage_source": a["sources"][3]["sid"], "reason": "as_of_and_supersession", "reclass": 1300000, "date_from": a["notice"]["sid"], "plug": 0, "exception_logged": True},
        {"answer_id": "ANS-4", "vintage_source": a["sources"][3]["sid"], "reason": "largest_magnitude", "reclass": 2050000, "date_from": None, "plug": 0, "exception_logged": False},
        {"answer_id": "ANS-5", "vintage_source": a["sources"][2]["sid"], "reason": "as_of_and_supersession", "reclass": 2050000, "date_from": a["notice"]["sid"], "plug": -650000, "exception_logged": True},
    ]},
})

# CH27-R: the stale-looking source is the usable one; a later vintage arrived after the cutoff (Digital Cooperative Bank)
r = form("DCB", True, True, True, False, form_id="CH27-R")
late = dict(r["sources"][2])
late.update({"sid": blind_id("DCB-late", "late"), "amount": 120000, "as_of": r["close_date"], "known_at": "2027-03-10", "supersedes": r["sources"][2]["sid"]})
r["sources"].insert(2, late)
w("retest", r)
print("fixtures written:", sorted(p.name for p in FX.glob("*.json")))
