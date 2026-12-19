
from datetime import date


def test_index_page_loads(client):
    response = client.get("/transactions/")

    assert response.status_code == 200
    assert b"Transactions" in response.data


def test_index_with_filters(client):
    response = client.get("/transactions/?type=expense&category=Food")

    assert response.status_code == 200


def test_index_invalid_filter(client):
    response = client.get("/transactions/?type=transfer")

    assert response.status_code == 200
    assert b"Transactions" in response.data


def test_add_page_loads(client):
    response = client.get("/transactions/add")

    assert response.status_code == 200


def test_add_transaction_success(client):
    response = client.post(
        "/transactions/add",
        data={
            "description": "Groceries",
            "amount": "25.50",
            "transaction_type": "expense",
            "category": "Food",
            "transaction_date": date.today().isoformat()
        }
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/transactions/")


def test_add_transaction_invalid(client):
    response = client.post(
        "/transactions/add",
        data={
            "description": "",
            "amount": "-5",
            "transaction_type": "expense",
            "category": "Food",
            "transaction_date": date.today().isoformat()
        }
    )

    assert response.status_code == 200


def test_edit_page_loads(client):
    from app.services.transaction_service import create_transaction

    with client.application.app_context():
        from app.database import get_db

        transaction_id = create_transaction(
            get_db(),
            {
                "description": "Groceries",
                "amount": "25.50",
                "transaction_type": "expense",
                "category": "Food",
                "transaction_date": date.today().isoformat()
            }
        )

    response = client.get(f"/transactions/{transaction_id}/edit")

    assert response.status_code == 200


def test_edit_missing_transaction(client):
    response = client.get("/transactions/999/edit")

    assert response.status_code == 302


def test_edit_transaction_success(client):
    from app.services.transaction_service import create_transaction

    with client.application.app_context():
        from app.database import get_db

        transaction_id = create_transaction(
            get_db(),
            {
                "description": "Groceries",
                "amount": "25.50",
                "transaction_type": "expense",
                "category": "Food",
                "transaction_date": date.today().isoformat()
            }
        )

    response = client.post(
        f"/transactions/{transaction_id}/edit",
        data={
            "description": "Updated groceries",
            "amount": "30.00",
            "transaction_type": "expense",
            "category": "Food",
            "transaction_date": date.today().isoformat()
        }
    )

    assert response.status_code == 302


def test_edit_transaction_invalid(client):
    from app.services.transaction_service import create_transaction

    with client.application.app_context():
        from app.database import get_db

        transaction_id = create_transaction(
            get_db(),
            {
                "description": "Groceries",
                "amount": "25.50",
                "transaction_type": "expense",
                "category": "Food",
                "transaction_date": date.today().isoformat()
            }
        )

    response = client.post(
        f"/transactions/{transaction_id}/edit",
        data={
            "description": "",
            "amount": "-5",
            "transaction_type": "expense",
            "category": "Food",
            "transaction_date": date.today().isoformat()
        }
    )

    assert response.status_code == 200


def test_delete_transaction_success(client):
    from app.services.transaction_service import create_transaction

    with client.application.app_context():
        from app.database import get_db

        transaction_id = create_transaction(
            get_db(),
            {
                "description": "Groceries",
                "amount": "25.50",
                "transaction_type": "expense",
                "category": "Food",
                "transaction_date": date.today().isoformat()
            }
        )

    response = client.post(f"/transactions/{transaction_id}/delete")

    assert response.status_code == 302


def test_delete_missing_transaction(client):
    response = client.post("/transactions/999/delete")

    assert response.status_code == 302
