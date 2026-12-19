"""Shared fixtures and the results recorder used by the requirement test suite.

Every requirement test case calls the ``record`` fixture with its Case and the
actual output it observed.  At the end of the run, pytest writes all recorded
cases, including the pass/fail outcome, to ``reports/test_results.json``.  The
report tables are generated from that file, so actual outputs are never typed
by hand.
"""
import json
from pathlib import Path

import pytest

from app import create_app
from app.database import get_db

RESULTS_FILE = Path(__file__).resolve().parent.parent / "reports" / "test_results.json"
_recorded = {}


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


@pytest.fixture
def record(request):
    """Store a case's details and its actual output for the report."""
    def _record(case, actual):
        request.node.user_properties.append(("case", {**case.as_dict(), "actual": actual}))
    return _record


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    for name, value in item.user_properties:
        if name != "case":
            continue
        entry = _recorded.setdefault(value["id"], dict(value))
        entry["actual"] = value["actual"]
        if report.when == "call":
            entry["result"] = "Pass" if report.passed else "Fail"
        elif report.failed:
            entry["result"] = "Fail"


def pytest_sessionfinish(session, exitstatus):
    if not _recorded:
        return
    RESULTS_FILE.parent.mkdir(exist_ok=True)
    ordered = dict(sorted(_recorded.items()))
    RESULTS_FILE.write_text(json.dumps(ordered, indent=2, ensure_ascii=False), encoding="utf-8")
