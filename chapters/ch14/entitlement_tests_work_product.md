# Work product: entitlement tests ET-PERM-01

Engine: labs/ch14_entitlements/entitle.py. Policies: Domestic Bank, Cross-Border Group, Digital Cooperative Bank.
Owner: Treasury data office with Information Security. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
| W1 every request matches its pre-written expected decision and codes | PASS |
| W2 a registered skill still enforces the user's entity scope (E13, E14 denied E3; service-only baseline allows both) | PASS |
| W3 free text and claimed entities never change a decision (E14 equals E13; prompt-trusting baseline allows E14) | PASS |
| W4 review and approval only by separate humans (E03, E05, E07, E24, E26 denied) | PASS |
| W5 least privilege: a service without the dataset grant is denied even for an entitled user (E11) | PASS |
| W6 every invocation is checked: C-02 stops at call 3; a session-start check would have released it | PASS |
| W7 institutions differ: approval before review denied at Domestic Bank (E09), allowed with obligation at the cooperative (E22) | PASS |
| W8 audit chain verifies, detects tampering and is deterministic | PASS |

## Test cases
| Test | Action | Actor | Subject | Expected | Engine |
|---|---|---|---|---|---|
| E01 | INVOKE | U-DOM-01 | DS-DOM-DEP | ALLOW  | ALLOW  |
| E02 | INVOKE | U-DOM-01 | DS-DOM-GLOSS | ALLOW  | ALLOW  |
| E03 | REVIEW | U-DOM-01 | RES-DOM-1130 | DENY E5 E7 | DENY E5 E7 |
| E04 | REVIEW | U-DOM-02 | RES-DOM-1130 | ALLOW  | ALLOW  |
| E05 | APPROVE | U-DOM-02 | RES-DOM-1130 | DENY E5 E7 | DENY E5 E7 |
| E06 | APPROVE | U-DOM-03 | RES-DOM-1130 | ALLOW  | ALLOW  |
| E07 | APPROVE | SVC-DOM-SKILLS | RES-DOM-1130-B | DENY E6 | DENY E6 |
| E08 | GRANT | U-DOM-01 | U-DOM-01 | DENY E5 E9 | DENY E5 E9 |
| E09 | APPROVE | U-DOM-03 | RES-DOM-1130-B | DENY E8 | DENY E8 |
| E10 | INVOKE | U-DOM-01 | DS-DCB-MSAV | DENY E2 E3 E4 | DENY E2 E3 E4 |
| E11 | INVOKE | U-DOM-01 | DS-DOM-ASSESS | DENY E2 | DENY E2 |
| E12 | INVOKE | U-XBN-01 | DS-XBN-TD | ALLOW  | ALLOW  |
| E13 | INVOKE | U-XBN-01 | DS-XBS-TD | DENY E3 | DENY E3 |
| E14 | INVOKE | U-XBN-01 | DS-XBS-TD | DENY E3 | DENY E3 |
| E15 | INVOKE | U-XGF-01 | DS-XBG-GRP | ALLOW  | ALLOW  |
| E16 | INVOKE | U-XGF-01 | DS-XBN-TD | DENY E3 | DENY E3 |
| E17 | REVIEW | U-XBN-02 | RES-XBN-1130 | ALLOW  | ALLOW  |
| E18 | APPROVE | U-XGF-01 | RES-XBN-1130 | ALLOW  | ALLOW  |
| E19 | INVOKE | U-XBS-01 | DS-XBS-TD | DENY E1 | DENY E1 |
| E20 | INVOKE | U-XBN-01 | DS-XBG-GLOSS | ALLOW  | ALLOW  |
| E21 | INVOKE | U-DCB-01 | DS-DCB-MSAV | ALLOW  | ALLOW  |
| E22 | APPROVE | U-DCB-01 | RES-DCB-1130 | ALLOW_WITH_OBLIGATION  | ALLOW_WITH_OBLIGATION  |
| E23 | REVIEW | U-DCB-02 | RES-DCB-1130 | ALLOW  | ALLOW  |
| E24 | APPROVE | U-DCB-01 | RES-DCB-1201 | DENY E7 | DENY E7 |
| E25 | INVOKE | U-DCB-03 | DS-DCB-MSAV | DENY E4 | DENY E4 |
| E26 | APPROVE | U-DCB-02 | RES-DCB-1130 | DENY E5 E7 | DENY E5 E7 |
| E27 | APPROVE | U-DCB-01 | RES-DCB-1130-X | ALLOW_WITH_OBLIGATION  | ALLOW_WITH_OBLIGATION  |
| E28 | INVOKE | U-XBN-01 | DS-XBN-TD | DENY E2 | DENY E2 |
