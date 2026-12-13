# Chapter 29 lab: retirement and portability (work product RD-MOV-01)

Author: Rajesh Ranjan Mahapatra. All tools, endpoints, operators, artefacts, clients and institutions are synthetic teaching fixtures.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/fallback_attempts.json (76 manual fallback cases at DOM, XBG and DCB with days since manual practice), assisted_baseline.json (December 2026, 40 cases with SK-MOV-3.1), artefacts.json (14 registered artefacts, alias movement-latest, traffic log incl. unregistered CLI-DOM-ADHOC, keywords), replacement.json (SK-MOV-3.1 contract 2.2 v SK-MOV-3.2 contract 2.3, 12 held-out cases, retired response), timeline.json and probes_dom.json |
| retirement.py | Fallback accuracy and minutes by institution and practice recency, close capacity scenarios S1-S3, dependency trace v registry-only v no-alias v keyword search, compatibility checks K1-K6, recognition classes -> lab_report.json and retirement_drill_work_product.md |
| oracle.py | Independent oracle: reads JSON only, imports no lab code (breadth-first closure over a reversed edge map; own decision table) -> oracle_output.json |
| drill_validator.py | Checks R1-R8 on RD-MOV-01 -> work_product_check.json |
| recognition_challenge.py | Acceptance challenge CH29-A (Cross-Border Group, eight items) and blind retest CH29-R (Digital Cooperative Bank offline packages); pass 85 with no critical miss -> acceptance/ |

Key results: DOM fallback 29/40, 34.375 min v assisted 38/40, 12.0 min; practised (<=90 days) 19/20 at 25.75 v 10/20 at 43.0; errors 7 plug, 4 stale. Capacity S1 4,125 of 3,840 (no), S2 3,090 of 1,920 (no), S3 1,990 of 3,840 (yes). 11 dependents (8 direct, 3 indirect); registry-only misses CLI-DOM-ADHOC; keyword 6 hits, 4 true, 2 false, 7 missed. K1-K6 true; held-out 12/12 v 11/12. Problems: CLI-DOM-ADHOC SILENT_STALE, L-21-04 STILL_TEACHES, EX-17-F6 STALE_KEY. XBG 19/24, DCB 9/12. CH29-A marks 100/25/50/88/88; CH29-R marks 100/50/83.

Run:

    python3 labs/ch29_retirement_portability/make_fixtures.py
    python3 labs/ch29_retirement_portability/retirement.py
    python3 labs/ch29_retirement_portability/recognition_challenge.py
    python3 labs/ch29_retirement_portability/oracle.py
    python3 labs/ch29_retirement_portability/drill_validator.py
