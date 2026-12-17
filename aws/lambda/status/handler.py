import json
import logging
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def publish_status(cloudwatch_client, metrics_namespace: str, execution: dict) -> None:
    name = execution.get("status", "UNKNOWN")
    cloudwatch_client.put_metric_data(
        Namespace=metrics_namespace,
        MetricData=[{"MetricName": "PipelineStatus", "Value": 1.0,
                     "Dimensions": [{"Name": "Status", "Value": name}],
                     "Unit": "Count"}],
    )


def handler(event, context):
    logger.info(json.dumps({"event": "pipeline_status", "execution": event}))
    return {"statusCode": 200, "executionArn": event.get("executionArn"), "status": event.get("status")}
