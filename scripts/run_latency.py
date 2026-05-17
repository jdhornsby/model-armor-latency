"""Run the latency study."""

import argparse
import logging
import sys
from pathlib import Path

from model_armor_study.client import ModelArmorClient
from model_armor_study.config import StudyConfig
from model_armor_study.latency import run_latency
from model_armor_study.results import GCSWriter, LocalWriter


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    parser = argparse.ArgumentParser(description="Run Model Armor latency study")
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    parser.add_argument("--gcs-bucket", type=str, default=None)
    parser.add_argument("--label", type=str, default="")
    args = parser.parse_args()

    config = StudyConfig()  # type: ignore[call-arg]

    if args.gcs_bucket or config.output_destination == "gcs":
        bucket = args.gcs_bucket or config.gcs_bucket
        if not bucket:
            sys.exit("GCS destination requires --gcs-bucket or GCS_BUCKET env var")
        writer = GCSWriter(bucket_name=bucket)
    else:
        writer = LocalWriter(output_dir=args.output_dir, label=args.label)

    client = ModelArmorClient(config)
    run_latency(config, client, writer)


if __name__ == "__main__":
    main()
