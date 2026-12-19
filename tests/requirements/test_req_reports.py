"""R18-R20: monthly income, monthly expenses and the dashboard summary."""
import pytest

from app.services.report_service import monthly_summary
from app.services.transaction_service import create_transaction
from tests.helpers import Case, as_params, flash_messages, input_value, outcome, page_text, tx


def seed(db, *items):
    for item in items:
        create_transaction(db, item)


def inc(amount, day):
    return tx("Pay", amount, "income", "Salary", day)


def exp(amount, day):
    return tx("Spend", amount, "expense", "Food", day)


def total(db, key, month, year):
    def run():
        return f"{monthly_summary(db, month, year)[key] / 100:.2f} JOD"
    return outcome(run)


# ------------------------------------------------------------ R18 income
YEAR_DATA = [inc("200", "2026-11-30"), inc("1000", "2026-12-01"), inc("250", "2026-12-15"),
             exp("100", "2026-12-10"), inc("999", "2025-12-05"), exp("40", "2026-10-05")]
YEAR_TEXT = ("income 200 (2026-11-30), 1000 (12-01), 250 (12-15), 999 (2025-12-05); "
             "expense 100 (2026-12-10), 40 (2026-10-05)")

R18 = [
    Case("R18-1-1", "Month with income records", f"12/2026; {YEAR_TEXT}", "Accepted: 1250.00 JOD", data=(YEAR_DATA, 12, 2026)),
    Case("R18-1-2", "Month with no records at all", "09/2026; same data", "Accepted: 0.00 JOD", data=(YEAR_DATA, 9, 2026)),
    Case("R18-1-3", "Month with expenses only", "10/2026; same data", "Accepted: 0.00 JOD", data=(YEAR_DATA, 10, 2026)),
    Case("R18-1-4", "Invalid month", "13/2026", "Rejected: Month must be between 1 and 12.", data=(YEAR_DATA, 13, 2026)),
    Case("R18-2-1", "Last day of previous month excluded", "12/2026; income on 11-30 and 12-01 only",
         "Accepted: 1000.00 JOD", data=([inc("200", "2026-11-30"), inc("1000", "2026-12-01")], 12, 2026)),
    Case("R18-2-2", "Last day of month included", "11/2026; income on 11-30 and 12-01 only",
         "Accepted: 200.00 JOD", data=([inc("200", "2026-11-30"), inc("1000", "2026-12-01")], 11, 2026)),
    Case("R18-2-3", "0 income records", "12/2026; no data", "Accepted: 0.00 JOD", data=([], 12, 2026)),
    Case("R18-2-4", "1 income record", "12/2026; income 0.01 on 12-01", "Accepted: 0.01 JOD",
         data=([inc("0.01", "2026-12-01")], 12, 2026)),
    Case("R18-2-5", "Same month, previous year excluded", "12/2026; income 999 on 2025-12-05 only",
         "Accepted: 0.00 JOD", data=([inc("999", "2025-12-05")], 12, 2026)),
    Case("R18-3-1", "monthly_summary: query + loop body + balance", "12/2026; full data", "Accepted: 1250.00 JOD",
         data=(YEAR_DATA, 12, 2026)),
    Case("R18-3-2", "monthly_summary: validate_month_year raise", "month 0", "Rejected: Month must be between 1 and 12.",
         data=(YEAR_DATA, 0, 2026)),
    Case("R18-4-1", "Loop 'for row in rows' entered (>= 1 row)", "12/2026; full data", "Accepted: 1250.00 JOD",
         data=(YEAR_DATA, 12, 2026)),
    Case("R18-4-2", "Loop not entered (0 rows)", "09/2026; full data", "Accepted: 0.00 JOD", data=(YEAR_DATA, 9, 2026)),
]


@pytest.mark.requirement("R18")
@pytest.mark.parametrize("case", as_params(R18))
def test_r18_monthly_income(case, db, record):
    items, month, year = case.data
    seed(db, *items)
    actual = total(db, "income_cents", month, year)
    record(case, actual)
    assert actual == case.expected


