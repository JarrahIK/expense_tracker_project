from app.services.validation import validate_month_year


def monthly_summary(db, month, year):
    """Return income, expense and balance totals (in cents) for one calendar month."""
    month, year = validate_month_year(month, year)
    prefix = f"{year:04d}-{month:02d}"
    rows = db.execute(
        '''SELECT transaction_type, COALESCE(SUM(amount_cents), 0) AS total
           FROM transactions
           WHERE substr(transaction_date, 1, 7)=?
           GROUP BY transaction_type''',
        (prefix,)
    ).fetchall()
    totals = {"income_cents": 0, "expense_cents": 0}
    for row in rows:
        # transaction_type is restricted to 'income'/'expense' by a CHECK constraint.
        totals[f"{row['transaction_type']}_cents"] = row["total"]
    totals["balance_cents"] = totals["income_cents"] - totals["expense_cents"]
    return totals
