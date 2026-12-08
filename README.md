# Pocket Ledger – Personal Expense & Budget Tracker

A small Flask + SQLite application for recording income and expenses, managing category budgets, and viewing monthly summaries.

## 1. Requirements
- Python 3.10 or newer
- pip
- A web browser

## 2. Setup (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, use:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3. Run the application
```powershell
python run.py
```
Open http://127.0.0.1:5000 in your browser. The SQLite database is created automatically in `instance/`.

## 4. Run automated tests
```powershell
pytest
```

## 5. Generate coverage report
```powershell
pytest --cov=app.services --cov-branch --cov-report=term-missing --cov-report=html
```
Open `htmlcov/index.html` to inspect the report.

Important: report the actual coverage percentages produced by your test run. Do not copy a target percentage into the report as if it were achieved.

## 6. Project structure
- `app/services/`: business rules and calculations
- `app/routes/`: Flask request handlers
- `app/templates/`: HTML pages
- `app/database.py`: SQLite setup and connection handling
- `tests/`: automated Pytest tests
- `requirements/`: functional requirements and Gherkin scenarios

## 7. Scope decisions
This is a single-user local application. It intentionally excludes login, online payments, bank connections, and external integrations. Categories are predefined. Transactions are dated today or earlier. Budgets are unique by category/month/year.

## 8. Academic note
The test suite is a starting automated test suite, not a substitute for the assignment's complete black-box test-case tables. Expand the equivalence partitioning and boundary value analysis tables for every requirement and record actual execution results.
