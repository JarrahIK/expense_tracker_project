"""R03-R06: transaction field validation rules (black-box and white-box)."""
import pytest

from app.services.validation import (
    parse_amount, validate_category, validate_date, validate_description,
)
from tests.helpers import Case, as_params, outcome

LONG_100 = "x" * 100
LONG_101 = "x" * 101


def describe_description(value):
    """Short form of an accepted description so long strings fit in the report."""
    result = validate_description(value)
    return result if len(result) <= 30 else f"<{len(result)} characters>"


# ---------------------------------------------------------------- R03 amount
R03 = [
    # Equivalence partitioning
    Case("R03-1-1", "Valid: numeric, 0 < amount <= 100000, <= 2 decimals", "12.50", "Accepted: 12.50"),
    Case("R03-1-2", "Invalid: missing (empty)", "\"\" (empty)", "Rejected: Amount is required.", data=""),
    Case("R03-1-3", "Invalid: non-numeric text", "abc", "Rejected: Amount must be numeric."),
    Case("R03-1-4", "Invalid: not a number", "NaN", "Rejected: Amount must be a finite number."),
    Case("R03-1-5", "Invalid: infinite", "Infinity", "Rejected: Amount must be a finite number."),
    Case("R03-1-6", "Invalid: negative", "-5", "Rejected: Amount must be greater than zero."),
    Case("R03-1-7", "Invalid: above maximum", "250000", "Rejected: Amount cannot exceed 100000.00 JOD."),
    Case("R03-1-8", "Invalid: more than 2 decimals", "12.345", "Rejected: Amount can have at most two decimal places."),
    # Boundary value analysis (2-value: each side of each boundary)
    Case("R03-2-1", "Lower bound, just outside", "0.00", "Rejected: Amount must be greater than zero."),
    Case("R03-2-2", "Lower bound, just inside", "0.01", "Accepted: 0.01"),
    Case("R03-2-3", "Upper bound, just inside", "100000.00", "Accepted: 100000.00"),
    Case("R03-2-4", "Upper bound, just outside", "100000.01", "Rejected: Amount cannot exceed 100000.00 JOD."),
    Case("R03-2-5", "Precision bound, 2 decimals (inside)", "1.23", "Accepted: 1.23"),
    Case("R03-2-6", "Precision bound, 3 decimals (outside)", "1.234", "Rejected: Amount can have at most two decimal places."),
    # Statement coverage - parse_amount(): one test per raise plus the return
    Case("R03-3-1", "parse_amount: 'required' raise", "None", "Rejected: Amount is required.", data=None),
    Case("R03-3-2", "parse_amount: 'numeric' raise (except block)", "abc", "Rejected: Amount must be numeric."),
    Case("R03-3-3", "parse_amount: 'finite' raise", "Infinity", "Rejected: Amount must be a finite number."),
    Case("R03-3-4", "parse_amount: 'greater than zero' raise", "0", "Rejected: Amount must be greater than zero."),
    Case("R03-3-5", "parse_amount: 'cannot exceed' raise", "100000.01", "Rejected: Amount cannot exceed 100000.00 JOD."),
    Case("R03-3-6", "parse_amount: 'two decimals' raise", "1.234", "Rejected: Amount can have at most two decimal places."),
    Case("R03-3-7", "parse_amount: quantize + return", "12.5", "Accepted: 12.50"),
    # Branch coverage - every decision outcome of parse_amount()
    Case("R03-4-1", "D1 value is None = True", "None", "Rejected: Amount is required.", data=None),
    Case("R03-4-2", "D1 None = False, blank = True", "\"   \" (spaces)", "Rejected: Amount is required.", data="   "),
    Case("R03-4-3", "D1 = False; D2 Decimal() raises = True", "abc", "Rejected: Amount must be numeric."),
    Case("R03-4-4", "D2 = False; D3 not finite = True", "NaN", "Rejected: Amount must be a finite number."),
    Case("R03-4-5", "D3 = False; D4 amount <= 0 = True", "-0.01", "Rejected: Amount must be greater than zero."),
    Case("R03-4-6", "D4 = False; D5 amount > max = True", "100000.01", "Rejected: Amount cannot exceed 100000.00 JOD."),
    Case("R03-4-7", "D5 = False; D6 > 2 decimals = True", "0.001", "Rejected: Amount can have at most two decimal places."),
    Case("R03-4-8", "D1-D6 all False (valid path)", "99.99", "Accepted: 99.99"),
]


