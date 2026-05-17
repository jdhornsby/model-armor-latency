"""Fetch results from GCS to local."""

import argparse
import logging
from pathlib import Path

from google.cloud import storage

from model_armor_study.config import StudyConfig


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logger = logging.getLogger(__name__)

    parser = argparse.ArgumentParser(description="Fetch results from GCS to local")
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    parser.add_argument("--bucket", type=str, default=None)
    args = parser.parse_args()

    config = StudyConfig()  # type: ignore[call-arg]
    bucket_name = args.bucket or config.gcs_bucket
    if not bucket_name:
        raise SystemExit("No bucket specified. Use --bucket or set GCS_BUCKET env var.")

    args.output_dir.mkdir(parents=True, exist_ok=True)

    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blobs = list(bucket.list_blobs())

    if not blobs:
        logger.warning("No objects found in gs://%s", bucket_name)
        return

    for blob in blobs:
        dest = args.output_dir / blob.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        blob.download_to_filename(str(dest))
        logger.info("Downloaded gs://%s/%s -> %s", bucket_name, blob.name, dest)

    logger.info("Fetched %d files to %s", len(blobs), args.output_dir)


if __name__ == "__main__":
    main()
