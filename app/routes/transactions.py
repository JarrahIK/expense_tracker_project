from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.database import get_db
from app.services import transaction_service as service
from app.services.validation import ValidationError, CATEGORIES

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.get("/")
def index():
    db = get_db()
    try:
        rows = service.list_transactions(
            db, request.args.get("type"), request.args.get("category"),
            request.args.get("start_date"), request.args.get("end_date")
        )
    except ValidationError as exc:
        flash(str(exc), "danger")
        rows = service.list_transactions(db)
    return render_template("transactions.html", transactions=rows, categories=sorted(CATEGORIES))


@transactions_bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        try:
            service.create_transaction(get_db(), request.form)
            flash("Transaction added successfully.", "success")
            return redirect(url_for("transactions.index"))
        except ValidationError as exc:
            flash(str(exc), "danger")
    return render_template("transaction_form.html", transaction=None, categories=sorted(CATEGORIES))


@transactions_bp.route("/<int:transaction_id>/edit", methods=["GET", "POST"])
def edit(transaction_id):
    db = get_db()
    transaction = service.get_transaction(db, transaction_id)
    if transaction is None:
        flash("Transaction not found.", "danger")
        return redirect(url_for("transactions.index"))
    if request.method == "POST":
        try:
            service.update_transaction(db, transaction_id, request.form)
            flash("Transaction updated successfully.", "success")
            return redirect(url_for("transactions.index"))
        except ValidationError as exc:
            flash(str(exc), "danger")
    return render_template("transaction_form.html", transaction=transaction, categories=sorted(CATEGORIES))


@transactions_bp.post("/<int:transaction_id>/delete")
def delete(transaction_id):
    try:
        service.delete_transaction(get_db(), transaction_id)
        flash("Transaction deleted.", "success")
    except ValidationError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("transactions.index"))
