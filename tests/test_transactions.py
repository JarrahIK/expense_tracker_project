from datetime import date
import pytest
from app.services.transaction_service import (
    create_transaction, get_transaction, list_transactions,
    update_transaction, delete_transaction
)
from app.services.validation import ValidationError


def payload(**overrides):
    data = {
        "description": "Groceries", "amount": "25.50",
        "transaction_type": "expense", "category": "Food",
        "transaction_date": date.today().isoformat()
    }
    data.update(overrides)
    return data


def test_create_and_get_transaction(db):
    transaction_id = create_transaction(db, payload())
    row = get_transaction(db, transaction_id)
    assert row["description"] == "Groceries"
    assert row["amount_cents"] == 2550


def test_create_rejects_invalid_payload(db):
    with pytest.raises(ValidationError):
        create_transaction(db, payload(amount="-3"))


def test_list_transactions_and_filters(db):
    create_transaction(db, payload())
    create_transaction(db, payload(description="Salary", amount="100", transaction_type="income", category="Salary"))
    assert len(list_transactions(db)) == 2
    assert len(list_transactions(db, transaction_type="income")) == 1
    assert len(list_transactions(db, category="Food")) == 1


def test_list_transactions_date_filter(db):
    create_transaction(db, payload())
    today = date.today().isoformat()
    assert len(list_transactions(db, start_date=today, end_date=today)) == 1


def test_invalid_filter_rejected(db):
    with pytest.raises(ValidationError):
        list_transactions(db, transaction_type="transfer")


def test_update_transaction(db):
    transaction_id = create_transaction(db, payload())
    update_transaction(db, transaction_id, payload(description="Updated"))
    assert get_transaction(db, transaction_id)["description"] == "Updated"


def test_update_missing_transaction(db):
    with pytest.raises(ValidationError):
        update_transaction(db, 999, payload())


def test_delete_transaction(db):
    transaction_id = create_transaction(db, payload())
    delete_transaction(db, transaction_id)
    assert get_transaction(db, transaction_id) is None


def test_delete_missing_transaction(db):
    with pytest.raises(ValidationError):
        delete_transaction(db, 999)
