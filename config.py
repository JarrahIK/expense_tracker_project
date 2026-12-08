from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "instance" / "expense_tracker.sqlite3"
SECRET_KEY = "development-key-change-before-deployment"
