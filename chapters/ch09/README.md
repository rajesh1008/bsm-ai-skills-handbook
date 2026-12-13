# Chapter 9 lab: evidence card for a reported number

Fictional extracts for the three institutions (CU thousands), ten metric cards, label aliases and report lines; a SQLite
minimum working record (DDL, governed parameterised query, naive failing query, two partial repairs, six query cases).

    python3 labs/ch09_evidence_card/evidence.py          # evidence_report.json: governed values, queries, names, card checks E1-E8
    python3 labs/ch09_evidence_card/evidence_card_wp.py  # evidence_card_work_product.md, work_product_check.json
    python3 labs/ch09_evidence_card/period_challenge.py  # acceptance/: packet, assessor key, marked answers, blind retest
    python3 labs/ch09_evidence_card/oracle.py            # independent recomputation (reads JSON only, no lab imports)

Key results: November FTD 414,640, movement 2,000 (equals the Chapter 1 bridge); customer deposits 638,140; LDR 81.48;
XBG group-clock movement 1,440 (local clock 1,400); DCB posted movement 300 (470 with pending). Tests: tests/test_ch09_lab.py.
