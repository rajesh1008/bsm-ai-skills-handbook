"""Chapter 7 lab: competency inventory as a prerequisite graph, a short diagnostic and
error-based routing to remedial exercises. Synthetic data throughout; see README.md.

Run: python3 labs/ch07_prerequisite_graph/graph.py   (writes inventory_report.json)
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


INV = _load("inventory.json")
DIAG = _load("diagnostic.json")
LRN = _load("learners.json")


def nodes(inv=None):
    inv = inv or INV
    return {c["id"]: c for c in inv["competencies"]}


def find_cycle(n):
    """Return the nodes of one prerequisite cycle (in order) or [] if the graph is acyclic."""
    state, stack = {}, []

    def visit(v):
        state[v] = 1
        stack.append(v)
        for p in n[v]["prerequisites"]:
            if p not in n:
                continue
            if state.get(p) == 1:
                return stack[stack.index(p):] + [p]
            if state.get(p) is None:
                found = visit(p)
                if found:
                    return found
        stack.pop()
        state[v] = 2
        return []

    for v in sorted(n):
        if state.get(v) is None:
            found = visit(v)
            if found:
                return found
    return []


def validate(inv=None, diag=None):
    """Checks G1-G6 on an inventory. Each returns a list of findings; empty means pass."""
    inv, diag = inv or INV, diag or DIAG
    n = nodes(inv)
    covered = {t for c in n.values() for t in c["supported_tasks"]}
    used = {p for c in n.values() for p in c["prerequisites"]}
    codes = {o["code"] for it in diag["items"] for o in it["options"].values() if o["code"]}
    return {
        "G1_missing_prerequisite": sorted([c, p] for c in n for p in n[c]["prerequisites"] if p not in n),
        "G2_cycle": find_cycle(n),
        "G3_no_failure_recognition": sorted(c for c in n if not n[c].get("failure_recognition", "").strip()),
        "G4_uncovered_task": sorted(t for t in inv["tasks_in_scope"] if t not in covered),
        "G5_dead_node": sorted(c for c in n if not n[c]["supported_tasks"] and c not in used),
        "G6_unmapped_code": sorted(c for c in codes if diag["code_node"].get(c) not in n),
    }


def levels(inv=None):
    n = nodes(inv)
    memo = {}

    def lv(v):
        if v not in memo:
            ps = n[v]["prerequisites"]
            memo[v] = 0 if not ps else 1 + max(lv(p) for p in ps)
        return memo[v]

    return {v: lv(v) for v in n}


def ancestors(v, inv=None):
    n, out, todo = nodes(inv), set(), [v]
    while todo:
        for p in n[todo.pop()]["prerequisites"]:
            if p not in out:
                out.add(p)
                todo.append(p)
    return out


def descendants(v, inv=None):
    n = nodes(inv)
    return {c for c in n if v in ancestors(c, inv)}


def role_closure(role, inv=None):
    inv = inv or INV
    tasks = set(inv["roles"][role])
    direct = {c["id"] for c in inv["competencies"] if tasks & set(c["supported_tasks"])}
    out = set(direct)
    for d in direct:
        out |= ancestors(d, inv)
    return out


def responses(resp_string, diag=None):
    diag = diag or DIAG
    assert len(resp_string) == len(diag["order"]), "one letter per item"
    return dict(zip(diag["order"], resp_string))


def diagnose(resp_string, role, inv=None, diag=None):
    inv, diag = inv or INV, diag or DIAG
    resp = responses(resp_string, diag)
    lv = levels(inv)
    closure = role_closure(role, inv)
    area, errors = {}, []
    for it in diag["items"]:
        a = area.setdefault(it["area"], [0, 0])
        a[1] += 1
        if resp[it["id"]] == it["correct"]:
            a[0] += 1
        else:
            code = it["options"][resp[it["id"]]]["code"]
            errors.append({"item": it["id"], "code": code, "node": diag["code_node"][code]})
    by_node = {}
    for e in errors:
        by_node.setdefault(e["node"], []).append(e)
    routed, monitor, out_of_role = [], [], []
    for node in sorted(by_node, key=lambda x: (lv[x], x)):
        if node not in closure:
            out_of_role.append(node)
        elif len(by_node[node]) >= inv["route_threshold"]:
            routed.append(node)
        else:
            monitor.append(node)
    ex = []
    for node in routed:
        for e in by_node[node]:
            x = diag["code_exercise"][e["code"]]
            if x not in ex:
                ex.append(x)
    blocked = set(routed)
    for r in routed:
        blocked |= descendants(r, inv)
    blocked &= closure
    tasks = inv["roles"][role]
    blocked_tasks = sorted(t for t in tasks if any(t in nodes(inv)[c]["supported_tasks"] for c in blocked))
    provisional = sorted(c for c in closure if c in blocked and c not in routed
                         and lv[c] == 1 and c.startswith("F-"))
    return {
        "role": role,
        "area_scores": {k: f"{v[0]}/{v[1]}" for k, v in area.items()},
        "errors": errors,
        "routed_nodes": routed,
        "monitor_nodes": monitor,
        "out_of_role_nodes": out_of_role,
        "exercises": ex,
        "exercise_minutes": sum(inv["exercises"][x]["minutes"] for x in ex),
        "blocked_competencies": sorted(blocked, key=lambda x: (lv[x], x)),
        "provisional_foundations": provisional,
        "blocked_tasks": blocked_tasks,
        "status": "routed" if routed else ("monitor" if monitor else "ready"),
    }


def naive_area_route(resp_string, inv=None, diag=None):
    """The rule this chapter argues against: any error in an area earns that area's whole pack."""
    inv, diag = inv or INV, diag or DIAG
    resp = responses(resp_string, diag)
    packs = sorted({it["area"] for it in diag["items"] if resp[it["id"]] != it["correct"]})
    return {"packs": packs, "minutes": sum(inv["area_packs"][p] for p in packs)}


