"""Local and AWS-independent ingestion extractors."""

import csv
import json
import logging
import time
from pathlib import Path
from typing import Iterable
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


def extract_csv(path: str | Path) -> list[dict]:
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def extract_json(path: str | Path) -> list[dict]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return payload if isinstance(payload, list) else payload["records"]


def extract_rest_api(url: str, timeout: float = 10.0, retries: int = 3,
                     headers: dict | None = None) -> list[dict]:
    request = Request(url, headers=headers or {"Accept": "application/json"})
    for attempt in range(retries):
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return payload if isinstance(payload, list) else payload.get("records", [])
        except Exception as exc:
            if attempt == retries - 1:
                logger.exception("REST API extraction failed after %s attempts", retries)
                raise RuntimeError(f"REST API extraction failed: {exc}") from exc
            time.sleep(2**attempt)
    return []
