#!/usr/bin/env python3
"""Independent oracle for Chapter 4: recomputes each Chapter 1 case's bridge from the Chapter 1 oracle's
own output (labs/ch01_two_million_movement/oracle_output.json, itself computed without the bsm_skills
package) and states the 2.0.0 amounts by multiplying by one thousand. Imports no Chapter 4 module and no
bsm_skills module."""
import json
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "ch01_two_million_movement" / "oracle_output.json"


def expected() -> dict:
    cases = json.loads(SRC.read_text())["cases"]
    out = {}
    for name, c in cases.items():
        explained = sum(d["amount_from_extract"] for d in c["drivers"])
        movement = c["closing_balance"] - c["opening_balance"]
        out[name] = {"movement_k": movement, "explained_k": explained, "residual_k": movement - explained,
                     "movement_cu": str(movement * 1000), "verdict": c["verdict"],
                     "exceptions": sorted(f"{f['driver_code']}:{f['rule']}" for f in c["findings"])}
    return out


if __name__ == "__main__":
    print(json.dumps(expected(), indent=2))
