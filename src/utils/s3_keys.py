"""Reusable S3 key and partition helpers."""

from datetime import date, datetime


def partition_date(value: date | datetime | str) -> tuple[str, str, str]:
    if isinstance(value, str):
        value = date.fromisoformat(value[:10])
    elif isinstance(value, datetime):
        value = value.date()
    return f"{value.year:04d}", f"{value.month:02d}", f"{value.day:02d}"


def build_s3_key(layer: str, source: str, ingested_at: date | datetime | str,
                 filename: str, batch_id: str = "") -> str:
    year, month, day = partition_date(ingested_at)
    parts = [layer.rstrip("/"), source.strip("/"), f"year={year}",
             f"month={month}", f"day={day}"]
    if batch_id:
        parts.append(f"batch={batch_id}")
    parts.append(filename.lstrip("/"))
    return "/".join(parts)
