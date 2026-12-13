#!/usr/bin/env python3
"""Chapter 12 definition retriever: an effective-dated glossary with scope checks and ambiguity handling.

Order of operations (each a separate, inspectable step):
  1 lexical lookup  - the query term must equal the entry term or one of its aliases (normalised)
  2 metadata filter - kind DEFINITION; document APPROVED (or SUPERSEDED but effective at as_of);
                      entity equal to the query entity; as_of within the document's effective dates
  3 scope rank      - purpose match ranks above purpose-unspecified; nothing else enters the rank
  4 similarity      - token Jaccard between query text and entry text, used only to order entries
                      inside the best scope tier and never to promote across tiers
  5 decision        - RESOLVED (one entry in the best tier), FOLLOW_UP (two or more equally applicable
                      entries with different measures), NO_MATCH (nothing survives the filter)
Informational entries that match the lexical lookup are returned as warnings, never as answers.
conflicts() compares resolved definitions across entities for one term, purpose and date."""
from __future__ import annotations

import json
import re
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
STOP = {"the", "of", "for", "is", "a", "an", "and", "what", "any", "to", "by", "per", "or", "plus", "less", "means", "measured"}


def load_corpus(include_setting=False):
    c = json.loads((HERE / "corpus" / "documents.json").read_text())
    docs, entries = list(c["documents"]), list(c["entries"])
    if include_setting:
        s = json.loads((HERE / "corpus" / "setting_dcb.json").read_text())
        docs += s["documents"]; entries += s["entries"]
    return {d["doc_id"]: d for d in docs}, entries


def norm(s):
    return " ".join(re.findall(r"[a-z0-9]+", (s or "").lower()))


def tokens(s):
    return {t for t in norm(s).split() if t not in STOP}


def similarity(a, b):
    x, y = tokens(a), tokens(b)
    return round(len(x & y) / len(x | y), 4) if x | y else 0.0


def effective(doc, as_of):
    return doc["effective_from"] <= as_of and (doc["effective_to"] is None or as_of <= doc["effective_to"])


def lexical(entries, term):
    t = norm(term)
    return [e for e in entries if t == norm(e["term"]) or t in {norm(a) for a in e["aliases"]}]


def retrieve(q, docs, entries):
    trace = {"query_id": q["query_id"]}
    hits = lexical(entries, q["term"])
    trace["lexical"] = [e["def_id"] for e in hits]
    kept, rejected, warnings = [], {}, []
    for e in hits:
        d = docs[e["doc_id"]]
        why = []
        if e["kind"] != "DEFINITION" or d["doc_type"] == "REPORT":
            why.append("not a definition")
        if d["status"] == "INFORMATIONAL":
            why.append("informational, not approved")
        if e["entity"] != q["entity"]:
            why.append(f"entity {e['entity']}")
        if not effective(d, q["as_of"]):
            why.append("not effective at as_of")
        if why:
            rejected[e["def_id"]] = why
            if d["status"] == "INFORMATIONAL" and e["kind"] == "DEFINITION" and e["entity"] == q["entity"] and effective(d, q["as_of"]):
                warnings.append({"def_id": e["def_id"], "doc_id": d["doc_id"], "warning": "unapproved text gives a different meaning; route to the policy owner"})
        else:
            kept.append(e)
    trace["rejected"] = rejected

    def tier(e):
        if q["purpose"] is None:
            return 1
        return 0 if e["purpose"] == q["purpose"] else 9
    ranked = sorted(((tier(e), -similarity(q["text"], e["text"]), e["def_id"], e) for e in kept if tier(e) < 9),
                    key=lambda r: (r[0], r[1], r[2]))
    trace["ranked"] = [{"def_id": r[2], "tier": r[0], "similarity": -r[1]} for r in ranked]
    trace["warnings"] = warnings
    if not ranked:
        trace.update(decision="NO_MATCH", answer=None,
                     follow_up=f"No approved definition of '{q['term']}' is effective for {q['entity']} on {q['as_of']}; ask the entity's policy owner.")
        return trace
    best = [r for r in ranked if r[0] == ranked[0][0]]
    measures = {json.dumps(r[3]["measure"], sort_keys=True) for r in best}
    if len(best) > 1 and len(measures) > 1:
        trace.update(decision="FOLLOW_UP", answer=None, candidates=[r[2] for r in best],
                     follow_up="Two or more approved definitions apply equally; state the purpose: " + ", ".join(sorted(r[3]["purpose"] for r in best)) + ".")
        return trace
    e = best[0][3]
    d = docs[e["doc_id"]]
    trace.update(decision="RESOLVED", answer={"def_id": e["def_id"], "doc_id": d["doc_id"], "title": d["title"], "version": d["version"],
                                              "entity": e["entity"], "purpose": e["purpose"], "effective_from": d["effective_from"],
                                              "effective_to": d["effective_to"], "measure": e["measure"]})
    return trace


