# Start here: companion archive for The Balance Sheet Management AI Skills Handbook

Author: Rajesh Ranjan Mahapatra. Book 10 in the AI Practitioner Playbooks series.

This archive is the teaching repository behind the book: every lab, oracle, test, figure and tool, plus the
Markdown manuscript the editions are built from. Everything is synthetic and deterministic.

1. Use Python 3.11 or later. The labs and src/bsm_skills use the standard library only; the test suite needs pytest.
2. From the unpacked folder run: python3 starter.py   then: python3 -m pytest -q   (the whole suite should pass).
3. Each chapter's lab lives in labs/chNN_*/ (examinations in labs/examNN_*/). Run its scripts and then its
   independent oracle (oracle.py), which reads the lab's JSON outputs only and imports no lab code.
4. README.md lists the exact command for every lab and figure. Figures are regenerated with
   python3 tools/make_figures_partNN.py and ship as SVG, PNG, CSV and JSON in figures/.
5. python3 tools/wordcount.py manuscript reproduces the narrative word count; python3 tools/dupcheck.py
   repeats the duplicate-prose check; python3 tools/build_editions.py rebuilds the HTML, PDF and EPUB editions
   (needs pandoc 3.x, WeasyPrint and Pillow).
