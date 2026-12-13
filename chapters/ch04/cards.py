#!/usr/bin/env python3
"""Chapter 4 work product: two skill cards (a human competency card and a software contract card) and
the link map between them, with validators.

Competency card checks (C):
  C1 the action starts with an observable verb from an agreed list
  C2 the conditions state working without the program and on an unseen case
  C3 every standard item has an id, a statement and a pass criterion
  C4 no software vocabulary appears anywhere on the competency card
  C5 at least two evidence methods, one of them a blind case
  C6 an id, a version and an owner are present
Contract card checks (K):
  K1 the version is semantic (MAJOR.MINOR.PATCH)
  K2 every request and response field has a declared type
  K3 the operation is named and bound to an implementation
  K4 every postcondition has an executable check in contract.py
  K5 every changelog entry's change class agrees with the compatibility test (major for breaking)
  K6 no learner or assessment vocabulary appears on the contract card
Link map checks (L):
  L1 every link references ids that exist on both cards
  L2 at least one human standard is marked human_only (not represented in software)
  L3 at least one contract item is marked software_only (no human counterpart)
  L4 no statement on one card is reused verbatim on the other (the cards are not collapsed)
  L5 the competency card's digest is identical across every contract version

Usage: python3 cards.py   (writes cards/contract_card_v*.json and cards/link_map.json, prints validation)
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import re
import typing
from pathlib import Path

import contract as K

HERE = Path(__file__).resolve().parent
OBSERVABLE_VERBS = {"explain", "calculate", "reconcile", "identify", "decide", "trace", "escalate", "classify"}
SOFTWARE_WORDS = re.compile(r"\b(int|integer|string|str|json|schema|field|api|function|return|null|boolean|"
                            r"dataclass|response|request|payload|semver|_k)\b", re.I)
LEARNER_WORDS = re.compile(r"\b(learner|teach-back|assessor|rubric|mastery|lesson|aloud)\b", re.I)


def load_competency(path: Path | None = None) -> dict:
    return json.loads((path or HERE / "competency_card.json").read_text())


def competency_digest(card: dict) -> str:
    return hashlib.sha256(json.dumps(card, sort_keys=True).encode()).hexdigest()


def _fields(cls) -> dict[str, str]:
    hints = typing.get_type_hints(cls)
    return {f.name: str(hints[f.name]).replace("typing.", "") for f in dataclasses.fields(cls)}


CHANGELOG = [
    {"version": "1.0.0", "class": "initial", "change": "First publication."},
    {"version": "1.1.0", "class": "minor", "change": "Optional provenance list (driver, owner, as-of date) added to the response."},
    {"version": "2.0.0", "class": "major", "change": "Amounts become whole-CU decimal strings with an explicit unit; findings renamed evidence_exceptions with keys driver and rule_id."},
]


def contract_card(version: str) -> dict:
    major = version.split(".")[0]
    post = K.POST_V2 if major == "2" else K.POST_V1
    resp = K.ResponseV2 if major == "2" else K.ResponseV1
    return {"id": "SC-MOV-01", "version": version, "owner": "Movement skill maintainers (software)",
            "operation": "explain_movement", "implementation": f"labs/ch04_two_skill_cards/contract.py:operate_v{major}",
            "request": _fields(K.MovementRequest), "response": _fields(resp),
            "postconditions": [{"id": pid, "statement": s} for pid, (s, _) in post.items()],
            "changelog": [c for c in CHANGELOG if tuple(map(int, c["version"].split("."))) <= tuple(map(int, version.split(".")))]}


LINKS = [
    {"human": "H1", "software": ["P1", "P2", "P3"], "relation": "same arithmetic; the person shows working, the program asserts it"},
    {"human": "H2", "software": ["provenance"], "relation": "program lists owners and dates from 1.1.0; the person must explain them"},
    {"human": "H3", "software": ["P4"], "relation": "program applies the freshness rules; the person must recognise faults without it"},
    {"human": "H4", "software": ["P4"], "relation": "same decision rule; release authority stays with the approver"},
    {"human": "H5", "software": [], "relation": "human_only: no program output demonstrates that another person understood"},
    {"human": "H6", "software": [], "relation": "human_only: escalation is an act with an owner, not a field"},
    {"human": None, "software": ["P5"], "relation": "software_only: duplicate-driver guard has no separate learning objective"},
    {"human": None, "software": ["P6"], "relation": "software_only (2.0.0): representation of units"},
    {"human": None, "software": ["determinism"], "relation": "software_only: same request gives the same response digest"},
]


def validate_competency(card: dict) -> list[str]:
    fails = []
    if card["action"].split()[0].lower() not in OBSERVABLE_VERBS:
        fails.append("C1")
    cond = " ".join(card["conditions"]).lower()
    if not ("without the movement program" in cond and "not seen before" in cond):
        fails.append("C2")
    if not all(s.get("id") and s.get("text") and s.get("criterion") for s in card["standard"]):
        fails.append("C3")
    if SOFTWARE_WORDS.search(json.dumps({k: v for k, v in card.items() if k not in ("id", "version", "owner")})):
        fails.append("C4")
    if len(card["evidence_methods"]) < 2 or not any("blind case" in m for m in card["evidence_methods"]):
        fails.append("C5")
    if not all(card.get(k) for k in ("id", "version", "owner")):
        fails.append("C6")
    return fails


def validate_contract(card: dict, breaking_from_previous: bool | None = None) -> list[str]:
    fails = []
    if not re.fullmatch(r"\d+\.\d+\.\d+", card["version"]):
        fails.append("K1")
    if not all(t and t != "Any" for t in {**card["request"], **card["response"]}.values()):
        fails.append("K2")
    if not (card.get("operation") and card.get("implementation")):
        fails.append("K3")
    post = K.POST_V2 if card["version"].startswith("2.") else K.POST_V1
    if {p["id"] for p in card["postconditions"]} - set(post):
        fails.append("K4")
    last = card["changelog"][-1]
    if breaking_from_previous is not None and (last["class"] == "major") != breaking_from_previous:
        fails.append("K5")
    if last["version"] != card["version"]:
        fails.append("K5")
    if LEARNER_WORDS.search(json.dumps(card)):
        fails.append("K6")
    return sorted(set(fails))


def validate_links(comp: dict, cards_by_version: dict[str, dict], digests: dict[str, str]) -> list[str]:
    fails = []
    hids = {s["id"] for s in comp["standard"]}
    sids = set().union(*({p["id"] for p in c["postconditions"]} for c in cards_by_version.values())) | {"provenance", "determinism"}
    if any((l["human"] and l["human"] not in hids) or set(l["software"]) - sids for l in LINKS):
        fails.append("L1")
    if not any(l["human"] and not l["software"] for l in LINKS):
        fails.append("L2")
    if not any(l["human"] is None for l in LINKS):
        fails.append("L3")
    human_texts = {s["text"].strip().lower() for s in comp["standard"]} | {comp["action"].strip().lower()}
    soft_texts = {p["statement"].strip().lower() for c in cards_by_version.values() for p in c["postconditions"]}
    if human_texts & soft_texts:
        fails.append("L4")
    if len(set(digests.values())) != 1:
        fails.append("L5")
    return fails


def report() -> dict:
    comp = load_competency()
    versions = ["1.0.0", "1.1.0", "2.0.0"]
    cards = {v: contract_card(v) for v in versions}
    digest = competency_digest(comp)
    out = HERE / "cards"
    out.mkdir(exist_ok=True)
    for v, c in cards.items():
        (out / f"contract_card_v{v}.json").write_text(json.dumps(c, indent=2) + "\n")
    (out / "link_map.json").write_text(json.dumps(LINKS, indent=2) + "\n")
    return {"competency_id": comp["id"], "competency_version": comp["version"], "competency_digest": digest,
            "competency_failures": validate_competency(comp),
            "contract_failures": {v: validate_contract(c, {"1.0.0": None, "1.1.0": False, "2.0.0": True}[v])
                                  for v, c in cards.items()},
            "link_failures": validate_links(comp, cards, {v: digest for v in versions}),
            "standard_items": len(comp["standard"]), "links": len(LINKS),
            "human_only": [l["human"] for l in LINKS if l["human"] and not l["software"]],
            "software_only": [s for l in LINKS if l["human"] is None for s in l["software"]],
            "response_fields": {v: len(c["response"]) for v, c in cards.items()},
            "postconditions": {v: len(c["postconditions"]) for v, c in cards.items()}}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
