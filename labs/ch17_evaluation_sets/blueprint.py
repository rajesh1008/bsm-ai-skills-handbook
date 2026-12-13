#!/usr/bin/env python3
"""Chapter 17 lab: design of evaluation sets (assessment blueprint AB-MOV-01).

Computes, from fixtures/ only:
  * the bridge arithmetic of every item that carries amounts (residual non-zero exactly where a driver is missing);
  * leakage of every item against the exposure register under rules L1-L4, with the transfer set held to zero leaks;
  * perturbation coverage of the draft (v0) and clean (v1) transfer sets;
  * each candidate's responses, component scores, total, transfer percentage and workflow evidence;
  * grades in a two-by-two design: draft or clean transfer set, naive or generalisation grade rule;
  * the ten retrieval quizzes ("ten perfect quizzes");
  * the acceptance key for CH17-A and the blind retest CH17-R.
Writes lab_report.json. Run: python3 labs/ch17_evaluation_sets/blueprint.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
QUIZ_COMPONENT = {"F1": "IMPLEMENTATION", "F2": "RECALL", "F3": "RECALL", "F4": "RECALL"}


def load():
    return {n: json.loads((FX / f"{n}.json").read_text()) for n in ("families", "exposure", "items", "blueprint", "candidates", "packets")}


def whole_cu(amounts, unit):
    k = 1000 if unit == "CU thousands" else 1
    return sorted(a * k for a in amounts)


def words(t):
    return set(re.findall(r"[a-z0-9]+", t.lower()))


def jaccard(a, b):
    A, B = words(a), words(b)
    return len(A & B) / len(A | B) if A | B else 0.0


def leaks(it, D):
    ex = D["exposure"]["artefacts"]
    thr = D["blueprint"]["jaccard_threshold"]
    exposed_fams = {a["family"] for a in ex}
    rules, matches = [], []
    if it["case_ref"] and any(a["id"] == it["case_ref"] for a in ex):
        rules.append("L1")
        matches.append(it["case_ref"])
    if it["amounts"]:
        mine = whole_cu(it["amounts"], it["unit"])
        hit = [a["id"] for a in ex if a["amounts"] and whole_cu(a["amounts"], a["unit"]) == mine]
        if hit:
            rules.append("L2")
            matches += hit
    if it["family"] in exposed_fams:
        rules.append("L3")
    best = max(ex, key=lambda a: jaccard(it["text"], a["text"]))
    j = jaccard(it["text"], best["text"])
    if j >= thr:
        rules.append("L4")
        matches.append(best["id"])
    return {"rules": rules, "matches": sorted(set(matches)), "max_jaccard": round(j, 3), "nearest": best["id"]}


def arithmetic(it):
    if len(it["amounts"]) < 3:
        return None
    mv = it["amounts"][1] - it["amounts"][0]
    s = sum(it["amounts"][2:])
    return {"movement": mv, "explained": s, "residual": mv - s}


def seen(it, lk):
    return "L1" in lk["rules"] or "L2" in lk["rules"]


def correct(c, it, lk, reserved):
    if c["memorises"] and seen(it, lk):
        return True
    if it["component"] not in c["abilities"]:
        return False
    if it["family"] in reserved and c["reach"] != "all":
        return False
    return set(it["hidden"]) <= set(c["handles"])


def score(c, D, transfer, L, reserved):
    bp = D["blueprint"]
    items = {i["id"]: i for i in D["items"]["items"]}
    comp = dict(bp["fixed"], TRANSFER=transfer)
    out, total = {}, 0.0
    for k, ids in comp.items():
        got = [x for x in ids if correct(c, items[x], L[x], reserved)]
        pct = 100.0 * len(got) / len(ids)
        out[k] = {"correct": len(got), "of": len(ids), "pct": round(pct, 1)}
        total += bp["weights"][k] * len(got) / len(ids)
    return {"components": out, "total": round(total, 1), "transfer_pct": out["TRANSFER"]["pct"], "workflow": len(c["workflow"])}


def grade(s, rule):
    for r in rule:
        if s["total"] >= r["total"] and s["transfer_pct"] >= r.get("transfer_pct", 0) and s["workflow"] >= r.get("workflow", 0):
            return r["grade"]
    return "NOT_YET"


def coverage(ids, items):
    return sorted({p for x in ids for p in items[x]["hidden"]})


def review(proposed, D, L):
    items = {i["id"]: i for i in D["items"]["items"]}
    reserved = {f["id"] for f in D["families"]["families"] if f["reserved"]}
    excl = {x: L[x]["rules"] for x in proposed if L[x]["rules"]}
    kept = [x for x in proposed if x not in excl]
    req = D["blueprint"]["required_perturbations"]
    pool = [i["id"] for i in D["items"]["items"] if i["component"] == "TRANSFER" and i["family"] in reserved and not L[i["id"]]["rules"] and i["id"] not in proposed]
    chosen, cov = [], set(coverage(kept, items))
    for x in pool:
        if not set(items[x]["hidden"]) <= cov:
            chosen.append(x)
            cov |= set(items[x]["hidden"])
    return {"excluded": excl, "kept": kept, "kept_coverage": coverage(kept, items), "replacement_pool": pool,
            "replacements": chosen, "final": kept + chosen, "final_coverage": coverage(kept + chosen, items),
            "complete": set(req) <= set(coverage(kept + chosen, items))}


def run_all():
    D = load()
    items = {i["id"]: i for i in D["items"]["items"]}
    reserved = {f["id"] for f in D["families"]["families"] if f["reserved"]}
    L = {x: leaks(it, D) for x, it in items.items()}
    bp = D["blueprint"]
    sets = {"v0": bp["transfer_v0"], "v1": bp["transfer_v1"]}
    cands = {}
    for c in D["candidates"]["candidates"]:
        row = {"profile": c["profile"]}
        for v, ts in sets.items():
            s = score(c, D, ts, L, reserved)
            row[v] = dict(s, grade_naive=grade(s, bp["grade_rules"]["naive"]), grade_generalisation=grade(s, bp["grade_rules"]["generalisation"]))
        q = []
        for a in D["exposure"]["artefacts"]:
            if a["id"].startswith("Q"):
                comp = QUIZ_COMPONENT[a["family"]]
                q.append(c["memorises"] or comp in c["abilities"])
        row["quiz_correct"] = sum(q)
        row["quiz_of"] = len(q)
        cands[c["id"]] = row
    grid = {f"{v}|{r}": {k: cands[k][v][f"grade_{r}"] for k in cands} for v in sets for r in ("naive", "generalisation")}
    minutes = {v: sum(items[x]["minutes"] for ids in list(bp["fixed"].values()) + [ts] for x in ids) for v, ts in sets.items()}
    return {"leaks": L, "arithmetic": {x: arithmetic(it) for x, it in items.items() if arithmetic(it)},
            "transfer_leaks": {v: {x: L[x]["rules"] for x in ts if L[x]["rules"]} for v, ts in sets.items()},
            "coverage": {v: coverage(ts, items) for v, ts in sets.items()}, "candidates": cands, "grid": grid, "minutes": minutes,
            "acceptance": review(D["packets"]["acceptance"]["proposed_transfer"], D, L),
            "retest": review(D["packets"]["retest"]["proposed_transfer"], D, L)}


def main():
    out = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"transfer_leaks": out["transfer_leaks"], "coverage": out["coverage"], "grid": out["grid"], "minutes": out["minutes"]}))
    print(json.dumps({k: (v["v0"]["total"], v["v0"]["transfer_pct"], v["v1"]["total"], v["v1"]["transfer_pct"], v["workflow"] if "workflow" in v else v["v1"]["workflow"], v["quiz_correct"]) for k, v in out["candidates"].items()}))
    print(json.dumps({"acceptance": out["acceptance"], "retest": out["retest"]}))


if __name__ == "__main__":
    main()
