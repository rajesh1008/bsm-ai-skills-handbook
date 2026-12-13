# The Balance Sheet Management AI Skills Handbook — Companion Code Repository

Companion chapterwise Python code, typed `bsm_skills` package, deterministic synthetic fixtures, 36 independent oracles, unseen certification packets, and verification tests for **The Balance Sheet Management AI Skills Handbook** (*AI Practitioner Playbooks*, Book 10) by **Rajesh Ranjan Mahapatra**.

## Quickstart (Offline, Standard-Library Core)

```bash
python3 starter.py
PYTHONPATH=src python3 -m bsm_skills explain --lab labs/ch01_two_million_movement --case base
PYTHONPATH=src python3 -m bsm_skills explain --lab labs/ch01_two_million_movement --case stale_relabelled
python3 labs/ch01_two_million_movement/oracle.py
python3 labs/least_similar_setting_check/reproduce_cooperative.py
pytest -q
```

## Chapterwise Code Map (Chapters 1–30)

| Chapter | Topic | Chapter Folder | Core Lab Module |
|---|---|---|---|
| Chapter 01 | The Job Behind a Skill | [`chapters/ch01`](chapters/ch01) | [`labs/ch01_two_million_movement`](labs/ch01_two_million_movement) |
| Chapter 02 | First Principles of Balance Sheets | [`chapters/ch02`](chapters/ch02) | [`labs/ch02_miniature_ledger`](labs/ch02_miniature_ledger) |
| Chapter 03 | First Principles of AI | [`chapters/ch03`](chapters/ch03) | [`labs/ch03_four_mechanisms`](labs/ch03_four_mechanisms) |
| Chapter 04 | Two Meanings of Skill | [`chapters/ch04`](chapters/ch04) | [`labs/ch04_two_skill_cards`](labs/ch04_two_skill_cards) |
| Chapter 05 | Evidence of Mastery | [`chapters/ch05`](chapters/ch05) | [`labs/ch05_mastery_evidence`](labs/ch05_mastery_evidence) |
| Chapter 06 | Roles and Jobs to Be Done | [`chapters/ch06`](chapters/ch06) | [`labs/ch06_role_map`](labs/ch06_role_map) |
| Chapter 07 | Competency Inventory | [`chapters/ch07`](chapters/ch07) | [`labs/ch07_prerequisite_graph`](labs/ch07_prerequisite_graph) |
| Chapter 08 | Tool Inventory | [`chapters/ch08`](chapters/ch08) | [`labs/ch08_software_registry`](labs/ch08_software_registry) |
| Chapter 09 | Data Literacy | [`chapters/ch09`](chapters/ch09) | [`labs/ch09_evidence_card`](labs/ch09_evidence_card) |
| Chapter 10 | Facilitation and Accessibility | [`chapters/ch10`](chapters/ch10) | [`labs/ch10_mixed_cohort`](labs/ch10_mixed_cohort) |
| Chapter 11 | Building the First Skill | [`chapters/ch11`](chapters/ch11) | [`labs/ch11_reconcile_movement`](labs/ch11_reconcile_movement) |
| Chapter 12 | Retrieving Definitions | [`chapters/ch12`](chapters/ch12) | [`labs/ch12_definition_retriever`](labs/ch12_definition_retriever) |
| Chapter 13 | Tool Composition | [`chapters/ch13`](chapters/ch13) | [`labs/ch13_composition_trace`](labs/ch13_composition_trace) |
| Chapter 14 | Skill Permissions | [`chapters/ch14`](chapters/ch14) | [`labs/ch14_entitlements`](labs/ch14_entitlements) |
| Chapter 15 | Versioning | [`chapters/ch15`](chapters/ch15) | [`labs/ch15_versioning`](labs/ch15_versioning) |
| Chapter 16 | Curriculum Design | [`chapters/ch16`](chapters/ch16) | [`labs/ch16_curriculum_design`](labs/ch16_curriculum_design) |
| Chapter 17 | Design of Evaluation Sets | [`chapters/ch17`](chapters/ch17) | [`labs/ch17_evaluation_sets`](labs/ch17_evaluation_sets) |
| Chapter 18 | Rubric Reliability | [`chapters/ch18`](chapters/ch18) | [`labs/ch18_rubric_reliability`](labs/ch18_rubric_reliability) |
| Chapter 19 | Human Learning Measurement | [`chapters/ch19`](chapters/ch19) | [`labs/ch19_learning_measurement`](labs/ch19_learning_measurement) |
| Chapter 20 | System Skill Evaluation | [`chapters/ch20`](chapters/ch20) | [`labs/ch20_system_evaluation`](labs/ch20_system_evaluation) |
| Chapter 21 | Deployment Pathways | [`chapters/ch21`](chapters/ch21) | [`labs/ch21_deployment_pathways`](labs/ch21_deployment_pathways) |
| Chapter 22 | Governance and Change | [`chapters/ch22`](chapters/ch22) | [`labs/ch22_governance_change`](labs/ch22_governance_change) |
| Chapter 23 | Operating Economics | [`chapters/ch23`](chapters/ch23) | [`labs/ch23_operating_economics`](labs/ch23_operating_economics) |
| Chapter 24 | Trainers and Champions | [`chapters/ch24`](chapters/ch24) | [`labs/ch24_trainer_calibration`](labs/ch24_trainer_calibration) |
| Chapter 25 | Platform Observability | [`chapters/ch25`](chapters/ch25) | [`labs/ch25_platform_observability`](labs/ch25_platform_observability) |
| Chapter 26 | Delivery at Different Scales | [`chapters/ch26`](chapters/ch26) | [`labs/ch26_delivery_scales`](labs/ch26_delivery_scales) |
| Chapter 27 | Hidden-Case Assessment | [`chapters/ch27`](chapters/ch27) | [`labs/ch27_hidden_case`](labs/ch27_hidden_case) |
| Chapter 28 | Adoption Failure | [`chapters/ch28`](chapters/ch28) | [`labs/ch28_adoption_failure`](labs/ch28_adoption_failure) |
| Chapter 29 | Retirement and Portability | [`chapters/ch29`](chapters/ch29) | [`labs/ch29_retirement_portability`](labs/ch29_retirement_portability) |
| Chapter 30 | Capstone Dual Certification | [`chapters/ch30`](chapters/ch30) | [`labs/ch30_capstone_dual_certification`](labs/ch30_capstone_dual_certification) |

