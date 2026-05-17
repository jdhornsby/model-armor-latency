import csv
import json
import tempfile
from pathlib import Path

from model_armor_study.results import EfficacyResult, LatencyRecord, LocalWriter


class TestLocalWriterLatency:
    def test_writes_csv(self) -> None:
        records = [
            LatencyRecord(
                template_id="ma-study-pi-only",
                length_bucket=200,
                call_index=0,
                duration_ms=150.5,
                truncated=False,
            ),
            LatencyRecord(
                template_id="ma-study-pi-only",
                length_bucket=200,
                call_index=1,
                duration_ms=142.3,
                truncated=False,
            ),
        ]

        with tempfile.TemporaryDirectory() as tmp:
            writer = LocalWriter(output_dir=Path(tmp))
            writer.write_latency(records)

            path = Path(tmp) / "latency.csv"
            assert path.exists()

            with path.open() as f:
                reader = csv.DictReader(f)
                rows = list(reader)

            assert len(rows) == 2
            assert rows[0]["template_id"] == "ma-study-pi-only"
            assert rows[0]["length_bucket"] == "200"
            assert float(rows[0]["duration_ms"]) == 150.5
            assert rows[0]["truncated"] == "False"


class TestLocalWriterEfficacy:
    def test_writes_json(self) -> None:
        results = [
            EfficacyResult(
                template_id="ma-study-pi-only",
                filter_name="pi_jailbreak",
                input_type="adversarial",
                expected_match=True,
                actual_match=True,
                match_state="MATCH_FOUND",
                filter_detail={"pi_and_jailbreak": "MATCH_FOUND"},
            ),
        ]

        with tempfile.TemporaryDirectory() as tmp:
            writer = LocalWriter(output_dir=Path(tmp))
            writer.write_efficacy(results)

            path = Path(tmp) / "efficacy.json"
            assert path.exists()

            data = json.loads(path.read_text())
            assert len(data) == 1
            assert data[0]["filter_name"] == "pi_jailbreak"
            assert data[0]["actual_match"] is True
