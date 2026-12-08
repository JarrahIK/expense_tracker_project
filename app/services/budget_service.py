from app.services.validation import (
    validate_category, validate_budget_amount, validate_month_year, ValidationError
)


def create_budget(db, data):
    category = validate_category(data.get("category"))
    amount_cents = validate_budget_amount(data.get("amount"))
    month, year = validate_month_year(data.get("month"), data.get("year"))
    try:
        cursor = db.execute(
            "INSERT INTO budgets (category, amount_cents, month, year) VALUES (?, ?, ?, ?)",
            (category, amount_cents, month, year)
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        if "UNIQUE constraint failed" in str(exc):
            raise ValidationError("A budget already exists for this category and month.")
        raise
    return cursor.lastrowid


def list_budgets(db):
    return db.execute(
        "SELECT * FROM budgets ORDER BY year DESC, month DESC, category"
    ).fetchall()


def get_budget(db, budget_id):
    return db.execute("SELECT * FROM budgets WHERE id = ?", (budget_id,)).fetchone()


def update_budget(db, budget_id, data):
    if get_budget(db, budget_id) is None:
        raise ValidationError("Budget not found.")
    category = validate_category(data.get("category"))
    amount_cents = validate_budget_amount(data.get("amount"))
    month, year = validate_month_year(data.get("month"), data.get("year"))
    try:
        db.execute(
            "UPDATE budgets SET category=?, amount_cents=?, month=?, year=? WHERE id=?",
            (category, amount_cents, month, year, budget_id)
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        if "UNIQUE constraint failed" in str(exc):
            raise ValidationError("A budget already exists for this category and month.")
        raise


def delete_budget(db, budget_id):
    cursor = db.execute("DELETE FROM budgets WHERE id = ?", (budget_id,))
    db.commit()
    if cursor.rowcount == 0:
        raise ValidationError("Budget not found.")


def budget_usage(db, budget):
    spent = db.execute(
        '''SELECT COALESCE(SUM(amount_cents), 0) AS total
           FROM transactions
           WHERE transaction_type='expense' AND category=?
           AND substr(transaction_date, 1, 4)=?
           AND substr(transaction_date, 6, 2)=?''',
        (budget["category"], str(budget["year"]), f'{budget["month"]:02d}')
    ).fetchone()["total"]
    limit = budget["amount_cents"]
    percentage = (spent / limit * 100) if limit else 0
    return {"spent_cents": spent, "limit_cents": limit,
            "percentage": round(percentage, 2), "remaining_cents": limit - spent}
