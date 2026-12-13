"""Chapter 2 lab (Session 3): interest flows, the rate move, economic value, three settings, the
balance-sheet sketch and the acceptance challenge, each checked against the independent oracle."""
import copy
import importlib.util
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parents[1] / "labs" / "ch02_miniature_ledger"
sys.path.insert(0, str(LAB))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, LAB / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


L = _load("ledger")
I = _load("institutions")
S = _load("sketch")
C = _load("challenge")
O = json.loads(subprocess.run([sys.executable, str(LAB / "oracle.py")], capture_output=True, text=True,
                              check=True).stdout)
D = Decimal


def test_oracle_does_not_import_the_lab():
    src = (LAB / "oracle.py").read_text()
    for mod in ("ledger", "institutions", "sketch", "challenge"):
        assert f"import {mod}" not in src and f"from {mod}" not in src


def test_every_entry_balances_and_every_balance_sheet_balances():
    lg = L.two_month_ledger()
    assert all(sum(a for _, a in e.lines) == 0 for e in lg.entries)
    for d in ("2026-01-01", "2026-01-31", "2026-02-01", "2026-02-28", "2026-03-01"):
        assert lg.balance_sheet(d)["balances"] is True, d


def test_monthly_measures_match_oracle():
    lg = L.two_month_ledger()
    for p, key in (("2026-01", "jan"), ("2026-02", "feb")):
        m, o = L.measures(lg, *L.PERIODS[p]), O["flows"][key]
        assert m["accrued_interest_income"] == D(o["loan_interest"])
        assert m["accrued_interest_expense"] == D(o["deposit_interest"])
        assert m["net_interest_income"] == D(o["nii"])
        assert m["cash_interest_received"] == D(o["cash_received"])
        assert m["cash_interest_paid"] == D(o["cash_paid"])


def test_balances_match_oracle():
    lg = L.two_month_ledger()
    for d, o in O["balances"].items():
        bs = lg.balance_sheet(d)
        assert bs["assets"]["CASH"] == D(o["cash"]) and bs["assets"]["INT_RECEIVABLE"] == D(o["receivable"])
        assert bs["total_assets"] == D(o["total_assets"])
        if "equity" in o:
            assert bs["total_equity"] == D(o["equity"])
    b = lg.balances("2026-02-28")
    assert -b["INT_INCOME"] == D(O["balances"]["2026-02-28"]["ytd_income"])


def test_accrued_income_is_not_cash_received_in_january():
    m = L.measures(L.two_month_ledger(), *L.PERIODS["2026-01"])
    assert m["accrued_interest_income"] == D("4.00") and m["cash_interest_received"] == 0


def test_rate_move_changes_loan_income_not_deposit_expense_and_moves_no_cash():
    up, flat = L.two_month_ledger(), L.two_month_ledger(D(0))
    mu, mf = L.measures(up, *L.PERIODS["2026-02"]), L.measures(flat, *L.PERIODS["2026-02"])
    assert mu["accrued_interest_income"] - mf["accrued_interest_income"] == D("1.00")
    assert mu["accrued_interest_expense"] == mf["accrued_interest_expense"]
    assert up.balances("2026-02-01")["CASH"] == flat.balances("2026-02-01")["CASH"]
    fall = L.measures(L.two_month_ledger(D("-0.015")), *L.PERIODS["2026-02"])
    assert fall["accrued_interest_income"] == D(O["flows"]["feb_falling_rate"]["loan_interest"])
    assert fall["net_interest_income"] == D(O["flows"]["feb_falling_rate"]["nii"])


def test_economic_values_match_oracle_closed_form():
    for name, mv in (("no_move", D(0)), ("move", L.RATE_MOVE), ("fall", -L.RATE_MOVE)):
        ev, o = L.economic_values(mv), O["economic_value_1feb"][name]
        assert ev["deposit_economic_value"] == D(o["deposit_pv"])
        assert ev["loan_economic_value"] == D(o["loan_pv"])
        assert ev["economic_value_of_equity"] == D(o["eve"])
    assert L.economic_values(D(0))["economic_value_of_equity"] == L.economic_values(D(0))["book_equity"]


def test_nii_horizon_liquidity_and_loss_match_oracle():
    assert str(L.nii_horizon(D(0))) == O["nii_feb_dec"]["no_move"]
    assert str(L.nii_horizon()) == O["nii_feb_dec"]["move"]
    dec = next(r for r in L.liquidity_position() if r["month"] == "2026-12")
    assert dec["cumulative_cash"] == D(O["cash_31dec_no_refinancing"])
    assert min(r["cumulative_cash"] for r in L.liquidity_position()) == dec["cumulative_cash"]
    ls = L.loss_scenario(D(100))
    assert ls["equity_after"] == D(O["loss_100_equity_28feb"]) and ls["balances"] is True


def test_three_settings_match_oracle():
    s = I.all_settings()
    x, c = O["settings"]["XBG"], O["settings"]["DCB"]
    assert s["XBG"]["jan"]["accrued_interest_expense"] == D(x["jan_deposit_interest"])
    assert s["XBG"]["feb"]["accrued_interest_expense"] == D(x["feb_deposit_interest"])
    assert s["XBG"]["q1_payment_31_march"] == D(x["q1_payment"])
    assert s["XBG"]["march_true_up"] == s["XBG"]["q1_payment_31_march"] - sum(s["XBG"]["monthly_deposit_accruals_q1"].values())
    assert s["DCB"]["jan"]["interest_credited"] == D(c["jan_credited"])
    assert s["DCB"]["feb"]["interest_credited"] == D(c["feb_credited"])
    assert s["DCB"]["jan"]["net_interest_income"] == D(c["jan_nii"])
    assert s["DCB"]["deposit_closing_2026-02-28"] == D(c["deposit_28feb"])
    # the same rate move raises Domestic Bank's NII and lowers the cooperative's
    assert s["DOM"]["feb"]["net_interest_income"] > s["DOM"]["jan"]["net_interest_income"]
    assert s["DCB"]["feb"]["net_interest_income"] < s["DCB"]["jan"]["net_interest_income"]


