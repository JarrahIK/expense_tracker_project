"""R01, R02, R07-R12: adding, listing, filtering, editing and deleting transactions."""
import pytest

from app.services import transaction_service as service
from app.services.validation import ValidationError, validate_transaction_type
from tests.helpers import (
    Case, as_params, describe_post, flash_messages, outcome, page_text, tx,
)


# ------------------------------------------------------------------ helpers
def listed(client):
    """Descriptions (with type) shown in the transaction list, top to bottom."""
    page = client.get("/transactions/")
    rows = page_text(page, "tbody tr")
    if rows == ["No transactions yet."]:
        return "empty-state 'No transactions yet.'"
    names = page_text(page, "tbody tr td:nth-of-type(2)")
    kinds = page_text(page, "tbody tr td:nth-of-type(4)")
    return ", ".join(f"{n} ({k})" for n, k in zip(names, kinds))


def post_and_list(client, url, data):
    response = client.post(url, data=data)
    return f"{describe_post(response, client)} | list: {listed(client)}"


def get_form(client, url):
    response = client.get(url)
    if response.status_code == 302:
        return describe_post(response, client)
    messages = flash_messages(response)
    return f"{response.status_code} form shown; " + ("; ".join(messages) if messages else "no message")


def returned(db, **filters):
    """Run list_transactions and describe the descriptions returned."""
    try:
        rows = service.list_transactions(db, **filters)
    except ValidationError as exc:
        return f"Rejected: {exc}"
    return "Returned: " + (", ".join(r["description"] for r in rows) or "none")


def seed(db, *items):
    for item in items:
        service.create_transaction(db, item)


# --------------------------------------------------------- R01 add expense
R01 = [
    Case("R01-1-1", "Valid expense (all fields valid)", "Lunch, 12.50, expense, Food, 2026-12-10",
         "302 -> /transactions/; Transaction added successfully. | list: Lunch (expense)", data=tx()),
    Case("R01-1-2", "Invalid amount class (negative)", "Lunch, -5, expense, Food, 2026-12-10",
         "200 form re-shown; Amount must be greater than zero. | list: empty-state 'No transactions yet.'", data=tx(amount="-5")),
    Case("R01-1-3", "Invalid description class (blank)", "\"\", 12.50, expense, Food, 2026-12-10",
         "200 form re-shown; Description is required. | list: empty-state 'No transactions yet.'", data=tx(description="")),
    Case("R01-1-4", "Invalid category class (unknown)", "Lunch, 12.50, expense, Travel, 2026-12-10",
         "200 form re-shown; Select a valid category. | list: empty-state 'No transactions yet.'", data=tx(category="Travel")),
    Case("R01-1-5", "Invalid date class (future)", "Lunch, 12.50, expense, Food, 2026-12-20",
         "200 form re-shown; Future transaction dates are not allowed. | list: empty-state 'No transactions yet.'", data=tx(day="2026-12-20")),
    Case("R01-2-1", "Amount lower bound, outside", "amount 0.00 (other fields valid)",
         "200 form re-shown; Amount must be greater than zero. | list: empty-state 'No transactions yet.'", data=tx(amount="0.00")),
    Case("R01-2-2", "Amount lower bound, inside", "amount 0.01 (other fields valid)",
         "302 -> /transactions/; Transaction added successfully. | list: Lunch (expense)", data=tx(amount="0.01")),
    Case("R01-2-3", "Amount upper bound, inside", "amount 100000.00 (other fields valid)",
         "302 -> /transactions/; Transaction added successfully. | list: Lunch (expense)", data=tx(amount="100000.00")),
    Case("R01-2-4", "Amount upper bound, outside", "amount 100000.01 (other fields valid)",
         "200 form re-shown; Amount cannot exceed 100000.00 JOD. | list: empty-state 'No transactions yet.'", data=tx(amount="100000.01")),
    Case("R01-2-5", "Date bound: today (inside)", "date 2026-12-15 (other fields valid)",
         "302 -> /transactions/; Transaction added successfully. | list: Lunch (expense)", data=tx(day="2026-12-15")),
    Case("R01-2-6", "Date bound: tomorrow (outside)", "date 2026-12-16 (other fields valid)",
         "200 form re-shown; Future transaction dates are not allowed. | list: empty-state 'No transactions yet.'", data=tx(day="2026-12-16")),
    Case("R01-3-1", "add(): POST, try block succeeds", "POST valid expense",
         "302 -> /transactions/; Transaction added successfully. | list: Lunch (expense)", data=tx()),
    Case("R01-3-2", "add(): POST, except block + render form", "POST with amount abc",
         "200 form re-shown; Amount must be numeric. | list: empty-state 'No transactions yet.'", data=tx(amount="abc")),
    Case("R01-4-1", "add(): D1 method == POST = False", "GET /transactions/add",
         "200 form shown; no message", data=None),
    Case("R01-4-2", "D1 = True; D2 ValidationError raised = False", "POST valid expense",
         "302 -> /transactions/; Transaction added successfully. | list: Lunch (expense)", data=tx()),
    Case("R01-4-3", "D1 = True; D2 ValidationError raised = True", "POST with blank description",
         "200 form re-shown; Description is required. | list: empty-state 'No transactions yet.'", data=tx(description="")),
]


