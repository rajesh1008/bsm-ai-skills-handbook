#!/usr/bin/env python3
"""Governance and change for POL-LIQ-04 v4 (XBG-N). Author: Rajesh Ranjan Mahapatra.

Traces the policy change through definitions, lessons, example solutions, permissions, skill manifests and prior
certifications; compares the trace with a keyword search; replays example answers and certified cases under the new
rule; assigns proportionate re-assessment R-A..R-D; checks the approval record; computes the control register
CTRL-GOV-01 status at every session date (expired by date v invalidated by change) and derives the remediation
plan for evidence that expires mid-course -> lab_report.json."""
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ("policy_change", "artefacts", "certifications", "approval", "register", "course", "institutions", "packets")


def load():
    return {n: json.loads((HERE / "fixtures" / f"{n}.json").read_text()) for n in NAMES}


def d(s):
    return date.fromisoformat(s)


def trace(L):
    arts = {a["id"]: a for a in L["artefacts"]["artefacts"]}
    root = L["policy_change"]["policy"]
    hit, depth, frontier, level = {}, {}, [root], 0
    while frontier:
        level += 1
        nxt = []
        for node in frontier:
            for a in arts.values():
                if node in a["depends_on"] and a["id"] not in hit:
                    hit[a["id"]] = node
                    depth[a["id"]] = level
                    nxt.append(a["id"])
        frontier = nxt
    by_type = {}
    for i in hit:
        by_type.setdefault(arts[i]["type"], []).append(i)
    kw = sorted(a["id"] for a in arts.values() if a["mentions_term"] and a["type"] != "policy")
    return {"affected": sorted(hit), "via": hit, "depth": depth, "by_type": {k: sorted(v) for k, v in sorted(by_type.items())},
            "keyword": kw, "keyword_true": sorted(set(kw) & set(hit)), "keyword_false": sorted(set(kw) - set(hit)),
            "keyword_missed": sorted(set(hit) - set(kw)), "indirect": sorted(i for i, v in depth.items() if v >= 3)}


def operational(deposits, months):
    return sum(amt for m, amt in deposits.values() if m >= months)


def example_answers(L):
    before = L["policy_change"]["rule_before"]["min_relationship_months"]
    after = L["policy_change"]["rule_after"]["min_relationship_months"]
    out = {}
    for es, v in L["artefacts"]["example_answers"].items():
        b, a = operational(v["deposits"], before), operational(v["deposits"], after)
        out[es] = {"before": b, "after": a, "change": a - b, "flipped": sorted(k for k, (m, _) in v["deposits"].items() if before <= m < after)}
    return out


def closure(L, ids):
    arts = {a["id"]: a for a in L["artefacts"]["artefacts"]}
    seen, stack = set(), list(ids)
    while stack:
        x = stack.pop()
        if x in seen or x not in arts:
            continue
        seen.add(x)
        stack += arts[x]["depends_on"]
    return seen


def certifications(L, tr, ex):
    pc = L["policy_change"]
    lo, hi = pc["rule_before"]["min_relationship_months"], pc["rule_after"]["min_relationship_months"]
    changed_es = {k for k, v in ex.items() if v["change"] != 0}
    levels = L["certifications"]["levels"]
    out = []
    for c in L["certifications"]["certifications"]:
        deps = closure(L, c["evidence"])
        touches = bool(deps & set(tr["affected"]))
        flips = [m for m in c["case_relationship_months"] if lo <= m < hi] if c["entity"] == pc["business_unit"] else []
        if touches and deps & changed_es and c["entity"] == pc["business_unit"]:
            lv = "R-D"
        elif touches and flips:
            lv = "R-C"
        elif touches:
            lv = "R-B"
        else:
            lv = "R-A"
        out.append({"id": c["id"], "entity": c["entity"], "touches_affected": touches, "flips": flips, "level": lv, "hours": levels[lv]["hours"]})
    counts = {k: sum(x["level"] == k for x in out) for k in levels}
    xbg = [c for c in L["certifications"]["certifications"] if c["entity"].startswith("XBG")]
    return {"certs": out, "counts": counts, "hours": sum(x["hours"] for x in out),
            "all_full_hours": len(out) * levels["R-D"]["hours"],
            "share_of_all_full": round(sum(x["hours"] for x in out) / (len(out) * levels["R-D"]["hours"]), 3),
            "share_of_xbg_full": round(sum(x["hours"] for x in out) / (len(xbg) * levels["R-D"]["hours"]), 3), "xbg_full_hours": len(xbg) * levels["R-D"]["hours"], "xbg_count": len(xbg),
            "naive_xbg_wrong_ra": sorted(x["id"] for x in out if x["entity"].startswith("XBG") and x["level"] == "R-A")}


