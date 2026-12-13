#!/usr/bin/env python3
"""Chapter 18 lab: rubric reliability for marked sample MS-MOV-01. Author: Rajesh Ranjan Mahapatra.

Derives the evidence level each response deserves from the source register (the audit key), builds agreement
matrices, raw and chance-adjusted agreement (Cohen's kappa, linear and quadratic weighted kappa), the binary
adequacy collapse with prevalence and bias indices and PABAK, the critical-error flag agreement (with the undefined
case), the disagreement register and its adjudications, accuracy against the audit key, the v1.1 calibration round
and the prevalence experiment. Writes lab_report.json."""
import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
INSTS = ["DOM", "XBG", "DCB"]


def load():
    return {n: json.loads((FX / f"{n}.json").read_text()) for n in
            ("rubric", "sources", "responses", "marks", "calibration", "prevalence", "custody", "packets")}


def register(D):
    return {s["id"]: s for s in D["sources"]["sources"]}


def audit_level(item, reg, report_date):
    """Level the evidence supports, from the register, never from either reviewer."""
    if not item["claim"]:
        return 0
    src = item.get("source_cited")
    if src is None or src not in reg:
        return 1
    s = reg[src]
    if s["vintage"] == report_date and s["reconciles"]:
        return 3
    return 2


def matrix(a, b, k=4):
    m = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        m[x][y] += 1
    return m


def kappa(m, weights=None):
    k = len(m)
    n = sum(map(sum, m))
    rows = [sum(r) for r in m]
    cols = [sum(m[i][j] for i in range(k)) for j in range(k)]
    if weights is None:
        w = [[1 if i == j else 0 for j in range(k)] for i in range(k)]
    elif weights == "linear":
        w = [[1 - F(abs(i - j), k - 1) for j in range(k)] for i in range(k)]
    else:
        w = [[1 - F((i - j) ** 2, (k - 1) ** 2) for j in range(k)] for i in range(k)]
    po = sum(w[i][j] * F(m[i][j], n) for i in range(k) for j in range(k))
    pe = sum(w[i][j] * F(rows[i], n) * F(cols[j], n) for i in range(k) for j in range(k))
    kap = None if pe == 1 else (po - pe) / (1 - pe)
    return po, pe, kap


def r3(x):
    return None if x is None else round(float(x), 3)


def stats_block(a, b, k=4):
    m = matrix(a, b, k)
    po, pe, kap = kappa(m)
    out = {"n": len(a), "matrix": m, "agreements": sum(m[i][i] for i in range(k)), "po": r3(po), "pe": r3(pe),
           "kappa": r3(kap), "po_exact": str(po), "pe_exact": str(pe), "kappa_exact": None if kap is None else str(kap)}
    if k > 2:
        lpo, lpe, lk = kappa(m, "linear")
        qpo, qpe, qk = kappa(m, "quadratic")
        out["kappa_linear"] = r3(lk)
        out["kappa_quadratic"] = r3(qk)
        out["weighted_exact"] = {"linear": [str(lpo), str(lpe), None if lk is None else str(lk)],
                                 "quadratic": [str(qpo), str(qpe), None if qk is None else str(qk)]}
    return out


def binary_block(a, b):
    """2x2 on fail/pass, row = reviewer A, index 0 = fail."""
    m = matrix(a, b, 2)
    n = sum(map(sum, m))
    po, pe, kap = kappa(m)
    prev = F(m[0][0] - m[1][1], n)
    bias = F(m[0][1] - m[1][0], n)
    return {"n": n, "matrix": m, "po": r3(po), "pe": r3(pe), "kappa": r3(kap), "kappa_exact": None if kap is None else str(kap),
            "prevalence_index": r3(prev), "bias_index": r3(bias), "pabak": r3(2 * po - 1),
            "undefined": kap is None}


def disagreements(D, gold):
    out = []
    thr = D["rubric"]["versions"]["1.0"]["adequate_from"]
    for mk in D["marks"]["marks"]:
        a, b = mk["REV-A"], mk["REV-B"]
        crit = mk["critical_A"] != mk["critical_B"]
        if a == b and not crit:
            continue
        reasons = []
        if abs(a - b) >= 2:
            reasons.append("gap of two or more levels")
        if (a >= thr) != (b >= thr):
            reasons.append("straddles the adequacy threshold")
        if crit:
            reasons.append("critical-error flags differ")
        out.append({"response": mk["response"], "REV-A": a, "REV-B": b, "critical_A": mk["critical_A"], "critical_B": mk["critical_B"],
                    "meaningful": bool(reasons), "reasons": reasons, "audit_level": gold[mk["response"]]})
    return out