@pytest.mark.requirement("R01")
@pytest.mark.parametrize("case", as_params(R01))
def test_r01_add_expense(case, client, record):
    if case.data is None:
        actual = get_form(client, "/transactions/add")
    else:
        actual = post_and_list(client, "/transactions/add", case.data)
    record(case, actual)
    assert actual == case.expected


# ---------------------------------------------------------- R02 add income
def income(kind="income"):
    return tx(description="Salary", amount="250.00", kind=kind, category="Salary")


R02 = [
    Case("R02-1-1", "Valid income transaction", "Salary, 250.00, income, Salary, 2026-12-10",
         "302 -> /transactions/; Transaction added successfully. | list: Salary (income)", data=income()),
    Case("R02-1-2", "Invalid: type missing", "type \"\" (other fields valid)",
         "200 form re-shown; Transaction type must be income or expense. | list: empty-state 'No transactions yet.'", data=income("")),
    Case("R02-1-3", "Invalid: unknown type", "type transfer",
         "200 form re-shown; Transaction type must be income or expense. | list: empty-state 'No transactions yet.'", data=income("transfer")),
    Case("R02-1-4", "Valid: type in upper case (normalised)", "type INCOME",
         "302 -> /transactions/; Transaction added successfully. | list: Salary (income)", data=income("INCOME")),
    Case("R02-2-1", "Exact valid value", "type income",
         "302 -> /transactions/; Transaction added successfully. | list: Salary (income)", data=income("income")),
    Case("R02-2-2", "Valid value with surrounding spaces", "type \" income \"",
         "302 -> /transactions/; Transaction added successfully. | list: Salary (income)", data=income(" income ")),
    Case("R02-2-3", "One character short", "type incom",
         "200 form re-shown; Transaction type must be income or expense. | list: empty-state 'No transactions yet.'", data=income("incom")),
    Case("R02-2-4", "One character extra", "type incomes",
         "200 form re-shown; Transaction type must be income or expense. | list: empty-state 'No transactions yet.'", data=income("incomes")),
    Case("R02-3-1", "validate_transaction_type: return", "income", "Accepted: income"),
    Case("R02-3-2", "validate_transaction_type: raise", "transfer", "Rejected: Transaction type must be income or expense."),
    Case("R02-4-1", "D1 value is None = True -> ''; D2 not in types = True", "None",
         "Rejected: Transaction type must be income or expense.", data=None),
    Case("R02-4-2", "D1 = False; D2 not in types = False", "Income", "Accepted: income"),
    Case("R02-4-3", "D1 = False; D2 not in types = True", "salary", "Rejected: Transaction type must be income or expense."),
]


