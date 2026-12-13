# Retirement drill RD-MOV-01

Author: Rajesh Ranjan Mahapatra. Chapter 29 work product (synthetic fixture, labs/ch29_retirement_portability).

## 1. Capability retired
- SK-MOV-3.1 retired at 2027-02-02T09:00 during the January 2027 close, Domestic Bank; replacement SK-MOV-3.2 live at 2027-02-02T14:00; deadline 2027-02-03T17:00.

## 2. Manual fallback (Domestic Bank)
- Fallback: 29/40 correct, mean 34.375 minutes; December assisted baseline 38/40, mean 12.0 minutes.
- Practised within 90 days: 19/20; not practised: 10/20.
- Errors: plug 7, stale source 4.
- Cross-Border Group 19/24; Digital Cooperative Bank 9/12.

## 3. Close capacity
- S1_all_manual_all_operators: needed 4125.0 of 3840 minutes, fits False, expected errors 33.0
- S2_manual_recent_operators_only: needed 3090.0 of 1920 minutes, fits False, expected errors 6.0
- S3_recent_manual_until_replacement: needed 1990.0 of 3840 minutes, fits True, expected errors 2.0

## 4. Dependent materials
- Trace (declared, aliases, traffic): 11 dependents (8 direct, 3 indirect).
- Registry only misses: CLI-DOM-ADHOC.
- Keyword search: 6 hits, 4 true, 2 false, 7 missed.

## 5. Compatible replacement
- K1_same_contract_major: True
- K2_inputs_superset_new_inputs_optional: True
- K3_outputs_superset: True
- K4_same_unit: True
- K5_held_out_all_match: True
- K6_retired_endpoint_points_to_replacement_and_fallback: True
- Held-out cases: SK-MOV-3.2 12/12; SK-MOV-3.1 11/12.

## 6. Recognition of the obsolete capability
- CLI-DOM-PACK: RECOGNISES
- CLI-DOM-REVIEW: RECOVERED
- CLI-DOM-ADHOC: SILENT_STALE
- L-16-02: RECOGNISES
- L-21-04: STILL_TEACHES
- WE-16-01: RECOVERED
- EX-17-F6: STALE_KEY
- RB-CLOSE-07: RECOGNISES
- EVT-SCHEMA-25: RECOGNISES
- DSH-25-UD: RECOGNISES
- CUR-MOV-01: RECOGNISES

## 7. Verdict
- Drill not closed: 3 items still treat the retired capability as live (CLI-DOM-ADHOC, EX-17-F6, L-21-04).
- Each is assigned an owner and re-probed; the drill closes only when every dependent is probed and none is in a problem class.