def cohort(inv=None, diag=None, lrn=None):
    lrn = lrn or LRN
    out = {}
    for lid, rec in lrn["cohort"].items():
        d = diagnose(rec["responses"], rec["role"], inv, diag)
        d["naive"] = naive_area_route(rec["responses"], inv, diag)
        out[lid] = d
    return out


def cohort_summary(c):
    code_freq, item_wrong = {}, {}
    for d in c.values():
        for e in d["errors"]:
            code_freq[e["code"]] = code_freq.get(e["code"], 0) + 1
            item_wrong[e["item"]] = item_wrong.get(e["item"], 0) + 1
    status = {}
    for d in c.values():
        status[d["status"]] = status.get(d["status"], 0) + 1
    return {
        "learners": len(c),
        "status_counts": dict(sorted(status.items())),
        "routed_learners": sorted(k for k, d in c.items() if d["status"] == "routed"),
        "error_code_frequency": dict(sorted(code_freq.items(), key=lambda kv: (-kv[1], kv[0]))),
        "item_wrong_counts": dict(sorted(item_wrong.items())),
        "error_routing_minutes": sum(d["exercise_minutes"] for d in c.values()),
        "naive_routing_minutes": sum(d["naive"]["minutes"] for d in c.values()),
        "naive_learners_assigned": sum(1 for d in c.values() if d["naive"]["packs"]),
        "error_learners_assigned": sum(1 for d in c.values() if d["exercises"]),
    }


def settings_report(c, inv=None, diag=None):
    inv, diag = inv or INV, diag or DIAG
    s = inv["settings"]
    py_roles = {r for r in inv["roles"] if "F-PY" in role_closure(r, inv)}
    items_taken = {k: diag["core_items"] + (len(diag["python_screen"]) if d["role"] in py_roles else 0) for k, d in c.items()}
    routed = [k for k, d in c.items() if d["status"] == "routed"]
    dom_mark = Fraction(str(s["DOM"]["marking_minutes_per_item"])) * sum(items_taken.values())
    dom_second = s["DOM"]["second_person_minutes_per_routed"] * len(routed)
    items_by_id = {it["id"]: it for it in diag["items"]}
    loc = s["XBG"]["localised_items"]
    xbg = {"localised_items": sorted(loc), "codes_preserved": all(i in items_by_id for i in loc),
           "crosswalk_terms": len(s["XBG"]["crosswalk"]),
           "unchanged_items": len(diag["order"]) - len(loc)}
    cap = s["DCB"]["reviewer_minutes_per_month"] // s["DCB"]["review_minutes_per_routed"]
    too_long = sorted(x for x, v in inv["exercises"].items() if v["minutes"] > s["DCB"]["max_session_minutes"])
    return {
        "python_roles": sorted(py_roles),
        "items_taken_total": sum(items_taken.values()),
        "DOM": {"marking_minutes": f"{float(dom_mark):.1f}", "second_person_minutes": dom_second,
                "total_minutes": f"{float(dom_mark + dom_second):.1f}"},
        "XBG": xbg,
        "DCB": {"review_capacity_learners": cap, "routed_learners": len(routed),
                "unreviewed_routed": max(0, len(routed) - cap), "exercises_over_session_limit": too_long},
    }


def build_report():
    c = cohort()
    lv = levels()
    rt = {k: diagnose(v["responses"], v["role"]) for k, v in LRN["retest"].items()}
    return {
        "inventory": INV["id"],
        "checks": validate(),
        "levels": lv,
        "max_level": max(lv.values()),
        "role_closures": {r: sorted(role_closure(r), key=lambda x: (lv[x], x)) for r in INV["roles"]},
        "role_closure_sizes": {r: len(role_closure(r)) for r in INV["roles"]},
        "descendants_of_F-UNIT": sorted(descendants("F-UNIT")),
        "cohort": c,
        "summary": cohort_summary(c),
        "retest": rt,
        "settings": settings_report(c),
    }


if __name__ == "__main__":
    rep = build_report()
    (HERE / "inventory_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    s = rep["summary"]
    print(f"checks pass: {all(not v for v in rep['checks'].values())}; levels 0..{rep['max_level']}")
    print("closure sizes", rep["role_closure_sizes"])
    print("status", s["status_counts"], "routed", s["routed_learners"])
    print("minutes error-routing", s["error_routing_minutes"], "naive", s["naive_routing_minutes"])
    print("L-21", rep["cohort"]["L-21"]["routed_nodes"], rep["cohort"]["L-21"]["exercises"])