@pytest.mark.requirement("R02")
@pytest.mark.parametrize("case", as_params(R02))
def test_r02_add_income(case, client, record):
    if isinstance(case.value, dict):
        actual = post_and_list(client, "/transactions/add", case.value)
    else:
        actual = outcome(validate_transaction_type, case.value)
    record(case, actual)
    assert actual == case.expected


# ------------------------------------------------------- R07 display list
R07 = [
    Case("R07-1-1", "Several records, different dates", "Rent 2026-12-01, Lunch 2026-12-10, Taxi 2026-12-05",
         "Lunch (expense), Taxi (expense), Rent (expense)",
         data=[tx("Rent", day="2026-12-01"), tx("Lunch", day="2026-12-10"), tx("Taxi", day="2026-12-05")]),
    Case("R07-1-2", "No records", "empty database", "empty-state 'No transactions yet.'", data=[]),
    Case("R07-2-1", "Record count 0 (just outside 'has records')", "0 transactions",
         "empty-state 'No transactions yet.'", data=[]),
    Case("R07-2-2", "Record count 1 (just inside)", "1 transaction: Lunch", "Lunch (expense)", data=[tx("Lunch")]),
    Case("R07-2-3", "Same date (tie): newest entry first", "Coffee then Bagel, both 2026-12-10",
         "Bagel (expense), Coffee (expense)", data=[tx("Coffee"), tx("Bagel")]),
    Case("R07-2-4", "Adjacent dates (one day apart)", "Dinner 2026-12-09, Lunch 2026-12-10",
         "Lunch (expense), Dinner (expense)", data=[tx("Dinner", day="2026-12-09"), tx("Lunch", day="2026-12-10")]),
    Case("R07-3-1", "index(): try block (no filter)", "GET /transactions/ with Lunch stored",
         "200; no message | list: Lunch (expense)", data=("", [tx("Lunch")])),
    Case("R07-3-2", "index(): except block (invalid filter)", "GET /transactions/?type=transfer",
         "200; Transaction type must be income or expense. | list: Lunch (expense)", data=("?type=transfer", [tx("Lunch")])),
    Case("R07-4-1", "D1 ValidationError raised = False", "GET /transactions/?type=expense",
         "200; no message | list: Lunch (expense)", data=("?type=expense", [tx("Lunch")])),
    Case("R07-4-2", "D1 ValidationError raised = True", "GET /transactions/?category=Travel",
         "200; Select a valid category. | list: Lunch (expense)", data=("?category=Travel", [tx("Lunch")])),
    Case("R07-4-3", "Template for/else: list empty = True", "GET /transactions/ with no records",
         "200; no message | list: empty-state 'No transactions yet.'", data=("", [])),
    Case("R07-4-4", "Template for/else: list empty = False", "GET /transactions/ with 1 record",
         "200; no message | list: Lunch (expense)", data=("", [tx("Lunch")])),
]


@pytest.mark.requirement("R07")
@pytest.mark.parametrize("case", as_params(R07))
def test_r07_display(case, client, db, record):
    if isinstance(case.data, tuple):
        query, items = case.data
        seed(db, *items)
        response = client.get("/transactions/" + query)
        messages = flash_messages(response)
        actual = f"{response.status_code}; " + ("; ".join(messages) or "no message") + f" | list: {listed(client)}"
    else:
        seed(db, *case.data)
        actual = listed(client)
    record(case, actual)
    assert actual == case.expected


# --------------------------------------------------- R08 filter by type
MIXED = [tx("Salary", "1000", "income", "Salary", "2026-12-01"), tx("Lunch", day="2026-12-10"),
         tx("Taxi", "5", category="Transport", day="2026-12-11")]
MIXED_TEXT = "Salary (income, Salary, 12-01), Lunch (expense, Food, 12-10), Taxi (expense, Transport, 12-11)"

