# Chapter 8 lab: tool inventory and software registry

All people, tools, approvals and costs are synthetic. Amounts in CU (neutral currency unit).

| File | Purpose |
|---|---|
| `registry.json` | SR-TRY-01: three skills (SK-DEF-01 definition lookup, SK-REC-01 movement reconciliation, SK-COM-01 commentary generator) with effective-dated owners and deputies, versions, inputs, permissions, dependencies, side effects, failure codes, costs, approvals and retirement; registry policy RP-1 to RP-5; November usage; three settings |
| `people.json` | Seven synthetic people with leaving dates and absences |
| `calls.json` | Twelve calls between 27 November and 8 December 2026 |
| `registry.py` | Checks R1-R8, capability/permission/failure-mode matrix, call decisions, owner location under RP-2, costs, retirement impact, settings; writes `registry_report.json` |
| `registry_validator.py` | Validator (W1-W7) for a submitted registry; renders `software_registry_work_product.md` |
| `owner_challenge.py` | Acceptance challenge: locate the owner when a previously approved skill expires; O1-O6, blind retest O7, naive methods, marked answers |
| `oracle.py` | Independent recomputation (imports no lab code) |

```
python3 labs/ch08_software_registry/registry.py
python3 labs/ch08_software_registry/registry_validator.py
python3 labs/ch08_software_registry/owner_challenge.py
python3 labs/ch08_software_registry/oracle.py
python3 -m pytest tests/test_ch08_lab.py -q
```
