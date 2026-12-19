"""Pytest features used in this project, collected in one place for the demonstration.

Feature                         Where it is shown
------------------------------  ----------------------------------------------
Fixtures + dependency injection app / client / db (conftest.py), used below
yield fixtures (setup/teardown) conftest.py `app`, `db`; `budget_ready` below
Fixture scopes                  `category_names` (scope="module")
autouse fixtures                tests/requirements/conftest.py `fixed_today`
Built-in fixtures               tmp_path, monkeypatch, request, capsys
conftest.py + hooks             pytest_runtest_makereport / pytest_sessionfinish
Parametrize (+ ids, pytest.param, marks)  every requirement test; TestParametrizeStyles
Custom markers + -m selection   blackbox, whitebox, requirement, stress (pytest.ini)
pytest.raises (+ match)         TestExceptions
pytest.approx                   test_budget_usage_percentage_is_approx
skip / skipif                   test_stress_many_transactions, test_skip_example
xfail (strict)                  test_thousands_separator_not_supported
Test classes + setup_method     TestExceptions
monkeypatch                     test_monkeypatch_freezes_today
unittest.mock                   R15/R16 database-error tests, test_mock_rollback
"""
import os
import sqlite3
from datetime import date
from unittest.mock import MagicMock

import pytest

import app.services.validation as validation
from app.services import budget_service, transaction_service
from app.services.validation import CATEGORIES, ValidationError, parse_amount, validate_date


@pytest.fixture(scope="module")
def category_names():
    """Module-scoped: built once and shared by every test in this file."""
    return sorted(CATEGORIES)


@pytest.fixture
def budget_ready(db):
    """yield fixture: creates a budget before the test and removes it afterwards."""
    budget_id = budget_service.create_budget(
        db, {"category": "Food", "amount": "300", "month": "12", "year": "2026"})
    yield budget_id
    db.execute("DELETE FROM budgets")
    db.commit()


def test_module_scoped_fixture(category_names):
    assert category_names[0] == "Education" and len(category_names) == 10


def test_yield_fixture_and_approx(db, budget_ready):
    transaction_service.create_transaction(db, {
        "description": "Groceries", "amount": "100", "transaction_type": "expense",
        "category": "Food", "transaction_date": "2026-12-01"})
    usage = budget_service.budget_usage(db, budget_service.get_budget(db, budget_ready))
    assert usage["percentage"] == pytest.approx(33.33, abs=0.01)


def test_budget_usage_percentage_is_approx(db):
    budget_id = budget_service.create_budget(
        db, {"category": "Health", "amount": "3", "month": "12", "year": "2026"})
    usage = budget_service.budget_usage(db, budget_service.get_budget(db, budget_id))
    assert usage["percentage"] == pytest.approx(0.0)
    assert usage["remaining_cents"] == 300


class TestExceptions:
    """Class-based tests with setup_method / teardown_method."""

    def setup_method(self, method):
        self.invalid_values = ["0", "-1", "abc"]

    def teardown_method(self, method):
        self.invalid_values = None

    def test_raises_with_match(self):
        with pytest.raises(ValidationError, match="greater than zero"):
            parse_amount(self.invalid_values[0])

    def test_raises_exception_info(self):
        with pytest.raises(ValidationError) as info:
            parse_amount(self.invalid_values[2])
        assert str(info.value) == "Amount must be numeric."


class TestParametrizeStyles:
    @pytest.mark.parametrize("month,year", [(1, 2000), (12, 2100)], ids=["min", "max"])
    def test_stacked_ids(self, month, year):
        assert validation.validate_month_year(month, year) == (month, year)

    @pytest.mark.parametrize("value", [
        pytest.param("12.50", id="normal"),
        pytest.param("1,000.00", id="comma", marks=pytest.mark.xfail(raises=ValidationError, strict=True)),
    ])
    def test_param_with_mark(self, value):
        assert parse_amount(value)


def test_monkeypatch_freezes_today(monkeypatch):
    class Frozen(date):
        @classmethod
        def today(cls):
            return date(2030, 1, 1)

    monkeypatch.setattr(validation, "date", Frozen)
    assert validate_date("2029-12-31") == "2029-12-31"   # would be a future date in 2026


def test_mock_rollback_on_database_error(db):
    fake = MagicMock(wraps=db)
    fake.execute.side_effect = sqlite3.IntegrityError("CHECK constraint failed")
    with pytest.raises(sqlite3.IntegrityError):
        budget_service.create_budget(fake, {"category": "Food", "amount": "1", "month": "1", "year": "2026"})
    fake.rollback.assert_called_once()
    fake.commit.assert_not_called()


def test_capsys_captures_output(capsys):
    print("Pocket Ledger")
    assert capsys.readouterr().out == "Pocket Ledger\n"


@pytest.mark.xfail(reason="Known limitation: amounts with a thousands separator are not parsed", strict=True)
def test_thousands_separator_not_supported():
    assert parse_amount("1,000") == parse_amount("1000")


@pytest.mark.skip(reason="Example of an unconditional skip: UI layout is checked manually in the demo")
def test_skip_example():
    raise AssertionError("never runs")


@pytest.mark.stress
@pytest.mark.skipif(os.environ.get("RUN_STRESS") != "1", reason="set RUN_STRESS=1 to run the stress test")
def test_stress_many_transactions(db):
    for day in range(1, 29):
        for n in range(40):
            transaction_service.create_transaction(db, {
                "description": f"Item {n}", "amount": "1.00", "transaction_type": "expense",
                "category": "Food", "transaction_date": f"2026-11-{day:02d}"})
    rows = transaction_service.list_transactions(db)
    assert len(rows) == 28 * 40
    assert rows[0]["transaction_date"] == "2026-11-28"
