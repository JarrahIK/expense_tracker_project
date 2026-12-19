"""Fixtures for the requirement suite (R01-R20).

``fixed_today`` is autouse: every requirement test runs as if today were
15 December 2026, so date boundaries (today / tomorrow) give the same
result on every run and the recorded outputs in the report are reproducible.
"""
from datetime import date

import pytest

import app.routes.dashboard as dashboard_module
import app.services.validation as validation_module
from tests.helpers import FIXED_TODAY


class FrozenDate(date):
    @classmethod
    def today(cls):
        return FIXED_TODAY


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr(validation_module, "date", FrozenDate)
    monkeypatch.setattr(dashboard_module, "date", FrozenDate)
    return FIXED_TODAY
