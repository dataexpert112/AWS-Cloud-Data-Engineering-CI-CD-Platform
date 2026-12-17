"""Shared row standardization helpers."""

def clean_text(value):
    return str(value).strip() if value is not None else None


def normalize_email(value):
    return clean_text(value).lower() if value not in (None, "") else None


def normalize_status(value):
    return clean_text(value).upper().replace(" ", "_") if value not in (None, "") else None


def deduplicate(records: list[dict], identifier_field: str,
                updated_field: str = "updated_at") -> list[dict]:
    latest = {}
    for record in records:
        identifier = record.get(identifier_field)
        if identifier is not None:
            previous = latest.get(identifier)
            if previous is None or str(record.get(updated_field, "")) >= str(previous.get(updated_field, "")):
                latest[identifier] = record
    return list(latest.values())
