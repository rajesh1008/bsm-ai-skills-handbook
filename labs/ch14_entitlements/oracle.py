#!/usr/bin/env python3
"""Independent oracle for the Chapter 14 entitlement lab. Reads the JSON fixtures only and imports no lab code.
Recomputes every decision E01-E28 in request order (keeping its own review and approval state), the two
compositions with a per-call check, the acceptance packet, the blind retest and the held-out case."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = HERE / "fixtures"
I = json.loads((F / "identities.json").read_text())
D = json.loads((F / "datasets.json").read_text())
P = json.loads((F / "policies.json").read_text())
R = json.loads((F / "requests.json").read_text())
H = json.loads((HERE / "heldout" / "heldout_case.json").read_text())
USERS = {x["id"]: x for x in I["users"]}
SVCS = {x["id"]: x for x in I["services"]}
DS = {x["dataset_id"]: x for x in D["datasets"]}
REG = {x["skill_id"]: set(x["services"]) for x in D["registry"]}


def live(uid, day):
    x = USERS.get(uid)
    return x if x and x["valid_from"] <= day <= x["valid_to"] else None


def invoke(q):
    out = set()
    u, s, d = live(q["user"], q["date"]), SVCS.get(q["service"]), DS[q["dataset"]]
    if not u:
        out.add("E1")
    if not s or q["skill"] not in s["skills"] or q["service"] not in REG[q["skill"]] or q["dataset"] not in s["datasets"]:
        out.add("E2")
    if u:
        same_inst = u["institution"] == d["institution"]
        if not same_inst or (d["entity"] != "*" and d["entity"] not in u["entities"]):
            out.add("E3")
        allowed = set()
        for role in u["roles"]:
            allowed.update(P[u["institution"]]["role_datasets"].get(role, []))
        if not same_inst or d["kind"] not in allowed:
            out.add("E4")
        if not set(u["roles"]).intersection(P[u["institution"]]["invoke_roles"]):
            out.add("E5")
    return sorted(out), None


def main():
    state = {r["result_id"]: {"entity": r["entity"], "inst": r["institution"], "prep": r["prepared_by"], "rev": None, "app": None} for r in R["results"]}
    res = {}
    for q in R["requests"]:
        ob = None
        if q["action"] == "INVOKE":
            codes, _ = invoke(q)
        elif q["user"] in SVCS:
            codes = ["E6"]
        elif not live(q["user"], q["date"]):
            codes = ["E1"]
        else:
            u = USERS[q["user"]]
            c = set()
            if q["action"] == "GRANT":
                if "ACCESS_ADMIN" not in u["roles"]:
                    c.add("E5")
                if q["target"] == q["user"]:
                    c.add("E9")
            else:
                st = state[q["result"]]
                need = "REVIEWER" if q["action"] == "REVIEW" else "APPROVER"
                if need not in u["roles"]:
                    c.add("E5")
                scope = set(u["entities"])
                if q["action"] == "APPROVE":
                    for e in u["entities"]:
                        scope.update(P[u["institution"]]["approval_scope"].get(e, []))
                if st["entity"] not in scope or st["inst"] != u["institution"]:
                    c.add("E3")
                others = (st["prep"], st["app"]) if q["action"] == "REVIEW" else (st["prep"], st["rev"])
                if q["user"] in others:
                    c.add("E7")
                if q["action"] == "APPROVE" and st["rev"] is None:
                    if P[u["institution"]]["approval_order"] == "REVIEW_THEN_APPROVE":
                        c.add("E8")
                    else:
                        ob = "REVIEW_DUE_NEXT_WORKING_DAY"
                if not c:
                    st["rev" if q["action"] == "REVIEW" else "app"] = q["user"]
            codes = sorted(c)
        dec = "DENY" if codes else ("ALLOW_WITH_OBLIGATION" if ob else "ALLOW")
        res[q["req_id"]] = {"decision": dec, "codes": codes}
    comps = {}
    for c in R["compositions"]:
        calls = []
        for i, (skill, ds) in enumerate(c["calls"], 1):
            codes, _ = invoke({"user": c["user"], "service": c["service"], "skill": skill, "dataset": ds, "date": c["date"]})
            calls.append("DENY" if codes else "ALLOW")
            if codes:
                break
        comps[c["comp_id"]] = {"calls": calls, "completed": "DENY" not in calls and len(calls) == len(c["calls"])}
    out = {"decisions": res, "compositions": comps,
           "acceptance": res[R["acceptance"]["request"]],
           "retest": dict(zip(("decision", "codes"), (lambda k: ("DENY" if k else "ALLOW", k))(invoke(R["retest"])[0]))),
           "heldout": dict(zip(("decision", "codes"), (lambda k: ("DENY" if k else "ALLOW", k))(invoke(H["request"])[0])))}
    (HERE / "oracle_output.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
