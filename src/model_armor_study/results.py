"""Result types and writer implementations (local filesystem, GCS)."""

import csv
import io
import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Protocol

from google.cloud import storage

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LatencyRecord:
    template_id: str
    length_bucket: int
    call_index: int
    duration_ms: float
    truncated: bool


@dataclass(frozen=True)
class EfficacyResult:
    template_id: str
    filter_name: str
    input_type: str  # "benign" or "adversarial"
    expected_match: bool
    actual_match: bool
    match_state: str
    filter_detail: dict[str, Any]


class ResultWriter(Protocol):
    def write_latency(self, records: list[LatencyRecord]) -> None: ...
    def write_efficacy(self, results: list[EfficacyResult]) -> None: ...


class LocalWriter:
    def __init__(self, output_dir: Path, label: str = "") -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._suffix = f"-{label}" if label else ""

    def write_latency(self, records: list[LatencyRecord]) -> None:
        path = self.output_dir / f"latency{self._suffix}.csv"
        with path.open("w", newline="") as f:
            fields = ["template_id", "length_bucket", "call_index", "duration_ms", "truncated"]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for r in records:
                writer.writerow(asdict(r))
        logger.info("Wrote %d latency records to %s", len(records), path)

    def write_efficacy(self, results: list[EfficacyResult]) -> None:
        path = self.output_dir / f"efficacy{self._suffix}.json"
        serializable = [asdict(r) for r in results]
        path.write_text(json.dumps(serializable, indent=2))
        logger.info("Wrote %d efficacy results to %s", len(results), path)


class GCSWriter:
    def __init__(self, bucket_name: str, prefix: str = "") -> None:
        self.client = storage.Client()
        self.bucket = self.client.bucket(bucket_name)
        self.prefix = prefix.rstrip("/") + "/" if prefix else ""

    def write_latency(self, records: list[LatencyRecord]) -> None:
        buf = io.StringIO()
        writer = csv.DictWriter(
            buf,
            fieldnames=["template_id", "length_bucket", "call_index", "duration_ms", "truncated"],
        )
        writer.writeheader()
        for r in records:
            writer.writerow(asdict(r))

        blob = self.bucket.blob(f"{self.prefix}latency.csv")
        blob.upload_from_string(buf.getvalue(), content_type="text/csv")
        logger.info(
            "Wrote %d latency records to gs://%s/%s", len(records), self.bucket.name, blob.name
        )

    def write_efficacy(self, results: list[EfficacyResult]) -> None:
        serializable = [asdict(r) for r in results]
        content = json.dumps(serializable, indent=2)

        blob = self.bucket.blob(f"{self.prefix}efficacy.json")
        blob.upload_from_string(content, content_type="application/json")
        logger.info(
            "Wrote %d efficacy results to gs://%s/%s",
            len(results),
            self.bucket.name,
            blob.name,
        )