# ---------------------------------------------------------- R19 expenses
EXP_DATA = [exp("30", "2026-11-30"), exp("12.50", "2026-12-01"), exp("7.50", "2026-12-15"),
            inc("1000", "2026-12-01"), exp("55", "2025-12-20"), inc("80", "2026-10-03")]
EXP_TEXT = ("expense 30 (2026-11-30), 12.50 (12-01), 7.50 (12-15), 55 (2025-12-20); "
            "income 1000 (2026-12-01), 80 (2026-10-03)")

R19 = [
    Case("R19-1-1", "Month with expense records", f"12/2026; {EXP_TEXT}", "Accepted: 20.00 JOD", data=(EXP_DATA, 12, 2026)),
    Case("R19-1-2", "Month with no records at all", "09/2026; same data", "Accepted: 0.00 JOD", data=(EXP_DATA, 9, 2026)),
    Case("R19-1-3", "Month with income only", "10/2026; same data", "Accepted: 0.00 JOD", data=(EXP_DATA, 10, 2026)),
    Case("R19-1-4", "Invalid year", "12/1999", "Rejected: Year must be between 2000 and 2100.", data=(EXP_DATA, 12, 1999)),
    Case("R19-2-1", "Last day of previous month excluded", "12/2026; expenses on 11-30 and 12-01 only",
         "Accepted: 12.50 JOD", data=([exp("30", "2026-11-30"), exp("12.50", "2026-12-01")], 12, 2026)),
    Case("R19-2-2", "Last day of month included", "11/2026; expenses on 11-30 and 12-01 only",
         "Accepted: 30.00 JOD", data=([exp("30", "2026-11-30"), exp("12.50", "2026-12-01")], 11, 2026)),
    Case("R19-2-3", "0 expense records", "12/2026; no data", "Accepted: 0.00 JOD", data=([], 12, 2026)),
    Case("R19-2-4", "1 expense record", "12/2026; expense 0.01 on 12-15", "Accepted: 0.01 JOD",
         data=([exp("0.01", "2026-12-15")], 12, 2026)),
    Case("R19-2-5", "Same month, previous year excluded", "12/2026; expense 55 on 2025-12-20 only",
         "Accepted: 0.00 JOD", data=([exp("55", "2025-12-20")], 12, 2026)),
    Case("R19-3-1", "monthly_summary: query + loop body + balance", "12/2026; full data", "Accepted: 20.00 JOD",
         data=(EXP_DATA, 12, 2026)),
    Case("R19-3-2", "monthly_summary: validate_month_year raise", "month 'x'",
         "Rejected: Month and year must be whole numbers.", data=(EXP_DATA, "x", 2026)),
    Case("R19-4-1", "Loop entered (>= 1 row)", "12/2026; full data", "Accepted: 20.00 JOD", data=(EXP_DATA, 12, 2026)),
    Case("R19-4-2", "Loop not entered (0 rows)", "09/2026; full data", "Accepted: 0.00 JOD", data=(EXP_DATA, 9, 2026)),
]


@pytest.mark.requirement("R19")
@pytest.mark.parametrize("case", as_params(R19))
def test_r19_monthly_expenses(case, db, record):
    items, month, year = case.data
    seed(db, *items)
    actual = total(db, "expense_cents", month, year)
    record(case, actual)
    assert actual == case.expected


# --------------------------------------------------- R20 dashboard summary
def dashboard(client, query):
    response = client.get("/" + query)
    income, expenses, balance = page_text(response, ".display-6")
    month, year = input_value(response, "month"), input_value(response, "year")
    shown = f"{response.status_code}; {int(month):02d}/{year}: Income {income}, Expenses {expenses}, Balance {balance}"
    messages = flash_messages(response)
    return shown + (f"; message: {messages[0]}" if messages else "")


DEC = "?month=12&year=2026"

