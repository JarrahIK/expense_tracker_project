from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.database import get_db
from app.services import budget_service as service
from app.services.validation import ValidationError, CATEGORIES

budgets_bp = Blueprint("budgets", __name__)


@budgets_bp.get("/")
def index():
    db = get_db()
    budgets = service.list_budgets(db)
    items = [(budget, service.budget_usage(db, budget)) for budget in budgets]
    return render_template("budgets.html", budgets=items, categories=sorted(CATEGORIES))


@budgets_bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        try:
            service.create_budget(get_db(), request.form)
            flash("Budget created successfully.", "success")
            return redirect(url_for("budgets.index"))
        except ValidationError as exc:
            flash(str(exc), "danger")
    return render_template("budget_form.html", budget=None, categories=sorted(CATEGORIES))


@budgets_bp.route("/<int:budget_id>/edit", methods=["GET", "POST"])
def edit(budget_id):
    db = get_db()
    budget = service.get_budget(db, budget_id)
    if budget is None:
        flash("Budget not found.", "danger")
        return redirect(url_for("budgets.index"))
    if request.method == "POST":
        try:
            service.update_budget(db, budget_id, request.form)
            flash("Budget updated successfully.", "success")
            return redirect(url_for("budgets.index"))
        except ValidationError as exc:
            flash(str(exc), "danger")
    return render_template("budget_form.html", budget=budget, categories=sorted(CATEGORIES))


@budgets_bp.post("/<int:budget_id>/delete")
def delete(budget_id):
    try:
        service.delete_budget(get_db(), budget_id)
        flash("Budget deleted.", "success")
    except ValidationError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("budgets.index"))
