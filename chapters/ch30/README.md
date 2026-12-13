# Chapter 30 lab: Capstone dual certification

Synthetic teaching fixtures only; all amounts in CU.

Run from this folder, in order:

    python3 make_fixtures.py          # fixtures/: cohort, system, accounts, graph, staff, signoffs
    python3 capstone.py               # lab_report.json and independent_signoffs_work_product.md (SO-MOV-01)
    python3 separation_challenge.py   # acceptance/: CH30-A packet, key and marked answers; CH30-R retest
    python3 oracle.py                 # independent recomputation from the fixtures (imports no lab code) -> oracle_output.json
    python3 signoff_validator.py      # checks S1-S8 on the work product -> work_product_check.json

What it computes:

- Learner gate: the unaided, unseen transfer task U-DCB-07. Each script is double-marked, adjudicated when the markers' totals differ by 10 or more or their critical-mistake flags differ, and checked by novice reproduction. The 85-point gate is compared with an assisted quiz rule.
- System panel: SK-MOV-3.2 and SK-DEF-1.4 on 12 held-out cases with 3 trials each (any-trial, all-trial and per-trial rates, an independence projection, critical cases, gates G1-G3).
- Definition shift: DCB-SMS-v1 against DCB-SMS-v2, with a driver bridge and a zero residual.
- Impact trace: the retirement of POL-DEP-CLS-v5 and a permission change, traced through a 17-artefact dependency graph.
- Panels: separate learner and system panels at three institutions, with conflicts and borrowing.

Tests: tests/test_ch30_lab.py.
