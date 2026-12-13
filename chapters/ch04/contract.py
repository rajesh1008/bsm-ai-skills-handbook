#!/usr/bin/env python3
"""Chapter 4 lab: the software skill card as a versioned contract.

The operation is the Chapter 1 movement skill (bsm_skills.movement.explain_movement, the typed software
pathway). This module wraps it in three published versions of a contract:

  1.0.0  typed request (line, case, dates); response amounts are integers in CU thousands; exceptions in
         a list called "findings"
  1.1.0  additive and backward compatible: an optional "provenance" list is added to the response
  2.0.0  breaking: amounts become decimal strings in whole CU with an explicit unit, and "findings" is
         renamed "evidence_exceptions" with keys "driver" and "rule_id"

Each version declares postconditions as executable checks. adapt_v2_to_v1() maps a 2.0.0 response back
to 1.0.0 so that regression can prove the operation's meaning did not change.

Usage: python3 contract.py   (runs all Chapter 1 cases under every version and prints a summary)
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Callable, Literal

from bsm_skills.movement import explain_movement

ROOT = Path(__file__).resolve().parents[2]
CH01 = ROOT / "labs" / "ch01_two_million_movement"
CASES = sorted(p.name for p in (CH01 / "cases").iterdir() if p.is_dir())
Verdict = Literal["RELEASABLE", "NOT_RELEASABLE"]


@dataclass(frozen=True)
class MovementRequest:
    line_id: str
    case_id: str
    opening_date: date
    closing_date: date

    def validate(self) -> None:
        if not re.fullmatch(r"[A-Z][A-Z0-9_]+", self.line_id):
            raise ValueError("line_id must be an upper-case identifier")
        if not re.fullmatch(r"[a-z0-9_]+", self.case_id):
            raise ValueError("case_id must be a lower-case identifier")
        if not self.opening_date < self.closing_date:
            raise ValueError("opening_date must precede closing_date")


@dataclass
class ResponseV1:
    contract_version: str
    case_id: str
    line_id: str
    opening_balance_k: int
    closing_balance_k: int
    movement_k: int
    explained_k: int
    residual_k: int
    drivers: list[dict]
    findings: list[dict]
    comparability_failures: list[str]
    verdict: Verdict
    provenance: list[dict] | None = None


@dataclass
class ResponseV2:
    contract_version: str
    case_id: str
    line_id: str
    unit: Literal["CU"]
    opening_balance: str
    closing_balance: str
    movement: str
    explained: str
    residual: str
    drivers: list[dict]
    evidence_exceptions: list[dict]
    comparability_failures: list[str]
    verdict: Verdict
    provenance: list[dict] = field(default_factory=list)


def request_for(case_id: str) -> MovementRequest:
    doc = json.loads((CH01 / "cases" / case_id / "evidence.json").read_text())
    return MovementRequest(doc["line_id"], case_id, date.fromisoformat(doc["opening_date"]),
                           date.fromisoformat(doc["closing_date"]))


def _run(req: MovementRequest, drop_rules: frozenset[str] = frozenset()):
    req.validate()
    r = explain_movement(CH01, req.case_id)
    if (r.bridge.line_id, r.bridge.opening_date, r.bridge.closing_date) != (req.line_id, req.opening_date, req.closing_date):
        raise ValueError("request does not match the case on file")
    findings = [f for f in r.findings if f.rule not in drop_rules]
    return r, findings


def _verdict(residual: int, findings: list, comp: list) -> Verdict:
    return "RELEASABLE" if residual == 0 and not findings and not comp else "NOT_RELEASABLE"


def operate_v1(req: MovementRequest, minor: int = 0) -> ResponseV1:
    r, findings = _run(req)
    b = r.bridge
    return ResponseV1(f"1.{minor}.0", req.case_id, b.line_id, b.opening_balance, b.closing_balance, b.movement,
                      b.explained, b.residual, [{"code": l.driver_code, "amount_k": l.amount} for l in b.lines],
                      [{"driver_code": f.driver_code, "rule": f.rule} for f in findings], list(r.comparability_failures),
                      _verdict(b.residual, findings, r.comparability_failures),
                      [{"driver_code": p["driver_code"], "owner": p["owner"], "as_of_date": p["as_of_date"]}
                       for p in r.provenance] if minor >= 1 else None)


def _cu(k: int) -> str:
    return str(Decimal(k) * 1000)


def operate_v2(req: MovementRequest, drop_rules: frozenset[str] = frozenset()) -> ResponseV2:
    r, findings = _run(req, drop_rules)
    b = r.bridge
    return ResponseV2("2.0.0", req.case_id, b.line_id, "CU", _cu(b.opening_balance), _cu(b.closing_balance),
                      _cu(b.movement), _cu(b.explained), _cu(b.residual),
                      [{"code": l.driver_code, "amount": _cu(l.amount)} for l in b.lines],
                      [{"driver": f.driver_code, "rule_id": f.rule} for f in findings], list(r.comparability_failures),
                      _verdict(b.residual, findings, r.comparability_failures),
                      [{"driver_code": p["driver_code"], "owner": p["owner"], "as_of_date": p["as_of_date"]}
                       for p in r.provenance])


def adapt_v2_to_v1(v2: ResponseV2) -> ResponseV1:
    k = lambda s: int(Decimal(s) / 1000)  # noqa: E731
    return ResponseV1("1.0.0", v2.case_id, v2.line_id, k(v2.opening_balance), k(v2.closing_balance), k(v2.movement),
                      k(v2.explained), k(v2.residual), [{"code": d["code"], "amount_k": k(d["amount"])} for d in v2.drivers],
                      [{"driver_code": e["driver"], "rule": e["rule_id"]} for e in v2.evidence_exceptions],
                      list(v2.comparability_failures), v2.verdict)


# Postconditions: id -> (statement, check). Each check takes the response and returns True or False.
POST_V1: dict[str, tuple[str, Callable[[ResponseV1], bool]]] = {
    "P1": ("movement_k equals closing_balance_k minus opening_balance_k",
           lambda r: r.movement_k == r.closing_balance_k - r.opening_balance_k),
    "P2": ("explained_k equals the sum of drivers[].amount_k", lambda r: r.explained_k == sum(d["amount_k"] for d in r.drivers)),
    "P3": ("residual_k equals movement_k minus explained_k", lambda r: r.residual_k == r.movement_k - r.explained_k),
    "P4": ("verdict is RELEASABLE if and only if residual_k is 0 and findings and comparability_failures are empty",
           lambda r: (r.verdict == "RELEASABLE") == (r.residual_k == 0 and not r.findings and not r.comparability_failures)),
    "P5": ("every driver code appears at most once in drivers",
           lambda r: len({d["code"] for d in r.drivers}) == len(r.drivers)),
}
POST_V2: dict[str, tuple[str, Callable[[ResponseV2], bool]]] = {
    "P1": ("movement equals closing_balance minus opening_balance, in CU",
           lambda r: Decimal(r.movement) == Decimal(r.closing_balance) - Decimal(r.opening_balance)),
    "P2": ("explained equals the sum of drivers[].amount", lambda r: Decimal(r.explained) == sum(Decimal(d["amount"]) for d in r.drivers)),
    "P3": ("residual equals movement minus explained", lambda r: Decimal(r.residual) == Decimal(r.movement) - Decimal(r.explained)),
    "P4": ("verdict is RELEASABLE if and only if residual is 0 and evidence_exceptions and comparability_failures are empty",
           lambda r: (r.verdict == "RELEASABLE") == (Decimal(r.residual) == 0 and not r.evidence_exceptions and not r.comparability_failures)),
    "P5": ("every driver code appears at most once in drivers",
           lambda r: len({d["code"] for d in r.drivers}) == len(r.drivers)),
    "P6": ("unit is CU and every amount is a whole-CU decimal string",
           lambda r: r.unit == "CU" and all(re.fullmatch(r"-?\d+", s) for s in
                                           [r.opening_balance, r.closing_balance, r.movement, r.explained, r.residual]
                                           + [d["amount"] for d in r.drivers])),
}


def digest(obj) -> str:
    return hashlib.sha256(json.dumps(asdict(obj) if hasattr(obj, "__dataclass_fields__") else obj,
                                     sort_keys=True, default=str).encode()).hexdigest()


def check_post(resp, post) -> dict[str, bool]:
    return {pid: bool(fn(resp)) for pid, (_, fn) in post.items()}


def summary() -> dict:
    rows = []
    for c in CASES:
        req = request_for(c)
        v1, v11, v2 = operate_v1(req), operate_v1(req, minor=1), operate_v2(req)
        rows.append({"case": c, "verdict_v1": v1.verdict, "verdict_v2": v2.verdict,
                     "movement_k": v1.movement_k, "movement_v2": v2.movement,
                     "post_v1": check_post(v1, POST_V1), "post_v11": check_post(v11, POST_V1),
                     "post_v2": check_post(v2, POST_V2),
                     "v2_round_trips_to_v1": asdict(adapt_v2_to_v1(v2)) == asdict(v1),
                     "deterministic": digest(operate_v1(req)) == digest(v1),
                     "findings_v1": [f"{f['driver_code']}:{f['rule']}" for f in v1.findings]})
    return {"cases": rows}


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
