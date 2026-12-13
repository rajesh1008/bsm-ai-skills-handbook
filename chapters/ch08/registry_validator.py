"""Chapter 8 work product validator: a software registry entry is accepted only if it answers the
questions the chapter brief names (owner, purpose, inputs, permissions, dependencies, retirement
date, version, approved consumers, side effects, cost, failure codes, retirement criteria) in a
form a third party can act on. Rules W1-W7. Validates the lab registry and three flawed
submissions and renders software_registry_work_product.md.
Run: python3 labs/ch08_software_registry/registry_validator.py
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIEF_FIELDS = ["owner", "purpose", "inputs", "permissions", "dependencies", "retirement date", "version",
                "approved consumers", "side effects", "cost", "failure codes", "retirement criteria"]


def entry_answers(s):
    """Map each brief field to whether the entry answers it."""
    vs = s.get("versions") or []
    return {
        "owner": bool(s.get("owner_history")) and all(r.get("owner") and r.get("deputy") for r in s["owner_history"]),
        "purpose": bool(str(s.get("purpose", "")).strip()),
        "inputs": bool(vs) and all(v.get("inputs") for v in vs),
        "permissions": bool(vs) and all(isinstance(v.get("permissions"), dict) and
                                        {"read", "write", "external"} <= set(v["permissions"]) for v in vs),
        "dependencies": bool(vs) and all("dependencies" in v for v in vs),
        "retirement date": bool((s.get("retirement") or {}).get("date")),
        "version": bool(vs) and all(v.get("version") and v.get("status") for v in vs),
        "approved consumers": "approvals" in s and all({"consumer", "version", "approved_by", "expires"} <= set(a)
                                                       for a in s["approvals"]),
        "side effects": bool(vs) and all("side_effects" in v for v in vs),
        "cost": bool(vs) and all({"unit", "per_call", "fixed_per_month"} <= set(v.get("cost") or {}) for v in vs),
        "failure codes": bool(vs) and all(v.get("failure_codes") for v in vs),
        "retirement criteria": bool((s.get("retirement") or {}).get("criteria")),
    }


def validate_submission(reg):
    out = []
    ids = [s.get("id") for s in reg.get("skills", [])]
    for s in reg.get("skills", []):
        missing = [k for k, ok in entry_answers(s).items() if not ok]
        if missing:
            out.append(("W1", f"{s.get('id')}: does not answer {', '.join(missing)}"))
        for v in s.get("versions") or []:
            for dep in v.get("dependencies", []):
                if "skill" in dep and dep["skill"] not in ids:
                    out.append(("W2", f"{s['id']} {v.get('version')}: depends on unregistered {dep['skill']}"))
            for f in v.get("failure_codes") or []:
                if not f.get("consumer_action") or not f.get("escalate_to"):
                    out.append(("W3", f"{s['id']} {v.get('version')} {f.get('code')}: code without consumer action"))
            p = v.get("permissions") or {}
            if (p.get("write") or p.get("external")) and not v.get("side_effects"):
                out.append(("W4", f"{s['id']} {v.get('version')}: writes or calls out, no side effect declared"))
        for a in s.get("approvals") or []:
            if a.get("approved_by") and any(r.get("owner") == a["approved_by"] for r in s.get("owner_history", [])):
                out.append(("W5", f"{a.get('id')}: approver {a['approved_by']} also owns {s['id']}"))
            if (s.get("retirement") or {}).get("date") and a.get("expires", "") > s["retirement"]["date"]:
                out.append(("W6", f"{a.get('id')}: expires after the retirement date of {s['id']}"))
        hist = sorted(s.get("owner_history") or [], key=lambda r: r["from"])
        for a, b in zip(hist, hist[1:]):
            if a.get("to") is None or a["to"] >= b["from"]:
                out.append(("W7", f"{s['id']}: ownership rows from {a['from']} and {b['from']} overlap or leave no end"))
    return out


def flawed_variants(reg):
    a = copy.deepcopy(reg)  # spreadsheet habit: one 'owner' column, no deputy, no history
    a["skills"][2]["owner_history"] = [{"from": "2026-04-01", "to": None, "owner": "P-03", "deputy": None}]
    b = copy.deepcopy(reg)  # commentary generator with failure codes but no actions, cost without unit
    for v in b["skills"][2]["versions"]:
        v["failure_codes"] = [{"code": f["code"], "meaning": f["meaning"]} for f in v["failure_codes"]]
        v["cost"] = {"per_call": v["cost"]["per_call"]}
    c = copy.deepcopy(reg)  # owner approves own skill; model version hides its external call
    c["skills"][1]["approvals"][2]["approved_by"] = "P-03"
    c["skills"][2]["versions"][2]["side_effects"] = []
    c["skills"][2]["versions"][1]["side_effects"] = []
    return {"no_deputy": a, "silent_failures": b, "self_approval_and_hidden_call": c}


def render(reg, people):
    nm = {p["id"]: p["name"] for p in people}
    L = [f"# Work product: software registry {reg['registry_id']} (snapshot {reg['snapshot']})", "",
         "Synthetic teaching artefact. Amounts in CU.", ""]
    for s in reg["skills"]:
        cur = s["owner_history"][-1]
        L += [f"## {s['id']} {s['name']}", "", f"- Purpose: {s['purpose']}",
              f"- Owner: {nm[cur['owner']]} ({cur['owner']}), deputy {nm[cur['deputy']]} ({cur['deputy']}), from {cur['from']}",
              f"- Retirement: {s['retirement']['date']}; criteria: " + "; ".join(s["retirement"]["criteria"]), "",
              "| Version | Status | Inputs | Reads | Writes | External | Side effects | Failure codes | Cost (CU) |",
              "|---|---|---|---|---|---|---|---|---|"]
        for v in s["versions"]:
            L.append(f"| {v['version']} | {v['status']} | {', '.join(v['inputs'])} | {', '.join(v['permissions']['read']) or '-'} | "
                     f"{', '.join(v['permissions']['write']) or '-'} | {', '.join(v['permissions']['external']) or '-'} | "
                     f"{'; '.join(v['side_effects']) or 'none'} | {', '.join(f['code'] for f in v['failure_codes'])} | "
                     f"{v['cost']['per_call']} per call + {v['cost']['fixed_per_month']} per month |")
        L += ["", "| Approval | Consumer | Version | Approver | From | Expires |", "|---|---|---|---|---|---|"]
        for a in s["approvals"]:
            L.append(f"| {a['id']} | {a['consumer']} | {a['version']} | {nm[a['approved_by']]} | {a['from']} | {a['expires']} |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    reg = json.loads((HERE / "registry.json").read_text())
    people = json.loads((HERE / "people.json").read_text())["people"]
    res = {"reference": validate_submission(reg)}
    for k, v in flawed_variants(reg).items():
        res[k] = validate_submission(v)
    (HERE / "work_product_check.json").write_text(json.dumps(res, indent=1))
    (HERE / "software_registry_work_product.md").write_text(render(reg, people))
    for k, v in res.items():
        print(k, v)
