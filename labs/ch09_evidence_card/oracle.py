"""Independent oracle for the Chapter 9 lab. Reads records/*.json and recomputes governed metric values, the expected
results of the balance queries (correct and naive semantics), the label diagnosis and the acceptance dispositions with
its own code and exact Fractions. Imports nothing from the lab. Run: python3 labs/ch09_evidence_card/oracle.py
"""
import json
import os
from fractions import Fraction

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "records")
X = {e["extract_id"]: e for e in json.load(open(os.path.join(D, "extracts.json")))["extracts"]}
LN = json.load(open(os.path.join(D, "balance_lines.json")))["lines"]
MONTH_END = {"2026-08": "2026-08-31", "2026-09": "2026-09-30", "2026-10": "2026-10-31", "2026-11": "2026-11-30"}
PRIOR = {"2026-09-30": "2026-08-31", "2026-10-31": "2026-09-30", "2026-11-30": "2026-10-31"}
REVIEW = "2026-12-07T09:00"


def total(xid, products, posted_only=False):
    sign = -1 if X[xid]["sign_convention"] == "liability_negative" else 1
    s = 0
    for ln in LN:
        if ln["extract_id"] == xid and ln["product"] in products and (not posted_only or ln["row_status"] == "posted"):
            s += sign * ln["amount_cu_k"]
    return s


def pick(perimeter, day, known_at, final_only=True, exact=True):
    best = None
    for xid, e in X.items():
        if e["perimeter"] != perimeter or e["extracted_at"] > known_at:
            continue
        if exact and e["as_of_date"] != day:
            continue
        if not exact and e["as_of_date"] > day:
            continue
        if final_only and e["status"] != "FINAL":
            continue
        if best is None or e["extracted_at"] > X[best]["extracted_at"]:
            best = xid
    return best


def r2(fr):  # round half even to 2 dp, returned as string
    q = fr * 100
    n = q.numerator // q.denominator
    rem = q - n
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and n % 2 == 1):
        n += 1
    return f"{n // 100}.{n % 100:02d}"


SPEC = {  # metric -> (perimeter, products, posted_only)
    "MC-FTD-BAL": ("DOM-RETAIL", ["FTD"], False), "MC-CUST-DEP": ("DOM-RETAIL", ["FTD", "IAS"], False),
    "MC-LOAN-BAL": ("DOM-RETAIL", ["LOAN"], False), "MC-FTD-BAL-G": ("XBG-NORTH", ["TD"], False),
    "MC-MSAV-BAL": ("DCB-MEMBERS", ["MSAV"], True),
}
MOV = {"MC-FTD-MOV": "MC-FTD-BAL", "MC-FTD-MOV-G": "MC-FTD-BAL-G", "MC-MSAV-MOV": "MC-MSAV-BAL"}


def bal(metric, day, known_at=REVIEW):
    per, prods, po = SPEC[metric]
    xid = pick(per, day, known_at)
    return None if xid is None else total(xid, prods, po)


def mov(metric, day):
    b = MOV[metric]
    c, o = bal(b, day), bal(b, PRIOR[day])
    return None if c is None or o is None else c - o


out = {}
n = "2026-11-30"
out["governed"] = {"MC-FTD-BAL": bal("MC-FTD-BAL", n), "MC-FTD-MOV": mov("MC-FTD-MOV", n),
                   "MC-CUST-DEP": bal("MC-CUST-DEP", n), "MC-LOAN-BAL": bal("MC-LOAN-BAL", n),
                   "MC-MSAV-BAL": bal("MC-MSAV-BAL", n), "MC-MSAV-MOV": mov("MC-MSAV-MOV", n),
                   "MC-FTD-MOV@2026-10-31": mov("MC-FTD-MOV", "2026-10-31"),
                   "MC-MSAV-MOV@2026-10-31": mov("MC-MSAV-MOV", "2026-10-31"),
                   "MC-FTD-MOV-G@2026-10-31": mov("MC-FTD-MOV-G", "2026-10-31")}
out["ldr"] = r2(100 * Fraction(out["governed"]["MC-LOAN-BAL"], out["governed"]["MC-CUST-DEP"]))
out["ldr_ftd_only_denominator"] = r2(100 * Fraction(out["governed"]["MC-LOAN-BAL"], out["governed"]["MC-FTD-BAL"]))
out["growth"] = r2(100 * Fraction(out["governed"]["MC-FTD-MOV"], bal("MC-FTD-BAL", "2026-10-31")))
out["cust_dep_movement"] = out["governed"]["MC-CUST-DEP"] - bal("MC-CUST-DEP", "2026-10-31")
fx = pick("XBG-NORTH", "2026-10-30", REVIEW)
out["xbg_local_clock_movement"] = total(fx, ["TD"]) - bal("MC-FTD-BAL-G", "2026-09-30")
out["xbg_two_month_movement"] = bal("MC-FTD-BAL-G", "2026-10-31") - bal("MC-FTD-BAL-G", "2026-08-31")
out["dcb_with_pending"] = total("EX-DCB-1130-F", ["MSAV"]) - total("EX-DCB-1031-F", ["MSAV"])
out["dom_provisional_movement"] = total("EX-DOM-1130-P", ["FTD"]) - bal("MC-FTD-BAL", "2026-10-31")

# expected results for the query cases
CASES = {"Q1": ("MC-FTD-BAL", n, "2026-12-03T00:00"), "Q2": ("MC-FTD-BAL", n, "2026-12-01T12:00"),
         "Q3": ("MC-FTD-BAL", n, "2026-11-15T00:00"), "Q4": ("MC-FTD-BAL", "2026-10-31", "2026-12-03T00:00"),
         "Q5": ("MC-FTD-BAL-G", "2026-10-31", "2026-11-03T00:00"), "Q6": ("MC-MSAV-BAL", n, "2026-12-02T00:00")}
out["queries"] = {}
for q, (m, day, k) in CASES.items():
    per, prods, po = SPEC[m]
    good = pick(per, day, k)
    bad = pick(per, day, k, final_only=False, exact=False)
    out["queries"][q] = {"correct": None if good is None else [good, total(good, prods, po)],
                         "naive": None if bad is None else [bad, total(bad, prods, po)]}

# acceptance: (metric, period, closing, opening, claimed value)
ACC = {"C1": ("MC-FTD-MOV", n, "EX-DOM-1031-F", "EX-DOM-0930-F", 1850),
       "C2": ("MC-MSAV-MOV", n, "EX-DCB-1031-F", "EX-DCB-0930-F", 300),
       "C3": ("MC-FTD-MOV", n, "EX-DOM-1130-F", "EX-DOM-1031-F", 2000),
       "C4": ("MC-FTD-MOV", n, "EX-DOM-1130-P", "EX-DOM-1031-F", 1460),
       "R1": ("MC-FTD-MOV-G", "2026-10-31", "EX-XBG-1031-G", "EX-XBG-0831-L", 3040)}
out["acceptance"] = {}
for cid, (m, day, c, o, v) in ACC.items():
    wrong_period = X[c]["as_of_date"] != day or X[o]["as_of_date"] != PRIOR[day]
    not_final = X[c]["status"] != "FINAL" or X[o]["status"] != "FINAL"
    gov = mov(m, day)
    if not (wrong_period or not_final):
        d = "ACCEPT"
    elif gov == v:
        d = "RESOURCE"
    else:
        d = "REJECT"
    out["acceptance"][cid] = {"disposition": d, "governed": gov, "wrong_period": wrong_period, "not_final": not_final}
print(json.dumps(out, indent=1))