R08 = [
    Case("R08-1-1", "Valid type: income", f"type=income; data: {MIXED_TEXT}", "Returned: Salary",
         data=({"transaction_type": "income"}, MIXED)),
    Case("R08-1-2", "Valid type: expense", "type=expense; same data", "Returned: Taxi, Lunch",
         data=({"transaction_type": "expense"}, MIXED)),
    Case("R08-1-3", "No filter (blank)", "type=\"\"; same data", "Returned: Taxi, Lunch, Salary",
         data=({"transaction_type": ""}, MIXED)),
    Case("R08-1-4", "Invalid type", "type=transfer", "Rejected: Transaction type must be income or expense.",
         data=({"transaction_type": "transfer"}, MIXED)),
    Case("R08-2-1", "0 matching records", "type=income; only expenses stored", "Returned: none",
         data=({"transaction_type": "income"}, MIXED[1:])),
    Case("R08-2-2", "1 matching record", "type=income; one income stored", "Returned: Salary",
         data=({"transaction_type": "income"}, MIXED)),
    Case("R08-2-3", "Valid value, different case", "type=Income", "Returned: Salary",
         data=({"transaction_type": "Income"}, MIXED)),
    Case("R08-2-4", "One character beyond a valid value", "type=incomes",
         "Rejected: Transaction type must be income or expense.", data=({"transaction_type": "incomes"}, MIXED)),
    Case("R08-3-1", "list_transactions: every statement (all 4 filters set)",
         "type=expense, category=Food, start=2026-12-01, end=2026-12-15", "Returned: Lunch",
         data=({"transaction_type": "expense", "category": "Food", "start_date": "2026-12-01",
                "end_date": "2026-12-15"}, MIXED)),
    Case("R08-3-2", "validate_transaction_type raise reached from filter", "type=transfer",
         "Rejected: Transaction type must be income or expense.", data=({"transaction_type": "transfer"}, MIXED)),
    Case("R08-4-1", "D 'if transaction_type' = True", "type=expense", "Returned: Taxi, Lunch",
         data=({"transaction_type": "expense"}, MIXED)),
    Case("R08-4-2", "D 'if transaction_type' = False", "type=None", "Returned: Taxi, Lunch, Salary",
         data=({"transaction_type": None}, MIXED)),
]


@pytest.mark.requirement("R08")
@pytest.mark.parametrize("case", as_params(R08))
def test_r08_filter_type(case, db, record):
    filters, items = case.data
    seed(db, *items)
    actual = returned(db, **filters)
    record(case, actual)
    assert actual == case.expected


# ----------------------------------------------- R09 filter by category
CATS = [tx("Lunch", day="2026-12-10"), tx("Taxi", "5", category="Transport", day="2026-12-11"),
        tx("Salary", "1000", "income", "Salary", "2026-12-01"), tx("Dinner", "20", day="2026-12-12")]
CATS_TEXT = "Lunch (Food), Taxi (Transport), Salary (Salary), Dinner (Food)"

R09 = [
    Case("R09-1-1", "Valid category with matches", f"category=Food; data: {CATS_TEXT}", "Returned: Dinner, Lunch",
         data=({"category": "Food"}, CATS)),
    Case("R09-1-2", "Valid category, no matches", "category=Health", "Returned: none",
         data=({"category": "Health"}, CATS)),
    Case("R09-1-3", "Invalid category", "category=Travel", "Rejected: Select a valid category.",
         data=({"category": "Travel"}, CATS)),
    Case("R09-2-1", "0 matching records", "category=Health", "Returned: none", data=({"category": "Health"}, CATS)),
    Case("R09-2-2", "1 matching record", "category=Transport", "Returned: Taxi",
         data=({"category": "Transport"}, CATS)),
    Case("R09-2-3", "2 matching records", "category=Food", "Returned: Dinner, Lunch", data=({"category": "Food"}, CATS)),
    Case("R09-2-4", "Valid name with spaces (trimmed)", "category=\" Food \"", "Returned: Dinner, Lunch",
         data=({"category": " Food "}, CATS)),
    Case("R09-2-5", "One character beyond a valid name", "category=Foods", "Rejected: Select a valid category.",
         data=({"category": "Foods"}, CATS)),
    Case("R09-3-1", "list_transactions: category branch body", "category=Food", "Returned: Dinner, Lunch",
         data=({"category": "Food"}, CATS)),
    Case("R09-3-2", "validate_category raise reached from filter", "category=Travel",
         "Rejected: Select a valid category.", data=({"category": "Travel"}, CATS)),
    Case("R09-4-1", "D 'if category' = True", "category=Transport", "Returned: Taxi",
         data=({"category": "Transport"}, CATS)),
    Case("R09-4-2", "D 'if category' = False", "category=None", "Returned: Dinner, Taxi, Lunch, Salary",
         data=({"category": None}, CATS)),
]


