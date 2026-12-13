"""Chapter 8 lab: a software registry for the three tools of the movement job (definition lookup,
reconciliation function, commentary generator). Validates the registry (R1-R8), builds the
capability, permission and failure-mode matrix, decides calls against approvals and dependencies,
locates the accountable owner at any date, prices the tools and compares three settings.
Synthetic data throughout. Run: python3 labs/ch08_software_registry/registry.py
(writes registry_report.json)
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
REG = json.loads((HERE / "registry.json").read_text(encoding="utf-8"))
PEOPLE = {p["id"]: p for p in json.loads((HERE / "people.json").read_text(encoding="utf-8"))["people"]}
CALLS = json.loads((HERE / "calls.json").read_text(encoding="utf-8"))["calls"]

SKILL_FIELDS = ("id", "name", "purpose", "owner_history", "versions", "approvals", "retirement")
VERSION_FIELDS = ("version", "status", "inputs", "outputs", "permissions", "dependencies", "side_effects",
                  "failure_codes", "cost")


def d(s):
    return date.fromisoformat(s) if isinstance(s, str) else s


def skills(reg=None):
    return {s["id"]: s for s in (reg or REG)["skills"]}


def vparse(v):
    return tuple(int(x) for x in v.split("."))


def satisfies(version, rng):
    """'^1.1' means same major version and at least 1.1.0."""
    assert rng.startswith("^")
    want = vparse(rng[1:] + ".0" * (2 - rng[1:].count(".")))
    have = vparse(version)
    return have[0] == want[0] and have >= want


def version_rec(skill, version, reg=None):
    for v in skills(reg)[skill]["versions"]:
        if v["version"] == version:
            return v
    return None


def availability(pid, on, people=None, known_at=None):
    """(available, reason). known_at limits what the registry knew: a leaving date after known_at is unseen."""
    p = (people or PEOPLE)[pid]
    on = d(on)
    k = d(known_at) if known_at else None
    if p.get("left_on") and d(p["left_on"]) <= on and (k is None or d(p["left_on"]) <= k):
        return False, f"left on {p['left_on']}"
    for a in p.get("absences", []):
        if d(a["from"]) <= on <= d(a["to"]) and (k is None or d(a["from"]) <= k):
            return False, f"absent {a['from']} to {a['to']}"
    return True, "available"


def fallback_holder(people=None):
    people = people or PEOPLE
    return next(pid for pid, p in people.items() if p.get("holds_fallback_role"))


def locate_owner(skill_id, on, reg=None, people=None, known_at=None):
    """Accountable owner of a skill on a date under RP-1 and RP-2."""
    people = people or PEOPLE
    s = skills(reg)[skill_id]
    on = d(on)
    rows = [r for r in s["owner_history"] if d(r["from"]) <= on and (r["to"] is None or on <= d(r["to"]))
            and (known_at is None or d(r["from"]) <= d(known_at))]
    if not rows:
        return {"skill": skill_id, "on": str(on), "named_owner": None, "acting_owner": None, "basis": "RP-1 breach"}
    row = rows[-1]
    chain = []
    for pid, basis in ((row["owner"], "named owner"), (row["deputy"], "RP-2 deputy"),
                       (fallback_holder(people), "RP-2 fallback role")):
        ok, why = availability(pid, on, people, known_at)
        chain.append({"person": pid, "name": people[pid]["name"], "basis": basis, "status": why})
        if ok:
            return {"skill": skill_id, "on": str(on), "named_owner": row["owner"],
                    "named_owner_name": people[row["owner"]]["name"], "acting_owner": pid,
                    "acting_owner_name": people[pid]["name"], "basis": basis, "chain": chain}
    return {"skill": skill_id, "on": str(on), "named_owner": row["owner"], "acting_owner": None,
            "basis": "no available owner", "chain": chain}


def check_call(consumer, skill_id, version, on, reg=None):
    on = d(on)
    S = skills(reg)
    if skill_id not in S or version_rec(skill_id, version, reg) is None:
        return {"allowed": False, "codes": ["REG-UNKNOWN"], "detail": []}
    s, v = S[skill_id], version_rec(skill_id, version, reg)
    codes, detail = [], []
    if v["status"] == "retired" or on > d(s["retirement"]["date"]):
        codes.append("REG-RETIRED")
    aps = [a for a in s["approvals"] if a["consumer"] == consumer and a["version"] == version and d(a["from"]) <= on]
    valid = [a for a in aps if on <= d(a["expires"])]
    if valid:
        detail.append(f"approval {valid[0]['id']} valid to {valid[0]['expires']}")
    elif aps:
        codes.append("REG-EXPIRED")
        detail.append(f"approval {aps[-1]['id']} expired {aps[-1]['expires']}")
    else:
        codes.append("REG-UNAPPROVED")
        detail.append(f"no approval for {consumer} on {skill_id} {version}")
    for dep in v["dependencies"]:
        if "skill" not in dep:
            continue
        dap = [a for a in S[dep["skill"]]["approvals"] if a["consumer"] == skill_id
               and satisfies(a["version"], dep["range"]) and d(a["from"]) <= on]
        if any(on <= d(a["expires"]) for a in dap):
            continue
        if dap:
            if "REG-DEP-EXPIRED" not in codes:
                codes.append("REG-DEP-EXPIRED")
            detail.append(f"dependency {dep['skill']} {dep['range']}: approval {dap[-1]['id']} expired {dap[-1]['expires']}")
        else:
            if "REG-DEP-UNAPPROVED" not in codes:
                codes.append("REG-DEP-UNAPPROVED")
            detail.append(f"dependency {dep['skill']} {dep['range']}: no approval for {skill_id}")
    return {"allowed": not codes, "codes": codes, "detail": detail}


def validate(on, reg=None, people=None):
    reg = reg or REG
    S = skills(reg)
    on = d(on)
    f = {k: [] for k in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8")}
    for s in reg["skills"]:
        miss = [k for k in SKILL_FIELDS if k not in s or s[k] in (None, "", [])]
        if "retirement" in s and (not s["retirement"].get("criteria") or not s["retirement"].get("date")):
            miss.append("retirement criteria/date")
        if miss:
            f["R1"].append(f"{s.get('id')}: missing {', '.join(miss)}")
        for v in s.get("versions", []):
            vm = [k for k in VERSION_FIELDS if k not in v]
            if vm:
                f["R1"].append(f"{s['id']} {v.get('version')}: missing {', '.join(vm)}")
                continue
            if v["status"] == "active":
                for dep in v["dependencies"]:
                    if "skill" in dep:
                        ok = [x for x in S[dep["skill"]]["versions"] if satisfies(x["version"], dep["range"])]
                        if not ok:
                            f["R2"].append(f"{s['id']} {v['version']}: no version of {dep['skill']} satisfies {dep['range']}")
                        elif not any(x["status"] == "active" for x in ok):
                            f["R2"].append(f"{s['id']} {v['version']}: {dep['skill']} {dep['range']} resolves only to "
                                           + ", ".join(f"{x['version']} ({x['status']})" for x in ok))
            for fcode in v["failure_codes"]:
                if not fcode.get("consumer_action") or not fcode.get("escalate_to"):
                    f["R3"].append(f"{s['id']} {v['version']} {fcode.get('code')}: no consumer action or escalation")
            if (v["permissions"]["write"] or v["permissions"]["external"]) and not v["side_effects"]:
                f["R5"].append(f"{s['id']} {v['version']}: writes or calls out with no declared side effect")
            c = v["cost"]
            try:
                ok = c.get("unit") and Decimal(c["per_call"]) >= 0 and Decimal(c["fixed_per_month"]) >= 0
            except Exception:
                ok = False
            if not ok:
                f["R7"].append(f"{s['id']} {v['version']}: cost lacks unit or basis")
            if v["status"] == "active":
                if not any(a["version"] == v["version"] and d(a["from"]) <= on <= d(a["expires"]) for a in s["approvals"]):
                    f["R8"].append(f"{s['id']} {v['version']}: active with no valid approval on {on}")
        for a in s.get("approvals", []):
            if d(a["expires"]) > d(s["retirement"]["date"]):
                f["R4"].append(f"{a['id']} on {s['id']} expires {a['expires']}, after retirement {s['retirement']['date']}")
        o = locate_owner(s["id"], on, reg, people)
        if o["acting_owner"] is None:
            f["R6"].append(f"{s['id']}: no available owner on {on}")
        elif o["acting_owner"] != o["named_owner"]:
            f["R6"].append(f"{s['id']}: named owner {o['named_owner']} unavailable; {o['acting_owner']} acting under {o['basis']}")
    return f


def matrix(on, reg=None):
    on = d(on)
    rows = []
    for s in (reg or REG)["skills"]:
        for v in s["versions"]:
            if v["status"] not in ("active", "pending", "proposed"):
                continue
            rows.append({
                "skill": s["id"], "version": v["version"], "status": v["status"], "kind": v.get("kind", s["kind"]),
                "reads": v["permissions"]["read"], "writes": v["permissions"]["write"],
                "external": v["permissions"]["external"], "side_effects": len(v["side_effects"]),
                "failure_codes": [x["code"] for x in v["failure_codes"]],
                "valid_consumers": sorted(a["consumer"] for a in s["approvals"]
                                          if a["version"] == v["version"] and d(a["from"]) <= on <= d(a["expires"])),
            })
    return rows


def costs(reg=None):
    reg = reg or REG
    out = {}
    for s in reg["skills"]:
        v = next(x for x in s["versions"] if x["status"] == "active")
        n = reg["usage_november"][s["id"]]
        total = Decimal(v["cost"]["fixed_per_month"]) + n * Decimal(v["cost"]["per_call"])
        out[s["id"]] = {"version": v["version"], "calls": n, "total": f"{total:.2f}",
                        "per_call_all_in": f"{(total / n):.4f}"}
    out["total"] = f"{sum(Decimal(v['total']) for v in out.values()):.2f}"
    prop = version_rec("SK-COM-01", "2.0.0", reg)
    n = reg["usage_november"]["SK-COM-01"]
    pt = Decimal(prop["cost"]["fixed_per_month"]) + n * Decimal(prop["cost"]["per_call"])
    out["proposal_SK-COM-01_2.0.0"] = {"calls": n, "total": f"{pt:.2f}", "per_call_all_in": f"{(pt / n):.4f}",
                                       "ratio_to_template": f"{(pt / Decimal(out['SK-COM-01']['total'])):.2f}"}
    return out


def retirement_impact(skill_id, reg=None):
    reg = reg or REG
    s = skills(reg)[skill_id]
    dependents = sorted(f"{x['id']} {v['version']}" for x in reg["skills"] for v in x["versions"]
                        if any(dep.get("skill") == skill_id for dep in v["dependencies"]))
    beyond = sorted(a["id"] for a in s["approvals"] if d(a["expires"]) > d(s["retirement"]["date"]))
    return {"skill": skill_id, "retirement_date": s["retirement"]["date"], "dependents": dependents,
            "approvals_beyond_retirement": beyond}


def evaluate_calls(calls=None, reg=None):
    out = []
    for c in calls or CALLS:
        r = check_call(c["consumer"], c["skill"], c["version"], c["date"], reg)
        out.append({**c, **r})
    counts = {}
    for r in out:
        key = "allowed" if r["allowed"] else r["codes"][0]
        counts[key] = counts.get(key, 0) + 1
    return out, dict(sorted(counts.items()))


def settings_report(reg=None):
    reg = reg or REG
    st = reg["settings"]
    rd = d(st["DOM"]["review_date"])
    horizon = rd + timedelta(days=st["DOM"]["reminder_days"])
    due = sorted(a["id"] for s in reg["skills"] for a in s["approvals"] if rd < d(a["expires"]) <= horizon)
    viol = []
    for dep in st["XBG"]["deployments"]:
        v = version_rec(dep["skill"], dep["version"], reg)
        if dep["scope"] == "group" and set(v["permissions"]["read"]) & set(st["XBG"]["account_level_sources"]):
            viol.append(f"{dep['skill']} {dep['version']} at {dep['scope']}: {dep['config']}")
    snap, chk = st["DCB"]["bundle_snapshot"], st["DCB"]["check_date"]
    dcb = {}
    for s in reg["skills"]:
        live = locate_owner(s["id"], chk, reg)
        old = locate_owner(s["id"], chk, reg, known_at=snap)
        dcb[s["id"]] = {"live": live["acting_owner"], "snapshot": old["acting_owner"],
                        "mismatch": live["acting_owner"] != old["acting_owner"]}
    return {"DOM": {"review_date": str(rd), "horizon": str(horizon), "approvals_due": due},
            "XBG": {"permission_violations": viol},
            "DCB": {"snapshot": snap, "check_date": chk, "owners": dcb,
                    "mismatches": sorted(k for k, v in dcb.items() if v["mismatch"])}}


def build_report(on="2026-12-07"):
    evaluated, counts = evaluate_calls()
    return {
        "registry": REG["registry_id"], "as_of": on,
        "findings": validate(on),
        "matrix": matrix(on),
        "calls": evaluated, "call_outcomes": counts,
        "owners": {s["id"]: locate_owner(s["id"], on) for s in REG["skills"]},
        "costs": costs(),
        "retirement_impact": {s["id"]: retirement_impact(s["id"]) for s in REG["skills"]},
        "settings": settings_report(),
    }


if __name__ == "__main__":
    rep = build_report()
    (HERE / "registry_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print({k: len(v) for k, v in rep["findings"].items()})
    print("calls", rep["call_outcomes"])
    print("owners", {k: (v["acting_owner"], v["basis"]) for k, v in rep["owners"].items()})
    print("costs", rep["costs"]["total"])
