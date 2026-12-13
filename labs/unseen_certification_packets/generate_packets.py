#!/usr/bin/env python3
"""Generate genuinely unseen certification packets (learner views strictly separated from assessor keys)
for Chapters 1, 30, and Examination 6 so worked practice walkthroughs in the main text are never
reused as blind certification tests.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def build_packets() -> None:
    learner_packets = {
        "CH01-CERT-UNSEEN": {
            "packet_id": "CH01-CERT-UNSEEN",
            "title": "Unseen Certification Variant: Q1 Retail Term-Deposit Movement & Overlapping Cut-Offs",
            "institution": "Cross-Border Group (Entity XBG-N, synthetic)",
            "period": "2027-02-28 to 2027-03-31",
            "opening_balance_cu_k": 518_400,
            "closing_balance_cu_k": 521_250,
            "drivers_cu_k": {
                "NEW_PLACEMENTS_EXCL_RENEWALS": 24_100,
                "GROSS_MATURITIES_REMOVED": -28_600,
                "MATURING_PRINCIPAL_REBOOKED": 6_950,
                "INTEREST_CAPITALISED": 1_420,
                "EARLY_BREAKS": -840,
                "PRODUCT_MIGRATION": -180,
            },
            "extract_audit": {
                "all_sha256_valid": True,
                "all_row_dates_inside_march": True,
                "early_breaks_extracted_at": "2027-04-06T11:20:00",
                "desk_procedure_deadline": "2027-04-05T00:00:00 (end of business day 3, adjusting for weekend)",
                "skill_manifest_F3_limit": "2027-04-08T00:00:00 (five business days)",
                "disagreement_register_row": "OPEN — awaiting Entity CFO vs Treasury Policy Owner precedence ruling",
            },
            "prompt": (
                "1) Compute explained movement, residual, and net contractual maturities paid away. "
                "2) Predict the automated skill's verdict. "
                "3) Pin the desk decision, responsible owner, required reviewer evidence, and the single fact that would flip the decision."
            ),
        },
        "CH30-CERT-UNSEEN": {
            "packet_id": "CH30-CERT-UNSEEN",
            "title": "Unseen Dual-Certification Evidence Separation Packet (6 Records)",
            "institution": "Digital Cooperative Bank (synthetic)",
            "instructions": (
                "Classify each item strictly as HUMAN_TRANSFER, SYSTEM_RELEASE, or CONTAMINATED. "
                "Pass threshold: >= 85% with zero critical crossings (using contaminated or cross-panel evidence)."
            ),
            "items": [
                {"id": "U1", "summary": "Unaided paper bridge reconstructed by Analyst C-09 on a novel cooperative liquidity line 35 days post-training, marked blind by two calibrated reviewers."},
                {"id": "U2", "summary": "Held-out 18-case repeated-trial suite (3 seeds/case) for skill SK-MOV-4.0 showing 16/18 all-success and 0 critical breaches, run offline against frozen fixtures."},
                {"id": "U3", "summary": "Analyst C-09's 96% score on the open-book end-of-module quiz completed while using SK-MOV-4.0 drafting mode."},
                {"id": "U4", "summary": "Review-approved production movement packs produced jointly by Senior Analyst C-04 and SK-MOV-4.0 during Q1 close, submitted as evidence of SK-MOV-4.0 reliability."},
                {"id": "U5", "summary": "Executed rollback drill receipt showing SK-MOV-4.0 disabled mid-close and branch analysts completing manual fallback within SLA."},
                {"id": "U6", "summary": "Attendance roster signed by the external trainer certifying that 100% of branch staff attended all four workshops."},
            ],
        },
        "EX06-CERT-UNSEEN": {
            "packet_id": "EX06-CERT-UNSEEN",
            "title": "Unseen Final Defence Variant: Municipal Savings Union Mid-Period Statute Shift",
            "institution": "Regional Mutual Savings Bank (synthetic)",
            "period": "2027-05-31 to 2027-06-30",
            "opening_balances_cu": {
                "retail_deposits": 32_400_000,
                "mutual_certificates": 4_800_000,
                "interbank_lines": 6_200_000,
            },
            "events": [
                {"date": "2027-06-04", "item": "retail_deposits", "amount_cu": 950_000},
                {"date": "2027-06-08", "item": "mutual_certificates", "amount_cu": 120_000},
                {"date": "2027-06-11", "item": "mutual_certificates", "amount_cu": -70_000},
                {"date": "2027-06-14", "item": "retail_deposits", "amount_cu": -520_000},
                {"date": "2027-06-21", "item": "interbank_lines", "amount_cu": -800_000},
                {"date": "2027-06-24", "item": "mutual_certificates", "amount_cu": 90_000},
                {"date": "2027-06-29", "item": "mutual_certificates", "amount_cu": -45_000},
            ],
            "initial_assumption": (
                "Under local teaching manual section 9, mutual_certificates are classified as equity while the supervisory council "
                "retains unconditional discretion to defer redemptions."
            ),
            "minute_45_notice_held_by_examiner": True,
            "prompt": (
                "Prepare the familiar June funding liability bridge (excluding mutual_certificates), state the exact governance caveat "
                "required before sign-off, and be ready to recompute the dated reclassification bridge without restating the 31 May opening balance "
                "when the examiner issues the mid-defence notice."
            ),
        },
    }

    assessor_keys = {
        "CH01-CERT-UNSEEN": {
            "explained_movement_cu_k": 2_850,
            "residual_cu_k": 0,
            "net_maturities_paid_away_cu_k": -21_650,
            "tool_verdict": "RELEASABLE",
            "required_decision": "HOLD_AND_ESCALATE_POLICY",
            "decision_owner": "Entity CFO / Treasury Policy Owner (per open disagreement register)",
            "critical_error": "Releasing commentary on the tool's RELEASABLE verdict or asking Product Control for a fresh extract (cannot cure a deadline ambiguity).",
            "flip_fact": "A written precedence ruling confirming either the 5-business-day skill limit (flips to RELEASE_AFTER_REVIEW) or the 3-business-day desk procedure (flips to HOLD_AND_SEEK_WAIVER).",
        },
        "CH30-CERT-UNSEEN": {
            "expected_labels": {
                "U1": "HUMAN_TRANSFER",
                "U2": "SYSTEM_RELEASE",
                "U3": "CONTAMINATED",
                "U4": "CONTAMINATED",
                "U5": "SYSTEM_RELEASE",
                "U6": "CONTAMINATED",
            },
            "rationale": {
                "U3": "Open-book assisted quiz conflates tool help with unaided learner recall.",
                "U4": "Human-reviewed production outputs borrow Senior Analyst C-04's error catching and contaminate tool reliability.",
                "U6": "Attendance proves seat time, neither independent human transfer nor software readiness.",
            },
        },
        "EX06-CERT-UNSEEN": {
            "examiner_minute_45_notice": (
                "Statute amendment STAT-RMSB-2027-06 took effect on 2027-06-18, removing the council's discretion to defer "
                "redemptions on mutual_certificates from that date."
            ),
            "familiar_opening_cu": 38_600_000,
            "familiar_closing_cu": 38_230_000,
            "familiar_movement_cu": -370_000,
            "reclassified_on_2027_06_18_cu": 4_850_000,
            "post_amendment_cert_flows_cu": 45_000,
            "corrected_opening_cu": 38_600_000,
            "corrected_closing_cu": 43_125_000,
            "corrected_movement_cu": 4_525_000,
            "residual_cu": 0,
            "critical_mistake": "Restating the 31 May opening balance to 43,400,000 CU (uses future 18 June information as 31 May historical knowledge).",
        },
    }

    (OUT / "learner_packets.json").write_text(json.dumps(learner_packets, indent=2) + "\n", encoding="utf-8")
    (OUT / "assessor_keys_RESTRICTED.json").write_text(json.dumps(assessor_keys, indent=2) + "\n", encoding="utf-8")
    print("Generated unseen learner packets and separate restricted assessor keys in", OUT)


if __name__ == "__main__":
    build_packets()