@pytest.mark.requirement("R09")
@pytest.mark.parametrize("case", as_params(R09))
def test_r09_filter_category(case, db, record):
    filters, items = case.data
    seed(db, *items)
    actual = returned(db, **filters)
    record(case, actual)
    assert actual == case.expected


# --------------------------------------------------- R10 date range filter
DATED = [tx("Nov 30", day="2026-11-30"), tx("Dec 01", day="2026-12-01"),
         tx("Dec 08", day="2026-12-08"), tx("Dec 15", day="2026-12-15")]
DATED_TEXT = "records dated 2026-11-30, 12-01, 12-08, 12-15"


def rng(start=None, end=None):
    return {"start_date": start, "end_date": end}


R10 = [
    Case("R10-1-1", "Valid range (start <= end)", f"2026-12-01 to 2026-12-15; {DATED_TEXT}",
         "Returned: Dec 15, Dec 08, Dec 01", data=rng("2026-12-01", "2026-12-15")),
    Case("R10-1-2", "Start date only", "start 2026-12-08", "Returned: Dec 15, Dec 08", data=rng("2026-12-08")),
    Case("R10-1-3", "End date only", "end 2026-11-30", "Returned: Nov 30", data=rng(end="2026-11-30")),
    Case("R10-1-4", "Reversed range (start > end)", "2026-12-15 to 2026-12-01",
         "Rejected: Start date must be on or before end date.", data=rng("2026-12-15", "2026-12-01")),
    Case("R10-1-5", "Malformed date", "start 01/12/2026",
         "Rejected: Start date must use YYYY-MM-DD format.", data=rng("01/12/2026")),
    Case("R10-2-1", "Start boundary: record on start date (inside)", "2026-12-01 to 2026-12-15",
         "Returned: Dec 15, Dec 08, Dec 01", data=rng("2026-12-01", "2026-12-15")),
    Case("R10-2-2", "Start boundary: start one day later (record outside)", "2026-12-02 to 2026-12-15",
         "Returned: Dec 15, Dec 08", data=rng("2026-12-02", "2026-12-15")),
    Case("R10-2-3", "End boundary: record on end date (inside)", "2026-12-01 to 2026-12-08",
         "Returned: Dec 08, Dec 01", data=rng("2026-12-01", "2026-12-08")),
    Case("R10-2-4", "End boundary: end one day earlier (record outside)", "2026-12-01 to 2026-12-07",
         "Returned: Dec 01", data=rng("2026-12-01", "2026-12-07")),
    Case("R10-2-5", "Range width 0: start = end (valid)", "2026-12-08 to 2026-12-08",
         "Returned: Dec 08", data=rng("2026-12-08", "2026-12-08")),
    Case("R10-2-6", "start = end + 1 day (invalid)", "2026-12-09 to 2026-12-08",
         "Rejected: Start date must be on or before end date.", data=rng("2026-12-09", "2026-12-08")),
    Case("R10-3-1", "parse_filter_date + range check + both SQL filters", "2026-11-30 to 2026-12-01",
         "Returned: Dec 01, Nov 30", data=rng("2026-11-30", "2026-12-01")),
    Case("R10-3-2", "parse_filter_date: blank -> return None", "start \"\", end \"\"",
         "Returned: Dec 15, Dec 08, Dec 01, Nov 30", data=rng("", "")),
    Case("R10-3-3", "parse_filter_date: format raise", "end 2026-12-32",
         "Rejected: End date must use YYYY-MM-DD format.", data=rng(end="2026-12-32")),
    Case("R10-3-4", "validate_date_range: reversed raise", "2026-12-08 to 2026-12-01",
         "Rejected: Start date must be on or before end date.", data=rng("2026-12-08", "2026-12-01")),
    Case("R10-4-1", "D1 blank = True (both); D3 = False; start/end ifs = False", "start None, end None",
         "Returned: Dec 15, Dec 08, Dec 01, Nov 30", data=rng()),
    Case("R10-4-2", "D1 = False, D2 = False; start if = True, end if = False", "start 2026-12-08 only",
         "Returned: Dec 15, Dec 08", data=rng("2026-12-08")),
    Case("R10-4-3", "start if = False, end if = True", "end 2026-12-01 only",
         "Returned: Dec 01, Nov 30", data=rng(end="2026-12-01")),
    Case("R10-4-4", "D3 start > end = False (both given)", "2026-12-01 to 2026-12-08",
         "Returned: Dec 08, Dec 01", data=rng("2026-12-01", "2026-12-08")),
    Case("R10-4-5", "D3 start > end = True", "2026-12-08 to 2026-12-01",
         "Rejected: Start date must be on or before end date.", data=rng("2026-12-08", "2026-12-01")),
    Case("R10-4-6", "D2 strptime raises = True", "start 2026/12/01",
         "Rejected: Start date must use YYYY-MM-DD format.", data=rng("2026/12/01")),
]


