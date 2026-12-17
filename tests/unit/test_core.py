import json
from pathlib import Path

from src.ingestion.extractors import extract_csv, extract_json
from src.ingestion.batch import incremental_extract
from src.transformation.standardize import deduplicate, normalize_email
from src.utils.s3_keys import build_s3_key
from src.validation.data_quality import validate_records


def test_csv_extraction():
    records = extract_csv("data/sample/customers.csv")
    assert len(records) == 4
    assert records[0]["customer_id"] == "C001"


def test_json_extraction():
    records = extract_json("data/sample/payments.json")
    assert len(records) == 3


def test_s3_key_partition():
    key = build_s3_key("bronze", "orders", "2026-12-12", "orders.csv", "batch-1")
    assert key == "bronze/orders/year=2026/month=12/day=12/batch=batch-1/orders.csv"


def test_incremental_extract():
    records = [{"order_id": "1", "updated_at": "2026-12-12"}, {"order_id": "2", "updated_at": "2026-12-10"}]
    assert incremental_extract(records, "2026-12-11") == [records[0]]


def test_deduplicate_keeps_latest():
    records = [{"customer_id": "C1", "email": "old", "updated_at": "2026-12-10"},
               {"customer_id": "C1", "email": "new", "updated_at": "2026-12-12"}]
    assert deduplicate(records, "customer_id")[0]["email"] == "new"


def test_email_standardization():
    assert normalize_email("  USER@Example.COM ") == "user@example.com"


def test_quality_validation():
    records = [{"customer_id": "C1", "email": "valid@example.com"},
               {"customer_id": "", "email": "bad"}]
    result = validate_records(records, ["customer_id", "email"], "customer_id")
    assert result["invalid_records"] == 2
    assert result["quality_score"] == 50.0
