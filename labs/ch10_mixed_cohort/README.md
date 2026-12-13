# Chapter 10 lab: mixed-cohort lesson assessed on the cooperative bank

One objective (MCL-MOV-01), two routes (ROUTE-P paper, 100 minutes; ROUTE-T failing checks, 95 minutes), one assessment
(AS-DCB-11, 40 minutes plus up to a quarter) on the Digital Cooperative Bank's November member savings. The 16-learner
cohort is synthetic.

    python3 labs/ch10_mixed_cohort/exercise_checks.py                  # K1-K6 against the stub (all fail)
    python3 labs/ch10_mixed_cohort/lesson.py           # lesson_report.json, worksheets, mixed_cohort_lesson_work_product.md (M1-M8)
    python3 labs/ch10_mixed_cohort/route_challenge.py  # acceptance/: designs D1-D4 vs C1-C6, marks, blind retest D5
    python3 labs/ch10_mixed_cohort/oracle.py           # independent recomputation

Key results: closing 48,800, movement 300, residual 0; passes 6/8 vs 5/8, Fisher two-sided p = 1.000; characteristic
errors A4-DUP (paper) and A3-SIGN (tests). Tests: tests/test_ch10_lab.py.
