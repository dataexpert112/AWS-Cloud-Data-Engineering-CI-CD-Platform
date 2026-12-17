"""Reusable in-process data quality framework."""

import re
from collections import Counter

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_records(records: list[dict], required_fields: list[str],
                     identifier_field: str) -> dict:
    valid, invalid = [], []
    null_count = duplicate_count = 0
    seen = set()
    for record in records:
        record_errors = []
        for field in required_fields:
            if record.get(field) in (None, ""):
                record_errors.append(f"missing:{field}")
                null_count += 1
        identifier = record.get(identifier_field)
        if identifier in (None, ""):
            record_errors.append(f"missing:{identifier_field}")
        elif identifier in seen:
            record_errors.append(f"duplicate:{identifier_field}")
            duplicate_count += 1
        seen.add(identifier)
        if "email" in record and record["email"] and not EMAIL_RE.match(str(record["email"])):
            record_errors.append("invalid:email")
        (invalid if record_errors else valid).append(
            {**record, "_quality_errors": record_errors} if record_errors else record
        )
    total = len(records)
    valid_count = len(valid)
    quality_score = round(valid_count / total * 100, 2) if total else 100.0
    return {
        "total_records": total,
        "valid_records": valid_count,
        "invalid_records": len(invalid),
        "duplicate_records": duplicate_count,
        "null_records": null_count,
        "quality_score": quality_score,
        "status": "PASS" if quality_score == 100.0 else "FAIL",
        "valid": valid,
        "invalid": invalid,
    }
