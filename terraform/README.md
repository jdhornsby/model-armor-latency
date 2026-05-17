# Terraform

Provisions all infrastructure for the Model Armor study.

## What this creates

- 13 Model Armor templates (7 single-filter, 6 combination)
- GCS bucket for Cloud Run Job results
- Artifact Registry repository for the harness Docker image
- Cloud Run Job definition + service account with minimal IAM
- Service account IAM bindings: `modelarmor.user`, `storage.objectCreator`

All resources are prefixed `ma-study-` to avoid collisions in a shared project.

## Prerequisites

- Terraform >= 1.6
- `gcloud` authenticated with a project that has Model Armor, Cloud Run,
  and Artifact Registry APIs enabled
- A `terraform.tfvars` file (or pass `-var` flags):

```hcl
project = "your-project-id"
```

## Usage

```bash
cd terraform
terraform init
terraform plan -out=plan.tfplan
terraform apply plan.tfplan
```

## Teardown

Fetch results first (the bucket is destroyed with its contents):

```bash
cd ..
uv run python scripts/fetch_results.py
cd terraform
terraform destroy
```

## Required APIs

Enable these on your project before applying:

- `modelarmor.googleapis.com`
- `run.googleapis.com`
- `artifactregistry.googleapis.com`
- `storage.googleapis.com`
