# Examination 1 - Part I (after Chapters 1-5)

Performance: explain the desk decision to a new joiner using a hand trace. Examiner's change: date (V-DATE),
sign (V-SIGN) or party (V-PARTY). Evidence for progression: drawing, own-words glossary, event sequence,
named owner, one limitation - plus a correct re-trace under the examiner's change. Synthetic; CU thousands.

| File | Role |
|---|---|
| learner_packet.md | Learner packet: prerequisites, 90-minute time estimate, permitted aids, events, tasks, diagnostic route |
| diagnostic_key.json | Key to the three-item diagnostic route for experienced readers |
| exam.py | Assessor key generator (assessor_key.json) and marker for five synthetic submissions (submissions_marked.json) |
| near_miss_marked.md | Marked near-miss X-02 (sign change not re-traced) |
| reassessment_packet.md | Changed version for reassessment (March 2027) |
| oracle.py | Independent oracle: parses the packets' event tables, exact Fractions, no import of exam.py |

Figure E1.1 (figures/part01/fig-e1-1-february-bridge.*) is generated from exam.py by tools/make_figures_part01.py.

    python3 exam.py && python3 oracle.py
