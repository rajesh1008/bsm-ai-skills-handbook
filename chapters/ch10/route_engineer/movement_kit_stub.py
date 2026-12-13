"""Engineer-first route: the starting kit learners receive. Every function is deliberately naive, and all six checks
in exercise_checks.py fail against it. Learners make the checks pass one at a time (steps T1-T5)."""

DIRECTION = {"new placement": 1, "maturity": -1, "early withdrawal": -1, "interest capitalised": -1,
             "reclassification out": -1}


def unique_rows(rows):
    return list(rows)


def posted_only(rows):
    return list(rows)


def signed_amount(row, crosswalk=None):
    return DIRECTION[row["type"]] * row["amount"]


def bridge(opening, rows, crosswalk=None):
    drivers = {}
    for r in posted_only(unique_rows(rows)):
        drivers[r["type"]] = drivers.get(r["type"], 0) + signed_amount(r, crosswalk)
    return {"opening": opening, "drivers": drivers, "closing": opening + sum(drivers.values())}


def residual(bridge_closing, ledger_closing):
    return 0


def card_period_ok(period_end, closing_as_of, opening_as_of, previous_period_end):
    return True
