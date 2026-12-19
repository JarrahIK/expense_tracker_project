from datetime import date, datetime
from decimal import Decimal, InvalidOperation

CATEGORIES = {
    "Food", "Transport", "Housing", "Utilities", "Health",
    "Shopping", "Entertainment", "Education", "Salary", "Other"
}
TRANSACTION_TYPES = {"income", "expense"}
MAX_AMOUNT = Decimal("100000.00")


class ValidationError(ValueError):
    pass


def parse_amount(value):
    if value is None or str(value).strip() == "":
        raise ValidationError("Amount is required.")
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError("Amount must be numeric.")
    if not amount.is_finite():
        raise ValidationError("Amount must be a finite number.")
    if amount <= 0:
        raise ValidationError("Amount must be greater than zero.")
    if amount > MAX_AMOUNT:
        raise ValidationError("Amount cannot exceed 100000.00 JOD.")
    if amount.as_tuple().exponent < -2:
        raise ValidationError("Amount can have at most two decimal places.")
    return amount.quantize(Decimal("0.01"))


def amount_to_cents(value):
    amount = parse_amount(value)
    return int(amount * 100)


def validate_description(value):
    if value is None:
        raise ValidationError("Description is required.")
    description = str(value).strip()
    if not description:
        raise ValidationError("Description is required.")
    if len(description) > 100:
        raise ValidationError("Description must be 100 characters or fewer.")
    return description


def validate_category(value):
    category = str(value).strip() if value is not None else ""
    if category not in CATEGORIES:
        raise ValidationError("Select a valid category.")
    return category


def validate_transaction_type(value):
    transaction_type = str(value).strip().lower() if value is not None else ""
    if transaction_type not in TRANSACTION_TYPES:
        raise ValidationError("Transaction type must be income or expense.")
    return transaction_type


def validate_date(value):
    if value is None or str(value).strip() == "":
        raise ValidationError("Date is required.")
    try:
        parsed = datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError("Date must use YYYY-MM-DD format.")
    if parsed > date.today():
        raise ValidationError("Future transaction dates are not allowed.")
    return parsed.isoformat()


def parse_filter_date(value, label):
    """Parse an optional YYYY-MM-DD filter date (future dates allowed). Returns None if blank."""
    if value is None or str(value).strip() == "":
        return None
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValidationError(f"{label} must use YYYY-MM-DD format.")


def validate_date_range(start_date, end_date):
    start = parse_filter_date(start_date, "Start date")
    end = parse_filter_date(end_date, "End date")
    if start and end and start > end:
        raise ValidationError("Start date must be on or before end date.")
    return start, end


def validate_transaction(data):
    return {
        "description": validate_description(data.get("description")),
        "amount_cents": amount_to_cents(data.get("amount")),
        "transaction_type": validate_transaction_type(data.get("transaction_type")),
        "category": validate_category(data.get("category")),
        "transaction_date": validate_date(data.get("transaction_date")),
    }


def validate_budget_amount(value):
    return amount_to_cents(value)


def validate_month_year(month, year):
    try:
        month_value = int(month)
        year_value = int(year)
    except (TypeError, ValueError):
        raise ValidationError("Month and year must be whole numbers.")
    if not 1 <= month_value <= 12:
        raise ValidationError("Month must be between 1 and 12.")
    if not 2000 <= year_value <= 2100:
        raise ValidationError("Year must be between 2000 and 2100.")
    return month_value, year_value
