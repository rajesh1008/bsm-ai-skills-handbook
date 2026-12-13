#!/usr/bin/env python3
"""Independent oracle for Examination 1. Imports nothing from exam.py. Reads the event tables in
learner_packet.md and reassessment_packet.md directly, applies the period rule and the examiner's changes
with exact Fractions, and prints the expected closing balances, movements and running balances."""
import json
import re
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4}


def table(md, first_col):
    rows = []
    for line in md.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and re.fullmatch(first_col, cells[0]):
            rows.append(cells)
    return rows


def amount(text):
    n = Fraction(int(re.search(r"(?<![A-Za-z\d-])(\d+)(?![\d-])", text).group(1)))
    if "is repaid" in text or "withdraws" in text or ("moved" in text and "into C1's instant" in text):
        return -n
    return n


def run(packet, month, opening, flip=None, redate=None):
    rows = table((HERE / packet).read_text(), r"[ER]\d")
    bal, seq = opening, []
    for ev, d, text in rows:
        day, mon = d.split()
        if redate and ev == redate:
            day, mon = "28", "Feb"
        if MONTHS[mon] != month:
            continue
        a = amount(text)
        if flip == ev:
            a = -a
        bal += a
        seq.append(int(bal))
    return {"closing": int(bal), "movement": int(bal - opening), "sequence": seq}


def main():
    feb_open = Fraction(500 + 400 + 300)
    out = {"BASE": run("learner_packet.md", 2, feb_open), "V-DATE": run("learner_packet.md", 2, feb_open, redate="E7"),
           "V-SIGN": run("learner_packet.md", 2, feb_open, flip="E5"),
           "REASSESS": run("reassessment_packet.md", 3, Fraction(454 + 252 + 150)),
           "C1_total_claim": int(Fraction(500) - 50 + 50 + 4), "C1_income": 4}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