@pytest.mark.requirement("R03")
@pytest.mark.parametrize("case", as_params(R03))
def test_r03_amount(case, record):
    actual = outcome(parse_amount, case.value)
    record(case, actual)
    assert actual == case.expected


# ----------------------------------------------------------- R04 description
R04 = [
    Case("R04-1-1", "Valid: 1-100 chars after trimming", "\" Groceries \"", "Accepted: Groceries", data=" Groceries "),
    Case("R04-1-2", "Invalid: missing (None)", "None", "Rejected: Description is required.", data=None),
    Case("R04-1-3", "Invalid: whitespace only", "\"   \"", "Rejected: Description is required.", data="   "),
    Case("R04-1-4", "Invalid: longer than 100 chars", "120 x 'x'", "Rejected: Description must be 100 characters or fewer.", data="x" * 120),
    Case("R04-2-1", "Min length, just outside (0)", "\"\" (empty)", "Rejected: Description is required.", data=""),
    Case("R04-2-2", "Min length, just inside (1)", "A", "Accepted: A"),
    Case("R04-2-3", "Max length, just inside (100)", "100 x 'x'", "Accepted: <100 characters>", data=LONG_100),
    Case("R04-2-4", "Max length, just outside (101)", "101 x 'x'", "Rejected: Description must be 100 characters or fewer.", data=LONG_101),
    Case("R04-2-5", "Max length after trimming (100 + 2 spaces)", "' ' + 100 x 'x' + ' '", "Accepted: <100 characters>", data=f" {LONG_100} "),
    Case("R04-3-1", "validate_description: None raise", "None", "Rejected: Description is required.", data=None),
    Case("R04-3-2", "validate_description: empty-after-trim raise", "\"   \"", "Rejected: Description is required.", data="   "),
    Case("R04-3-3", "validate_description: too-long raise", "101 x 'x'", "Rejected: Description must be 100 characters or fewer.", data=LONG_101),
    Case("R04-3-4", "validate_description: trim + return", "\" Taxi fare \"", "Accepted: Taxi fare", data=" Taxi fare "),
    Case("R04-4-1", "D1 value is None = True", "None", "Rejected: Description is required.", data=None),
    Case("R04-4-2", "D1 = False; D2 empty after trim = True", "\"   \"", "Rejected: Description is required.", data="   "),
    Case("R04-4-3", "D2 = False; D3 length > 100 = True", "101 x 'x'", "Rejected: Description must be 100 characters or fewer.", data=LONG_101),
    Case("R04-4-4", "D1, D2, D3 all False", "\" Taxi fare \"", "Accepted: Taxi fare", data=" Taxi fare "),
]


@pytest.mark.requirement("R04")
@pytest.mark.parametrize("case", as_params(R04))
def test_r04_description(case, record):
    actual = outcome(describe_description, case.value)
    record(case, actual)
    assert actual == case.expected


