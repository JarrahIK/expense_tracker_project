"""R13-R17: creating, validating, editing and deleting monthly budgets."""
import sqlite3
from unittest.mock import MagicMock

import pytest

from app.services import budget_service as service
from app.services.validation import validate_budget_amount, validate_month_year
from tests.helpers import Case, as_params, budget, describe_post, flash_messages, outcome, page_text


# ------------------------------------------------------------------ helpers
def budgets_shown(client):
    page = client.get("/budgets/")
    if "No budgets created yet." in page.get_data(as_text=True):
        return "'No budgets created yet.'"
    cats = page_text(page, "h2.h5")
    periods = page_text(page, "h2.h5 + span")
    return ", ".join(f"{c} {p}" for c, p in zip(cats, periods))


def post_and_show(client, url, data):
    response = client.post(url, data=data)
    return f"{describe_post(response, client)} | budgets: {budgets_shown(client)}"


def get_form(client, url):
    response = client.get(url)
    if response.status_code == 302:
        return describe_post(response, client)
    messages = flash_messages(response)
    return f"{response.status_code} form shown; " + ("; ".join(messages) if messages else "no message")


def failing_db(db, statement):
    """Wrap a real connection so that SQL starting with ``statement`` raises a
    database error, while every other query still reaches the real database."""
    def execute(sql, *args):
        if sql.lstrip().upper().startswith(statement):
            raise sqlite3.OperationalError("database is locked")
        return db.execute(sql, *args)
    fake = MagicMock(wraps=db)
    fake.execute.side_effect = execute
    return fake


def call_with_db_error(func, fake_db, *args):
    try:
        func(fake_db, *args)
    except sqlite3.OperationalError as exc:
        return f"Re-raised OperationalError: {exc}; rollback called={fake_db.rollback.called}"
    return "No error"


