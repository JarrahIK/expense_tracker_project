from app.services.transaction_service import create_transaction
from app.services.report_service import monthly_summary


def add(db, description, amount, kind, category, day):
    return create_transaction(db, {
        "description": description, "amount": amount,
        "transaction_type": kind, "category": category,
        "transaction_date": day
    })


def test_monthly_summary_income_expenses_and_balance(db):
    add(db, "Salary", "1000", "income", "Salary", "2026-11-01")
    add(db, "Food", "150", "expense", "Food", "2026-11-02")
    add(db, "Other month", "50", "expense", "Food", "2026-10-02")
    result = monthly_summary(db, 11, 2026)
    assert result == {"income_cents": 100000, "expense_cents": 15000, "balance_cents": 85000}


def test_monthly_summary_empty_month(db):
    assert monthly_summary(db, 11, 2026) == {
        "income_cents": 0, "expense_cents": 0, "balance_cents": 0
    }
