# Lab ch02: a miniature bank ledger

Synthetic setting 1 (Domestic Bank), with the Cross-Border Group and Digital Cooperative Bank variants of section 2.6. Amounts in CU (whole units, not thousands) so each entry can be traced by hand. All product terms, rates and rules are synthetic.

| File | Purpose | Sections |
|---|---|---|
| ledger.py | Balanced journal (J1-J11), balances, period flows, the three interest measures, one rate move (+1.50 points from 1 February 2026, parameterised), economic values under the teaching model, NII horizon, cash-flow ladder and liquidity position, credit-loss scenario | 2.1-2.5 |
| institutions.py | The same two months under XBG (actual/365, quarterly payment, true-up) and DCB (variable member savings, capitalised interest, fixed loan) | 2.6 |
| crosswalk.json | Neutral terms, definitions, local labels and decision rights for DOM, XBG, DCB | 2.6 |
| sketch.py, sketch/ | Work product: balance-sheet sketch (bank Jan, bank Feb, depositor Feb) and validator S1-S7 | 2.7 |
| challenge.py, acceptance/ | Acceptance challenge: learner packet (YTD balance claim), worked control (receivable coincidence), retest (partial payment), assessor key, marked near-miss | 2.8 |
| oracle.py | Independent oracle (Fractions, closed-form annuity, running totals); imports none of the above | all |

Commands (from the repository root):

    python3 labs/ch02_miniature_ledger/ledger.py
    python3 labs/ch02_miniature_ledger/institutions.py
    python3 labs/ch02_miniature_ledger/sketch.py
    python3 labs/ch02_miniature_ledger/challenge.py
    python3 labs/ch02_miniature_ledger/oracle.py
    python3 -m pytest -q tests/test_ch02_ledger.py tests/test_ch02_lab.py tests/test_ch02_manuscript.py

Teaching-model assumptions for economic value (section 2.4): flat curves; the deposit discounted at the reference rate with monthly compounding; the floating loan's coupons projected at, and discounted at, the reset loan rate (constant margin); cash at face; contractual dates certain.
