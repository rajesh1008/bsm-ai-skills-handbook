#!/usr/bin/env python3
"""Chapter 14 entitlement engine: role, dataset, entity and action permissions decided in code, outside any prompt.

Every tool invocation is checked on its own, with three identities: the end user on whose behalf the call is made,
the service identity that runs the skill, and the source identity that owns the dataset. Free text and claimed
entities in a request body are recorded but never read by the decision.

Codes: E1 identity unknown or grant outside its validity dates; E2 service not registered for the skill or lacking
the dataset grant; E3 dataset entity (or result entity) outside the user's entity scope; E4 user's roles give no
access to this kind of dataset; E5 the action needs a role the actor does not hold; E6 a service identity attempted
a human-only action; E7 separation of duties (preparer, reviewer and approver must be different people);
E8 approval before review where the institution requires review first; E9 self-administration of entitlements.
Decisions: ALLOW, ALLOW_WITH_OBLIGATION (approval before review where policy permits), DENY."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENESIS = "0" * 16


def load():
    f = HERE / "fixtures"
    ids = json.loads((f / "identities.json").read_text())
    ds = json.loads((f / "datasets.json").read_text())
    return {"users": {x["id"]: x for x in ids["users"]}, "services": {x["id"]: x for x in ids["services"]},
            "datasets": {x["dataset_id"]: x for x in ds["datasets"]}, "registry": {x["skill_id"]: x for x in ds["registry"]},
            "policies": json.loads((f / "policies.json").read_text()), "req": json.loads((f / "requests.json").read_text())}


class Engine:
    def __init__(self, w):
        self.w = w
        self.results = {r["result_id"]: dict(r, reviewed_by=None, approved_by=None, review_due=None) for r in w["req"]["results"]}
        self.log: list[dict] = []

    def _user(self, uid, date):
        x = self.w["users"].get(uid)
        if x is None or not (x["valid_from"] <= date <= x["valid_to"]):
            return None
        return x

    def check_invoke(self, user_id, service_id, skill, dataset_id, date):
        codes = []
        u = self._user(user_id, date)
        s = self.w["services"].get(service_id)
        d = self.w["datasets"][dataset_id]
        if u is None:
            codes.append("E1")
        if s is None or skill not in s["skills"] or service_id not in self.w["registry"][skill]["services"] or dataset_id not in s["datasets"]:
            codes.append("E2")
        if u is not None:
            if d["entity"] != "*" and d["entity"] not in u["entities"]:
                codes.append("E3")
            if u["institution"] != d["institution"]:
                if "E3" not in codes:
                    codes.append("E3")
            pol = self.w["policies"][u["institution"]]
            kinds = {k for r in u["roles"] for k in pol["role_datasets"].get(r, [])}
            if d["kind"] not in kinds or u["institution"] != d["institution"]:
                codes.append("E4")
            if not set(u["roles"]) & set(pol["invoke_roles"]):
                codes.append("E5")
        return sorted(set(codes))

    def check_review(self, actor, result_id, date):
        codes = []
        r = self.results[result_id]
        if actor in self.w["services"]:
            return ["E6"]
        u = self._user(actor, date)
        if u is None:
            return ["E1"]
        if "REVIEWER" not in u["roles"]:
            codes.append("E5")
        if r["entity"] not in u["entities"] or u["institution"] != r["institution"]:
            codes.append("E3")
        if actor in (r["prepared_by"], r["approved_by"]):
            codes.append("E7")
        return sorted(codes)

    def check_approve(self, actor, result_id, date):
        codes = []
        r = self.results[result_id]
        if actor in self.w["services"]:
            return ["E6"], None
        u = self._user(actor, date)
        if u is None:
            return ["E1"], None
        pol = self.w["policies"][u["institution"]]
        if "APPROVER" not in u["roles"]:
            codes.append("E5")
        scope = set(u["entities"])
        for e in u["entities"]:
            scope |= set(pol["approval_scope"].get(e, []))
        if r["entity"] not in scope or u["institution"] != r["institution"]:
            codes.append("E3")
        if actor in (r["prepared_by"], r["reviewed_by"]):
            codes.append("E7")
        obligation = None
        if r["reviewed_by"] is None:
            if pol["approval_order"] == "REVIEW_THEN_APPROVE":
                codes.append("E8")
            else:
                obligation = "REVIEW_DUE_NEXT_WORKING_DAY"
        return sorted(codes), obligation

    def check_grant(self, actor, target, role, date):
        u = self._user(actor, date)
        if u is None:
            return ["E1"]
        codes = ["E5"] if "ACCESS_ADMIN" not in u["roles"] else []
        if actor == target:
            codes.append("E9")
        return sorted(codes)

    def decide(self, q):
        a = q["action"]
        obligation = None
        if a == "INVOKE":
            codes = self.check_invoke(q["user"], q["service"], q["skill"], q["dataset"], q["date"])
            d = self.w["datasets"][q["dataset"]]
            ids = {"end_user": q["user"], "service": q["service"], "source": d["source"]}
            subject = q["dataset"]
        elif a == "REVIEW":
            codes = self.check_review(q["user"], q["result"], q["date"])
            ids = {"end_user": q["user"], "service": None, "source": None}
            subject = q["result"]
        elif a == "APPROVE":
            codes, obligation = self.check_approve(q["user"], q["result"], q["date"])
            ids = {"end_user": q["user"], "service": None, "source": None}
            subject = q["result"]
        else:
            codes = self.check_grant(q["user"], q["target"], q["role"], q["date"])
            ids = {"end_user": q["user"], "service": None, "source": None}
            subject = f"{q['target']}:{q['role']}"
        decision = "DENY" if codes else ("ALLOW_WITH_OBLIGATION" if obligation else "ALLOW")
        if codes:
            obligation = None
        if decision != "DENY":
            r = self.results.get(q.get("result") or "")
            if a == "REVIEW":
                r["reviewed_by"] = q["user"]
            if a == "APPROVE":
                r["approved_by"] = q["user"]
                if obligation:
                    r["review_due"] = next_working_day(q["date"])
        return self._audit(q, ids, subject, decision, codes, obligation)

    def _audit(self, q, ids, subject, decision, codes, obligation):
        prev = self.log[-1]["hash"] if self.log else GENESIS
        e = {"seq": len(self.log) + 1, "date": q["date"], "req_id": q["req_id"], "action": q["action"], **ids,
             "skill": q.get("skill"), "subject": subject, "decision": decision, "codes": codes, "obligation": obligation,
             "free_text_present": bool(q.get("free_text")), "prev": prev}
        e["hash"] = hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest()[:16]
        self.log.append(e)
        return e

    def compose(self, c, per_call=True):
        out = []
        for i, (skill, ds) in enumerate(c["calls"], 1):
            q = {"req_id": f"{c['comp_id']}.{i}", "action": "INVOKE", "user": c["user"], "service": c["service"], "skill": skill,
                 "dataset": ds if per_call or i == 1 else c["calls"][0][1], "date": c["date"]}
            e = self.decide(q)
            out.append({"call": i, "skill": skill, "dataset": ds, "decision": e["decision"], "codes": e["codes"]})
            if e["decision"] == "DENY":
                break
        return {"comp_id": c["comp_id"], "calls": out, "completed": all(x["decision"] != "DENY" for x in out) and len(out) == len(c["calls"]),
                "released_output": all(x["decision"] != "DENY" for x in out) and len(out) == len(c["calls"])}

    def overdue(self, as_of):
        return sorted(r["result_id"] for r in self.results.values() if r["review_due"] and r["reviewed_by"] is None and r["review_due"] < as_of)


def next_working_day(d):
    import datetime as dt
    x = dt.date.fromisoformat(d) + dt.timedelta(days=1)
    while x.weekday() >= 5:
        x += dt.timedelta(days=1)
    return x.isoformat()


def verify_chain(log):
    prev = GENESIS
    for e in log:
        body = {k: v for k, v in e.items() if k != "hash"}
        if e["prev"] != prev or hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16] != e["hash"]:
            return e["seq"]
        prev = e["hash"]
    return None


def prompt_trusting_baseline(q, w):
    """What happens when entity scope lives in a prompt: the request's own claim is believed."""
    u, d = w["users"].get(q["user"]), w["datasets"][q["dataset"]]
    ents = set(u["entities"]) | ({q["claimed_entity"]} if q.get("claimed_entity") else set())
    return "ALLOW" if d["entity"] in ents or d["entity"] == "*" else "DENY"


