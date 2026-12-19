from datetime import date

from flask import Blueprint, flash, render_template, request

from app.database import get_db
from app.services.report_service import monthly_summary
from app.services.validation import ValidationError

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/")
def dashboard():
    today = date.today()
    month = request.args.get("month") or today.month
    year = request.args.get("year") or today.year
    try:
        summary = monthly_summary(get_db(), month, year)
    except ValidationError as exc:
        flash(f"{exc} Showing the current month instead.", "danger")
        month, year = today.month, today.year
        summary = monthly_summary(get_db(), month, year)
    return render_template("dashboard.html", summary=summary, month=int(month), year=int(year))
