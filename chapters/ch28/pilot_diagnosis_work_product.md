# Pilot diagnosis PD-MOV-01

Author: Rajesh Ranjan Mahapatra. Chapter 28 work product (synthetic fixture, labs/ch28_adoption_failure).

## 1. Claim under test
Since SK-MOV-2.4 arrived, exceptions are up and evidence is weaker: the tool is making work worse.

## 2. Headline (Domestic Bank DOM-T4)
- Tool uses P0/P1/P2: 0/200/400
- Exception rate P0 70/400 = 0.175; P1 82/400 = 0.205
- Evidence completeness P0 0.9125; P1 0.835; P2 0.825

## 3. Case mix
- HARD share P0 0.25; P1 0.5
- P1 rate standardised to P0 mix: 0.1475 (P0 actual 0.175)

## 4. Selection
- Volunteer HARD share P0 0.2857 -> P1 0.8
- Pre-pilot gaps (volunteer minus non-volunteer): EASY -0.04, HARD -0.0417

## 5. Simpson's paradox (P1)
- Crude: tool 0.25 v no tool 0.16
- EASY: tool 0.05 v 0.1; HARD: tool 0.3 v 0.4
- Standardised to pooled P1 mix: tool 0.175 v no tool 0.25

## 6. Rollouts
- Difference in differences, first rollout: EASY -0.01, HARD -0.0583
- Staggered rollout: EASY -0.01, HARD -0.05
- Evidence, HARD: first -0.1, staggered -0.1

## 7. Other institutions
- Cross-Border Group: MULTI tool 0.3 v 0.2; SIMPLE tool 0.05 v 0.1
- Digital Cooperative Bank: smallest arm 2 cases; positivity rule met: False

## 8. Assumptions for a causal claim
- AC1_consistency: {"status": "STATED", "note": "tool use means the same SK-MOV-2.4 release in every arm"}
- AC2_exchangeability_within_stratum: {"status": "DOUBTFUL_DOM", "note": "volunteers were better before the pilot (selection gaps)"}
- AC3_positivity: {"DOM": true, "XBG": true, "DCB": false}
- AC4_stratum_fixed_before_tool: true
- AC5_parallel_trends: {"status": "ASSUMED", "note": "one pre-period only; supported, not proved, by agreement of the two rollouts"}
- AC6_no_spillover: {"status": "ASSUMED", "note": "volunteers and non-volunteers share a reviewer; spillover would bias toward zero"}

## 9. Diagnosis and actions
- DOM: MIX_EXPLAINS_RISE_EVIDENCE_WEAKER_ON_HARD - keep SK-MOV-2.4; require source attachments on HARD cases; do not report the crude rise as harm
- XBG: PARTLY_MIX_HARM_SIGNAL_ON_MULTI - restrict SK-MOV-2.4 to SIMPLE cases pending investigation of multi-currency handling
- DCB: INCONCLUSIVE_SMALL_CELLS - make no attribution; extend observation until each arm of each stratum has 20 cases
