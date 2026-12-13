#!/usr/bin/env python3
"""Independent oracle for Chapter 22. Reads the fixture JSON only and imports no lab code. Recomputes the affected
artefact set by a forward closure from each artefact, the keyword comparison, the example-answer change, the
re-assessment levels, approval findings, register status by session and the acceptance and retest keys.
Author: Rajesh Ranjan Mahapatra."""
import json
from pathlib import Path

H = Path(__file__).resolve().parent / "fixtures"
J = {p.stem: json.loads(p.read_text()) for p in H.glob("*.json")}
pc, arts = J["policy_change"], {a["id"]: a for a in J["artefacts"]["artefacts"]}


def ancestors(i):
    out, todo = set(), list(arts[i]["depends_on"]) if i in arts else []
    while todo:
        x = todo.pop()
        if x not in out:
            out.add(x)
            todo += arts.get(x, {"depends_on": []})["depends_on"]
    return out


affected = sorted(i for i in arts if pc["policy"] in ancestors(i))
kw = sorted(i for i, a in arts.items() if a["mentions_term"] and a["type"] != "policy")
lo, hi = pc["rule_before"]["min_relationship_months"], pc["rule_after"]["min_relationship_months"]
ex = {}
for k, v in J["artefacts"]["example_answers"].items():
    ex[k] = [sum(a for m, a in v["deposits"].values() if m >= lo), sum(a for m, a in v["deposits"].values() if m >= hi)]
changed = {k for k, v in ex.items() if v[0] != v[1]}
levels = {}
for c in J["certifications"]["certifications"]:
    anc = set(c["evidence"])
    for e in c["evidence"]:
        anc |= ancestors(e)
    t = bool(anc & set(affected))
    unit = c["entity"] == pc["business_unit"]
    flip = unit and any(lo <= m < hi for m in c["case_relationship_months"])
    levels[c["id"]] = "R-D" if (t and unit and anc & changed) else "R-C" if (t and flip) else "R-B" if t else "R-A"
hours = {"R-A": 0, "R-B": 0.5, "R-C": 2, "R-D": 4}

draft = J["approval"]["draft"]
findings = []
for r in draft:
    if not r["user"]:
        findings.append(("MISSING", r["role"]))
    elif r["user"] == pc["author"]:
        findings.append(("SEPARATION", r["role"]))
    if r["date"] and r["date"] >= pc["effective"]:
        findings.append(("LATE", r["role"]))

ctl = {c["id"]: c for c in J["register"]["controls"]}
status = {}
for s in J["course"]["sessions"]:
    row = {}
    for cid in s["controls"]:
        c = ctl[cid]
        if not c["evidence"]:
            row[cid] = "NOT_EVIDENCED"
        elif s["date"] > c["valid_to"]:
            row[cid] = "EXPIRED"
        elif s["date"] >= pc["effective"] and set(c["scope"]) & set(affected) and c["valid_from"] < pc["effective"]:
            row[cid] = "INVALIDATED_BY_CHANGE"
        else:
            row[cid] = "VALID"
    status[s["id"]] = row
snap = {}
day = J["course"]["sessions"][-1]["date"]
for cid, c in ctl.items():
    if not c["evidence"]:
        snap[cid] = "NOT_EVIDENCED"
    elif day > c["valid_to"]:
        snap[cid] = "EXPIRED"
    elif day >= pc["effective"] and set(c["scope"]) & set(affected) and c["valid_from"] < pc["effective"]:
        snap[cid] = "INVALIDATED_BY_CHANGE"
    else:
        snap[cid] = "VALID"
R = J["packets"]["CH22-R"]
out = {"affected": affected, "keyword": kw, "keyword_false": sorted(set(kw) - set(affected)), "keyword_missed": sorted(set(affected) - set(kw)),
       "examples": ex, "levels": levels, "level_counts": {k: list(levels.values()).count(k) for k in hours},
       "hours": sum(hours[v] for v in levels.values()), "approval_draft": sorted(findings), "register": status, "snapshot": snap,
       "unclean_sessions": sorted(k for k, v in status.items() if any(x != "VALID" for x in v.values())),
       "acceptance": {"delta_learners": sorted(k for k, v in J["course"]["learners"].items() if v == pc["business_unit"]),
                      "rv3_scripts": len(J["course"]["sessions"][-1]["markers"]["RV-3"])},
       "retest": {"stand": sorted(k for k, v in R["sessions"].items() if v <= R["evidence"]["valid_to"] and not R["session_uses_rule"][k]),
                  "delta": sorted(k for k, v in R["sessions"].items() if v <= R["evidence"]["valid_to"] and R["session_uses_rule"][k]),
                  "hold": sorted(k for k, v in R["sessions"].items() if v > R["evidence"]["valid_to"] and R["session_uses_rule"][k]),
                  "learners": sorted(k for k, v in R["learners"].items() if v == "savings")}}
print(json.dumps(out, indent=1))
