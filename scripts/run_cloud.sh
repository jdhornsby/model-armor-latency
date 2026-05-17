#!/usr/bin/env bash
# Build, push, execute both studies on Cloud Run, fetch results.
# Requires: gcloud authenticated, terraform already applied, .env with GCP_PROJECT.

set -euo pipefail

if [[ -f .env ]]; then
    # shellcheck disable=SC1091
    source .env
fi

PROJECT="${GCP_PROJECT:?GCP_PROJECT must be set}"
REGION="${GCP_REGION:-us-central1}"
REPO="ma-study"
IMAGE_NAME="ma-study-harness"
JOB_NAME="ma-study-harness"
TAG="latest"

AR_IMAGE="${REGION}-docker.pkg.dev/${PROJECT}/${REPO}/${IMAGE_NAME}:${TAG}"

echo "==> Building Docker image..."
docker build --platform linux/amd64 -t "${AR_IMAGE}" .

echo "==> Configuring Docker for Artifact Registry..."
gcloud auth configure-docker "${REGION}-docker.pkg.dev" --quiet

echo "==> Pushing image to Artifact Registry..."
docker push "${AR_IMAGE}"

echo "==> Updating Cloud Run Job image..."
gcloud run jobs update "${JOB_NAME}" \
    --image="${AR_IMAGE}" \
    --region="${REGION}" \
    --project="${PROJECT}" \
    --quiet

echo "==> Running efficacy study..."
gcloud run jobs execute "${JOB_NAME}" \
    --args="efficacy" \
    --region="${REGION}" \
    --project="${PROJECT}" \
    --wait

echo "==> Running latency study..."
gcloud run jobs execute "${JOB_NAME}" \
    --args="latency" \
    --region="${REGION}" \
    --project="${PROJECT}" \
    --wait

echo "==> Fetching results from GCS..."
uv run python scripts/fetch_results.py

echo "==> Done. Results are in results/"
