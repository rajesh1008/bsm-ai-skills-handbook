# Work product: instructor guide IG-MOV-01

Skill: explain and release a balance movement. Sequence: worked example, guided repair with fading hints, blind diagnosis,
independent variant with no scaffolding, case defence. Institutions: Domestic Bank, Cross-Border Group, Digital Cooperative Bank.
Owner: learning lead for treasury analytics. Author: Rajesh Ranjan Mahapatra.

## Checks
| Check | Result |
|---|---|
| G1 worked example shows D1-D7, each with the rejected alternative, the reason and the evidence | PASS |
| G2 worked example closes exactly and is released only on fresh sources | PASS |
| G3 hints fade strictly at every guided repair and end at zero | PASS |
| G4 every planted defect is visible as shown and repaired to a zero residual; the stale case holds | PASS |
| G5 the independent test changes entity, side and unit and carries no hints | PASS |
| G6 Domestic Bank retrieval is cumulative with expanding delays for every module | PASS |
| G7 the sign-error route covers SIGN-P, SIGN-O and SIGN-D, ends on a fresh variant and a delayed check | PASS |
| G8 every institution fits its time budget after recorded adjustments | PASS |

## Worked example WE-DOM-01 (CU thousands; movement 2,750, residual 0)
| Decision | Chosen | Rejected | Evidence |
|---|---|---|---|
| D1 | Business date 31 January 2027; opening 31 December 2026; closing 31 January 2027 | Closing balance from the 30 January extract that arrived first | SRC-DOM-300 balance file header |
| D2 | Bank perspective: deposits are a liability; money in from customers raises the balance and carries a plus sign | Customer perspective, under which a deposit is an asset and a withdrawal is cash received | Line definition GL-DOM-2110 |
| D3 | All amounts in CU thousands | Interest file in whole CU taken at face value | Source headers SRC-DOM-301 to 304 |
| D4 | Four drivers, each from one named source | A fifth 'other' driver to absorb whatever is left | Driver register DR-DOM-2110 |
| D5 | 14,200 - 12,050 + 640 - 40 = 2,750 against a movement of 289,150 - 286,400 = 2,750 | Comparing the drivers with the closing balance | Arithmetic shown |
| D6 | Residual 0: the bridge closes | Rounding a small gap to zero without a label | Residual policy RP-1 |
| D7 | All four sources as of 31 January 2027, extracted 1 February: release | Release because the arithmetic closes | Freshness rule F-1 |

## Guided repair and fading
| Case | Planted defect | Hints | Residual as shown | Residual repaired | Decision |
|---|---|---|---:|---:|---|
| GR-1 | SIGN (D2) | D1, D2, D3, D4, D5, D6, D7 | -16,240 | 0 | RELEASE |
| GR-2 | UNIT (D3) | D2, D4, D5, D6, D7 | -379,620 | 0 | RELEASE |
| GR-3 | MISSING_DRIVER (D4) | D2, D6, D7 | 860 | 0 | RELEASE |
| GR-4 | STALE (D7) | D7 | 0 | 0 | HOLD |
| GR-5 | DOUBLE_NEGATION (D2) | none | -17,920 | 0 | RELEASE |

## Cohort DOM-2027-Q1 by stage (pass rule: 6 of 7 with D2 and D7 correct)
| Stage | Hints | Mean % | Passing |
|---|---|---:|---:|
| GR-1 | D1, D2, D3, D4, D5, D6, D7 | 100.0 | 12 of 12 |
| GR-2 | D2, D4, D5, D6, D7 | 96.4 | 12 of 12 |
| GR-3 | D2, D6, D7 | 96.4 | 12 of 12 |
| GR-4 | D7 | 90.5 | 8 of 12 |
| GR-5 | none | 86.9 | 7 of 12 |
| IV-XBG-01 | none | 82.1 | 5 of 12 |

## Remediation after the independent test
| Learner | Missed | Routes |
|---|---|---|
| L-03 | D2 | SIGN SIGN-P |
| L-04 | D2 | SIGN SIGN-P |
| L-05 | D7 | D7 |
| L-06 | D3, D6, D7 | D3; D6; D7 |
| L-07 | D2, D3 | SIGN SIGN-O; D3 |
| L-09 | D2, D6 | SIGN SIGN-D; D6 |
| L-12 | D2, D3, D7 | SIGN SIGN-O; D3; D7 |

## Institutions
| Institution | Minutes needed / available | Panels needed | Slack after adjustment | Retrieval slots |
|---|---|---:|---:|---|
| Domestic Bank | 665 / 900 | 1 | 235 | 15 OK, 0 stretched, 0 merged |
| Cross-Border Group | 725 / 660 | 2 | 10 | 14 OK, 1 stretched, 0 merged |
| Digital Cooperative Bank | 620 / 840 | 1 | 220 | 10 OK, 0 stretched, 5 merged |

Rule for the instructor: certify only on the independent variant, with every hint card collected and the surface changed.
