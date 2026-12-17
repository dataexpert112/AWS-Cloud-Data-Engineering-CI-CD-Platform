"""Deterministic synthetic business dataset generator."""

import csv
import json
import random
from pathlib import Path


def generate_customers(count: int = 100, seed: int = 42) -> list[dict]:
    random.seed(seed)
    records = []
    for index in range(1, count + 1):
        records.append({
            "customer_id": f"C{index:05d}",
            "first_name": random.choice(["Ana", "Jon", "Maria", "Sam"]),
            "last_name": random.choice(["Lee", "Gomez", "Khan", "Patel"]),
            "email": f"customer{index}@example.com",
            "city": random.choice(["Miami", "Seattle", "London", "Austin"]),
            "state": random.choice(["FL", "WA", "GB", "TX"]),
            "country": random.choice(["US", "US", "GB", "US"]),
            "registration_date": f"2025-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            "updated_at": f"2026-12-{random.randint(10,17):02d}T10:00:00Z",
        })
    return records


def write_csv(records: list[dict], path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
