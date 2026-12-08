from app.services.validation import validate_month_year


def monthly_summary(db, month, year):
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
        if row["transaction_type"] == "income":
            totals["income_cents"] = row["total"]
        elif row["transaction_type"] == "expense":
            totals["expense_cents"] = row["total"]
    totals["balance_cents"] = totals["income_cents"] - totals["expense_cents"]
    return totals
