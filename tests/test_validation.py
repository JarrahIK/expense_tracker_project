from datetime import date, timedelta
import pytest
from app.services.validation import (
    parse_amount, validate_description, validate_category,
    validate_transaction_type, validate_date, ValidationError,
    validate_month_year
)


@pytest.mark.parametrize("value,expected", [
    ("0.01", "0.01"), ("25", "25.00"), ("100000", "100000.00")
])
def test_valid_amounts(value, expected):
    assert str(parse_amount(value)) == expected


@pytest.mark.parametrize("value", ["", None, "abc", "0", "-1", "100000.01", "1.999", "NaN", "Infinity"])
def test_invalid_amounts(value):
    with pytest.raises(ValidationError):
        parse_amount(value)


def test_valid_description():
    assert validate_description("  Groceries  ") == "Groceries"


@pytest.mark.parametrize("value", [None, "", "   ", "x" * 101])
def test_invalid_description(value):
    with pytest.raises(ValidationError):
        validate_description(value)


def test_description_max_length():
    assert len(validate_description("x" * 100)) == 100


def test_valid_category():
    assert validate_category("Food") == "Food"


def test_invalid_category():
    with pytest.raises(ValidationError):
        validate_category("Unknown")


def test_valid_transaction_type():
    assert validate_transaction_type("EXPENSE") == "expense"


def test_invalid_transaction_type():
    with pytest.raises(ValidationError):
        validate_transaction_type("transfer")


def test_today_date_is_valid():
    assert validate_date(date.today().isoformat()) == date.today().isoformat()


def test_future_date_is_invalid():
    future = (date.today() + timedelta(days=1)).isoformat()
    with pytest.raises(ValidationError):
        validate_date(future)


@pytest.mark.parametrize("value", ["", "2026/01/01", "not-a-date"])
def test_invalid_date_formats(value):
    with pytest.raises(ValidationError):
        validate_date(value)


@pytest.mark.parametrize("month,year", [(1, 2026), (12, 2100)])
def test_valid_month_year(month, year):
    assert validate_month_year(month, year) == (month, year)


@pytest.mark.parametrize("month,year", [(0, 2026), (13, 2026), (1, 1999), (1, 2101), ("x", 2026)])
def test_invalid_month_year(month, year):
    with pytest.raises(ValidationError):
        validate_month_year(month, year)
