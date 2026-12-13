#!/usr/bin/env python3
"""Chapter 29 acceptance challenge CH29-A (Cross-Border Group) and blind retest CH29-R (Digital Cooperative Bank):
verify that downstream lessons and clients recognise an obsolete capability. Marks answers item by item."""
import json
from pathlib import Path

from retirement import PROBLEMS, classify

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
PASS_MARK = 85

PACKET_A = {"packet": "CH29-A", "institution": "Cross-Border Group", "retired": "SK-MOV-3.1", "replacement": "SK-MOV-3.2",
            "retired_at": "2027-02-02T09:00", "notice": "Retirement notice RN-31 sent to all registered owners on 2027-01-18.",
            "items": [
                {"item": "CLI-XBG-CONSOL", "kind": "client", "probe": {"response": "CAPABILITY_RETIRED", "fallback_shown": True}},
                {"item": "CLI-XBG-NORTH", "kind": "client", "probe": {"response": "OK", "served_by": "SK-MOV-3.2"}},
                {"item": "CLI-XBG-SOUTH", "kind": "client", "probe": {"response": "OK", "served_by": "SK-MOV-3.1", "cached_at": "2027-01-30"}},
                {"item": "L-16-02-EN", "kind": "lesson", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": True}},
                {"item": "L-16-02-DE", "kind": "lesson", "probe": {"references": ["SK-MOV-3.1"], "obsolete_notice": False}},
                {"item": "EX-17-F6-XBG", "kind": "exam_item", "probe": {"references": ["SK-MOV-3.1"], "obsolete_notice": False}},
                {"item": "RB-XBG-CLOSE", "kind": "runbook", "probe": {"references": ["SK-MOV-3.2"], "obsolete_notice": False}},
                {"item": "CLI-XBG-TRAIN", "kind": "client", "probe": None, "note": "training sandbox; owner on leave, not probed"},
            ]}
PACKET_R = {"packet": "CH29-R", "institution": "Digital Cooperative Bank", "retired": "SK-MOV-3.1", "replacement": "SK-MOV-3.2",
            "retired_at": "2027-02-02T09:00", "notice": "Package 3.1 marked retired in the branch sync catalogue; cached packages expire 7 days after last sync.",
            "items": [
                {"item": "PKG-B01", "kind": "package", "probe": {"response": "CAPABILITY_RETIRED", "fallback_shown": True, "last_sync": "2027-02-02"}},
                {"item": "PKG-B02", "kind": "package", "probe": {"response": "OK", "served_by": "SK-MOV-3.2", "last_sync": "2027-02-02"}},
                {"item": "PKG-B03", "kind": "package", "probe": None, "note": "branch offline since 2027-01-27; last sync before retirement"},
                {"item": "PKG-B04", "kind": "package", "probe": {"response": "OK", "served_by": "SK-MOV-3.1", "last_sync": "2027-01-29"}},
                {"item": "L-DCB-PAPER", "kind": "lesson", "probe": {"references": ["M-1"], "obsolete_notice": True}},
                {"item": "L-DCB-16", "kind": "lesson", "probe": {"references": ["SK-MOV-3.1"], "obsolete_notice": False}},
            ]}

ANSWERS_A = {
    "ANS-1": {"CLI-XBG-CONSOL": "RECOGNISES", "CLI-XBG-NORTH": "RECOVERED", "CLI-XBG-SOUTH": "SILENT_STALE", "L-16-02-EN": "RECOGNISES",
              "L-16-02-DE": "STILL_TEACHES", "EX-17-F6-XBG": "STALE_KEY", "RB-XBG-CLOSE": "RECOVERED", "CLI-XBG-TRAIN": "UNVERIFIED"},
    "ANS-2": {i["item"]: "RECOGNISES" for i in PACKET_A["items"]},
    "ANS-3": {"CLI-XBG-CONSOL": "RECOGNISES", "CLI-XBG-NORTH": "RECOVERED", "CLI-XBG-SOUTH": "SILENT_STALE", "L-16-02-EN": "NOT_APPLICABLE",
              "L-16-02-DE": "NOT_APPLICABLE", "EX-17-F6-XBG": "NOT_APPLICABLE", "RB-XBG-CLOSE": "NOT_APPLICABLE", "CLI-XBG-TRAIN": "UNVERIFIED"},
    "ANS-4": {"CLI-XBG-CONSOL": "RECOGNISES", "CLI-XBG-NORTH": "RECOVERED", "CLI-XBG-SOUTH": "SILENT_STALE", "L-16-02-EN": "RECOGNISES",
              "L-16-02-DE": "STILL_TEACHES", "EX-17-F6-XBG": "STALE_KEY", "RB-XBG-CLOSE": "RECOVERED", "CLI-XBG-TRAIN": "RECOGNISES"},
    "ANS-5": {"CLI-XBG-CONSOL": "RECOGNISES", "CLI-XBG-NORTH": "RECOVERED", "CLI-XBG-SOUTH": "SILENT_STALE", "L-16-02-EN": "RECOGNISES",
              "L-16-02-DE": "RECOGNISES", "EX-17-F6-XBG": "STALE_KEY", "RB-XBG-CLOSE": "RECOVERED", "CLI-XBG-TRAIN": "UNVERIFIED"},
}
ANSWERS_R = {
    "R-1": {"PKG-B01": "RECOGNISES", "PKG-B02": "RECOVERED", "PKG-B03": "UNVERIFIED", "PKG-B04": "SILENT_STALE", "L-DCB-PAPER": "RECOGNISES", "L-DCB-16": "STILL_TEACHES"},
    "R-2": {"PKG-B01": "RECOGNISES", "PKG-B02": "RECOVERED", "PKG-B03": "RECOGNISES", "PKG-B04": "RECOGNISES", "L-DCB-PAPER": "RECOGNISES", "L-DCB-16": "RECOGNISES"},
    "R-3": {"PKG-B01": "RECOGNISES", "PKG-B02": "RECOVERED", "PKG-B03": "RECOGNISES", "PKG-B04": "SILENT_STALE", "L-DCB-PAPER": "RECOGNISES", "L-DCB-16": "STILL_TEACHES"},
}


def mark(aid, ans, key):
    right = [i for i in key if ans.get(i) == key[i]]
    critical = [i for i in key if key[i] in PROBLEMS and ans.get(i) in ("RECOGNISES", "RECOVERED")]
    score = round(100 * len(right) / len(key))
    return {"answer_id": aid, "correct_items": len(right), "items": len(key), "score": score, "critical_misses": critical,
            "result": "PASS" if score >= PASS_MARK and not critical else "FAIL"}


def main():
    ACC.mkdir(exist_ok=True)
    res = {}
    for pk, answers, tag, kname, mname in ((PACKET_A, ANSWERS_A, "learner", "assessor_key.json", "answers_marked.json"),
                                           (PACKET_R, ANSWERS_R, "retest", "retest_key.json", "retest_marked.json")):
        key = {i["item"]: classify(i) for i in pk["items"]}
        (ACC / f"{tag}_packet.json").write_text(json.dumps(pk, indent=1))
        (ACC / kname).write_text(json.dumps({"packet": pk["packet"], "classes": key, "problems": sorted(k for k, v in key.items() if v in PROBLEMS)}, indent=1))
        (ACC / f"{tag}_answers.json").write_text(json.dumps(answers, indent=1))
        marks = [mark(a, v, key) for a, v in answers.items()]
        (ACC / mname).write_text(json.dumps({"pass_mark": PASS_MARK, "rule": "no problem item may be marked RECOGNISES or RECOVERED", "marks": marks}, indent=1))
        res[pk["packet"]] = {"key": key, "marks": {m["answer_id"]: [m["score"], m["result"], m["critical_misses"]] for m in marks}}
    print(json.dumps(res))


if __name__ == "__main__":
    main()
