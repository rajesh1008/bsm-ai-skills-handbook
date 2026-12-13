# Work product: definition retriever DR-EXP-01

Tool: labs/ch12_definition_retriever/retriever.py. Corpus: five documents (DOC-1 to DOC-5) plus the cooperative
bank's offline glossary. Owner: Treasury data office. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
| W1 every answer cites definition ID, document ID and version | PASS |
| W2 a superseded version is returned only for a date inside its effective range (Q2) | PASS |
| W3 another entity's definition is never returned (Q6 abstains) | PASS |
| W4 the numerical report is never returned as a definition (Q8) | PASS |
| W5 the informational note is surfaced only as a warning (Q7) | PASS |
| W6 equally applicable definitions require a follow-up (Q3) | PASS |
| W7 no effective definition gives NO_MATCH (Q5) | PASS |
| W8 deterministic: two runs give identical traces | PASS |

## Queries
| Query | Decision | Answer | Similarity-only baseline |
|---|---|---|---|
| Q1 | RESOLVED | DEF-DOM-EXP-v4 | DEF-XBGN-EXP-v2 |
| Q2 | RESOLVED | DEF-DOM-EXP-v3 | DEF-XBGN-EXP-v2 |
| Q3 | FOLLOW_UP | - | DEF-XBGN-EXP-v2 |
| Q4 | RESOLVED | DEF-XBGN-EXP-v2 | DEF-XBGN-EXP-v2 |
| Q5 | NO_MATCH | - | DEF-XBGN-EXP-v2 |
| Q6 | NO_MATCH | - | DEF-XBGN-EXP-v2 |
| Q7 | RESOLVED | DEF-DOM-EXP-v4 | NOTE-DOM-17 |
| Q8 | RESOLVED | DEF-DOM-LEV-v4 | TXT-DOM-RPT-11 |
| Q9 | RESOLVED | DEF-DCB-MEXP-v1 | DEF-DCB-MEXP-v1 |
