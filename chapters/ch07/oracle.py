"""Independent oracle for the Chapter 7 lab. Reads only the raw JSON inputs and recomputes the
graph levels, role closures, cycle check, routing for every learner, cohort totals and the
L-21 / L-31 keys with its own code. It imports nothing from the lab.
Run: python3 labs/ch07_prerequisite_graph/oracle.py  (prints JSON)
"""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(D, "inventory.json")))
dg = json.load(open(os.path.join(D, "diagnostic.json")))
lr = json.load(open(os.path.join(D, "learners.json")))

pre = {c["id"]: list(c["prerequisites"]) for c in inv["competencies"]}
sup = {c["id"]: set(c["supported_tasks"]) for c in inv["competencies"]}

# Kahn's algorithm gives both acyclicity and levels
indeg = {k: len(v) for k, v in pre.items()}
level = {k: 0 for k in pre if indeg[k] == 0}
queue = sorted(level)
done = []
while queue:
    v = queue.pop(0)
    done.append(v)
    for k, ps in pre.items():
        if v in ps:
            indeg[k] -= 1
            if indeg[k] == 0:
                level[k] = 1 + max(level[p] for p in ps)
                queue.append(k)
acyclic = len(done) == len(pre)


def anc(v):
    seen = set()
    frontier = list(pre[v])
    while frontier:
        x = frontier.pop()
        if x not in seen:
            seen.add(x)
            frontier.extend(pre[x])
    return seen


closure = {}
for role, tasks in inv["roles"].items():
    s = set()
    for c in pre:
        if sup[c] & set(tasks):
            s |= {c} | anc(c)
    closure[role] = s

item = {i["id"]: i for i in dg["items"]}


def route(resp, role):
    errs = {}
    for idx, iid in enumerate(dg["order"]):
        it = item[iid]
        if resp[idx] != it["correct"]:
            code = it["options"][resp[idx]]["code"]
            errs.setdefault(dg["code_node"][code], []).append((iid, code))
    routed = sorted(n for n, e in errs.items() if n in closure[role] and len(e) >= inv["route_threshold"])
    monitor = sorted(n for n, e in errs.items() if n in closure[role] and len(e) < inv["route_threshold"])
    out = sorted(n for n in errs if n not in closure[role])
    ex = sorted({dg["code_exercise"][c] for n in routed for _, c in errs[n]})
    minutes = sum(inv["exercises"][x]["minutes"] for x in ex)
    blocked = set(routed) | {c for c in pre for r in routed if r in anc(c)}
    blocked &= closure[role]
    btasks = sorted(t for t in inv["roles"][role] if any(t in sup[c] for c in blocked))
    wrong_areas = sorted({item[iid]["area"] for idx, iid in enumerate(dg["order"]) if resp[idx] != item[iid]["correct"]})
    return {"routed": routed, "monitor": monitor, "out_of_role": out, "exercises": ex, "minutes": minutes,
            "blocked_tasks": btasks, "error_items": sorted(i for n in routed for i, _ in errs[n]),
            "naive_minutes": sum(inv["area_packs"][a] for a in wrong_areas)}


res = {k: route(v["responses"], v["role"]) for k, v in lr["cohort"].items()}
rt = {k: route(v["responses"], v["role"]) for k, v in lr["retest"].items()}
print(json.dumps({
    "acyclic": acyclic,
    "levels": level,
    "closure_sizes": {r: len(s) for r, s in closure.items()},
    "learners": res,
    "routed_learners": sorted(k for k, v in res.items() if v["routed"]),
    "error_minutes": sum(v["minutes"] for v in res.values()),
    "naive_minutes": sum(v["naive_minutes"] for v in res.values()),
    "retest": rt,
}, indent=1, sort_keys=True))