def test_crosswalk_covers_all_three_settings():
    cw = json.loads((LAB / "crosswalk.json").read_text())
    assert set(cw["decision_rights"]) == {"DOM", "XBG", "DCB"}
    for t in cw["terms"]:
        assert {"neutral", "definition", "DOM", "XBG", "DCB"} <= set(t)


def test_generated_sketches_validate_and_are_reproducible(tmp_path):
    before = {p.name: p.read_text() for p in (LAB / "sketch").glob("*")}
    res = json.loads(subprocess.run([sys.executable, str(LAB / "sketch.py")], capture_output=True, text=True,
                                    check=True).stdout)
    assert all(v == [] for v in res["validation"].values())
    after = {p.name: p.read_text() for p in (LAB / "sketch").glob("*")}
    assert before == after and len(after) == 6


def _feb():
    return json.loads((LAB / "sketch" / "DOM-2026-02-bank.json").read_text())


def test_sketch_validator_catches_a_flow_quoted_as_a_closing_balance():
    s = _feb()
    ri = next(a for a in s["accounts"] if a["account"] == "INT_RECEIVABLE")
    ri["closing"]["amount"] = "9.00"                    # the YTD income figure written in as a stock
    assert "S4:INT_RECEIVABLE" in S.validate_sketch(s)


def test_sketch_validator_catches_missing_perspective_and_mislabelled_stock():
    s = _feb()
    s["perspective"] = ""
    assert "S2" in S.validate_sketch(s)
    s = _feb()
    s["accounts"][0]["closing"]["period"] = "2026-02-01..2026-02-28"
    assert any(p.startswith("S5:CASH") for p in S.validate_sketch(s))


def test_sketch_validator_catches_profit_not_reaching_equity_and_bad_measures():
    s = _feb()
    s["measures"]["net_interest_income"] = "5.00"
    assert "S6" in S.validate_sketch(s)
    s = _feb()
    s["measures"]["cash_interest_received"] = "5.00"
    assert "S7" in S.validate_sketch(s)


def test_depositor_perspective_mirrors_the_bank():
    dep = json.loads((LAB / "sketch" / "DOM-2026-02-depositor.json").read_text())
    bank = _feb()
    assert dep["perspective"] == "depositor" and dep["partial"] is True
    claim = next(a for a in dep["accounts"] if a["account"] == "DEPOSIT_CLAIM_ON_BANK")
    liab = next(a for a in bank["accounts"] if a["account"] == "DEP_FTD")
    assert claim["closing"]["amount"] == liab["closing"]["amount"] and claim["side"] == "asset" != liab["side"]
    assert dep["measures"]["accrued_interest_income"] == bank["measures"]["accrued_interest_expense"]


def test_challenge_verdicts_and_figures():
    k = {n: C.run_case(n) for n in C.CASES}
    ch = O["challenge"]
    assert k["ytd_balance"]["verdict"] == "NUMBER_WRONG"
    assert k["ytd_balance"]["claimed"] == D(ch["ytd_income_28feb"])
    assert k["receivable_coincidence"]["verdict"] == "NUMBER_CORRECT_METHOD_INVALID"
    assert k["partial_payment"]["verdict"] == "NUMBER_WRONG"
    assert k["partial_payment"]["basis_rollforward"]["closing"] == D(ch["receivable_28feb_partial_payment"])
    assert k["partial_payment"]["overdue_interest_at_end"] == D(ch["overdue_partial"])
    assert k["partial_payment"]["escalation"]
    for n in k:
        pi = k[n]["period_interest"]
        assert pi["methods_agree"] and pi["sum_of_accruals"] == D(ch["feb_interest"])
        assert k[n]["loan_closing_balance"] != pi["sum_of_accruals"]


def test_claim_is_correct_by_rule_when_books_are_closed_monthly():
    """The assessor key's 'fact that would change the conclusion': a monthly closing entry."""
    lg = L.two_month_ledger()
    lg.post("CL1", "2026-01-31", "Close January income and expense to equity", ("INT_INCOME", "4.00"),
            ("INT_EXPENSE", "-2.25"), ("EQUITY", "-1.75"), kind="closing")
    r = C.assess_claim(lg, "2026-02-01", "2026-02-28", D("5.00"), "INT_INCOME")
    assert r["verdict"] == "CLAIM_CORRECT_METHOD_VALID"
    assert lg.balance_sheet("2026-02-28")["balances"] is True


def test_acceptance_files_regenerate_identically():
    acc = LAB / "acceptance"
    before = {p.name: p.read_text() for p in acc.glob("*")}
    subprocess.run([sys.executable, str(LAB / "challenge.py")], capture_output=True, check=True)
    after = {p.name: p.read_text() for p in acc.glob("*")}
    assert before == after
    assert {"learner_packet_ytd_balance.md", "retest_partial_payment.md", "assessor_key.json", "near_miss.md"} <= set(after)
    # the learner packet does not contain the answer
    packet = before["learner_packet_ytd_balance.md"]
    assert "NUMBER_WRONG" not in packet and "assessor" not in packet.lower()


def test_ledger_rejects_duplicate_entry_ids():
    lg = L.opening_ledger()
    with pytest.raises(ValueError, match="duplicate"):
        lg.post("J1", "2026-01-02", "again", ("CASH", 1), ("EQUITY", -1))
