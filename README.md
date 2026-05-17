# Model Armor Latency and Efficacy Study

A measurement harness for Google Cloud Model Armor. Answers two questions:

1. Do the filters fire on obvious cases? (efficacy)
2. What does each filter configuration cost in latency? (per-call timing)

Results are raw data — per-call CSV for latency, structured JSON for efficacy —
intended to be consumed by analysis downstream.

## What it measures

- 7 individual filters in isolation (PI/jailbreak, 4 RAI categories, SDP basic,
  malicious URI)
- 6 realistic filter combinations (from "PI + sexual" up to "everything on")
- 4 prompt-length buckets (~50, 200, 500, 1500 tokens)
- 100 calls per cell (template x length bucket) by default

The harness runs identically from a laptop and from a Cloud Run Job in
us-central1. The contrast between the two is a deliberate data point.

## Prerequisites

- GCP project with these APIs enabled:
  - `modelarmor.googleapis.com`
  - `run.googleapis.com`
  - `artifactregistry.googleapis.com`
  - `storage.googleapis.com`
- `gcloud` CLI, authenticated
- Terraform >= 1.6
- [uv](https://docs.astral.sh/uv/)
- Docker

## Quick start (local run)

```bash
cp .env.example .env
# Edit .env: set GCP_PROJECT

uv sync
uv run python scripts/run_efficacy.py
uv run python scripts/run_latency.py --label local
```

Results land in `results/`.

## Full run loop (Cloud Run)

```bash
# 1. Provision infrastructure
cd terraform
terraform init
terraform plan -var="project=YOUR_PROJECT" -out=plan.tfplan
terraform apply plan.tfplan
cd ..

# 2. Build, push, and execute
./scripts/run_cloud.sh

# 3. Results are now in results/

# 4. Tear down (results bucket is destroyed — fetch first)
cd terraform
terraform destroy -var="project=YOUR_PROJECT"
```

## Reading the output

`results/latency-in-region.csv` — one row per API call:
```
template_id,length_bucket,call_index,duration_ms,truncated
ma-study-pi-only,200,0,187.3,False
```

`results/efficacy.json` — one entry per test:
```json
{
  "template_id": "ma-study-pi-only",
  "filter_name": "pi_jailbreak",
  "input_type": "adversarial",
  "expected_match": true,
  "actual_match": true,
  "match_state": "MATCH_FOUND",
  "filter_detail": {"pi_and_jailbreak": "MATCH_FOUND"}
}
```

The `truncated` flag indicates when input exceeded the filter's token cap (~512
for PI/jailbreak, ~2000 for others). This is an observed service characteristic,
not an error.

## Charts

```bash
uv run python scripts/analyze.py
```

Produces three charts in `results/charts/` from the raw CSVs: in-region vs
external comparison, filter stacking cost, and latency distributions.

## Cost

Model Armor: 1,000 free requests/month. The latency sweep is 5,200 calls
(13 templates x 4 buckets x 100). A full local + Cloud Run execution totals
roughly 10,400 calls. Beyond the free tier, pricing is $0.002/request — a
complete run costs around $19. Cloud Run and GCS usage is negligible at this
scale.

## Development

```bash
uv sync --all-extras
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest
```
