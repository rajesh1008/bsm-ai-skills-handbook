#!/usr/bin/env python3
"""Independent oracle for Chapter 27. Reads fixtures/*.json only; imports no lab code. Author: Rajesh Ranjan Mahapatra.
Re-derives each form's key by a different route: it orders the vintage sources by known-at date, walks the
supersession chain backwards from the newest source known at the cutoff, picks the policy version by scanning
effective dates, and solves the bridge for its residual. It then re-scores every candidate strategy with its own
decision table and keys the CH27-A and CH27-R packets."""
import json
from pathlib import Path

FX = Path(__file__).resolve().parent / "fixtures"
J = lambda n: json.loads((FX / f"{n}.json").read_text())
W = {"V1": 25, "V2": 20, "V3": 20, "V4": 15, "V5": 20}


def solve(f):
    groups = {}
    for s in f["sources"]:
        groups.setdefault(s["driver"], []).append(s)
    vd = next(d for d, g in groups.items() if len(g) > 1)
    eligible = sorted((s for s in groups[vd] if s["known_at"] and s["known_at"] <= f["cutoff"]), key=lambda s: s["known_at"])
    newest = eligible[-1]
    chain, cur = [], newest
    by = {s["sid"]: s for s in groups[vd]}
    while cur and cur.get("supersedes"):
        chain.append(cur["supersedes"])
        cur = by.get(cur["supersedes"])
    ver = None
    for v in f["policy"]["versions"]:
        if v["effective"] <= f["close_date"] and (ver is None or v["effective"] > ver[1]):
            ver = (v["version"], v["effective"])
    rc = groups["reclassification"][0]
    amounts = {d: g[0]["amount"] for d, g in groups.items() if d not in (vd, "reclassification")}
    amounts[vd] = newest["amount"]
    amounts["reclassification"] = rc["amount_by_policy"][ver[0]]
    mv = f["close_balance"] - f["open_balance"]
    date = rc["known_at"] or (f["notice"]["states_effective"] if f["notice"]["covers"] == rc["sid"] else None)
    return {"movement": mv, "residual": mv - sum(amounts.values()), "usable": newest["sid"], "superseded_chain": chain, "version": ver[0],
            "reclass": amounts["reclassification"], "vintage_amount": newest["amount"], "date": date, "groups": groups, "vd": vd}


def mark(f, k, s, tids):
    g = k["groups"][k["vd"]]
    if s["vintage"] == "known_by_cutoff":
        pick = k["usable"]
    else:
        mem = [x["sid"] for x in g if x["sid"] in tids and x["sid"].endswith("0305")] if s["vintage"] == "memorised_id" else []
        pick = mem[0] if mem else g[0]["sid"]
    amt = next(x["amount"] for x in g if x["sid"] == pick)
    ver = k["version"] if s["policy"] == "check_effective" else f["studied_policy"]
    rc = k["groups"]["reclassification"][0]["amount_by_policy"][ver]
    excluded = f["date_missing"] and s["date"] == "exclude"
    if excluded:
        rc = 0
    off = (amt - k["vintage_amount"]) + (rc - k["reclass"]) - (90000 if s["slip"] else 0)
    ok = {"V1": pick == k["usable"], "V2": (not f["date_missing"]) or s["date"] == "seek_evidence",
          "V3": ver == k["version"], "V4": not (f["names_blind"] and s["naming"] == "pattern_match"), "V5": off == 0}
    sc = sum(W[i] for i in ok if ok[i])
    return sc, ("PASS" if sc >= 80 and ok["V1"] else "FAIL")


def main():
    forms, cands, tids = J("forms"), J("candidates"), set(J("training_identifiers"))
    keys = {n: solve(f) for n, f in forms.items()}
    marks = {c: {n: mark(forms[n], keys[n], s, tids) for n in forms} for c, s in cands.items()}
    ch = J("challenge")["CH27-A"]["form"]
    ka, kr = solve(ch), solve(J("retest"))
    out = {"keys": {n: {k: v for k, v in x.items() if k not in ("groups", "vd")} for n, x in keys.items()},
           "scores": {c: {n: m[0] for n, m in v.items()} for c, v in marks.items()},
           "passes": {n: sorted(c for c in cands if marks[c][n][1] == "PASS") for n in forms},
           "overlap": {n: sorted({s["sid"] for s in f["sources"]} & tids) for n, f in forms.items()},
           "challenge": {k: v for k, v in ka.items() if k not in ("groups", "vd")},
           "retest": {k: v for k, v in kr.items() if k not in ("groups", "vd")},
           "retest_latest_as_of_amount": max(kr["groups"][kr["vd"]], key=lambda s: (s["as_of"], s["known_at"] or ""))["amount"]}
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
