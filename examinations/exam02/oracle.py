"""Independent oracle for Examination 2. Parses raw_inputs.json, reassessment_inputs.json and data_contract.json and
recomputes the as-at closing, residual and exception list for each examiner change with its own code.
Imports nothing from exam.py. Run: python3 labs/exam02_part_two/oracle.py
"""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(D, "raw_inputs.json")))
rea = json.load(open(os.path.join(D, "reassessment_inputs.json")))
SIGN = {"placement": 1, "interest_cap": 1, "maturity": -1, "early_break": -1}


def solve(opening, rows, control, cutoff, month):
    bal, exc = opening, []
    for r in rows:
        if r["product_label"] == "Sight deposits":
            continue
        if r["product_label"] != "Term deposits":
            exc.append(r["row_id"]); continue
        if r["unit"] != "CU thousands":
            exc.append(r["row_id"]); continue
        if r["observed_at"] > cutoff or r["status"] != "posted" or r["value_date"][:7] != month:
            exc.append(r["row_id"]); continue
        bal += SIGN[r["event"]] * r["amount"]
    return {"closing": bal, "residual": control - bal, "exceptions": sorted(exc)}


def rows_with(change):
    rows = [dict(r) for r in base["rows"]]
    control = base["control"]["closing"]
    if change == "V-LABEL":
        rows[2]["product_label"] = "Deposits"
    if change == "V-UNIT":
        rows[0]["unit"], rows[0]["amount"] = None, 2400000
    if change == "V-LATE":
        rows.append({"row_id": "R09", "product_label": "Term deposits", "event": "placement", "amount": 500,
                     "unit": "CU thousands", "value_date": "2027-01-28", "observed_at": "2027-02-03T10:00", "status": "posted"})
        control = 97585
    return rows, control


out = {}
for ch in ("BASE", "V-LABEL", "V-LATE", "V-UNIT"):
    rows, control = rows_with(ch)
    out[ch] = solve(base["opening"], rows, control, base["cutoff"], base["period"])
rows, control = rows_with("V-LATE")
out["V-LATE-rerun"] = solve(base["opening"], rows, control, "2027-02-04T09:00", base["period"])
out["reassessment"] = solve(rea["opening"], rea["rows"], rea["control"]["closing"], rea["cutoff"], rea["period"])
print(json.dumps(out, indent=1))
