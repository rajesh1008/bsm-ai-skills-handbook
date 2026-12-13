"""Chapter 1 acceptance challenge: pin the decision and the evidence a reviewer would ask for.

pin_decision() derives the reference pin for a case from the typed skill's result, the
discovery packet and its disagreement register. grade_pin() marks a learner's pin against
an assessor key. The tool's verdict is one input to the decision, never the decision.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from bsm_skills.discovery import (approver_role, authorised_role, disagreement_register, load_packet,
                                  within_procedure_window)
from bsm_skills.movement import explain_movement

BASE_EVIDENCE = ["E-DEF", "E-COMP", "E-BRIDGE", "E-EVID", "E-VERDICT"]
EXTRA_EVIDENCE = {
    "RELEASE_AFTER_REVIEW": ["E-APPROVAL"],
    "HOLD_ESCALATE_POLICY": ["E-RULING"],
    "HOLD_ESCALATE_EVIDENCE": ["E-REEXTRACT"],
    "HOLD_SEEK_WAIVER": ["E-ATTEST", "E-WAIVER"],
    "HOLD_ESCALATE_DEFINITION": ["E-DEF-CONFIRM"],
}
EVIDENCE_GLOSSARY = {
    "E-DEF": "Line definition and version for both snapshots",
    "E-COMP": "Comparability result C1-C4",
    "E-BRIDGE": "Bridge with movement and labelled residual",
    "E-EVID": "Every evidence record: source system, owner, as-of, extracted-at, sha256, rows",
    "E-VERDICT": "Tool verdict with the rules that fired",
    "E-APPROVAL": "Second-person approval recorded under the governing approval matrix",
    "E-RULING": "Written ruling from the authorised role on which freshness window binds",
    "E-REEXTRACT": "Corrected or fresh extract, or a written attestation, from the named evidence owner",
    "E-ATTEST": "Written attestation from the evidence owner that the late extract reflects the closed period unchanged",
    "E-WAIVER": "Recorded waiver of the breached freshness rule by the role the approval matrix authorises",
    "E-DEF-CONFIRM": "Written confirmation from the definition owner of the rule change's effect",
}


def pin_decision(lab: Path, case_id: str, packet_dir: Path, decision_date: date) -> dict:
    res = explain_movement(lab, case_id)
    packet = load_packet(packet_dir)
    closing = res.bridge.closing_date
    register = disagreement_register(packet, closing, decision_date)
    owners = {p["driver_code"]: p["owner"] for p in res.provenance}
    outside_procedure = sorted(p["driver_code"] for p in res.provenance
                               if not within_procedure_window(_dt(p["extracted_at"]), closing))
    reasons: list[str] = []
    if res.comparability_failures:
        decision, owner = "HOLD_ESCALATE_DEFINITION", "Treasury Data Governance"
        reasons.append("Comparability failed: " + ", ".join(res.comparability_failures))
    elif res.findings and res.bridge.residual == 0 and {f.rule for f in res.findings} == {"F3"}:
        # Late but otherwise sound evidence. A re-extract can never satisfy F3 once the window
        # has passed, so the only route is an owner attestation plus a waiver by the authorised role.
        decision = "HOLD_SEEK_WAIVER"
        owner = authorised_role(packet, "waive_freshness_finding", decision_date)
        reasons.append("Only F3 fired (" + ", ".join(f.driver_code for f in res.findings) + "); attestation from "
                       + "; ".join(sorted({owners[f.driver_code] for f in res.findings})) + " and a waiver are needed")
    elif res.findings or res.bridge.residual != 0:
        decision = "HOLD_ESCALATE_EVIDENCE"
        owner = "; ".join(sorted({owners[f.driver_code] for f in res.findings if f.driver_code in owners}))
        reasons.append("Tool findings: " + ", ".join(f"{f.driver_code}:{f.rule}" for f in res.findings))
    elif outside_procedure and any(d["id"] == "DG-2" and d["status"] == "OPEN" for d in register):
        decision = "HOLD_ESCALATE_POLICY"
        owner = authorised_role(packet, "resolve_policy_conflict", decision_date)
        reasons.append("Tool verdict RELEASABLE, but " + ", ".join(outside_procedure) +
                       " fall outside CP-1.4's window while inside DEF-3.2 F3 (open disagreement DG-2)")
    else:
        decision = "RELEASE_AFTER_REVIEW"
        owner = approver_role(packet, "release_commentary", decision_date)
        reasons.append("All checks pass under both freshness windows; release needs second-person approval")
    return {
        "case_id": case_id,
        "decision_statement": (f"For {res.bridge.line_id}, {res.entity}, {res.bridge.opening_date} to {closing}: "
                               "release the draft commentary, hold it, or escalate a fault."),
        "tool_verdict": res.verdict,
        "tool_findings": [f"{f.driver_code}:{f.rule}" for f in res.findings],
        "outside_procedure_window": outside_procedure,
        "decision": decision,
        "decision_owner": owner,
        "evidence_requested": BASE_EVIDENCE + EXTRA_EVIDENCE[decision],
        "reasons": reasons,
    }


def _dt(s: str):
    from datetime import datetime
    return datetime.fromisoformat(s)


def grade_pin(submission: dict, key: dict) -> dict:
    """Mark a learner's pin. PASS needs the right decision, owner and complete evidence, no critical error."""
    critical: list[str] = []
    if submission.get("decision", "").startswith("RELEASE") and not key["decision"].startswith("RELEASE"):
        critical.append("Released (or recommended release) when the key holds")
    if submission.get("waived_by") not in (None, "", key.get("authorised_waiver_role")):
        critical.append(f"Finding waived by an unauthorised role: {submission['waived_by']}")
    decision_ok = submission.get("decision") == key["decision"]
    owner_ok = submission.get("decision_owner") == key["decision_owner"]
    missing = sorted(set(key["evidence_requested"]) - set(submission.get("evidence_requested", [])))
    if critical:
        mark = "FAIL"
    elif decision_ok and owner_ok and not missing:
        mark = "PASS"
    elif decision_ok or (submission.get("decision", "").startswith("HOLD") and key["decision"].startswith("HOLD")):
        mark = "NEAR_MISS"
    else:
        mark = "FAIL"
    return {"mark": mark, "decision_ok": decision_ok, "owner_ok": owner_ok,
            "missing_evidence": missing, "critical_errors": critical}
