#!/usr/bin/env python3
"""Chapter 19 fixtures (synthetic teaching data). Author: Rajesh Ranjan Mahapatra.

Writes fixtures/forms.json (task forms B0, A1, T2, T4 with calibration-panel scores), fixtures/cohort.json (eighteen
participants P-01..P-18, six per institution, with baseline, assisted, delayed and supervisor-observed practice and
reason codes for missing observations), fixtures/pilot.json (an earlier pilot that repeated the identical form),
fixtures/waitlist.json (six untrained colleagues measured on the same schedule), fixtures/design.json (study design
RE-MOV-01: phases, delays, pass mark, reason codes) and fixtures/packets.json (acceptance packet CH19-A, retest CH19-R)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FX = HERE / "fixtures"
FX.mkdir(exist_ok=True)

forms = {"task_family": "movement reconciliation", "forms": [
    {"id": "B0", "item_version": "B0-1.0", "institution_style": "DOM", "vocabulary": "fixed-term deposits", "unit": "CU thousands",
     "decision_points": 10, "exposed_to_cohort": True, "use": "baseline (independent, unaided)",
     "panel": [90, 80, 80, 70, 90, 80, 70, 80, 90, 70]},
    {"id": "A1", "item_version": "A1-1.0", "institution_style": "DOM", "vocabulary": "fixed-term deposits", "unit": "CU thousands",
     "decision_points": 10, "exposed_to_cohort": True, "use": "immediate assisted (skill RT-MOV-01 and hints)",
     "panel": [80, 80, 70, 80, 90, 70, 80, 80, 70, 80]},
    {"id": "T2", "item_version": "T2-1.0", "institution_style": "XBG", "vocabulary": "term funding", "unit": "CU millions with FX translation",
     "decision_points": 10, "exposed_to_cohort": False, "use": "delayed unaided transfer (changed task)",
     "panel": [70, 60, 70, 60, 80, 60, 70, 60, 70, 60]},
    {"id": "T4", "item_version": "T4-1.0", "institution_style": "DCB", "vocabulary": "member deposits and member shares", "unit": "CU",
     "decision_points": 10, "exposed_to_cohort": False, "use": "delayed unaided transfer (changed task, alternate)",
     "panel": [70, 70, 60, 70, 80, 60, 70, 70, 60, 70]},
]}

design = {"id": "RE-MOV-01", "pass_mark": 70, "min_delay_days": 21, "delayed_day": 28, "observation_window": "weeks 5-6",
          "phases": ["baseline", "assisted_immediate", "delayed_transfer", "supervisor_observation"],
          "behaviours": ["SOP-1 names the source vintage before using a balance", "SOP-2 states the unit and sign convention",
                         "SOP-3 closes the bridge to a zero residual or holds", "SOP-4 escalates a stale source rather than relabelling it",
                         "SOP-5 explains the largest driver in one sentence"],
          "reason_codes": {"LEFT_INSTITUTION": "left the institution before the follow-up", "ROLE_CHANGE": "moved to a role outside treasury",
                           "ABSENT_ON_DAY": "absent on the scheduled day; no re-sit within the window", "DECLINED": "declined the follow-up",
                           "SUPERVISOR_UNAVAILABLE": "supervisor unavailable in the observation window"}}

INST = ["DOM"] * 6 + ["XBG"] * 6 + ["DCB"] * 6
BASE = [50, 60, 40, 70, 30, 50, 40, 50, 30, 60, 40, 20, 60, 50, 40, 70, 30, 50]
ASSIST = [90, 90, 80, 100, 70, 90, 80, 90, 70, 90, 80, 60, 90, 90, 80, 100, 70, 90]
DELAY = [70, 80, 50, 90, None, 70, 50, 60, None, 70, None, None, 70, 70, 50, 90, None, 60]
DREASON = {5: "LEFT_INSTITUTION", 9: "ROLE_CHANGE", 11: "ABSENT_ON_DAY", 12: "LEFT_INSTITUTION", 17: "DECLINED"}
OBS = [4, 4, 2, 5, None, 3, 2, 3, None, 4, None, None, 4, 3, None, 5, None, 3]
OREASON = {5: "LEFT_INSTITUTION", 9: "ROLE_CHANGE", 11: "ABSENT_ON_DAY", 12: "LEFT_INSTITUTION", 15: "SUPERVISOR_UNAVAILABLE", 17: "DECLINED"}
cohort = {"cohort": "COH-2026-11", "participants": []}
for k in range(18):
    n = k + 1
    cohort["participants"].append({
        "id": f"P-{n:02d}", "institution": INST[k], "baseline": BASE[k], "assisted": ASSIST[k],
        "delayed": DELAY[k], "delayed_missing_reason": DREASON.get(n),
        "observed": OBS[k], "observed_missing_reason": OREASON.get(n),
        "delayed_critical_error": n in (3, 15),
    })

pilot = {"cohort": "PILOT-2026-06", "note": "Earlier pilot: day-28 follow-up re-used the identical baseline form B0; changed task T2 added at day 35.",
         "participants": [{"id": f"PL-{k+1:02d}", "baseline_B0": b, "repeat_B0_day28": r, "changed_T2_day35": c}
                          for k, (b, r, c) in enumerate(zip([40, 50, 30, 60, 50, 40, 60, 30], [80, 90, 70, 90, 90, 80, 100, 70], [50, 60, 40, 70, 60, 50, 70, 40]))]}

waitlist = {"cohort": "WAIT-2026-11", "note": "Untrained colleagues from the same desks; B0 at day 0 and T2 at day 28, no programme.",
            "participants": [{"id": f"W-{k+1:02d}", "baseline_B0": b, "delayed_T2": d}
                             for k, (b, d) in enumerate(zip([50, 40, 60, 30, 50, 40], [40, 40, 50, 30, 40, 30]))]}

packets = {
    "CH19-A": {"cohort": "COH-2027-01", "task": "Schedule the delayed follow-up for this cohort on a changed task, run it unaided after the delay, and record every missing observation with its reason. Report the denominators and compare those observed with those missing at baseline.",
               "forms_available": ["B0", "A1", "T2", "T4"], "delays_available": [10, 28], "minutes": 40,
               "participants": [{"id": f"C2-{k+1:02d}", "institution": inst, "baseline": b, "assisted": a}
                                for k, (inst, b, a) in enumerate(zip(["DCB"] * 4 + ["XBG"] * 4, [50, 40, 60, 30, 50, 40, 70, 30], [90, 80, 90, 70, 90, 80, 100, 70]))],
               "session_log": {"form": "T4", "day": 28, "assistance_mode": "unaided",
                               "results": {"C2-01": 70, "C2-02": None, "C2-03": 80, "C2-04": None, "C2-05": 60, "C2-06": 50, "C2-07": 90, "C2-08": None},
                               "reasons": {"C2-02": "ROLE_CHANGE", "C2-04": "LEFT_INSTITUTION", "C2-08": "ABSENT_ON_DAY"}}},
    "CH19-R": {"cohort": "COH-2027-02", "forms_available": ["B0", "A1", "T2", "T4"], "delays_available": [14, 35], "minutes": 40,
               "participants": [{"id": f"C3-{k+1:02d}", "institution": "DOM", "baseline": b, "assisted": a}
                                for k, (b, a) in enumerate(zip([60, 30, 50, 40, 70, 50], [90, 70, 90, 80, 100, 90]))],
               "session_log": {"form": "T2", "day": 35, "assistance_mode": "unaided",
                               "results": {"C3-01": 80, "C3-02": None, "C3-03": 60, "C3-04": None, "C3-05": 90, "C3-06": 70},
                               "reasons": {"C3-02": "DECLINED", "C3-04": "ABSENT_ON_DAY"}}},
}
for name, obj in [("forms.json", forms), ("design.json", design), ("cohort.json", cohort), ("pilot.json", pilot),
                  ("waitlist.json", waitlist), ("packets.json", packets)]:
    (FX / name).write_text(json.dumps(obj, indent=2) + "\n")
print("fixtures written: 18 participants, 8 pilot, 6 waitlist, packets CH19-A and CH19-R")
