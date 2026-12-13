# Lab ch04: two skill cards

The Chapter 1 movement task written twice: as a human competency (action, conditions, standard) and as a versioned software contract (typed request, operation, postconditions), linked without collapsing.

- competency_card.json - CC-MOV-01 v1.0: action, four conditions, standard items H1-H6 with pass criteria, three evidence methods
- contract.py - SC-MOV-01 at 1.0.0, 1.1.0 (additive provenance) and 2.0.0 (breaking: whole-CU decimal strings with unit; findings -> evidence_exceptions); executable postconditions P1-P5 (P6 at 2.0.0); adapter 2.0.0 -> 1.0.0; wraps bsm_skills.movement.explain_movement
- cards.py - work product: contract cards (written to cards/), link map (9 links), validators C1-C6, K1-K6, L1-L5
- challenge.py - acceptance challenge: change a software schema without changing the human learning objective; gates G1-G5; four marked submissions (X-31..X-34); writes acceptance/
- oracle.py - independent: recomputes each Chapter 1 case from the Chapter 1 oracle output (imports no Chapter 4 or bsm_skills module)

Run (from the repository root): `PYTHONPATH=src python3 labs/ch04_two_skill_cards/cards.py && PYTHONPATH=src python3 labs/ch04_two_skill_cards/challenge.py`