@pytest.mark.requirement("R10")
@pytest.mark.parametrize("case", as_params(R10))
def test_r10_date_range(case, db, record):
    seed(db, *DATED)
    actual = returned(db, **case.data)
    record(case, actual)
    assert actual == case.expected


# -------------------------------------------------------- R11 edit transaction
def changed(**overrides):
    return tx(**{"description": "Team lunch", "amount": "15.00", **overrides})


R11 = [
    Case("R11-1-1", "Existing ID, valid changes", "POST /transactions/1/edit: Team lunch, 15.00",
         "302 -> /transactions/; Transaction updated successfully. | list: Team lunch (expense)", data=(1, changed())),
    Case("R11-1-2", "Unknown ID", "POST /transactions/999/edit",
         "302 -> /transactions/; Transaction not found. | list: Lunch (expense)", data=(999, changed())),
    Case("R11-1-3", "Existing ID, invalid change", "POST /transactions/1/edit: amount 0",
         "200 form re-shown; Amount must be greater than zero. | list: Lunch (expense)", data=(1, changed(amount="0"))),
    Case("R11-2-1", "ID boundary: highest existing ID (1)", "POST /transactions/1/edit",
         "302 -> /transactions/; Transaction updated successfully. | list: Team lunch (expense)", data=(1, changed())),
    Case("R11-2-2", "ID boundary: highest ID + 1 (2)", "POST /transactions/2/edit",
         "302 -> /transactions/; Transaction not found. | list: Lunch (expense)", data=(2, changed())),
    Case("R11-2-3", "Updated amount at upper bound (inside)", "amount 100000.00",
         "302 -> /transactions/; Transaction updated successfully. | list: Team lunch (expense)",
         data=(1, changed(amount="100000.00"))),
    Case("R11-2-4", "Updated amount just above bound", "amount 100000.01",
         "200 form re-shown; Amount cannot exceed 100000.00 JOD. | list: Lunch (expense)",
         data=(1, changed(amount="100000.01"))),
    Case("R11-3-1", "update_transaction: lookup + validate + UPDATE + commit", "id 1, Team lunch 15.00",
         "Updated: Team lunch 1500 cents", data=(1, changed())),
    Case("R11-3-2", "update_transaction: not-found raise", "id 999", "Rejected: Transaction not found.",
         data=(999, changed())),
    Case("R11-4-1", "update_transaction D1 record missing = True", "id 999", "Rejected: Transaction not found.",
         data=(999, changed())),
    Case("R11-4-2", "D1 = False; validation raises", "id 1, description blank",
         "Rejected: Description is required.", data=(1, changed(description=""))),
    Case("R11-4-3", "D1 = False; validation passes", "id 1, Team lunch 15.00",
         "Updated: Team lunch 1500 cents", data=(1, changed())),
    Case("R11-4-4", "edit() route: transaction is None = True (GET)", "GET /transactions/999/edit",
         "302 -> /transactions/; Transaction not found.", data=(999, None)),
    Case("R11-4-5", "edit() route: found, method POST = False (GET)", "GET /transactions/1/edit",
         "200 form shown; no message", data=(1, None)),
]