# -------------------------------------------------------------- R05 category
R05 = [
    Case("R05-1-1", "Valid: predefined category", "Food", "Accepted: Food"),
    Case("R05-1-2", "Invalid: unknown category", "Travel", "Rejected: Select a valid category."),
    Case("R05-1-3", "Invalid: missing (None)", "None", "Rejected: Select a valid category.", data=None),
    Case("R05-1-4", "Invalid: wrong letter case", "food", "Rejected: Select a valid category."),
    Case("R05-2-1", "First listed category", "Food", "Accepted: Food"),
    Case("R05-2-2", "Last listed category", "Other", "Accepted: Other"),
    Case("R05-2-3", "Valid name with surrounding spaces (trimmed)", "\" Food \"", "Accepted: Food", data=" Food "),
    Case("R05-2-4", "One character short of a valid name", "Foo", "Rejected: Select a valid category."),
    Case("R05-2-5", "One character longer than a valid name", "Foods", "Rejected: Select a valid category."),
    Case("R05-3-1", "validate_category: return statement", "Salary", "Accepted: Salary"),
    Case("R05-3-2", "validate_category: raise statement", "Travel", "Rejected: Select a valid category."),
    Case("R05-4-1", "D1 value is None = True -> ''; D2 not in set = True", "None", "Rejected: Select a valid category.", data=None),
    Case("R05-4-2", "D1 = False; D2 not in set = False", "Health", "Accepted: Health"),
    Case("R05-4-3", "D1 = False; D2 not in set = True", "Travel", "Rejected: Select a valid category."),
]


@pytest.mark.requirement("R05")
@pytest.mark.parametrize("case", as_params(R05))
def test_r05_category(case, record):
    actual = outcome(validate_category, case.value)
    record(case, actual)
    assert actual == case.expected


# ------------------------------------------------------------------ R06 date
# "today" is frozen at 2026-12-15 by the fixed_today fixture.
R06 = [
    Case("R06-1-1", "Valid: real date in the past", "2026-11-30", "Accepted: 2026-11-30"),
    Case("R06-1-2", "Invalid: missing", "\"\" (empty)", "Rejected: Date is required.", data=""),
    Case("R06-1-3", "Invalid: wrong format", "15/12/2026", "Rejected: Date must use YYYY-MM-DD format."),
    Case("R06-1-4", "Invalid: impossible calendar date", "2026-02-30", "Rejected: Date must use YYYY-MM-DD format."),
    Case("R06-1-5", "Invalid: future date", "2027-01-10", "Rejected: Future transaction dates are not allowed."),
    Case("R06-2-1", "Day before today (inside)", "2026-12-14", "Accepted: 2026-12-14"),
    Case("R06-2-2", "Today (inside, on boundary)", "2026-12-15", "Accepted: 2026-12-15"),
    Case("R06-2-3", "Tomorrow (just outside)", "2026-12-16", "Rejected: Future transaction dates are not allowed."),
    Case("R06-2-4", "Last day of Feb, non-leap year (inside)", "2026-02-28", "Accepted: 2026-02-28"),
    Case("R06-2-5", "Day after, non-leap year (outside)", "2026-02-29", "Rejected: Date must use YYYY-MM-DD format."),
    Case("R06-2-6", "Feb 29 in a leap year (inside)", "2024-02-29", "Accepted: 2024-02-29"),
    Case("R06-3-1", "validate_date: 'required' raise", "None", "Rejected: Date is required.", data=None),
    Case("R06-3-2", "validate_date: format raise (except block)", "2026-13-01", "Rejected: Date must use YYYY-MM-DD format."),
    Case("R06-3-3", "validate_date: future raise", "2026-12-16", "Rejected: Future transaction dates are not allowed."),
    Case("R06-3-4", "validate_date: return isoformat", "2026-12-01", "Accepted: 2026-12-01"),
    Case("R06-4-1", "D1 value is None = True", "None", "Rejected: Date is required.", data=None),
    Case("R06-4-2", "D1 None = False, blank = True", "\"  \" (spaces)", "Rejected: Date is required.", data="  "),
    Case("R06-4-3", "D1 = False; D2 strptime raises = True", "abc", "Rejected: Date must use YYYY-MM-DD format."),
    Case("R06-4-4", "D2 = False; D3 date > today = True", "2026-12-16", "Rejected: Future transaction dates are not allowed."),
    Case("R06-4-5", "D1, D2, D3 all False", "2026-12-15", "Accepted: 2026-12-15"),
]


@pytest.mark.requirement("R06")
@pytest.mark.parametrize("case", as_params(R06))
def test_r06_date(case, record):
    actual = outcome(validate_date, case.value)
    record(case, actual)
    assert actual == case.expected