def approval_findings(L, record):
    pc = L["policy_change"]
    eff = d(pc["effective"])
    order = L["approval"]["required_order"]
    rows = {r["role"]: r for r in record}
    f = []
    for role in order:
        r = rows.get(role)
        if not r or not r["user"]:
            f.append({"code": "MISSING", "role": role})
            continue
        if r["user"] == pc["author"]:
            f.append({"code": "SEPARATION", "role": role, "user": r["user"]})
        if d(r["date"]) >= eff:
            f.append({"code": "LATE", "role": role, "date": r["date"]})
    dated = [d(rows[x]["date"]) for x in order if rows.get(x) and rows[x]["date"]]
    if dated != sorted(dated):
        f.append({"code": "ORDER"})
    return f


def register_status(L, tr):
    eff = d(L["policy_change"]["effective"])
    aff = set(tr["affected"])
    sessions = L["course"]["sessions"]
    ctl = {c["id"]: c for c in L["register"]["controls"]}
    out = {}
    for s in sessions:
        sd = d(s["date"])
        st = {}
        for cid in s["controls"]:
            c = ctl[cid]
            if c["evidence"] is None:
                st[cid] = "NOT_EVIDENCED"
            elif sd > d(c["valid_to"]):
                st[cid] = "EXPIRED"
            elif sd >= eff and set(c["scope"]) & aff and d(c["valid_from"]) < eff:
                st[cid] = "INVALIDATED_BY_CHANGE"
            else:
                st[cid] = "VALID"
        out[s["id"]] = {"date": s["date"], "status": st, "clean": all(v == "VALID" for v in st.values())}
    change_hit = sorted(c["id"] for c in ctl.values() if c["evidence"] and set(c["scope"]) & aff)
    return {"by_session": out, "controls_touching_change": change_hit,
            "first_unclean_session": next((k for k, v in out.items() if not v["clean"]), None)}


def snapshot(L, tr, on):
    """Status of every control on one date if no remediation has been done."""
    eff = d(L["policy_change"]["effective"])
    aff = set(tr["affected"])
    out = {}
    for c in L["register"]["controls"]:
        if c["evidence"] is None:
            out[c["id"]] = "NOT_EVIDENCED"
        elif d(on) > d(c["valid_to"]):
            out[c["id"]] = "EXPIRED"
        elif d(on) >= eff and set(c["scope"]) & aff and d(c["valid_from"]) < eff:
            out[c["id"]] = "INVALIDATED_BY_CHANGE"
        else:
            out[c["id"]] = "VALID"
    return out


