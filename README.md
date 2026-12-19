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
pytest                      # whole suite
pytest tests/requirements   # requirement suite R01-R20 only
pytest -m blackbox          # equivalence partitioning + boundary value cases
pytest -m whitebox          # statement + branch coverage cases
pytest -k "R10"             # one requirement
```
Running the whole suite writes every requirement case, with its actual output and Pass/Fail result, to `reports/test_results.json`.

## 5. Generate coverage report
```powershell
pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=html
```
Open `htmlcov/index.html` to inspect the report.

## 6. Project structure
- `app/services/`: business rules and calculations
- `app/routes/`: Flask request handlers
- `app/templates/`: HTML pages
- `app/database.py`: SQLite setup and connection handling
- `tests/requirements/`: requirement test suite; one test per row of the report tables (IDs `Rxx-t-n`)
- `tests/`: unit, route and setup tests, plus `test_pytest_features.py` (pytest feature showcase)
- `requirements/`: functional requirements (`requirements.md`) and Gherkin scenarios (`gherkin.feature`)
- `reports/`: generated test results (`test_results.json`)

## 7. Scope decisions
This is a single-user local application. It intentionally excludes login, online payments, bank connections, and external integrations. Categories are predefined. Transactions are dated today or earlier. Budgets are unique by category/month/year.
