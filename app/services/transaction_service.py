from app.services.validation import (
    validate_transaction, ValidationError, validate_category,
    validate_transaction_type, validate_date_range
)


def create_transaction(db, data):
    clean = validate_transaction(data)
    cursor = db.execute(
        '''INSERT INTO transactions
           (description, amount_cents, transaction_type, category, transaction_date)
           VALUES (?, ?, ?, ?, ?)''',
        (clean["description"], clean["amount_cents"], clean["transaction_type"],
         clean["category"], clean["transaction_date"])
    )
    db.commit()
    return cursor.lastrowid


def get_transaction(db, transaction_id):
    return db.execute(
        "SELECT * FROM transactions WHERE id = ?", (transaction_id,)
    ).fetchone()


def list_transactions(db, transaction_type=None, category=None, start_date=None, end_date=None):
    start_date, end_date = validate_date_range(start_date, end_date)
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    if transaction_type:
        query += " AND transaction_type = ?"
        params.append(validate_transaction_type(transaction_type))
    if category:
        query += " AND category = ?"
        params.append(validate_category(category))
    if start_date:
        query += " AND transaction_date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND transaction_date <= ?"
        params.append(end_date)
    query += " ORDER BY transaction_date DESC, id DESC"
    return db.execute(query, params).fetchall()


def update_transaction(db, transaction_id, data):
    if get_transaction(db, transaction_id) is None:
        raise ValidationError("Transaction not found.")
    clean = validate_transaction(data)
    db.execute(
        '''UPDATE transactions
           SET description=?, amount_cents=?, transaction_type=?, category=?, transaction_date=?
           WHERE id=?''',
        (clean["description"], clean["amount_cents"], clean["transaction_type"],
         clean["category"], clean["transaction_date"], transaction_id)
    )
    db.commit()


def delete_transaction(db, transaction_id):
    cursor = db.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    db.commit()
    if cursor.rowcount == 0:
        raise ValidationError("Transaction not found.")
