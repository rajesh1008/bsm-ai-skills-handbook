"""Chapter 7 work product validator: checks a submitted prerequisite graph (JSON) against the
rules a reviewer applies before the graph is used to route learners.

A submission is a dict with keys: id, version, owner, tasks_in_scope, roles, competencies
(each with id, title, prerequisites, supported_tasks, supported_actions, failure_recognition)
and, optionally, a diagnostic mapping code_node. Rules W1-W8 below.
Run: python3 labs/ch07_prerequisite_graph/graph_validator.py   (validates the lab's own graph and
two flawed submissions, and writes prerequisite_graph_work_product.md)
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUIRED = ("id", "title", "prerequisites", "supported_tasks", "supported_actions", "failure_recognition")


def _cycle(byid):
    colour = {}

    def walk(v, path):
        colour[v] = 1
        for p in byid[v]["prerequisites"]:
            if p not in byid:
                continue
            if colour.get(p) == 1:
                return path[path.index(p):] + [p]
            if p not in colour:
                got = walk(p, path + [p])
                if got:
                    return got
        colour[v] = 2
        return None

    for v in sorted(byid):
        if v not in colour:
            got = walk(v, [v])
            if got:
                return got
    return None


def validate_submission(sub, code_node=None):
    findings = []
    for k in ("id", "version", "owner", "tasks_in_scope", "roles", "competencies"):
        if k not in sub:
            findings.append(("W1", f"missing top-level field {k}"))
    if findings:
        return findings
    byid = {}
    for c in sub["competencies"]:
        miss = [k for k in REQUIRED if k not in c]
        if miss:
            findings.append(("W1", f"{c.get('id', '?')} missing {', '.join(miss)}"))
            continue
        byid[c["id"]] = c
    for c in byid.values():
        for p in c["prerequisites"]:
            if p not in byid:
                findings.append(("W2", f"{c['id']} needs unknown prerequisite {p}"))
    cyc = _cycle(byid)
    if cyc:
        findings.append(("W3", "cycle " + " -> ".join(cyc)))
    for c in byid.values():
        if not str(c["failure_recognition"]).strip():
            findings.append(("W4", f"{c['id']} states no failure it recognises"))
        if not str(c["supported_actions"]).strip():
            findings.append(("W5", f"{c['id']} states no supported action"))
    covered = {t for c in byid.values() for t in c["supported_tasks"]}
    for t in sub["tasks_in_scope"]:
        if t not in covered:
            findings.append(("W6", f"task {t} has no competency"))
    for role, tasks in sub["roles"].items():
        for t in tasks:
            if t in sub["tasks_in_scope"] and t not in covered:
                findings.append(("W7", f"role {role} task {t} cannot be assessed"))
    for code, node in (code_node or {}).items():
        if node not in byid:
            findings.append(("W8", f"diagnostic code {code} routes to unknown node {node}"))
    return findings


def flawed_variants(inv):
    a = copy.deepcopy(inv)  # cycle: definition needs bridge, bridge needs definition
    for c in a["competencies"]:
        if c["id"] == "C-DEF":
            c["prerequisites"] = ["F-ACF", "C-BRG"]
    b = copy.deepcopy(inv)  # a node with no failure recognition and an uncovered task
    for c in b["competencies"]:
        if c["id"] == "C-FRS":
            c["failure_recognition"] = ""
            c["supported_tasks"] = []
    return {"cycle": a, "silent_freshness": b}


def render_markdown(inv, levels):
    lines = [f"# Work product: prerequisite graph {inv['id']} v{inv['version']}", "",
             f"Owner: {inv['owner']}. Synthetic teaching artefact.", "",
             "| Level | Node | Competency | Prerequisites | Supports tasks | Failure it recognises |",
             "|---|---|---|---|---|---|"]
    for c in sorted(inv["competencies"], key=lambda c: (levels[c["id"]], c["id"])):
        lines.append(f"| {levels[c['id']]} | {c['id']} | {c['title']} | {', '.join(c['prerequisites']) or '-'} | "
                     f"{', '.join(c['supported_tasks']) or '-'} | {c['failure_recognition']} |")
    lines += ["", "Edges (prerequisite -> dependent):", ""]
    for c in sorted(inv["competencies"], key=lambda c: c["id"]):
        for p in c["prerequisites"]:
            lines.append(f"- {p} -> {c['id']}")
    lines += ["", "Excluded tasks:", ""] + [f"- {k}: {v}" for k, v in inv["excluded_tasks"].items()]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import graph
    inv = json.loads((HERE / "inventory.json").read_text())
    diag = json.loads((HERE / "diagnostic.json").read_text())
    res = {"reference": validate_submission(inv, diag["code_node"])}
    for k, v in flawed_variants(inv).items():
        res[k] = validate_submission(v, diag["code_node"])
    (HERE / "work_product_check.json").write_text(json.dumps(res, indent=1))
    (HERE / "prerequisite_graph_work_product.md").write_text(render_markdown(inv, graph.levels()))
    for k, v in res.items():
        print(k, v)
