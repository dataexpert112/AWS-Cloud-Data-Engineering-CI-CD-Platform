import json
import logging
import sys

from src.validation.data_quality import validate_records

logger = logging.getLogger()
logger.setLevel(logging.INFO)

REQUIRED_FIELDS = {
    "customers": ["customer_id", "email"],
    "orders": ["order_id", "customer_id", "total_amount"],
    "products": ["product_id", "unit_price"],
    "payments": ["payment_id", "order_id", "payment_amount"],
    "inventory": ["inventory_id", "product_id", "available_quantity"],
}


def validate_payload(payload: dict) -> dict:
    source = payload["source"]
    identifier = payload["identifier"]
    result = validate_records(payload["records"], REQUIRED_FIELDS[source], identifier)
    logger.info(json.dumps({"event": "data_quality_result", "source": source,
                            "quality_score": result["quality_score"], "status": result["status"]}))
    return result


def handler(event, context):
    try:
        result = validate_payload(event)
        return {"statusCode": 200 if result["status"] == "PASS" else 422, "body": result}
    except (KeyError, TypeError, ValueError) as exc:
        logger.exception("Validation failed")
        return {"statusCode": 400, "error": str(exc)}
