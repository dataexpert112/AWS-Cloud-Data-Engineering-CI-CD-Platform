import json
import logging
import os
from datetime import datetime, timezone
from uuid import uuid4

logger = logging.getLogger()
logger.setLevel(logging.INFO)
SUPPORTED = {"customers": "csv", "orders": "csv", "products": "csv", "payments": "json", "inventory": "csv"}


def parse_s3_event(event: dict) -> list[dict]:
    records = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]
        source = key.split("/", 2)[1] if "/" in key else ""
        extension = key.rsplit(".", 1)[-1].lower() if "." in key else ""
        records.append({"bucket": bucket, "key": key, "source": source, "extension": extension})
    return records


def build_ingestion_metadata(record: dict) -> dict:
    source = record["source"]
    if source not in SUPPORTED:
        raise ValueError(f"Unsupported source: {source}")
    if record["extension"] != SUPPORTED[source]:
        raise ValueError(f"Unsupported extension .{record['extension']} for {source}")
    return {
        "batch_id": f"batch-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid4().hex[:8]}",
        "source": source,
        "bucket": record["bucket"],
        "key": record["key"],
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "status": "validated",
    }


def handler(event, context):
    metadata = []
    for record in parse_s3_event(event):
        try:
            metadata.append(build_ingestion_metadata(record))
        except ValueError as exc:
            logger.warning(json.dumps({"event": "ingestion_rejected", "error": str(exc), "key": record["key"]}))
    logger.info(json.dumps({"event": "ingestion_metadata", "count": len(metadata)}))
    return {"statusCode": 200 if metadata else 400, "metadata": metadata}
