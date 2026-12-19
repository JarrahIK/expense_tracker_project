"""Helpers for the requirement test suite.

A ``Case`` holds one row of a report table.  Its ID follows the format
``Rxx-t-n`` where ``t`` is the table: 1 = equivalence partitioning,
2 = boundary value analysis, 3 = statement coverage, 4 = branch coverage.
"""
from dataclasses import dataclass
from datetime import date
from typing import Any

import pytest
from bs4 import BeautifulSoup

from app.services.validation import ValidationError

FIXED_TODAY = date(2026, 12, 15)

TABLE_KINDS = {
    "1": "Equivalence partitioning",
    "2": "Boundary value analysis",
    "3": "Statement coverage",
    "4": "Branch coverage",
}


@dataclass
class Case:
    id: str
    condition: str
    input: str
    expected: str
    data: Any = ...          # value passed to the code; ``...`` means "use input"
    target: str = ""         # function / decision under test (white-box rows)

    @property
    def value(self):
        return self.input if self.data is ... else self.data

    @property
    def requirement(self):
        return self.id.split("-")[0]

    @property
    def kind(self):
        return TABLE_KINDS[self.id.split("-")[1]]

    def as_dict(self):
        return {
            "id": self.id, "requirement": self.requirement, "kind": self.kind,
            "condition": self.condition, "input": self.input,
            "expected": self.expected, "target": self.target,
        }


def outcome(func, *args):
    """Call ``func`` and describe the result the way the report shows it."""
    try:
        value = func(*args)
    except ValidationError as exc:
        return f"Rejected: {exc}"
    return f"Accepted: {value}"


def flash_messages(response):
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    return [div.get_text(" ", strip=True) for div in soup.select("div.alert")]


def page_text(response, selector):
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    return [node.get_text(" ", strip=True) for node in soup.select(selector)]


def input_value(response, name):
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    return soup.select_one(f'input[name="{name}"]')["value"]


def describe_post(response, client):
    """Describe a POST: status, redirect target, and flash message shown next."""
    if response.status_code == 302:
        location = response.headers["Location"]
        follow = client.get(location)
        messages = flash_messages(follow)
        return f"302 -> {location}; " + ("; ".join(messages) if messages else "no message")
    messages = flash_messages(response)
    return f"{response.status_code} form re-shown; " + ("; ".join(messages) if messages else "no message")


def tx(description="Lunch", amount="12.50", kind="expense", category="Food", day="2026-12-10"):
    return {"description": description, "amount": amount, "transaction_type": kind,
            "category": category, "transaction_date": day}


def budget(category="Food", amount="300.00", month="12", year="2026"):
    return {"category": category, "amount": amount, "month": month, "year": year}


def as_params(cases):
    """Wrap cases as pytest params, marked blackbox (tables 1-2) or whitebox (tables 3-4)."""
    params = []
    for case in cases:
        mark = pytest.mark.blackbox if case.id.split("-")[1] in ("1", "2") else pytest.mark.whitebox
        params.append(pytest.param(case, id=case.id, marks=mark))
    return params