## Applied Examinations & Certification Packs

| Examination | Scope | Folder |
|---|---|---|
| Exam 01 | Examination 1 (Chapters 1–5) | [`examinations/exam01`](examinations/exam01) |
| Exam 02 | Examination 2 (Chapters 6–10) | [`examinations/exam02`](examinations/exam02) |
| Exam 03 | Examination 3 (Chapters 11–15) | [`examinations/exam03`](examinations/exam03) |
| Exam 04 | Examination 4 (Chapters 16–20) | [`examinations/exam04`](examinations/exam04) |
| Exam 05 | Examination 5 (Chapters 21–25) | [`examinations/exam05`](examinations/exam05) |
| Exam 06 | Examination 6 & Final Defence (Chapters 26–30) | [`examinations/exam06`](examinations/exam06) |

- **Unseen Certification Packets (strictly separated learner prompts vs restricted keys):** [`labs/unseen_certification_packets`](labs/unseen_certification_packets)
- **Least-Similar-Setting Clean-Room Reproduction (Digital Cooperative Bank):** [`labs/least_similar_setting_check`](labs/least_similar_setting_check)
- **Bespoke High-Resolution Architecture & Concept Diagrams (SVG + PNG):** [`diagrams/`](diagrams/)

## Educational & Synthetic Data Notice

All institutions (**Domestic Bank**, **Cross-Border Group**, **Digital Cooperative Bank**, **Regional Mutual Savings Bank**), staff rosters, monetary ledgers (neutral currency unit **CU**), and thresholds in this repository are synthetic teaching fixtures created for deterministic mathematical verification.
