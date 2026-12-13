#!/usr/bin/env python3
"""Expert case conference, first attempt (Part I): measure the learner and the tool separately.

Packet (conference/packet.md): a desk of 20 analysts; unaided task score 60% -> 70%; tool-assisted
75% -> 90%. The answer key (conference/assessor_key.json) is written separately and is not in the packet.
Every variant below is synthetic and constructed to show what the four observations cannot rule out.
All arithmetic is exact (Fractions).  Usage: python3 case_conference.py
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESK = 20
OBS = {"unaided": (12, 14), "assisted": (15, 18)}   # passes before, after, out of 20 each time


def pct(x: F) -> str:
    v = x * 100
    return str(v.numerator) if v.denominator == 1 else f"{float(v):.1f}"


def headline() -> dict:
    out = {}
    for mode, (b, a) in OBS.items():
        out[mode] = {"before": F(b, DESK), "after": F(a, DESK), "change_points": (F(a, DESK) - F(b, DESK)) * 100}
    out["gap_before_points"] = (out["assisted"]["before"] - out["unaided"]["before"]) * 100
    out["gap_after_points"] = (out["assisted"]["after"] - out["unaided"]["after"]) * 100
    return out


def case_mix() -> dict:
    """Variant A: the same people, harder cases before. Hard/easy counts change; within-stratum rates
    for unaided work do not change at all."""
    before = {"hard": (10, {"unaided": 4, "assisted": 6}), "easy": (10, {"unaided": 8, "assisted": 9})}
    after = {"hard": (5, {"unaided": 2, "assisted": 3}), "easy": (15, {"unaided": 12, "assisted": 15})}
    rows = {}
    for mode in ("unaided", "assisted"):
        tot_b = sum(v[1][mode] for v in before.values())
        tot_a = sum(v[1][mode] for v in after.values())
        rows[mode] = {"overall_before": F(tot_b, DESK), "overall_after": F(tot_a, DESK),
                      "hard_before": F(before["hard"][1][mode], before["hard"][0]),
                      "hard_after": F(after["hard"][1][mode], after["hard"][0]),
                      "easy_before": F(before["easy"][1][mode], before["easy"][0]),
                      "easy_after": F(after["easy"][1][mode], after["easy"][0])}
        # reweight the after-period stratum rates to the before-period mix (10 hard, 10 easy)
        rows[mode]["after_at_before_mix"] = (rows[mode]["hard_after"] * 10 + rows[mode]["easy_after"] * 10) / DESK
    return rows


def attendance() -> dict:
    """Variant B: four analysts who failed before leave; four experienced transfers join and pass.
    Stayers: 16 people, 12 passes before; 10 passes after."""
    stayers_before, stayers_after, n_stay = 12, 10, 16
    joiners_pass, n_join = 4, 4
    return {"headline_before": F(stayers_before + 0, DESK), "headline_after": F(stayers_after + joiners_pass, DESK),
            "stayers_before": F(stayers_before, n_stay), "stayers_after": F(stayers_after, n_stay),
            "joiners_after": F(joiners_pass, n_join)}


def report() -> dict:
    h, m, a = headline(), case_mix(), attendance()
    conv = lambda d: {k: (pct(v) if isinstance(v, F) and k not in ("change_points", "gap_before_points", "gap_after_points") else str(v) if isinstance(v, F) else conv(v) if isinstance(v, dict) else v) for k, v in d.items()}
    return {"headline": conv(h), "case_mix": conv(m), "attendance": conv(a)}


def write_key() -> None:
    (HERE / "conference").mkdir(exist_ok=True)
    key = {
        "question": "What can the four observations establish?",
        "establishes": ["On the tasks given, the desk's unaided pass rate was 60% then 70%, and its assisted pass rate 75% then 90%.",
                        "In both periods assisted work passed more often than unaided work on those tasks (gap 15 then 20 points)."],
        "cannot_establish": ["That any individual improved (the people may differ: attendance variant).",
                             "That capability improved at all (the task mix may differ: case-mix variant reproduces the unaided rise with no change inside either stratum).",
                             "That the tool caused the assisted rise, or training caused the unaided rise (no comparison group, no randomisation, no delayed measure).",
                             "Anything about transfer to unfamiliar work, or about work done when the tool is unavailable."],
        "balanced_design": ["Same people in both periods, attrition reported.",
                            "Comparable task forms of equal difficulty, assigned by rule (each person sees each form once, order counterbalanced).",
                            "Unaided condition on every person in every period, scored blind.",
                            "Delayed transfer task on an unseen case, at least two weeks later.",
                            "Learner and tool scored on separate records; assisted results never substitute for unaided ones."],
        "still_missing_for_causal_attribution": "A comparison of people who did and did not receive the training (or tool) over the same period, assigned by a rule that does not depend on ability, such as a staggered rollout; this is revisited in Parts IV and VI.",
        "computed": report()}
    (HERE / "conference" / "assessor_key.json").write_text(json.dumps(key, indent=2) + "\n")


if __name__ == "__main__":
    write_key()
    print(json.dumps(report(), indent=2))
