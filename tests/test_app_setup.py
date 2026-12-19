"""White-box tests for application setup code (app factory, connection handling)."""
import app as app_package
import app.database as database
from app import create_app
from app.database import get_db


def test_create_app_without_test_config_uses_default_database(tmp_path, monkeypatch):
    """Branch: `if test_config` = False -> the default DATABASE_PATH is used."""
    default_db = tmp_path / "default.sqlite3"
    monkeypatch.setattr(app_package, "DATABASE_PATH", default_db)

    application = create_app()

    assert application.config["DATABASE"] == str(default_db)
    assert default_db.exists()


def test_get_db_reuses_the_connection_within_one_context(app):
    """Branch: `if "db" not in g` = False on the second call."""
    with app.app_context():
        first = get_db()
        second = get_db()
        assert first is second


def test_teardown_closes_connection_opened_by_request(client):
    """Branch: teardown finds a connection (db is not None) and closes it."""
    response = client.get("/transactions/")
    assert response.status_code == 200


def test_teardown_without_connection_does_not_open_one(app, monkeypatch):
    """Branch: teardown finds no connection (db is None) - nothing to close.

    Before the fix, teardown called get_db(), which opened a brand-new
    connection only to close it again.
    """
    opened = []
    real_connect = database.connect_db

    def spy_connect(path):
        opened.append(path)
        return real_connect(path)

    monkeypatch.setattr(database, "connect_db", spy_connect)

    response = app.test_client().get("/static/style.css")

    assert response.status_code == 200
    assert opened == []
