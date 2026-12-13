# Lab ch03: four mechanisms, one question

Question carried over from Chapter 2: "What was the Domestic Bank's interest income for February 2026?" All data synthetic.

- mechanisms.py - exact calculation (Decimal), dated dictionary lookup of versioned definitions (never guesses), template that refuses missing slots (section 3.1-3.2)
- facts.py - fact table read from the Chapter 2 ledger for the partial-payment retest and the paid-in-full ledger (nothing typed by hand)
- retrieval.py - eight-document synthetic library, transparent word-overlap ranking, entity/date/status filters (section 3.3)
- drafts.py - four HAND-WRITTEN illustrative drafts (not model output) and a numeric claim checker with two attribution rules, naive "priority" and default "position" (section 3.4)
- agent.py - six scripted policies standing in for an agent's run-time choices, executed against real tools; trace checker for decision points D1-D5 (section 3.5)
- comparison.py - work product: the mechanism comparison for the February commentary task (12 steps), validator codes M1-M6, three flawed variants (section 3.7)
- acceptance.py - acceptance challenge: identify which part of the task can be solved with a simple calculation; key, four marked submissions, retest key on the paid-in-full ledger (section 3.8); writes acceptance/
- oracle.py - independent figures from the loan and deposit terms in words (Fractions; imports no lab module)

Run: `python3 retrieval.py; python3 drafts.py; python3 agent.py; python3 comparison.py; python3 acceptance.py; python3 oracle.py`
No language model is called anywhere in this lab and no claim about model behaviour is made from it.