# ------------------------------------------------------- R13 create budget
R13 = [
    Case("R13-1-1", "Valid budget", "Food, 300.00, month 12, year 2026",
         "302 -> /budgets/; Budget created successfully. | budgets: Food 12/2026", data=budget()),
    Case("R13-1-2", "Invalid category", "Travel, 300.00, 12, 2026",
         "200 form re-shown; Select a valid category. | budgets: 'No budgets created yet.'", data=budget(category="Travel")),
    Case("R13-1-3", "Invalid month (out of range)", "Food, 300.00, 13, 2026",
         "200 form re-shown; Month must be between 1 and 12. | budgets: 'No budgets created yet.'", data=budget(month="13")),
    Case("R13-1-4", "Invalid year (out of range)", "Food, 300.00, 12, 1999",
         "200 form re-shown; Year must be between 2000 and 2100. | budgets: 'No budgets created yet.'", data=budget(year="1999")),
    Case("R13-1-5", "Invalid month (not a whole number)", "Food, 300.00, Dec, 2026",
         "200 form re-shown; Month and year must be whole numbers. | budgets: 'No budgets created yet.'", data=budget(month="Dec")),
    Case("R13-1-6", "Invalid amount (missing)", "Food, \"\", 12, 2026",
         "200 form re-shown; Amount is required. | budgets: 'No budgets created yet.'", data=budget(amount="")),
    Case("R13-2-1", "Month lower bound, outside", "month 0",
         "200 form re-shown; Month must be between 1 and 12. | budgets: 'No budgets created yet.'", data=budget(month="0")),
    Case("R13-2-2", "Month lower bound, inside", "month 1",
         "302 -> /budgets/; Budget created successfully. | budgets: Food 01/2026", data=budget(month="1")),
    Case("R13-2-3", "Month upper bound, inside", "month 12",
         "302 -> /budgets/; Budget created successfully. | budgets: Food 12/2026", data=budget(month="12")),
    Case("R13-2-4", "Month upper bound, outside", "month 13",
         "200 form re-shown; Month must be between 1 and 12. | budgets: 'No budgets created yet.'", data=budget(month="13")),
    Case("R13-2-5", "Year lower bound, outside", "year 1999",
         "200 form re-shown; Year must be between 2000 and 2100. | budgets: 'No budgets created yet.'", data=budget(year="1999")),
    Case("R13-2-6", "Year lower bound, inside", "year 2000",
         "302 -> /budgets/; Budget created successfully. | budgets: Food 12/2000", data=budget(year="2000")),
    Case("R13-2-7", "Year upper bound, inside", "year 2100",
         "302 -> /budgets/; Budget created successfully. | budgets: Food 12/2100", data=budget(year="2100")),
    Case("R13-2-8", "Year upper bound, outside", "year 2101",
         "200 form re-shown; Year must be between 2000 and 2100. | budgets: 'No budgets created yet.'", data=budget(year="2101")),
    Case("R13-3-1", "validate_month_year: int() + return", "(12, 2026)", "Accepted: (12, 2026)", data=(12, 2026)),
    Case("R13-3-2", "validate_month_year: whole-number raise", "('x', 2026)",
         "Rejected: Month and year must be whole numbers.", data=("x", 2026)),
    Case("R13-3-3", "validate_month_year: month raise", "(13, 2026)", "Rejected: Month must be between 1 and 12.", data=(13, 2026)),
    Case("R13-3-4", "validate_month_year: year raise", "(1, 2101)", "Rejected: Year must be between 2000 and 2100.", data=(1, 2101)),
    Case("R13-4-1", "D1 int() raises = True", "(None, 2026)", "Rejected: Month and year must be whole numbers.", data=(None, 2026)),
    Case("R13-4-2", "D2 month out of range = True (low side)", "(0, 2026)", "Rejected: Month must be between 1 and 12.", data=(0, 2026)),
    Case("R13-4-3", "D2 month out of range = True (high side)", "(13, 2026)", "Rejected: Month must be between 1 and 12.", data=(13, 2026)),
    Case("R13-4-4", "D3 year out of range = True (low side)", "(1, 1999)", "Rejected: Year must be between 2000 and 2100.", data=(1, 1999)),
    Case("R13-4-5", "D3 year out of range = True (high side)", "(1, 2101)", "Rejected: Year must be between 2000 and 2100.", data=(1, 2101)),
    Case("R13-4-6", "D1, D2, D3 all False", "('6', '2030')", "Accepted: (6, 2030)", data=("6", "2030")),
]


@pytest.mark.requirement("R13")
@pytest.mark.parametrize("case", as_params(R13))
def test_r13_create_budget(case, client, record):
    if isinstance(case.data, dict):
        actual = post_and_show(client, "/budgets/add", case.data)
    else:
        actual = outcome(validate_month_year, *case.data)
    record(case, actual)
    assert actual == case.expected


# ------------------------------------------------------- R14 budget amount
def amount_in_cents(value):
    return f"{validate_budget_amount(value)} cents"


R14 = [
    Case("R14-1-1", "Valid amount", "250.00", "Accepted: 25000 cents"),
    Case("R14-1-2", "Invalid: missing", "\"\" (empty)", "Rejected: Amount is required.", data=""),
    Case("R14-1-3", "Invalid: text", "abc", "Rejected: Amount must be numeric."),
    Case("R14-1-4", "Invalid: infinite", "Infinity", "Rejected: Amount must be a finite number."),
    Case("R14-1-5", "Invalid: negative", "-10", "Rejected: Amount must be greater than zero."),
    Case("R14-1-6", "Invalid: above maximum", "150000", "Rejected: Amount cannot exceed 100000.00 JOD."),
    Case("R14-1-7", "Invalid: 3 decimals", "10.999", "Rejected: Amount can have at most two decimal places."),
    Case("R14-2-1", "Lower bound, outside", "0.00", "Rejected: Amount must be greater than zero."),
    Case("R14-2-2", "Lower bound, inside", "0.01", "Accepted: 1 cents"),
    Case("R14-2-3", "Upper bound, inside", "100000.00", "Accepted: 10000000 cents"),
    Case("R14-2-4", "Upper bound, outside", "100000.01", "Rejected: Amount cannot exceed 100000.00 JOD."),
    Case("R14-2-5", "Precision, 2 decimals (inside)", "10.99", "Accepted: 1099 cents"),
    Case("R14-2-6", "Precision, 3 decimals (outside)", "10.999", "Rejected: Amount can have at most two decimal places."),
    Case("R14-3-1", "validate_budget_amount -> amount_to_cents: convert + return", "19.99", "Accepted: 1999 cents"),
    Case("R14-3-2", "amount_to_cents: error from parse_amount propagates", "0", "Rejected: Amount must be greater than zero."),
    Case("R14-4-1", "budgets add(): D1 method == POST = False", "GET /budgets/add", "200 form shown; no message", data="GET"),
    Case("R14-4-2", "D1 = True; D2 ValidationError raised = False", "POST amount 450.50",
         "302 -> /budgets/; Budget created successfully. | budgets: Food 12/2026", data=budget(amount="450.50")),
    Case("R14-4-3", "D1 = True; D2 ValidationError raised = True", "POST amount 0",
         "200 form re-shown; Amount must be greater than zero. | budgets: 'No budgets created yet.'", data=budget(amount="0")),
]


