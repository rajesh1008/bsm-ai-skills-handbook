# Chapter 6 lab: role map and authority challenge

All people, institutions and records are synthetic. Currency unit CU where amounts appear.

| File | Purpose |
|---|---|
| `evidence.json` | Six roles, thirteen essential tasks, nine coded interview statements, document references, six-month review log |
| `role_map.py` | Builds the role x task map, runs checks M1-M6, sizes the gap from the review log, derives IR-1 and TR-1, compares the three settings; writes `role_map_report.json` |
| `local_matrices.json` | Local release rules: DOM (AM-2 v2 plus delegation DEL-2026-07), XBG (XBG-AM-1), DCB (DCB-AM-1) |
| `authority.py` | Acceptance challenge: proficiency versus authority to approve; scenarios K1-K7, five answer sets; writes `acceptance/` |
| `oracle.py` | Independent recomputation from the raw JSON (no lab imports) |

Run:

```
python3 labs/ch06_role_map/role_map.py
python3 labs/ch06_role_map/authority.py
python3 labs/ch06_role_map/oracle.py
python3 -m pytest tests/test_ch06_lab.py -q
```
