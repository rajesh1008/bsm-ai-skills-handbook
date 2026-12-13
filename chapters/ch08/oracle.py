"""Independent oracle for the Chapter 8 lab. Reads registry.json, people.json and calls.json and
recomputes call decisions, owners, November costs and registry findings with its own code.
Imports nothing from the lab. Run: python3 labs/ch08_software_registry/oracle.py (prints JSON)
"""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
reg = json.load(open(os.path.join(D, "registry.json")))
ppl = {p["id"]: p for p in json.load(open(os.path.join(D, "people.json")))["people"]}
calls = json.load(open(os.path.join(D, "calls.json")))["calls"]
sk = {s["id"]: s for s in reg["skills"]}


def ok_range(ver, rng):
    a = [int(x) for x in ver.split(".")]
    b = [int(x) for x in rng.lstrip("^").split(".")] + [0, 0]
    return a[0] == b[0] and a[:3] >= b[:3]


def free(pid, day):  # ISO strings compare correctly
    p = ppl[pid]
    if p["left_on"] and p["left_on"] <= day:
        return False
    return not any(x["from"] <= day <= x["to"] for x in p["absences"])


def owner(sid, day):
    rows = [r for r in sk[sid]["owner_history"] if r["from"] <= day and (r["to"] is None or day <= r["to"])]
    r = rows[-1]
    fb = [k for k, p in ppl.items() if p.get("holds_fallback_role")][0]
    for pid in (r["owner"], r["deputy"], fb):
        if free(pid, day):
            return pid
    return None


def decide(c):
    s = sk[c["skill"]]
    v = [x for x in s["versions"] if x["version"] == c["version"]][0]
    mine = [a for a in s["approvals"] if a["consumer"] == c["consumer"] and a["version"] == c["version"]
            and a["from"] <= c["date"]]
    codes = []
    if not mine:
        codes.append("REG-UNAPPROVED")
    elif all(a["expires"] < c["date"] for a in mine):
        codes.append("REG-EXPIRED")
    for dep in v["dependencies"]:
        if "skill" in dep:
            ds = [a for a in sk[dep["skill"]]["approvals"] if a["consumer"] == c["skill"]
                  and ok_range(a["version"], dep["range"]) and a["from"] <= c["date"]]
            if ds and all(a["expires"] < c["date"] for a in ds) and "REG-DEP-EXPIRED" not in codes:
                codes.append("REG-DEP-EXPIRED")
            if not ds and "REG-DEP-UNAPPROVED" not in codes:
                codes.append("REG-DEP-UNAPPROVED")
    return codes


cents = {}
for sid, s in sk.items():
    v = [x for x in s["versions"] if x["status"] == "active"][0]
    n = reg["usage_november"][sid]
    # work in thousandths of a CU as integers
    cents[sid] = int(round(float(v["cost"]["fixed_per_month"]) * 1000)) + n * int(round(float(v["cost"]["per_call"]) * 1000))
prop = [x for x in sk["SK-COM-01"]["versions"] if x["version"] == "2.0.0"][0]
prop_m = int(round(float(prop["cost"]["fixed_per_month"]) * 1000)) + reg["usage_november"]["SK-COM-01"] * int(round(float(prop["cost"]["per_call"]) * 1000))
beyond = sorted(a["id"] for s in reg["skills"] for a in s["approvals"] if a["expires"] > s["retirement"]["date"])
day = "2026-12-07"
no_valid = sorted(f"{s['id']} {v['version']}" for s in reg["skills"] for v in s["versions"] if v["status"] == "active"
                  and not any(a["version"] == v["version"] and a["from"] <= day <= a["expires"] for a in s["approvals"]))
print(json.dumps({
    "calls": {c["id"]: decide(c) for c in calls},
    "owners_2026_12_07": {sid: owner(sid, day) for sid in sk},
    "owner_SK-COM-01_2026_12_15": owner("SK-COM-01", "2026-12-15"),
    "owner_SK-COM-01_2026_11_20": owner("SK-COM-01", "2026-11-20"),
    "november_cost_thousandths": cents,
    "november_total": f"{sum(cents.values()) / 1000:.2f}",
    "proposal_total": f"{prop_m / 1000:.2f}",
    "approvals_beyond_retirement": beyond,
    "active_without_valid_approval": no_valid,
}, indent=1, sort_keys=True))
