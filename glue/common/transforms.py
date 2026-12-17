"""PySpark-independent reusable transformation specifications for Glue jobs."""

from src.validation.data_quality import validate_records
from src.transformation.standardize import clean_text, normalize_email, normalize_status, deduplicate


def customer_transform(records: list[dict]) -> dict:
    standardized = []
    for record in records:
        row = dict(record)
        row["first_name"] = clean_text(row.get("first_name"))
        row["last_name"] = clean_text(row.get("last_name"))
        row["email"] = normalize_email(row.get("email"))
        row["country"] = clean_text(row.get("country")).upper() if row.get("country") else None
        standardized.append(row)
    deduped = deduplicate(standardized, "customer_id")
    return validate_records(deduped, ["customer_id", "first_name", "last_name", "email"], "customer_id")


def order_transform(records: list[dict]) -> dict:
    standardized = []
    for record in records:
        row = dict(record)
        row["order_status"] = normalize_status(row.get("order_status"))
        row["payment_status"] = normalize_status(row.get("payment_status"))
        try:
            row["total_amount"] = float(row["total_amount"])
        except (KeyError, TypeError, ValueError):
            row["total_amount"] = None
        if row["total_amount"] is not None and row["total_amount"] < 0:
            row["_negative_amount"] = True
        standardized.append(row)
    deduped = deduplicate(standardized, "order_id")
    result = validate_records(deduped, ["order_id", "customer_id", "total_amount"], "order_id")
    return result
