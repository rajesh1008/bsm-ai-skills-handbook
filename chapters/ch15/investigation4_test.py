#!/usr/bin/env python3
"""Required investigation (4): the compatibility test for DOM-PACK, the Domestic Bank's 1.0.0 commentary pack.

The test asks one question of a response route: does DOM-PACK, reading the response exactly as it was built to read
1.0.0, recover the true December figures in whole CU? Run it against the in-place units change and it fails:

    python3 labs/ch15_versioning/investigation4_test.py --route R1.2    # exits 1 with the failing assertion
    python3 labs/ch15_versioning/investigation4_test.py --route R1.0    # exits 0: explicit 1.0.0 contract, exact translation

The failing run is kept as a regression test (tests/test_ch15_lab.py asserts that it still fails)."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import versioning as V  # noqa: E402


def compatibility_test(route_id: str) -> list:
    pack = next(c for c in V.fx("consumers.json")["consumers"] if c["consumer_id"] == "DOM-PACK")
    failures = []
    for cid, cr in V.december_core().items():
        seen = V.read(pack["reader"], V.encode(cr, V.ROUTE_ENCODING[route_id]))
        t = V.truth_of(cr)
        for k in ("status", "movement_cu", "residual_cu"):
            if seen[k] != t[k]:
                failures.append(f"{cid}: DOM-PACK read {k}={seen[k]} but the true value is {t[k]}")
    return failures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--route", default="R1.2")
    a = ap.parse_args()
    fails = compatibility_test(a.route)
    print(json.dumps({"route": a.route, "result": "FAIL" if fails else "PASS", "failures": fails}, indent=1))
    try:
        assert not fails, f"compatibility test failed on {a.route}: {fails[0]}"
    except AssertionError as exc:
        print("AssertionError:", exc, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
