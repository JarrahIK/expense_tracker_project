import pytest
from app.services.budget_service import (
    create_budget, list_budgets, get_budget, update_budget,
    delete_budget, budget_usage
)
from app.services.transaction_service import create_transaction
from app.services.validation import ValidationError


def budget_payload(**overrides):
    data = {"category": "Food", "amount": "200", "month": "11", "year": "2026"}
    data.update(overrides)
    return data


def test_create_and_list_budget(db):
    budget_id = create_budget(db, budget_payload())
    assert get_budget(db, budget_id)["amount_cents"] == 20000
    assert len(list_budgets(db)) == 1


def test_duplicate_budget_rejected(db):
    create_budget(db, budget_payload())
    with pytest.raises(ValidationError):
        create_budget(db, budget_payload())


def test_update_budget(db):
    budget_id = create_budget(db, budget_payload())
    update_budget(db, budget_id, budget_payload(amount="300"))
    assert get_budget(db, budget_id)["amount_cents"] == 30000


def test_update_missing_budget(db):
    with pytest.raises(ValidationError):
        update_budget(db, 999, budget_payload())


def test_delete_budget(db):
    budget_id = create_budget(db, budget_payload())
    delete_budget(db, budget_id)
    assert get_budget(db, budget_id) is None


def test_delete_missing_budget(db):
    with pytest.raises(ValidationError):
        delete_budget(db, 999)


def test_budget_usage(db):
    create_budget(db, budget_payload())
    create_transaction(db, {
        "description": "Lunch", "amount": "25", "transaction_type": "expense",
        "category": "Food", "transaction_date": "2026-11-08"
    })
    budget = get_budget(db, 1)
    usage = budget_usage(db, budget)
    assert usage["spent_cents"] == 2500
    assert usage["remaining_cents"] == 17500
    assert usage["percentage"] == 12.5


def test_budget_usage_with_no_spending(db):
    create_budget(db, budget_payload())
    usage = budget_usage(db, get_budget(db, 1))
    assert usage["spent_cents"] == 0
    assert usage["percentage"] == 0
