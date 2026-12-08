from flask import Blueprint, render_template, request
from app.database import get_db
from app.services.report_service import monthly_summary

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/")
def dashboard():
    month = request.args.get("month")
    year = request.args.get("year")
    from datetime import date
    today = date.today()
    month = month or today.month
    year = year or today.year
    summary = monthly_summary(get_db(), month, year)
    return render_template("dashboard.html", summary=summary, month=int(month), year=int(year))
