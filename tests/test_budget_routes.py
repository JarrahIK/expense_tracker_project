
from app.services.budget_service import create_budget


def budget_form_data(**overrides):
    data = {
        "category": "Food",
        "amount": "200",
        "month": "11",
        "year": "2026"
    }
    data.update(overrides)
    return data


def test_budget_index_loads(client):
    response = client.get("/budgets/")

    assert response.status_code == 200


def test_budget_index_displays_existing_budget(client):
    with client.application.app_context():
        from app.database import get_db
        create_budget(get_db(), budget_form_data())

    response = client.get("/budgets/")

    assert response.status_code == 200


def test_add_budget_page_loads(client):
    response = client.get("/budgets/add")

    assert response.status_code == 200


def test_add_budget_success(client):
    response = client.post(
        "/budgets/add",
        data=budget_form_data()
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/budgets/")


def test_add_budget_invalid(client):
    response = client.post(
        "/budgets/add",
        data=budget_form_data(amount="-10")
    )

    assert response.status_code == 200


def test_edit_budget_page_loads(client):
    with client.application.app_context():
        from app.database import get_db
        budget_id = create_budget(get_db(), budget_form_data())

    response = client.get(f"/budgets/{budget_id}/edit")

    assert response.status_code == 200


def test_edit_missing_budget(client):
    response = client.get("/budgets/999/edit")

    assert response.status_code == 302


def test_edit_budget_success(client):
    with client.application.app_context():
        from app.database import get_db
        budget_id = create_budget(get_db(), budget_form_data())

    response = client.post(
        f"/budgets/{budget_id}/edit",
        data=budget_form_data(amount="300")
    )

    assert response.status_code == 302


def test_edit_budget_invalid(client):
    with client.application.app_context():
        from app.database import get_db
        budget_id = create_budget(get_db(), budget_form_data())

    response = client.post(
        f"/budgets/{budget_id}/edit",
        data=budget_form_data(amount="-10")
    )

    assert response.status_code == 200


def test_delete_budget_success(client):
    with client.application.app_context():
        from app.database import get_db
        budget_id = create_budget(get_db(), budget_form_data())

    response = client.post(f"/budgets/{budget_id}/delete")

    assert response.status_code == 302


def test_delete_missing_budget(client):
    response = client.post("/budgets/999/delete")

    assert response.status_code == 302