def remediation(L, tr, ex, rs):
    pc = L["policy_change"]
    learners = L["course"]["learners"]
    bu = sorted(k for k, v in learners.items() if v == pc["business_unit"])
    s5 = L["course"]["sessions"][-1]
    rv3 = s5["markers"]["RV-3"]
    items = [
        {"id": "RM-01", "control": "C-01", "owner": "definitions owner (finance policy)", "action": "renew attestation for DEF-XBGN-OPD-v3", "due": "2027-03-01"},
        {"id": "RM-02", "control": "C-08", "owner": "training lead", "action": "re-sign course content for S3-S5 against v4", "due": "2027-03-01"},
        {"id": "RM-03", "control": "C-05", "owner": "lead trainer", "action": f"revise ES-16-03 (operational balance {ex['ES-16-03']['before']} -> {ex['ES-16-03']['after']}) and LS-16-07", "due": "2027-03-01"},
        {"id": "RM-04", "control": "C-07", "owner": "skill owner (treasury tooling lead)", "action": "suspend XBG-N operational deposit classification in SM-RT-XBGN-2.1.0 (abstain to manual checklist CL-XBGN-01) until a v3 manifest is approved", "due": "2027-03-01"},
        {"id": "RM-05", "control": "C-02", "owner": "skill owner (treasury tooling lead)", "action": "refresh retriever corpus SM-DR-1.3.0 with DEF-XBGN-OPD-v3", "due": "2027-03-08"},
        {"id": "RM-06", "control": "C-03", "owner": "platform entitlements owner", "action": "grant relationship_start_date to PERM-XBGN-ANL-03", "due": "2027-03-01"},
        {"id": "RM-07", "control": "C-04", "owner": "training lead", "action": f"recalibrate RV-3 before S5 or second-mark {len(rv3)} scripts", "due": "2027-03-15"},
        {"id": "RM-08", "control": "C-06", "owner": "training lead", "action": "replay prior certifications and apply R-A..R-D", "due": "2027-03-31"},
    ]
    return {"items": items, "delta_learners": bu, "no_content_action": sorted(set(learners) - set(bu)), "rv3_scripts": rv3,
            "sessions_standing": [k for k, v in rs["by_session"].items() if d(v["date"]) < d(pc["effective"])],
            "sessions_needing_controls": [k for k, v in rs["by_session"].items() if not v["clean"]]}


def retest_key(L):
    R = L["packets"]["CH22-R"]
    exp = d(R["evidence"]["valid_to"])
    eff = d(R["change"].split("effective ")[1])
    stand = sorted(k for k, v in R["sessions"].items() if d(v) <= exp and not R["session_uses_rule"][k])
    delta = sorted(k for k, v in R["sessions"].items() if d(v) <= exp and R["session_uses_rule"][k])
    hold = sorted(k for k, v in R["sessions"].items() if d(v) > exp and R["session_uses_rule"][k])
    return {"stand": stand, "delta_sessions": delta, "hold_until_renewed": hold, "evidence_owner": R["evidence"]["owner"],
            "learners": sorted(k for k, v in R["learners"].items() if v == "savings"),
            "package_action": f"tool abstains on withdrawal notice cases from {eff.isoformat()}; replace {R['package']['id']} before {R['package']['expiry']}",
            "days_package_rule_wrong_before_expiry": (d(R["package"]["expiry"]) - eff).days}


def run_all():
    L = load()
    tr = trace(L)
    ex = example_answers(L)
    rs = register_status(L, tr)
    return {"trace": tr, "examples": ex, "certifications": certifications(L, tr, ex),
            "approval": {"draft": approval_findings(L, L["approval"]["draft"]), "corrected": approval_findings(L, L["approval"]["corrected"])},
            "register": rs, "snapshot_assessment_day": snapshot(L, tr, L["course"]["sessions"][-1]["date"]), "remediation": remediation(L, tr, ex, rs), "retest": retest_key(L),
            "institutions": {k: {"approvers": len(v["approvers"]), "controls": v["controls"]} for k, v in L["institutions"].items()}}


if __name__ == "__main__":
    rep = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    t = rep["trace"]
    print(t["by_type"], "kw", t["keyword"], "false", t["keyword_false"], "missed", t["keyword_missed"], "indirect", t["indirect"])
    print(rep["examples"])
    print([(c["id"], c["level"], c["flips"]) for c in rep["certifications"]["certs"]], rep["certifications"]["counts"], rep["certifications"]["hours"], rep["certifications"]["all_full_hours"], rep["certifications"]["xbg_full_hours"], rep["certifications"]["naive_xbg_wrong_ra"])
    print(rep["approval"])
    for k, v in rep["register"]["by_session"].items():
        print(k, v)
    print(rep["register"]["controls_touching_change"], rep["remediation"]["sessions_standing"], rep["remediation"]["sessions_needing_controls"])
    print(rep["retest"], rep["institutions"])
