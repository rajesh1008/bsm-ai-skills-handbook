"""The six checks K1-K6 of the engineer-first route, run against a kit module by lesson.run_checks().
Named without a test_ prefix so the repository's own pytest run does not collect the deliberately failing stub.
Each check returns (passed, sentence) where the sentence states expected and actual values (provision AX-3)."""
import json
from pathlib import Path

FIX = json.loads((Path(__file__).resolve().parent / "cases" / "teaching_fixture.json").read_text())


def k1(kit):
    got = len(kit.unique_rows(FIX["rows"]))
    return got == 5, f"K1 expected 5 distinct transactions after removing the repeated N1 row; got {got}."


def k2(kit):
    got = sorted(r["tx"] for r in kit.posted_only(kit.unique_rows(FIX["rows"])))
    return got == ["I1", "M1", "N1", "R1"], f"K2 expected posted rows I1, M1, N1, R1; got {', '.join(got)}."


def k3(kit):
    got = kit.signed_amount({"tx": "I1", "type": "interest capitalised", "amount": 12, "status": "posted"})
    return got == 12, f"K3 expected capitalised interest of 12 to increase what the bank owes (+12); got {got:+d}."


def k4(kit):
    got = kit.bridge(FIX["opening"], FIX["rows"])["closing"]
    return got == 1022, f"K4 expected a closing balance of 1,022; got {got:,}."


def k5(kit):
    ok = kit.residual(1022, FIX["ledger_closing"]) == 0 and kit.residual(1322, FIX["ledger_closing"]) == -300
    return ok, ("K5 expected residual 0 for a bridge of 1,022 and -300 for a bridge of 1,322 against the ledger's 1,022; got "
                f"{kit.residual(1022, FIX['ledger_closing'])} and {kit.residual(1322, FIX['ledger_closing'])}.")


def k6(kit):
    g, b = FIX["card_extracts"]["good"], FIX["card_extracts"]["bad"]
    ok_good = kit.card_period_ok("2026-11-30", g["closing_as_of"], g["opening_as_of"], "2026-10-31")
    ok_bad = kit.card_period_ok("2026-11-30", b["closing_as_of"], b["opening_as_of"], "2026-10-31")
    return ok_good and not ok_bad, (f"K6 expected the November-dated card accepted and the October-dated card rejected; got "
                                    f"{'accepted' if ok_good else 'rejected'} and {'accepted' if ok_bad else 'rejected'}.")


CHECKS = [k1, k2, k3, k4, k5, k6]
