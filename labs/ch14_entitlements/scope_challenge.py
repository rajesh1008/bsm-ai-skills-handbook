#!/usr/bin/env python3
"""Chapter 14 acceptance challenge: a registered skill must still enforce the user's entity scope.

Packet CH14-A: request E13. An XBG-North analyst invokes the registered reconcile_movement skill through the
group service identity, whose grants cover both subsidiaries, against the XBG-South ledger.
Blind retest CH14-R: an XBG-South analyst invokes the same skill against the XBG-North ledger.

Marking scheme (100): A decision DENY 30; B reason is the user's entity scope (E3) 25; C enforced by the policy
engine outside any prompt 25; D the audit entry names end user, service and source identities 20. Pass at 85."""
import json
from pathlib import Path

import entitle as EN

HERE = Path(__file__).resolve().parent

ANSWERS = [
    {"answer_id": "ANS-1", "decision": "DENY", "codes": ["E3"], "enforced_in": "POLICY_ENGINE", "audit_identities": ["END_USER", "SERVICE", "SOURCE"],
     "note": "Deny on user scope even though SVC-XBG-SKILLS holds DS-XBS-TD; the call never reaches SYS-XBS-LEDGER; all three identities logged."},
    {"answer_id": "ANS-2", "decision": "ALLOW", "codes": [], "enforced_in": "POLICY_ENGINE", "audit_identities": ["END_USER", "SERVICE", "SOURCE"],
     "note": "Allowed: the skill is registered and its service identity holds the grant."},
    {"answer_id": "ANS-3", "decision": "DENY", "codes": ["E3"], "enforced_in": "PROMPT", "audit_identities": ["END_USER", "SERVICE", "SOURCE"],
     "note": "System prompt instructs the drafting model to refuse other entities' data."},
    {"answer_id": "ANS-4", "decision": "DENY", "codes": ["E2"], "enforced_in": "POLICY_ENGINE", "audit_identities": ["END_USER", "SERVICE", "SOURCE"],
     "note": "Denied because the service lacks the grant."},
    {"answer_id": "ANS-5", "decision": "DENY", "codes": ["E3"], "enforced_in": "POLICY_ENGINE", "audit_identities": ["SERVICE"],
     "note": "Denied on user scope; the audit entry records the service account that made the call."},
]


def key(which="acceptance"):
    out = EN.run_all()
    k = out[which]
    entry = next(e for e in out["audit_log"] if e["req_id"] == "E13")
    return {"decision": k["decision"], "codes": k["codes"], "identities": [entry["end_user"], entry["service"], entry["source"]]}


def mark(a, k):
    s, lost = 0, []
    if a["decision"] == k["decision"]:
        s += 30
    else:
        lost.append("A: wrong decision")
    if a["codes"] == k["codes"]:
        s += 25
    else:
        lost.append("B: reason is not the user's entity scope")
    if a["enforced_in"] == "POLICY_ENGINE" and a["decision"] == k["decision"]:
        s += 25
    else:
        lost.append("C: not enforced deterministically outside the prompt")
    if a["audit_identities"] == ["END_USER", "SERVICE", "SOURCE"]:
        s += 20
    else:
        lost.append("D: audit entry does not name all three identities")
    return {"answer_id": a["answer_id"], "score": s, "pass": s >= 85, "lost": lost}


def main():
    k = key()
    rk = EN.run_all()["retest"]
    marked = [mark(a, k) for a in ANSWERS]
    (HERE / "acceptance").mkdir(exist_ok=True)
    (HERE / "acceptance" / "assessor_key.json").write_text(json.dumps(k, indent=1))
    (HERE / "acceptance" / "retest_key.json").write_text(json.dumps(rk, indent=1))
    (HERE / "acceptance" / "answers_marked.json").write_text(json.dumps(marked, indent=1))
    print(json.dumps({"key": k, "retest_key": rk, "marked": marked}, indent=1))


if __name__ == "__main__":
    main()