@pytest.mark.requirement("R14")
@pytest.mark.parametrize("case", as_params(R14))
def test_r14_budget_amount(case, client, record):
    if case.data == "GET":
        actual = get_form(client, "/budgets/add")
    elif isinstance(case.data, dict):
        actual = post_and_show(client, "/budgets/add", case.data)
    else:
        actual = outcome(amount_in_cents, case.value)
    record(case, actual)
    assert actual == case.expected


# ------------------------------------------------- R15 duplicate budgets
DUP_MSG = "Rejected: A budget already exists for this category and month."

R15 = [
    Case("R15-1-1", "Duplicate: same category, month, year", "existing Food 12/2026; add Food 12/2026",
         DUP_MSG, data=([budget()], budget())),
    Case("R15-1-2", "Unique: different category", "existing Food 12/2026; add Transport 12/2026",
         "Accepted: id 2", data=([budget()], budget(category="Transport"))),
    Case("R15-1-3", "Unique: different month", "existing Food 12/2026; add Food 11/2026",
         "Accepted: id 2", data=([budget()], budget(month="11"))),
    Case("R15-1-4", "Unique: different year", "existing Food 12/2026; add Food 12/2025",
         "Accepted: id 2", data=([budget()], budget(year="2025"))),
    Case("R15-2-1", "0 existing budgets (first insert)", "none existing; add Food 12/2026",
         "Accepted: id 1", data=([], budget())),
    Case("R15-2-2", "1 identical budget existing", "existing Food 12/2026; add Food 12/2026",
         DUP_MSG, data=([budget()], budget())),
    Case("R15-2-3", "Adjacent month (12 vs 11)", "existing Food 12/2026; add Food 11/2026",
         "Accepted: id 2", data=([budget()], budget(month="11"))),
    Case("R15-2-4", "Same tuple, different amount (amount is not part of key)",
         "existing Food 12/2026 300.00; add Food 12/2026 500.00", DUP_MSG, data=([budget()], budget(amount="500"))),
    Case("R15-3-1", "create_budget: try block INSERT + commit", "add Food 12/2026 (none existing)",
         "Accepted: id 1", data=([], budget())),
    Case("R15-3-2", "create_budget: except + duplicate raise", "add Food 12/2026 twice", DUP_MSG,
         data=([budget()], budget())),
    Case("R15-3-3", "create_budget: except + re-raise other DB error (mock)", "execute() raises OperationalError",
         "Re-raised OperationalError: database is locked; rollback called=True", data="DBERROR"),
    Case("R15-4-1", "D1 exception raised = False", "unique tuple", "Accepted: id 1", data=([], budget())),
    Case("R15-4-2", "D1 = True; D2 'UNIQUE constraint failed' in message = True", "duplicate tuple",
         DUP_MSG, data=([budget()], budget())),
    Case("R15-4-3", "D1 = True; D2 = False", "mocked 'database is locked' error",
         "Re-raised OperationalError: database is locked; rollback called=True", data="DBERROR"),
]