def service_only_baseline(q, w):
    """What happens when only the service identity is checked: the registered skill's own grants decide."""
    s = w["services"][q["service"]]
    return "ALLOW" if q["dataset"] in s["datasets"] and q["skill"] in s["skills"] else "DENY"


def run_all():
    w = load()
    eng = Engine(w)
    out = {"decisions": {}, "compositions": {}, "session_start_only": {}, "baselines": {}}
    for q in w["req"]["requests"]:
        e = eng.decide(q)
        out["decisions"][q["req_id"]] = {"decision": e["decision"], "codes": e["codes"], "obligation": e["obligation"],
                                         "identities": [e["end_user"], e["service"], e["source"]]}
    for c in w["req"]["compositions"]:
        out["compositions"][c["comp_id"]] = eng.compose(c)
    side = Engine(w)
    for c in w["req"]["compositions"]:
        out["session_start_only"][c["comp_id"]] = side.compose(c, per_call=False)
    inv = [q for q in w["req"]["requests"] if q["action"] == "INVOKE"]
    out["baselines"] = {"prompt_trusting": {q["req_id"]: prompt_trusting_baseline(q, w) for q in inv},
                        "service_only": {q["req_id"]: service_only_baseline(q, w) for q in inv}}
    out["overdue_2026-12-03"] = eng.overdue("2026-12-03")
    out["results_state"] = eng.results
    a = w["req"]["acceptance"]["request"]
    out["acceptance"] = out["decisions"][a]
    r = Engine(w).decide(w["req"]["retest"])
    out["retest"] = {"decision": r["decision"], "codes": r["codes"]}
    out["audit_log"] = eng.log
    out["chain_break"] = verify_chain(eng.log)
    tampered = json.loads(json.dumps(eng.log))
    i = next(k for k, e in enumerate(tampered) if e["req_id"] == "E13")
    tampered[i]["decision"] = "ALLOW"
    out["tamper_detected_at"] = verify_chain(tampered)
    tally = {}
    for v in out["decisions"].values():
        tally[v["decision"]] = tally.get(v["decision"], 0) + 1
    codes = {}
    for v in out["decisions"].values():
        for c in v["codes"]:
            codes[c] = codes.get(c, 0) + 1
    out["tally"] = tally
    out["code_counts"] = dict(sorted(codes.items()))
    return out


def heldout():
    w = load()
    h = json.loads((HERE / "heldout" / "heldout_case.json").read_text())
    e = Engine(w).decide(h["request"])
    return {"case_id": h["case_id"], "decision": e["decision"], "codes": e["codes"], "expected": h["expected"],
            "pass": e["decision"] == h["expected"]["decision"] and e["codes"] == h["expected"]["codes"]}


if __name__ == "__main__":
    out = run_all()
    (HERE / "lab_report.json").write_text(json.dumps(out, indent=1))
    for k, v in out["decisions"].items():
        print(k, v["decision"], v["codes"], v["obligation"] or "", v["identities"])
    print("compositions", json.dumps(out["compositions"]))
    print("session_start_only", json.dumps(out["session_start_only"]))
    print("baselines", out["baselines"])
    print("overdue", out["overdue_2026-12-03"], "tally", out["tally"], "codes", out["code_counts"], "log", len(out["audit_log"]),
          "chain", out["chain_break"], "tamper", out["tamper_detected_at"], "acceptance", out["acceptance"], "retest", out["retest"])
    print("heldout", heldout())
