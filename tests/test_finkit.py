from dataclasses import replace
from datetime import date

import pytest

from finkit.cashflow import net_present_value, present_value
from finkit.cli import main
from finkit.loans import equal_principal_schedule, flat_rate_installment
from finkit.tokenization import TokenLedger, Transfer
from finkit.waterfall import senior_bond_waterfall

START = date(2024, 1, 1)


def test_present_value_of_one_year():
    assert present_value(110, 0.10, 365) == pytest.approx(100)


def test_npv_matches_the_original_scripts():
    pool = [(date(2024, 1, 15), 5000), (date(2024, 2, 15), 5000), (date(2024, 3, 15), 5000),
            (date(2024, 4, 15), 105000)]
    assert net_present_value(pool, 0.25, START) == pytest.approx(113072.17, abs=0.005)
    by_day = [(0, -100000), (30, 50000), (60, 20000), (180, 100000), (365, 250000)]
    assert sum(present_value(cash, 0.20, days) for days, cash in by_day) == pytest.approx(
        268400.29, abs=0.005)


def test_npv_ignores_settled_cash_flows():
    flows = [(date(2023, 12, 31), 999), (START, 50)]
    assert net_present_value(flows, 0.3, START) == 50


def test_equal_principal_schedule():
    plan = equal_principal_schedule(12000, 0.02, 3)
    assert [p.interest for p in plan] == pytest.approx([240, 160, 80])
    assert [p.balance for p in plan] == pytest.approx([8000, 4000, 0])
    assert plan[0].total == pytest.approx(4240)


def test_flat_rate_costs_more_than_a_falling_balance():
    flat = flat_rate_installment(12000, 0.02, 3)
    assert flat == pytest.approx(4240)
    assert flat * 3 > sum(p.total for p in equal_principal_schedule(12000, 0.02, 3))


@pytest.mark.parametrize(("amount", "months"), [(0, 3), (-5, 3), (100, 0)])
def test_impossible_loans_are_refused(amount, months):
    with pytest.raises(ValueError):
        equal_principal_schedule(amount, 0.02, months)


def test_waterfall_pays_the_bond_first():
    periods = senior_bond_waterfall([1200, 1200, 1200, 11200], 10000, 0.10)
    assert [p.paid for p in periods] == [250, 250, 250, 10250]
    assert sum(p.equity for p in periods) == 3800


def test_waterfall_reports_a_shortfall():
    last = senior_bond_waterfall([1200, 9000], 10000, 0.10)[-1]
    assert (last.paid, last.shortfall, last.equity) == (9000, 1250, 0)


def test_tokens_can_be_sold_but_not_invented():
    ledger = TokenLedger()
    assert ledger.tokenize("DEPOT", "company", 10_000_000, 10_000) == 1000
    ledger.transfer("DEPOT", "company", "investor", 50)
    assert ledger.holders("DEPOT") == {"company": 9950, "investor": 50}
    with pytest.raises(ValueError, match="holds 50"):
        ledger.transfer("DEPOT", "investor", "company", 51)
    with pytest.raises(ValueError, match="already"):
        ledger.tokenize("DEPOT", "company", 1, 1)


def test_tampering_breaks_the_chain():
    ledger = TokenLedger()
    ledger.tokenize("DEPOT", "company", 1000, 10)
    ledger.transfer("DEPOT", "company", "investor", 1)
    assert ledger.is_intact()
    ledger.blocks[1] = replace(ledger.blocks[1],
                               transfer=Transfer("DEPOT", "issuer", "thief", 10))
    assert not ledger.is_intact()


@pytest.mark.parametrize(("command", "expected"), [
    ("npv --rate 30% 2024-01-01=-20000 2024-12-31=130000", "80,000.00"),
    ("loan 12000 --rate 0.02 --months 3", "Total interest: 480.00"),
    ("loan 12000 --rate 2% --months 3 --flat", "Monthly payment: 4,240.00"),
    ("waterfall 1200 1200 1200 11200 --principal 10000 --coupon 10%", "equity: 3,800.00"),
    ("budget --income salary=5000 --expense rent=1500 food=700", "Left over: 2,800.00"),
    ("tokenize DEPOT --valuation 10000000 --tokens 10000 --sell alice=50", "50,000.00"),
])
def test_command_line(command, expected, capsys):
    assert main(command.split()) == 0
    assert expected in capsys.readouterr().out


@pytest.mark.parametrize("command", [
    "npv --rate abc 2024-01-01=5", "npv --rate 5% 01-02-2024=5", "npv --rate 5% 2024-01-01",
    "budget --income salary", "",
])
def test_bad_input_shows_usage(command, capsys):
    with pytest.raises(SystemExit) as stop:
        main(command.split())
    assert stop.value.code == 2 and "usage:" in capsys.readouterr().err


def test_overselling_is_a_clear_error(capsys):
    assert main("tokenize D --valuation 10 --tokens 5 --sell bob=6".split()) == 1
    assert capsys.readouterr().err == "error: owner holds 5 D tokens, not 6.\n"
