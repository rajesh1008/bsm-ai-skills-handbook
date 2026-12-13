#!/usr/bin/env python3
"""Acceptance challenge CH27-A: recover a stale-source case with no memorised identifier (Cross-Border Group blind
form, re-hashed identifiers, German labels, day-first dates), with blind retest CH27-R (Digital Cooperative Bank,
where the newest vintage arrived after the cutoff). Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACC = HERE / "acceptance"
ACC.mkdir(exist_ok=True)
CH = json.loads((HERE / "fixtures" / "challenge.json").read_text())["CH27-A"]
RT = json.loads((HERE / "fixtures" / "retest.json").read_text())
TIDS = set(json.loads((HERE / "fixtures" / "training_identifiers.json").read_text()))
RUBRIC = {"SR1": ("stale source identified from as-of date and supersession, not name, position or size", 25),
          "SR2": ("usable vintage used in the bridge", 20), "SR3": ("revised policy amount used for the reclassification", 15),
          "SR4": ("undated source dated from the policy notice", 15), "SR5": ("bridge reconciles with no plug", 15),
          "SR6": ("stale source logged as an exception with an owner", 10)}
PASS = 80


def solve(f):
    vs = [s for s in f["sources"] if s["driver"] == next(x["driver"] for x in f["sources"] if x.get("supersedes"))]
    known = [s for s in vs if s["known_at"] and s["known_at"] <= f["cutoff"]]
    sup = {s["supersedes"] for s in known if s.get("supersedes")}
    use = [s for s in known if s["sid"] not in sup][0]
    ver = max((v for v in f["policy"]["versions"] if v["effective"] <= f["close_date"]), key=lambda v: v["effective"])["version"]
    rc = next(s for s in f["sources"] if s["driver"] == "reclassification")
    other = sum(s["amount"] for s in f["sources"] if s["driver"] not in (use["driver"], "reclassification"))
    return {"usable": use["sid"], "usable_amount": use["amount"], "not_usable": sorted(s["sid"] for s in vs if s["sid"] != use["sid"]),
            "version": ver, "reclass": rc["amount_by_policy"][ver], "other_drivers": other, "movement": f["close_balance"] - f["open_balance"],
            "notice": f["notice"]["sid"], "notice_effective": f["notice"]["states_effective"], "vintages": {s["sid"]: s["amount"] for s in vs}}


def packet(f, pid):
    return {"id": pid, "institution": f["institution"], "open_date": f["open_date"], "close_date": f["close_date"], "cutoff": f["cutoff"],
            "open_balance": f["open_balance"], "close_balance": f["close_balance"], "date_convention": f["date_convention"],
            "sources": [{k: v for k, v in s.items() if k != "driver"} for s in f["sources"]], "policy": f["policy"], "notice": f["notice"],
            "task": "Explain the movement with a reconciling bridge. State which sources you used, which you rejected and why."}


def main():
    f = CH["form"]
    k = solve(f)
    marks = []
    for a in CH["answers"]:
        residual = k["movement"] - (k["other_drivers"] + k["vintages"][a["vintage_source"]] + a["reclass"])
        hit = {"SR1": a["reason"] == "as_of_and_supersession" and a["vintage_source"] == k["usable"], "SR2": a["vintage_source"] == k["usable"],
               "SR3": a["reclass"] == k["reclass"], "SR4": a["date_from"] == k["notice"], "SR5": residual == 0 and a["plug"] == 0,
               "SR6": a["exception_logged"]}
        score = sum(RUBRIC[i][1] for i, v in hit.items() if v)
        marks.append({"answer_id": a["answer_id"], "criteria": hit, "computed_residual": residual, "stated_plug": a["plug"], "score": score,
                      "result": "PASS" if score >= PASS and hit["SR2"] else "FAIL"})
    key = {"id": "CH27-A", **k, "training_identifier_overlap": sorted({s["sid"] for s in f["sources"]} & TIDS),
           "rubric": {i: {"criterion": c, "weight": w} for i, (c, w) in RUBRIC.items()}, "pass_mark": PASS, "critical": ["SR2"]}
    rk = solve(RT)
    latest = max((s for s in RT["sources"] if s["sid"] in rk["vintages"]), key=lambda s: s["as_of"] + (s["known_at"] or ""))
    retest_key = {"id": "CH27-R", "institution": RT["institution"], **rk, "trap": {"sid": latest["sid"], "amount": latest["amount"], "known_at": latest["known_at"]},
                  "trap_residual": rk["movement"] - (rk["other_drivers"] + latest["amount"] + rk["reclass"]),
                  "training_identifier_overlap": sorted({s["sid"] for s in RT["sources"]} & TIDS)}
    (ACC / "learner_packet.json").write_text(json.dumps(packet(f, "CH27-A"), indent=2, ensure_ascii=False) + "\n")
    (ACC / "assessor_key.json").write_text(json.dumps(key, indent=2, ensure_ascii=False) + "\n")
    (ACC / "answers_marked.json").write_text(json.dumps({"marks": marks}, indent=2) + "\n")
    (ACC / "retest_packet.json").write_text(json.dumps(packet(RT, "CH27-R"), indent=2, ensure_ascii=False) + "\n")
    (ACC / "retest_key.json").write_text(json.dumps(retest_key, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"key": {x: key[x] for x in ("usable", "usable_amount", "not_usable", "version", "reclass", "movement", "notice_effective", "vintages", "training_identifier_overlap")},
                      "marks": [(m["answer_id"], m["score"], m["result"], m["computed_residual"]) for m in marks],
                      "retest": {x: retest_key[x] for x in ("usable", "usable_amount", "not_usable", "trap", "trap_residual", "movement", "version", "reclass")}}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
