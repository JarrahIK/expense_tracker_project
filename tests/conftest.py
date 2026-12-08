import pytest
from app import create_app
from app.database import get_db


@pytest.fixture
def app(tmp_path):
    database = tmp_path / "test.sqlite3"
    application = create_app({"TESTING": True, "DATABASE": str(database), "SECRET_KEY": "test"})
    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    with app.app_context():
        connection = get_db()
        yield connection
        connection.close()