def adjudicate(D, dis, reg, resp):
    """Adjudicator REV-C checks the register; the final level is what the evidence supports. Original marks are kept."""
    rd = D["sources"]["report_date"]
    log = []
    for k, d in enumerate([x for x in dis if x["meaningful"]]):
        item = resp[d["response"]]
        src = item.get("source_cited")
        s = reg.get(src) if src else None
        final = audit_level(item, reg, rd)
        def verdict(m):
            return "supported" if m == final else ("too high" if m > final else "too low")
        log.append({"id": f"ADJ-{k+1:02d}", "response": d["response"], "original": {"REV-A": d["REV-A"], "REV-B": d["REV-B"]},
                    "adjudicator": "REV-C", "disputed_evidence": src or "unregistered 'month-end treasury pack'",
                    "check": {"in_register": s is not None, "vintage": s["vintage"] if s else None,
                              "fresh": bool(s and s["vintage"] == rd), "reconciles": bool(s and s["reconciles"])},
                    "clause": D["rubric"]["versions"]["1.0"]["levels"][final]["clause"].split(":")[0],
                    "final": final, "verdict": {"REV-A": verdict(d["REV-A"]), "REV-B": verdict(d["REV-B"])},
                    "critical_final": item["critical_gold"], "reasons": d["reasons"]})
    return log


def run_all():
    D = load()
    reg = register(D)
    rd = D["sources"]["report_date"]
    resp = {r["id"]: r for r in D["responses"]["responses"]}
    gold = {k: audit_level(v, reg, rd) for k, v in resp.items()}
    mk = {m["response"]: m for m in D["marks"]["marks"]}
    ids = list(resp)
    A = [mk[i]["REV-A"] for i in ids]
    B = [mk[i]["REV-B"] for i in ids]
    rep = {"audit_levels": gold, "overall": stats_block(A, B), "by_institution": {}, "binary": {}, "critical": {}}
    thr = D["rubric"]["versions"]["1.0"]["adequate_from"]
    for inst in INSTS:
        sub = [i for i in ids if resp[i]["institution"] == inst]
        a = [mk[i]["REV-A"] for i in sub]
        b = [mk[i]["REV-B"] for i in sub]
        rep["by_institution"][inst] = stats_block(a, b)
        rep["binary"][inst] = binary_block([int(x >= thr) for x in a], [int(x >= thr) for x in b])
        rep["critical"][inst] = binary_block([0 if mk[i]["critical_A"] else 1 for i in sub], [0 if mk[i]["critical_B"] else 1 for i in sub])
    rep["binary"]["ALL"] = binary_block([int(x >= thr) for x in A], [int(x >= thr) for x in B])
    rep["critical"]["ALL"] = binary_block([0 if mk[i]["critical_A"] else 1 for i in ids], [0 if mk[i]["critical_B"] else 1 for i in ids])
    rep["marginals"] = {"REV-A": [A.count(v) for v in range(4)], "REV-B": [B.count(v) for v in range(4)],
                        "audit": [list(gold.values()).count(v) for v in range(4)]}
    dis = disagreements(D, gold)
    rep["disagreements"] = dis
    adj = adjudicate(D, dis, reg, resp)
    rep["adjudications"] = adj
    final = {i: mk[i]["REV-A"] if mk[i]["REV-A"] == mk[i]["REV-B"] else None for i in ids}
    for a in adj:
        final[a["response"]] = a["final"]
    for d in dis:
        if not d["meaningful"]:
            final[d["response"]] = min(d["REV-A"], d["REV-B"])  # adjacent, both adequate: record the lower, no adjudication
    rep["final_levels"] = final
    rep["accuracy"] = {
        "REV-A": sum(mk[i]["REV-A"] == gold[i] for i in ids), "REV-B": sum(mk[i]["REV-B"] == gold[i] for i in ids),
        "final": sum(final[i] == gold[i] for i in ids), "n": len(ids),
        "agreed_but_wrong": [i for i in ids if mk[i]["REV-A"] == mk[i]["REV-B"] and mk[i]["REV-A"] != gold[i]],
        "final_wrong": [i for i in ids if final[i] != gold[i]],
        "vs_audit": stats_block([final[i] for i in ids], [gold[i] for i in ids]),
        "by_institution": {inst: {who: sum((mk[i][who] if who != "final" else final[i]) == gold[i] for i in ids if resp[i]["institution"] == inst)
                                  for who in ("REV-A", "REV-B", "final")} for inst in INSTS},
    }
    cal = D["calibration"]["items"]
    ca = [c["REV-A"] for c in cal]
    cb = [c["REV-B"] for c in cal]
    cg = [audit_level(c, reg, rd) for c in cal]
    rep["calibration"] = {"overall": stats_block(ca, cb), "audit_levels": dict(zip([c["id"] for c in cal], cg)),
                          "accuracy": {"REV-A": sum(x == g for x, g in zip(ca, cg)), "REV-B": sum(x == g for x, g in zip(cb, cg))},
                          "disagreements": [c["id"] for c in cal if c["REV-A"] != c["REV-B"]],
                          "by_institution": {inst: stats_block([c["REV-A"] for c in cal if c["institution"] == inst],
                                                               [c["REV-B"] for c in cal if c["institution"] == inst]) for inst in INSTS}}
    prev = {}
    for t in D["prevalence"]["tables"]:
        m = [[t["both_fail"], t["a_only"]], [t["b_only"], t["both_pass"]]]
        po, pe, kap = kappa(m)
        n = sum(map(sum, m))
        prev[t["id"]] = {"matrix": m, "po": r3(po), "pe": r3(pe), "kappa": r3(kap), "kappa_exact": None if kap is None else str(kap),
                         "fail_prevalence_A": r3(F(m[0][0] + m[0][1], n)), "pabak": r3(2 * po - 1)}
    rep["prevalence"] = prev
    sens = {}
    for d in dis:
        if d["REV-A"] == d["REV-B"]:
            continue
        for who in ("REV-A", "REV-B"):
            other = "REV-B" if who == "REV-A" else "REV-A"
            A2 = [mk[i]["REV-A"] for i in ids]
            B2 = [mk[i]["REV-B"] for i in ids]
            j = ids.index(d["response"])
            if who == "REV-A":
                B2[j] = A2[j]
            else:
                A2[j] = B2[j]
            sens[d["response"] + "|" + who] = r3(kappa(matrix(A2, B2))[2])
    rep["sensitivity"] = sens
    rep["packets"] = {k: {"audit_level": audit_level({"claim": v.get("claim", True), "source_cited": v.get("source_cited", resp.get(v["case"], {}).get("source_cited"))}, reg, rd)} for k, v in D["packets"].items()}
    return rep