@pytest.mark.requirement("R15")
@pytest.mark.parametrize("case", as_params(R15))
def test_r15_duplicates(case, db, record):
    if case.data == "DBERROR":
        actual = call_with_db_error(service.create_budget, failing_db(db, "INSERT"), budget())
    else:
        existing, new = case.data
        for item in existing:
            service.create_budget(db, item)
        actual = outcome(lambda: f"id {service.create_budget(db, new)}")
    record(case, actual)
    assert actual == case.expected


# --------------------------------------------------------- R16 edit budget
def edit_and_read(db, budget_id, data):
    service.update_budget(db, budget_id, data)
    row = service.get_budget(db, budget_id)
    return f"{row['category']} {row['month']:02d}/{row['year']} {row['amount_cents']} cents"


R16 = [
    Case("R16-1-1", "Existing ID, valid unique change", "POST /budgets/2/edit: Transport 450.00 12/2026",
         "302 -> /budgets/; Budget updated successfully. | budgets: Food 12/2026, Transport 12/2026",
         data=(2, budget(category="Transport", amount="450.00"))),
    Case("R16-1-2", "Unknown ID", "POST /budgets/999/edit",
         "302 -> /budgets/; Budget not found. | budgets: Food 12/2026, Transport 12/2026",
         data=(999, budget(category="Health"))),
    Case("R16-1-3", "Change would duplicate another budget", "POST /budgets/2/edit: Food 12/2026",
         "200 form re-shown; A budget already exists for this category and month. | budgets: Food 12/2026, Transport 12/2026",
         data=(2, budget())),
    Case("R16-1-4", "Invalid field in change", "POST /budgets/2/edit: month 13",
         "200 form re-shown; Month must be between 1 and 12. | budgets: Food 12/2026, Transport 12/2026",
         data=(2, budget(category="Transport", month="13"))),
    Case("R16-2-1", "ID boundary: highest existing ID (2)", "POST /budgets/2/edit: Transport 12/2026 amount 99",
         "302 -> /budgets/; Budget updated successfully. | budgets: Food 12/2026, Transport 12/2026",
         data=(2, budget(category="Transport", amount="99"))),
    Case("R16-2-2", "ID boundary: highest ID + 1 (3)", "POST /budgets/3/edit",
         "302 -> /budgets/; Budget not found. | budgets: Food 12/2026, Transport 12/2026", data=(3, budget(category="Health"))),
    Case("R16-2-3", "Same key as itself (no self-conflict)", "POST /budgets/1/edit: Food 12/2026 amount 350",
         "302 -> /budgets/; Budget updated successfully. | budgets: Food 12/2026, Transport 12/2026",
         data=(1, budget(amount="350"))),
    Case("R16-2-4", "Key of the other budget (conflict)", "POST /budgets/1/edit: Transport 12/2026",
         "200 form re-shown; A budget already exists for this category and month. | budgets: Food 12/2026, Transport 12/2026",
         data=(1, budget(category="Transport"))),
    Case("R16-3-1", "update_budget: lookup + validate + UPDATE + commit", "id 2 -> Health 12/2026 200.00",
         "Accepted: Health 12/2026 20000 cents", data=(2, budget(category="Health", amount="200"))),
    Case("R16-3-2", "update_budget: not-found raise", "id 999", "Rejected: Budget not found.", data=(999, budget())),
    Case("R16-3-3", "update_budget: except + duplicate raise", "id 2 -> Food 12/2026",
         "Rejected: A budget already exists for this category and month.", data=(2, budget())),
    Case("R16-3-4", "update_budget: except + re-raise other DB error (mock)", "execute() raises OperationalError",
         "Re-raised OperationalError: database is locked; rollback called=True", data="DBERROR"),
    Case("R16-4-1", "D1 budget missing = True", "id 999", "Rejected: Budget not found.", data=(999, budget())),
    Case("R16-4-2", "D1 = False; D2 exception = False", "id 2 -> Health 12/2026 200.00",
         "Accepted: Health 12/2026 20000 cents", data=(2, budget(category="Health", amount="200"))),
    Case("R16-4-3", "D2 = True; D3 'UNIQUE constraint failed' = True", "id 2 -> Food 12/2026",
         "Rejected: A budget already exists for this category and month.", data=(2, budget())),
    Case("R16-4-4", "D2 = True; D3 = False", "mocked 'database is locked' error",
         "Re-raised OperationalError: database is locked; rollback called=True", data="DBERROR"),
    Case("R16-4-5", "edit() route: budget is None = True (GET)", "GET /budgets/999/edit",
         "302 -> /budgets/; Budget not found.", data=(999, None)),
    Case("R16-4-6", "edit() route: found, method POST = False (GET)", "GET /budgets/1/edit",
         "200 form shown; no message", data=(1, None)),
]


