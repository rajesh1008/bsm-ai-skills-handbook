# Chapter 20 lab: system skill evaluation (work product SE-MOV-01)

Author: Rajesh Ranjan Mahapatra. All cases, runs and results are synthetic teaching fixtures. The model-assisted route is a
seeded behavioural fixture standing in for an assistant; it is not a measurement of any real model.

| File | Purpose |
|---|---|
| make_fixtures.py | Writes fixtures/cases.json (frozen held-out tasks H-01..H-12, four per institution, seven case types), fixtures/key.json (labelled goals), fixtures/tools.json (controlled tool fixtures with scheduled transient and persistent get_drivers failures; variations V0 and V1), fixtures/policy.json (roles, grading rules T1-T3, hypothetical prices), fixtures/human_runs.json (AN-1..AN-3, checklist CL-MOV-01, unaided), fixtures/model_runs.json (216 trials: prompts P-A/P-B/P-C x variations V0/V1 x seeds 1-3) and fixtures/packets.json (CH20-A, CH20-R) |
| harness.py | Runs the deterministic skill (route RULES, 72 trials) through the tool fixtures; grades every trial of every route by final state against the key, trace against permitted actions and claims against cited evidence; route summaries with Wilson intervals; rates by case type and institution; any/all/trial rates; independence projections; rerun variability; economics; the advanced executable case; critical-failure list -> rules_runs.json, lab_report.json |
| oracle.py | Independent oracle: reads JSON only, imports no lab code; re-derives goals from documents and regrades every trial -> oracle_output.json |
| suite_validator.py | Work-product checks S1-S10 -> work_product_check.json and system_eval_suite_work_product.md |
| heldout_challenge.py | Acceptance challenge: compare error and abstention on identical held-out tasks (ANS-1..ANS-5; blind retest CH20-R) -> acceptance/ |

    python3 labs/ch20_system_evaluation/make_fixtures.py
    python3 labs/ch20_system_evaluation/harness.py
    python3 labs/ch20_system_evaluation/oracle.py > labs/ch20_system_evaluation/oracle_output.json
    python3 labs/ch20_system_evaluation/suite_validator.py
    python3 labs/ch20_system_evaluation/heldout_challenge.py

Key results: HUMAN 36 trials, 32 pass, 3 committed wrong (all critical), 7 abstentions (6 correct, 1 over); RULES 72 trials,
64 pass, 0 committed wrong, 20 abstentions (12 correct, 8 over: H-03 x6 and two persistent tool failures); MODEL 216 trials,
161 pass (0.745), 49 committed wrong (45 critical), 32 abstentions (26 correct, 6 over), 24 trials with unsupported claims.
Task level: HUMAN any 1, all 2/3; RULES any 11/12, all 3/4; MODEL any 1, all 1/12. Model configurations: empirical all-three
0.5 against a pooled independence projection 0.414. Challenge marks ANS-1 100, ANS-2 0, ANS-3 60, ANS-4 80, ANS-5 85.