def naive(q, entries):
    """Text similarity alone over every entry: the baseline the chapter argues against."""
    best = sorted(entries, key=lambda e: (-similarity(q["text"], e["text"]), e["def_id"]))[0]
    return {"def_id": best["def_id"], "similarity": similarity(q["text"], best["text"])}


def exposure(measure, fac):
    if measure is None:
        return None
    v = Decimal(fac["drawn"]) + Decimal(measure["undrawn_factor"]) * Decimal(fac["undrawn"])
    v -= {"gross": Decimal(0), "net_eligible": Decimal(fac["eligible_collateral"]), "net_all": Decimal(fac["all_collateral"]),
          "net_pledged_shares": Decimal(fac["pledged_shares"])}[measure["collateral"]]
    return str(v.quantize(Decimal(1)))


def conflicts(term, purpose, as_of, entities, docs, entries, fac=None):
    res = {}
    for ent in entities:
        r = retrieve({"query_id": f"C-{ent}", "term": term, "entity": ent, "purpose": purpose, "as_of": as_of, "text": term}, docs, entries)
        res[ent] = r["answer"]
    found = []
    ents = [e for e in entities if res[e]]
    for i in range(len(ents)):
        for j in range(i + 1, len(ents)):
            a, b = res[ents[i]], res[ents[j]]
            diff = sorted(k for k in a["measure"] if a["measure"][k] != b["measure"][k])
            if diff:
                c = {"entities": [ents[i], ents[j]], "def_ids": [a["def_id"], b["def_id"]], "fields": diff,
                     "values": {k: [a["measure"][k], b["measure"][k]] for k in diff}}
                if fac:
                    c["facility"] = fac["facility_id"]
                    c["exposure"] = [exposure(a["measure"], fac), exposure(b["measure"], fac)]
                found.append(c)
    return {"status": "CONFLICT" if found else ("NO_CONFLICT" if len(ents) == len(entities) else "INCOMPLETE"),
            "resolved": {k: (v["def_id"] if v else None) for k, v in res.items()}, "conflicts": found}


def run_all():
    docs, entries = load_corpus(include_setting=True)
    base_docs, base_entries = load_corpus()
    q = json.loads((HERE / "corpus" / "queries.json").read_text())
    facs = {f["facility_id"]: f for f in q["facilities"]}
    out = {"queries": {}, "naive": {}, "exposure_F01": {}, "exposure_F03": {}}
    for x in q["queries"]:
        out["queries"][x["query_id"]] = retrieve(x, docs, entries)
        out["naive"][x["query_id"]] = naive(x, base_entries if x["entity"] != "DCB" else entries)
    for e in entries:
        out["exposure_F01"][e["def_id"]] = exposure(e["measure"], facs["F-01"])
    out["exposure_F03"]["DEF-DCB-MEXP-v1"] = exposure(entries[-1]["measure"], facs["F-03"])
    p, r = q["packet"], q["retest"]
    out["packet"] = conflicts(p["term"], p["purpose"], p["as_of"], p["entities"], docs, entries, facs[p["facility_id"]])
    out["retest"] = conflicts(r["term"], r["purpose"], r["as_of"], r["entities"], docs, entries, facs[r["facility_id"]])
    out["three_entities"] = conflicts("exposure", "CREDIT_LIMIT", "2026-11-30", ["DOM", "XBG-N", "DCB"], docs, entries, facs["F-01"])
    out["same_entity_check"] = conflicts("exposure", "CREDIT_LIMIT", "2026-11-30", ["DOM", "DOM"], docs, entries)
    return out


if __name__ == "__main__":
    out = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1))
    for k, t in out["queries"].items():
        print(k, t["decision"], (t["answer"] or {}).get("def_id"), t.get("candidates"), "lex", len(t["lexical"]),
              "ranked", t["ranked"], "warn", [w["def_id"] for w in t["warnings"]], "naive", out["naive"][k])
    print("F01", out["exposure_F01"], "F03", out["exposure_F03"])
    print("packet", out["packet"]); print("retest", out["retest"]); print("three", out["three_entities"]); print("same", out["same_entity_check"])
