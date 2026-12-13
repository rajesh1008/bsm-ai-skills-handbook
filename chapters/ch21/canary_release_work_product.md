# Canary release CR-MOV-01

Author: Rajesh Ranjan Mahapatra. Synthetic teaching fixture.

Shadow disagreement 2/32; predeclared plan fires ['T4'] on day 7; outcome-only plan fires on day 10; exposure 24 cases.

## Checks

- W1 pilot and comparison groups named, disjoint and on different versions: PASS
- W2 acceptable outcomes and rollback triggers declared before day 1: PASS
- W3 stages ordered shadow, assisted review, bounded autonomy with stated review rules: PASS
- W4 at least one trigger watches tool behaviour, not only committed outcomes: PASS
- W5 every error mapped to an owner, an action and a rollback decision: PASS
- W6 manual process named and kept as the fallback for every stage: PASS
- W7 training and tool effects separated (2x2 with tool-off probe): PASS
- W8 rollback target pinned to a named previous version (never latest): PASS

## Error owners

- P-05-2 E-DEF -> definitions owner (finance policy) (clarify definition and update glossary; rollback False)
- P-07-4 E-SKILL -> skill owner (treasury tooling lead) (fix and re-release through shadow; rollback True)
- P-07-7 E-SKILL -> skill owner (treasury tooling lead) (fix and re-release through shadow; rollback True)
- P-08-1 E-USE -> trainer and desk lead (coaching and checklist reminder; rollback False)
- P-10-5 E-SKILL -> skill owner (treasury tooling lead) (fix and re-release through shadow; rollback True)
- P-10-6 E-SKILL -> skill owner (treasury tooling lead) (fix and re-release through shadow; rollback True)
- P-12-4 E-DATA -> data owner (market data) (repair feed and freshness flag; rollback False)
