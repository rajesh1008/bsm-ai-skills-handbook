# Chapter 7 lab: competency inventory and prerequisite graph

All learners, items and institutions are synthetic. Amounts in CU (neutral currency unit).

| File | Purpose |
|---|---|
| `inventory.json` | PG-MOV-01: 17 competency nodes with prerequisites, supported tasks (T01-T12 from Chapter 6), supported actions and failure recognition; remedial exercises; three settings |
| `diagnostic.json` | DIAG-MOV-01: 12 core items (percentages and units, accounting flow, data grain, evidence validity) plus a 3-item Python screen; every wrong option carries an error code mapped to a node and an exercise |
| `learners.json` | Ten-learner cohort and one blind-retest learner |
| `graph.py` | Validates the graph (G1-G6), computes levels and role closures, diagnoses and routes each learner, compares error routing with area-score routing, three-setting report; writes `inventory_report.json` |
| `graph_validator.py` | Validator (W1-W8) for a submitted prerequisite graph; renders `prerequisite_graph_work_product.md` |
| `units_challenge.py` | Acceptance challenge: a learner fluent in Python who misunderstands financial units; packet, key, four marked answers, blind retest |
| `oracle.py` | Independent recomputation from the raw JSON (imports no lab code) |

```
python3 labs/ch07_prerequisite_graph/graph.py
python3 labs/ch07_prerequisite_graph/graph_validator.py
python3 labs/ch07_prerequisite_graph/units_challenge.py
python3 labs/ch07_prerequisite_graph/oracle.py
python3 -m pytest tests/test_ch07_lab.py -q
```
