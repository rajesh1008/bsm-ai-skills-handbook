"""Command line: python -m bsm_skills explain|score-lesson|discover|pin|cohort-rates ..."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from bsm_skills.artefact import to_dict, to_markdown
from bsm_skills.lesson import load_json, score_learner
from bsm_skills.movement import explain_movement


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bsm_skills")
    sub = p.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("explain", help="Bridge a balance sheet movement and check its evidence")
    e.add_argument("--lab", type=Path, required=True)
    e.add_argument("--case", required=True)
    e.add_argument("--out", type=Path, help="Folder for artefact.json and artefact.md")
    s = sub.add_parser("score-lesson", help="Score learner records against the Pathway A rubric")
    s.add_argument("--lab", type=Path, required=True)
    d = sub.add_parser("discover", help="Disagreement register for a discovery packet")
    d.add_argument("--lab", type=Path, required=True)
    d.add_argument("--closing-date", default="2026-11-30")
    d.add_argument("--decision-date", default="2026-12-01")
    k = sub.add_parser("pin", help="Pin the decision and the evidence a reviewer would ask for")
    k.add_argument("--lab", type=Path, required=True)
    k.add_argument("--case", required=True)
    k.add_argument("--decision-date", default="2026-12-01")
    r = sub.add_parser("cohort-rates", help="Run the parameterised cohort query on the minimum working records")
    r.add_argument("--records", type=Path, required=True)
    r.add_argument("--cohort", required=True)
    r.add_argument("--task-family", default="FTD_MOVEMENT")
    r.add_argument("--phase", default="POST")
    r.add_argument("--cutoff", required=True)
    a = p.parse_args(argv)

    if a.cmd in ("discover", "pin", "cohort-rates"):
        from datetime import date
        if a.cmd == "discover":
            from bsm_skills.discovery import disagreement_register, load_packet
            oracle_path = a.lab / "oracle_output.json"
            oracle = json.loads(oracle_path.read_text())["cases"] if oracle_path.exists() else None
            reg = disagreement_register(load_packet(a.lab / "discovery_packet"), date.fromisoformat(a.closing_date),
                                        date.fromisoformat(a.decision_date), oracle)
            print(json.dumps(reg, indent=2))
            return 0
        if a.cmd == "pin":
            from bsm_skills.acceptance import pin_decision
            print(json.dumps(pin_decision(a.lab, a.case, a.lab / "discovery_packet",
                                          date.fromisoformat(a.decision_date)), indent=2))
            return 0
        from bsm_skills.records import cohort_rates
        print(json.dumps(cohort_rates(a.records, cohort_id=a.cohort, task_family=a.task_family,
                                      phase=a.phase, cutoff=a.cutoff)))
        return 0

    if a.cmd == "explain":
        res = explain_movement(a.lab, a.case)
        md = to_markdown(res)
        if a.out:
            a.out.mkdir(parents=True, exist_ok=True)
            (a.out / "artefact.json").write_text(json.dumps(to_dict(res), indent=2, sort_keys=True) + "\n")
            (a.out / "artefact.md").write_text(md)
        print(md)
        return 0 if res.releasable else 2

    lesson = a.lab / "lesson"
    quiz, cards, rubric = (load_json(lesson / n) for n in ("terminology_quiz.json", "diagnostic_cards.json", "rubric.json"))
    learners = load_json(lesson / "sample_learner_records.json")["learners"]
    print(json.dumps([score_learner(l, quiz, cards, rubric) for l in learners], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
