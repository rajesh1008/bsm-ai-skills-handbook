"""Render a MovementResult as a reviewable artefact (JSON for machines, Markdown for people)."""
from __future__ import annotations

from bsm_skills.movement import MovementResult


def _m(v: int) -> str:
    """CU thousands -> CU millions with two decimals, signed."""
    return f"{v / 1000:+,.2f}m"


def to_dict(res: MovementResult) -> dict:
    b = res.bridge
    return {
        "case_id": res.case_id,
        "line_id": b.line_id,
        "opening_balance": b.opening_balance,
        "closing_balance": b.closing_balance,
        "movement": b.movement,
        "drivers": sorted(({"driver_code": ln.driver_code, "amount_from_extract": ln.amount} for ln in b.lines),
                          key=lambda d: d["driver_code"]),
        "explained": b.explained,
        "residual": b.residual,
        "comparability_failures": res.comparability_failures,
        "findings": [{"driver_code": f.driver_code, "rule": f.rule} for f in res.findings],
        "verdict": res.verdict,
    }


def to_markdown(res: MovementResult) -> str:
    b = res.bridge
    out = [f"# Movement explanation: {res.line_name} ({b.line_id})", "",
           f"Entity: {res.entity}. Case: {res.case_id} - {res.title}.", "",
           f"Period: {b.opening_date} to {b.closing_date}. Unit: CU thousands.", "",
           "| Step | Amount (CU k) |", "|---|---:|",
           f"| Opening balance {b.opening_date} | {b.opening_balance:,} |"]
    for ln in b.lines:
        out.append(f"| {ln.description} ({ln.driver_code}) | {ln.amount:+,} |")
    out += [f"| Explained movement | {b.explained:+,} |",
            f"| Closing balance {b.closing_date} | {b.closing_balance:,} |",
            f"| Reported movement | {b.movement:+,} |",
            f"| Residual (unexplained) | {b.residual:+,} |", "",
            "Comparability: " + ("all checks passed" if not res.comparability_failures
                                 else "FAILED " + ", ".join(res.comparability_failures)), ""]
    if res.findings:
        out.append("Evidence findings:")
        out += [f"- {f.driver_code} [{f.rule}]: {f.message}" for f in res.findings]
    else:
        out.append("Evidence findings: none.")
    out += ["", f"Verdict: **{res.verdict}**", ""]
    if res.releasable:
        top = sorted(b.lines, key=lambda x: abs(x.amount), reverse=True)[:2]
        out.append(f"Draft commentary (for reviewer approval): {res.line_name} rose by {_m(b.movement)} "
                   f"in the month. The largest drivers were {top[0].description.lower()} ({_m(top[0].amount)}) "
                   f"and {top[1].description.lower()} ({_m(top[1].amount)}); the bridge reconciles with no residual.")
    else:
        out.append("Draft commentary: WITHHELD. Commentary may not be written until the findings above are resolved.")
    out += ["", "Provenance:"]
    out += [f"- {p['driver_code']}: {p['source_system']} / {p['owner']} / {p['extract_path']} "
            f"sha256={p['sha256'][:12]}... as_of={p['as_of_date']} extracted_at={p['extracted_at']} rows={p['rows']}"
            for p in res.provenance]
    return "\n".join(out) + "\n"
