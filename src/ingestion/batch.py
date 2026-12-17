"""Batch and incremental extraction orchestration."""

from datetime import datetime, timezone
from uuid import uuid4
from typing import Iterable


def create_batch_id(prefix: str = "batch") -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{prefix}-{timestamp}-{uuid4().hex[:8]}"


def incremental_extract(records: Iterable[dict], watermark: str,
                        timestamp_field: str = "updated_at") -> list[dict]:
    selected = []
    for record in records:
        value = record.get(timestamp_field)
        if value and str(value) > watermark:
            selected.append(record)
    return selected