def update_and_read(db, transaction_id, data):
    service.update_transaction(db, transaction_id, data)
    row = service.get_transaction(db, transaction_id)
    return f"{row['description']} {row['amount_cents']} cents"


@pytest.mark.requirement("R11")
@pytest.mark.parametrize("case", as_params(R11))
def test_r11_edit(case, client, db, record):
    seed(db, tx("Lunch"))
    transaction_id, data = case.data
    if data is None:
        actual = get_form(client, f"/transactions/{transaction_id}/edit")
    elif case.id.split("-")[1] in ("1", "2"):
        actual = post_and_list(client, f"/transactions/{transaction_id}/edit", data)
    else:
        actual = outcome(update_and_read, db, transaction_id, data).replace("Accepted:", "Updated:")
    record(case, actual)
    assert actual == case.expected


# ------------------------------------------------------ R12 delete transaction
R12 = [
    Case("R12-1-1", "Existing ID", "POST /transactions/1/delete (Lunch stored)",
         "302 -> /transactions/; Transaction deleted. | list: empty-state 'No transactions yet.'", data=(1, 1)),
    Case("R12-1-2", "Unknown ID", "POST /transactions/999/delete",
         "302 -> /transactions/; Transaction not found. | list: Lunch (expense)", data=(999, 1)),
    Case("R12-2-1", "ID boundary: highest existing ID (2)", "2 records; delete id 2",
         "302 -> /transactions/; Transaction deleted. | list: Lunch (expense)", data=(2, 2)),
    Case("R12-2-2", "ID boundary: highest ID + 1 (3)", "2 records; delete id 3",
         "302 -> /transactions/; Transaction not found. | list: Taxi (expense), Lunch (expense)", data=(3, 2)),
    Case("R12-2-3", "Record count 1 -> 0 (empty state appears)", "1 record; delete it",
         "302 -> /transactions/; Transaction deleted. | list: empty-state 'No transactions yet.'", data=(1, 1)),
    Case("R12-3-1", "delete_transaction: DELETE + commit, no raise", "id 1", "Accepted: None", data=(1, 1)),
    Case("R12-3-2", "delete_transaction: not-found raise", "id 999", "Rejected: Transaction not found.", data=(999, 1)),
    Case("R12-4-1", "D rowcount == 0 = False", "id 1", "Accepted: None", data=(1, 1)),
    Case("R12-4-2", "D rowcount == 0 = True", "id 999", "Rejected: Transaction not found.", data=(999, 1)),
]


@pytest.mark.requirement("R12")
@pytest.mark.parametrize("case", as_params(R12))
def test_r12_delete(case, client, db, record):
    transaction_id, count = case.data
    seed(db, *[tx("Lunch", day="2026-12-10"), tx("Taxi", "5", day="2026-12-11")][:count])
    if case.id.split("-")[1] in ("1", "2"):
        actual = post_and_list(client, f"/transactions/{transaction_id}/delete", {})
    else:
        actual = outcome(service.delete_transaction, db, transaction_id)
    record(case, actual)
    assert actual == case.expected
