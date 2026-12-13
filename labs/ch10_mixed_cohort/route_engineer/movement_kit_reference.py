"""Engineer-first route: reference solution for the kit (kept beside the stub; facilitators only)."""

DIRECTION = {"new placement": 1, "maturity": -1, "early withdrawal": -1, "interest capitalised": 1,
             "reclassification out": -1}


def unique_rows(rows):
    """One row per transaction id: an exported duplicate is the same event, not a second event."""
    seen, out = set(), []
    for r in rows:
        if r["tx"] not in seen:
            seen.add(r["tx"])
            out.append(r)
    return out


def posted_only(rows):
    return [r for r in rows if r["status"] == "posted"]


def signed_amount(row, crosswalk=None):
    """Direction from the bank's side: + means the bank owes more. Local terms go through the crosswalk."""
    t = row["type"]
    if t in DIRECTION:
        return DIRECTION[t] * row["amount"]
    for term in (crosswalk or {}).get("terms", []):
        if term["local"] == t and term["direction"] is not None:
            return term["direction"] * row["amount"]
    raise KeyError(f"no direction for {t!r}: add it to the crosswalk rather than guess")


def bridge(opening, rows, crosswalk=None):
    drivers = {}
    for r in posted_only(unique_rows(rows)):
        drivers[r["type"]] = drivers.get(r["type"], 0) + signed_amount(r, crosswalk)
    return {"opening": opening, "drivers": drivers, "closing": opening + sum(drivers.values())}


def residual(bridge_closing, ledger_closing):
    return ledger_closing - bridge_closing


def card_period_ok(period_end, closing_as_of, opening_as_of, previous_period_end):
    return closing_as_of == period_end and opening_as_of == previous_period_end
