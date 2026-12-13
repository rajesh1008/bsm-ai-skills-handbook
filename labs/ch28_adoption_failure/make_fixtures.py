#!/usr/bin/env python3
"""Chapter 28 fixtures: pilot case records for SK-MOV-2.4 at three synthetic institutions.

Every record is one movement-explanation case. Cell counts are declared below and expanded into
records deterministically, so the lab and the oracle both work from records, never from the counts.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"

# (institution, phase, group, stratum, tool, n, exceptions, evidence_complete)
CELLS = [
    # Domestic Bank DOM-T4: P0 before the pilot (weeks 1-4), P1 pilot for volunteers (weeks 5-8),
    # P2 staggered rollout to the non-volunteer group (weeks 9-12).
    ("DOM", "P0", "VOL", "EASY", False, 150, 12, 143),
    ("DOM", "P0", "VOL", "HARD", False, 60, 23, 48),
    ("DOM", "P0", "NON", "EASY", False, 150, 18, 142),
    ("DOM", "P0", "NON", "HARD", False, 40, 17, 32),
    ("DOM", "P1", "VOL", "EASY", True, 40, 2, 38),
    ("DOM", "P1", "VOL", "HARD", True, 160, 48, 112),
    ("DOM", "P1", "NON", "EASY", False, 160, 16, 152),
    ("DOM", "P1", "NON", "HARD", False, 40, 16, 32),
    ("DOM", "P2", "VOL", "EASY", True, 100, 5, 95),
    ("DOM", "P2", "VOL", "HARD", True, 100, 30, 70),
    ("DOM", "P2", "NON", "EASY", True, 100, 9, 95),
    ("DOM", "P2", "NON", "HARD", True, 100, 35, 70),
    # Cross-Border Group XBG-N: one pilot period, analysts choose per case whether to use the tool.
    ("XBG", "P1", "ALL", "SIMPLE", True, 60, 3, 57),
    ("XBG", "P1", "ALL", "SIMPLE", False, 90, 9, 86),
    ("XBG", "P1", "ALL", "MULTI", True, 90, 27, 72),
    ("XBG", "P1", "ALL", "MULTI", False, 60, 12, 48),
    # Digital Cooperative Bank region R-S: one pilot period, small volumes.
    ("DCB", "P1", "ALL", "STANDARD", True, 12, 1, 11),
    ("DCB", "P1", "ALL", "STANDARD", False, 18, 2, 17),
    ("DCB", "P1", "ALL", "COMPLEX", True, 8, 3, 6),
    ("DCB", "P1", "ALL", "COMPLEX", False, 2, 1, 2),
]
ANALYSTS = {"DOM": {"VOL": ["A-01", "A-02", "A-03"], "NON": ["A-04", "A-05", "A-06"]},
            "XBG": {"ALL": ["N-01", "N-02", "N-03", "N-04"]}, "DCB": {"ALL": ["S-01", "S-02"]}}
WEEKS = {"P0": [1, 2, 3, 4], "P1": [5, 6, 7, 8], "P2": [9, 10, 11, 12]}


def spread(n, k, stride):
    """Mark k of n positions deterministically, spread through the cell rather than bunched."""
    marked = set()
    i = 0
    while len(marked) < k:
        marked.add((i * stride) % n)
        i += 1
        if i > 10 * n:
            for j in range(n):
                if len(marked) < k:
                    marked.add(j)
    return marked


def build():
    records = []
    counter = {}
    for inst, phase, group, stratum, tool, n, exc, ev in CELLS:
        ex_set = spread(n, exc, 7)
        miss = spread(n, n - ev, 11)
        names = ANALYSTS[inst][group]
        for i in range(n):
            counter[inst] = counter.get(inst, 0) + 1
            records.append({
                "case": f"{inst}-{counter[inst]:04d}", "institution": inst, "phase": phase, "group": group,
                "week": WEEKS[phase][i % 4], "analyst": names[i % len(names)], "stratum": stratum,
                "stratum_labelled_at": "INTAKE", "tool_used": tool, "exception": i in ex_set,
                "evidence_complete": i not in miss,
            })
    return records


def main():
    FIX.mkdir(exist_ok=True)
    recs = build()
    (FIX / "pilot_cases.json").write_text(json.dumps({"tool": "SK-MOV-2.4", "unit": "case", "records": recs}, indent=1))
    meta = {
        "pilot": "PD-25 pilot of SK-MOV-2.4 (movement explanation assistant)",
        "institutions": {
            "DOM": {"name": "Domestic Bank", "team": "DOM-T4", "strata": ["EASY", "HARD"], "phases": ["P0", "P1", "P2"],
                    "design": "volunteer pilot in P1, staggered rollout to the non-volunteer group in P2"},
            "XBG": {"name": "Cross-Border Group", "team": "XBG-N", "strata": ["SIMPLE", "MULTI"], "phases": ["P1"],
                    "design": "analyst chooses tool use per case"},
            "DCB": {"name": "Digital Cooperative Bank", "team": "region R-S", "strata": ["STANDARD", "COMPLEX"], "phases": ["P1"],
                    "design": "analyst chooses tool use per case; small volumes"},
        },
        "positivity_min_per_arm": 20,
        "headline_claim": "Since SK-MOV-2.4 arrived, exceptions are up and evidence is weaker: the tool is making work worse.",
    }
    (FIX / "pilot_meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({"records": len(recs)}))


if __name__ == "__main__":
    main()