if __name__ == "__main__":
    rep = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=2) + "\n")
    o = rep["overall"]
    print("overall po", o["po"], "pe", o["pe"], "kappa", o["kappa"], "lin", o["kappa_linear"], "quad", o["kappa_quadratic"])
    for i in INSTS:
        b = rep["by_institution"][i]
        print(i, b["agreements"], "/8 po", b["po"], "pe", b["pe"], "kappa", b["kappa"], "lin", b["kappa_linear"], "quad", b["kappa_quadratic"],
              "| binary", rep["binary"][i]["po"], rep["binary"][i]["kappa"], "PI", rep["binary"][i]["prevalence_index"], "BI", rep["binary"][i]["bias_index"], "pabak", rep["binary"][i]["pabak"],
              "| critical kappa", rep["critical"][i]["kappa"], rep["critical"][i]["po"])
    print("binary ALL", rep["binary"]["ALL"], "\ncritical ALL", rep["critical"]["ALL"])
    print("marginals", rep["marginals"])
    for d in rep["disagreements"]:
        print("DIS", d)
    for a in rep["adjudications"]:
        print("ADJ", a)
    print("accuracy", {k: v for k, v in rep["accuracy"].items() if k != "vs_audit"}, "final vs audit kappa", rep["accuracy"]["vs_audit"]["kappa"])
    c = rep["calibration"]
    print("calibration", c["overall"]["agreements"], c["overall"]["po"], c["overall"]["pe"], c["overall"]["kappa"], c["overall"]["kappa_linear"], c["overall"]["kappa_quadratic"], c["accuracy"], c["disagreements"],
          {i: (c["by_institution"][i]["kappa"]) for i in INSTS})
    for k, v in rep["prevalence"].items():
        print("PREV", k, v)
    print("packets", rep["packets"])