@pytest.mark.requirement("R16")
@pytest.mark.parametrize("case", as_params(R16))
def test_r16_edit_budget(case, client, db, record):
    service.create_budget(db, budget())
    service.create_budget(db, budget(category="Transport"))
    if case.data == "DBERROR":
        # get_budget's SELECT must still work, so only the UPDATE fails.
        actual = call_with_db_error(service.update_budget, failing_db(db, "UPDATE"), 2, budget(category="Health"))
    else:
        budget_id, data = case.data
        if data is None:
            actual = get_form(client, f"/budgets/{budget_id}/edit")
        elif case.id.split("-")[1] in ("1", "2"):
            actual = post_and_show(client, f"/budgets/{budget_id}/edit", data)
        else:
            actual = outcome(edit_and_read, db, budget_id, data)
    record(case, actual)
    assert actual == case.expected


# ------------------------------------------------------- R17 delete budget
R17 = [
    Case("R17-1-1", "Existing ID", "POST /budgets/1/delete (Food 12/2026 stored)",
         "302 -> /budgets/; Budget deleted. | budgets: 'No budgets created yet.'", data=(1, 1)),
    Case("R17-1-2", "Unknown ID", "POST /budgets/999/delete",
         "302 -> /budgets/; Budget not found. | budgets: Food 12/2026", data=(999, 1)),
    Case("R17-2-1", "ID boundary: highest existing ID (2)", "2 budgets; delete id 2",
         "302 -> /budgets/; Budget deleted. | budgets: Food 12/2026", data=(2, 2)),
    Case("R17-2-2", "ID boundary: highest ID + 1 (3)", "2 budgets; delete id 3",
         "302 -> /budgets/; Budget not found. | budgets: Food 12/2026, Transport 12/2026", data=(3, 2)),
    Case("R17-2-3", "Budget count 1 -> 0 (empty message appears)", "1 budget; delete it",
         "302 -> /budgets/; Budget deleted. | budgets: 'No budgets created yet.'", data=(1, 1)),
    Case("R17-3-1", "delete_budget: DELETE + commit, no raise", "id 1", "Accepted: None", data=(1, 1)),
    Case("R17-3-2", "delete_budget: not-found raise", "id 999", "Rejected: Budget not found.", data=(999, 1)),
    Case("R17-4-1", "D rowcount == 0 = False", "id 1", "Accepted: None", data=(1, 1)),
    Case("R17-4-2", "D rowcount == 0 = True", "id 999", "Rejected: Budget not found.", data=(999, 1)),
]


@pytest.mark.requirement("R17")
@pytest.mark.parametrize("case", as_params(R17))
def test_r17_delete_budget(case, client, db, record):
    budget_id, count = case.data
    for item in [budget(), budget(category="Transport")][:count]:
        service.create_budget(db, item)
    if case.id.split("-")[1] in ("1", "2"):
        actual = post_and_show(client, f"/budgets/{budget_id}/delete", {})
    else:
        actual = outcome(service.delete_budget, db, budget_id)
    record(case, actual)
    assert actual == case.expected
