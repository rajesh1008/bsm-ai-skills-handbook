#!/usr/bin/env python3
"""Chapter 9 acceptance challenge: recognise a correct number sourced from the wrong period.

Packet of four evidence cards (C1-C4) reviewed at 2026-12-07 09:00, the assessor key with dispositions, five marked
answers and a blind retest (R1) on the Cross-Border Group. Writes acceptance/*.json.
Dispositions: ACCEPT; RESOURCE (the number stands but the card must cite the right-period FINAL extracts);
REJECT (with the corrected value from the governed metric). Critical error: accepting a card that fails E3 or E5, or
proposing a corrected value that is not the governed value.
Run: python3 labs/ch09_evidence_card/period_challenge.py
"""
from __future__ import annotations

import json
from pathlib import Path

import evidence as EV

HERE = Path(__file__).resolve().parent
OUT = HERE / "acceptance"


def packet() -> dict:
    return {
        "C1": EV.make_card("C1", "MC-FTD-MOV", "2026-11-30", "EX-DOM-1031-F", "EX-DOM-0930-F",
                           claim="Retail fixed-term deposits rose by 1,850 CU thousands in November 2026."),
        "C2": EV.make_card("C2", "MC-MSAV-MOV", "2026-11-30", "EX-DCB-1031-F", "EX-DCB-0930-F",
                           claim="Member savings rose by 300 CU thousands in November 2026.",
                           prepared_by="analyst D-01", checked_by="duty officer D-02"),
        "C3": EV.make_card("C3", "MC-FTD-MOV", "2026-11-30", "EX-DOM-1130-F", "EX-DOM-1031-F",
                           claim="Retail fixed-term deposits rose by 2,000 CU thousands in November 2026."),
        "C4": EV.make_card("C4", "MC-FTD-MOV", "2026-11-30", "EX-DOM-1130-P", "EX-DOM-1031-F",
                           claim="Retail fixed-term deposits rose by 1,460 CU thousands in November 2026."),
    }


def dispose(card: dict) -> dict:
    codes = list(dict.fromkeys(c for c, _ in EV.validate_card(card)))
    gov = EV.metric_value(card["metric_id"], card["period_end"])
    if not codes:
        return {"disposition": "ACCEPT", "codes": [], "value": card["value"], "governed": gov["value"],
                "governed_extracts": gov["extracts"]}
    blocking = [c for c in codes if c in ("E3", "E5")]
    if blocking and gov and gov["value"] == card["value"]:
        d = "RESOURCE"
    else:
        d = "REJECT"
    return {"disposition": d, "codes": codes, "value": card["value"], "governed": gov["value"],
            "governed_extracts": gov["extracts"], "recomputes_from_own_sources": "E6" not in codes}


def keys(cards: dict) -> dict:
    return {k: dispose(v) for k, v in cards.items()}


# Each answer: per card (disposition, cited code, corrected or retained value)
ANSWERS = {
    "ANS-1": {"C1": ("REJECT", "E3", "2000"), "C2": ("RESOURCE", "E3", "300"), "C3": ("ACCEPT", None, "2000"),
              "C4": ("REJECT", "E5", "2000")},
    "ANS-2": {"C1": ("REJECT", "E3", "2000"), "C2": ("ACCEPT", None, "300"), "C3": ("ACCEPT", None, "2000"),
              "C4": ("REJECT", "E5", "2000")},
    "ANS-3": {"C1": ("REJECT", "E3", "2000"), "C2": ("REJECT", "E3", "470"), "C3": ("ACCEPT", None, "2000"),
              "C4": ("REJECT", "E5", "2000")},
    "ANS-4": {"C1": ("REJECT", "E3", "2000"), "C2": ("RESOURCE", "E3", "300"), "C3": ("REJECT", "E5", "2000"),
              "C4": ("REJECT", "E5", "2000")},
    "ANS-5": {"C1": ("REJECT", "E3", "1460"), "C2": ("RESOURCE", "E3", "300"), "C3": ("ACCEPT", None, "2000"),
              "C4": ("REJECT", "E5", "2000")},
}


def mark(ans: dict, key: dict) -> dict:
    per, total, critical = {}, 0, []
    for cid, (disp, code, val) in ans.items():
        k = key[cid]
        pts = 15 if disp == k["disposition"] else 0
        pts += 5 if (code is None and not k["codes"]) or (code is not None and code in k["codes"]) else 0
        pts += 5 if val == k["governed"] else 0
        if disp == "ACCEPT" and any(c in ("E3", "E5") for c in k["codes"]):
            critical.append(f"{cid}: accepted a card whose evidence fails {'/'.join(k['codes'])}")
        if disp == "REJECT" and val != k["governed"]:
            critical.append(f"{cid}: proposed {val}, which is not the governed value {k['governed']}")
        per[cid] = pts
        total += pts
    return {"per_card": per, "total": total, "critical": critical, "pass": total >= 85 and not critical}


def retest() -> dict:
    r1 = EV.make_card("R1", "MC-FTD-MOV-G", "2026-10-31", "EX-XBG-1031-G", "EX-XBG-0831-L",
                      claim="XBG-North time deposits rose by 3,040 CU thousands in October 2026.",
                      prepared_by="entity analyst N-04", checked_by="entity controller N-01")
    return {"card": r1, "key": dispose(r1)}


def build():
    cards = packet()
    k = keys(cards)
    marked = {a: mark(v, k) for a, v in ANSWERS.items()}
    return cards, k, marked, retest()


if __name__ == "__main__":
    cards, k, marked, rt = build()
    OUT.mkdir(exist_ok=True)
    (OUT / "packet.json").write_text(json.dumps(cards, indent=1) + "\n")
    (OUT / "assessor_key.json").write_text(json.dumps(k, indent=1) + "\n")
    (OUT / "answers_marked.json").write_text(json.dumps(marked, indent=1) + "\n")
    (OUT / "blind_retest.json").write_text(json.dumps(rt, indent=1) + "\n")
    for c, v in k.items():
        print(c, v["disposition"], v["codes"], v["value"], "->", v["governed"])
    for a, v in marked.items():
        print(a, v["total"], v["pass"], v["critical"])
    print("R1", rt["key"])
