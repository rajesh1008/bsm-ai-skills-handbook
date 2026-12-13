#!/usr/bin/env python3
"""Vary one assumption of the brief's starter.py and recompute every rate.

starter.py is kept byte-for-byte as supplied in the brief. This script is the
'vary one assumption after the first run' exercise: it takes the same four
counts as arguments, checks the same consistency rule, and prints the rates.

    python3 labs/ch01_two_million_movement/starter_variant.py 20 18 12 10
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction


def rates(cohort: int, recall: int, transfer: int, both: int) -> dict:
    if not (0 <= both <= min(recall, transfer) and recall <= cohort and transfer <= cohort):
        raise ValueError("counts are impossible")
    if recall + transfer - both > cohort:
        raise ValueError("recall + transfer - both exceeds cohort")
    neither = cohort - (recall + transfer - both)
    r = {
        "cohort": cohort, "recall": recall, "transfer": transfer, "both": both,
        "recall_only": recall - both, "transfer_only": transfer - both, "neither": neither,
        "recall_rate": Fraction(recall, cohort), "transfer_rate": Fraction(transfer, cohort),
        "transfer_given_recall": Fraction(both, recall) if recall else None,
        "recall_given_transfer": Fraction(both, transfer) if transfer else None,
    }
    return r


def show(r: dict) -> dict:
    out = {}
    for k, v in r.items():
        if isinstance(v, Fraction):
            out[k] = {"fraction": f"{v.numerator}/{v.denominator}", "pct": round(float(100 * v), 1)}
        else:
            out[k] = v
    return out


if __name__ == "__main__":
    c, rc, t, b = (int(x) for x in sys.argv[1:5])
    print(json.dumps(show(rates(c, rc, t, b)), indent=2))
