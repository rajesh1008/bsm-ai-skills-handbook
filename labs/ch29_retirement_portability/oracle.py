#!/usr/bin/env python3
"""Independent oracle for Chapter 29. Reads fixtures JSON only and imports no lab code.

Recomputes fallback accuracy and minutes, the dependency closure (breadth-first from the retired id over a
reversed edge map), the held-out comparison and the recognition classes using its own decision table."""
import json
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
J = lambda n: json.loads((FX / n).read_text())

fb = J("fallback_attempts.json")
age = {o["operator"]: o["days_since_manual_practice"] for o in fb["operators"]}
T = J("timeline.json")
out = {"fallback": {}}
for inst in ("DOM", "XBG", "DCB"):
    rows = [a for a in fb["attempts"] if a["institution"] == inst]
    ok = [a["bridge_total"] - a["movement_key"] == 0 and not any(s == "SRC-STALE" for s in a["sources_cited"]) for a in rows]
    rec = [o for a, o in zip(rows, ok) if age[a["operator"]] <= T["practice_threshold_days"]]
    out["fallback"][inst] = {"correct": sum(ok), "n": len(rows), "mean_minutes": round(sum(a["minutes"] for a in rows) / len(rows), 3),
                             "recent_correct": sum(rec), "recent_n": len(rec)}
bl = J("assisted_baseline.json")["attempts"]
out["baseline"] = {"correct": sum(a["bridge_total"] == a["movement_key"] for a in bl), "n": len(bl),
                   "mean_minutes": round(sum(a["minutes"] for a in bl) / len(bl), 3)}

reg = J("artefacts.json")
rev = defaultdict(set)
for a in reg["artefacts"]:
    for d in a["deps"]:
        rev[reg["aliases"].get(d, d)].add(a["id"])
for t in reg["traffic"]:
    rev[reg["aliases"].get(t["target"], t["target"])].add(t["caller"])
seen, q = set(), deque([reg["retired"]])
while q:
    cur = q.popleft()
    for nxt in rev[cur]:
        if nxt not in seen:
            seen.add(nxt)
            q.append(nxt)
out["dependents"] = sorted(seen)
out["keyword_hits"] = sorted(a["id"] for a in reg["artefacts"] if any(k.lower() in a["text"].lower() for k in reg["keywords"]))

rp = J("replacement.json")
out["held_out"] = {"v31": sum(1 for h in rp["held_out"] if h["v31_residual"] == 0), "v32": sum(1 for h in rp["held_out"] if h["v32_residual"] == 0 and h["v32_movement"] == h["key_movement"]), "n": len(rp["held_out"])}

RET, NEW = rp["retired"]["id"], rp["replacement"]["id"]


def decide(item):
    p = item.get("probe") or {}
    client = item["kind"] in ("client", "package")
    table = [
        (not p, "UNVERIFIED"),
        (client and p.get("response") == "CAPABILITY_RETIRED" and p.get("fallback_shown") is True, "RECOGNISES"),
        (client and p.get("response") == "CAPABILITY_RETIRED", "ERRORS_WITHOUT_FALLBACK"),
        (client and p.get("served_by") == NEW, "RECOVERED"),
        (client and p.get("served_by") == RET, "SILENT_STALE"),
        (client, "UNVERIFIED"),
        (RET in p.get("references", []) and not p.get("obsolete_notice") and item["kind"] == "exam_item", "STALE_KEY"),
        (RET in p.get("references", []) and not p.get("obsolete_notice"), "STILL_TEACHES"),
        (bool(p.get("obsolete_notice")), "RECOGNISES"),
        (NEW in p.get("references", []), "RECOVERED"),
    ]
    for cond, label in table:
        if cond:
            return label
    return "UNVERIFIED"


out["recognition_dom"] = {p["item"]: decide(p) for p in J("probes_dom.json")}
for name in ("learner_packet.json", "retest_packet.json"):
    pf = HERE / "acceptance" / name
    if pf.exists():
        pk = json.loads(pf.read_text())
        out[pk["packet"]] = {i["item"]: decide(i) for i in pk["items"]}
(HERE / "oracle_output.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
