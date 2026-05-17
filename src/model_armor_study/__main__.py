"""Package entry point. Used by the Cloud Run Job entrypoint."""

import logging
import sys
from pathlib import Path

from model_armor_study.client import ModelArmorClient
from model_armor_study.config import StudyConfig
from model_armor_study.efficacy import run_efficacy
from model_armor_study.latency import run_latency
from model_armor_study.results import GCSWriter, LocalWriter


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if len(sys.argv) < 2 or sys.argv[1] not in ("efficacy", "latency"):
        sys.exit("Usage: python -m model_armor_study <efficacy|latency>")

    command = sys.argv[1]
    config = StudyConfig()  # type: ignore[call-arg]

    if config.output_destination == "gcs":
        if not config.gcs_bucket:
            sys.exit("GCS destination requires GCS_BUCKET env var")
        writer = GCSWriter(bucket_name=config.gcs_bucket)
    else:
        writer = LocalWriter(output_dir=Path("results"))

    client = ModelArmorClient(config)

    if command == "efficacy":
        run_efficacy(config, client, writer)
    else:
        run_latency(config, client, writer)


if __name__ == "__main__":
    main()
