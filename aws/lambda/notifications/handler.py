import json
import logging
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def format_alert(event: dict) -> dict:
    return {
        "subject": f"Data pipeline alert: {event.get('pipeline', 'enterprise-data-platform')}",
        "message": json.dumps({
            "pipeline": event.get("pipeline"),
            "status": event.get("status"),
            "error": event.get("error"),
            "executionArn": event.get("executionArn"),
        }, default=str),
    }


def handler(event, context):
    alert = format_alert(event)
    logger.error(json.dumps({"event": "pipeline_alert", **alert}))
    return {"statusCode": 200, "alert": alert}
