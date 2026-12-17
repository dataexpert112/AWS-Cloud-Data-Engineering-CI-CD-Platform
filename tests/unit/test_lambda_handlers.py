from aws.lambda.ingestion.handler import build_ingestion_metadata, parse_s3_event
from aws.lambda.notifications.handler import format_alert
from aws.lambda.validation.handler import validate_payload


def test_valid_s3_event():
    event = {"Records": [{"s3": {"bucket": {"name": "lake"}, "object": {"key": "bronze/customers/2026/file.csv"}}}]}
    record = parse_s3_event(event)[0]
    assert record["source"] == "customers"
    assert record["extension"] == "csv"
    metadata = build_ingestion_metadata(record)
    assert metadata["status"] == "validated"


def test_invalid_source_rejected():
    try:
        build_ingestion_metadata({"source": "unknown", "extension": "csv", "bucket": "lake", "key": "x"})
        assert False
    except ValueError:
        assert True


def test_notification_payload():
    alert = format_alert({"pipeline": "test", "status": "FAILED", "error": "Glue failure"})
    assert alert["subject"] == "Data pipeline alert: test"
    assert "Glue failure" in alert["message"]


def test_validation_handler_logic():
    result = validate_payload({"source": "customers", "identifier": "customer_id",
                               "records": [{"customer_id": "C1", "email": "a@example.com"}]})
    assert result["status"] == "PASS"