R20 = [
    Case("R20-1-1", "Income and expenses in month", "income 1000, expenses 650 in 12/2026",
         "200; 12/2026: Income 1000.00 JD, Expenses 650.00 JD, Balance 350.00 JD",
         data=([inc("1000", "2026-12-01"), exp("650", "2026-12-05")], DEC)),
    Case("R20-1-2", "Month with no transactions", "no data, 12/2026",
         "200; 12/2026: Income 0.00 JD, Expenses 0.00 JD, Balance 0.00 JD", data=([], DEC)),
    Case("R20-1-3", "Invalid month in URL", "?month=13&year=2026 (income 1000 in 12/2026)",
         "200; 12/2026: Income 1000.00 JD, Expenses 0.00 JD, Balance 1000.00 JD; message: "
         "Month must be between 1 and 12. Showing the current month instead.",
         data=([inc("1000", "2026-12-01")], "?month=13&year=2026")),
    Case("R20-1-4", "Non-numeric month in URL", "?month=abc",
         "200; 12/2026: Income 0.00 JD, Expenses 0.00 JD, Balance 0.00 JD; message: "
         "Month and year must be whole numbers. Showing the current month instead.", data=([], "?month=abc")),
    Case("R20-2-1", "Balance just below 0", "income 100.00, expenses 100.01",
         "200; 12/2026: Income 100.00 JD, Expenses 100.01 JD, Balance -0.01 JD",
         data=([inc("100", "2026-12-01"), exp("100.01", "2026-12-02")], DEC)),
    Case("R20-2-2", "Balance exactly 0", "income 100.00, expenses 100.00",
         "200; 12/2026: Income 100.00 JD, Expenses 100.00 JD, Balance 0.00 JD",
         data=([inc("100", "2026-12-01"), exp("100", "2026-12-02")], DEC)),
    Case("R20-2-3", "Balance just above 0", "income 100.01, expenses 100.00",
         "200; 12/2026: Income 100.01 JD, Expenses 100.00 JD, Balance 0.01 JD",
         data=([inc("100.01", "2026-12-01"), exp("100", "2026-12-02")], DEC)),
    Case("R20-2-4", "Month parameter 1 (inside)", "?month=1&year=2026 (no data)",
         "200; 01/2026: Income 0.00 JD, Expenses 0.00 JD, Balance 0.00 JD", data=([], "?month=1&year=2026")),
    Case("R20-2-5", "Month parameter 0 (outside)", "?month=0&year=2026",
         "200; 12/2026: Income 0.00 JD, Expenses 0.00 JD, Balance 0.00 JD; message: "
         "Month must be between 1 and 12. Showing the current month instead.", data=([], "?month=0&year=2026")),
    Case("R20-3-1", "dashboard(): try block (valid month)", "GET /?month=12&year=2026, income 500",
         "200; 12/2026: Income 500.00 JD, Expenses 0.00 JD, Balance 500.00 JD",
         data=([inc("500", "2026-12-03")], DEC)),
    Case("R20-3-2", "dashboard(): except block (invalid year)", "GET /?month=12&year=1999",
         "200; 12/2026: Income 0.00 JD, Expenses 0.00 JD, Balance 0.00 JD; message: "
         "Year must be between 2000 and 2100. Showing the current month instead.", data=([], "?month=12&year=1999")),
    Case("R20-4-1", "No parameters: default to current month; exception = False", "GET / (income 75 on 2026-12-14)",
         "200; 12/2026: Income 75.00 JD, Expenses 0.00 JD, Balance 75.00 JD", data=([inc("75", "2026-12-14")], "")),
    Case("R20-4-2", "Parameters given; exception = False", "GET /?month=11&year=2026 (expense 20 on 11-20)",
         "200; 11/2026: Income 0.00 JD, Expenses 20.00 JD, Balance -20.00 JD",
         data=([exp("20", "2026-11-20")], "?month=11&year=2026")),
    Case("R20-4-3", "Parameters given; exception = True", "GET /?month=13&year=2026",
         "200; 12/2026: Income 0.00 JD, Expenses 0.00 JD, Balance 0.00 JD; message: "
         "Month must be between 1 and 12. Showing the current month instead.", data=([], "?month=13&year=2026")),
]


@pytest.mark.requirement("R20")
@pytest.mark.parametrize("case", as_params(R20))
def test_r20_dashboard_summary(case, client, db, record):
    items, query = case.data
    seed(db, *items)
    actual = dashboard(client, query)
    record(case, actual)
    assert actual == case.expected
