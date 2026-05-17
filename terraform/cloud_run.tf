resource "google_service_account" "runner" {
  account_id   = "ma-study-runner"
  display_name = "Model Armor Study Runner"
  description  = "Service account for the Model Armor latency/efficacy study Cloud Run Job"
}

resource "google_project_iam_member" "runner_modelarmor" {
  project = var.project
  role    = "roles/modelarmor.user"
  member  = "serviceAccount:${google_service_account.runner.email}"
}

resource "google_storage_bucket_iam_member" "runner_storage" {
  bucket = google_storage_bucket.results.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.runner.email}"
}

resource "google_artifact_registry_repository" "study" {
  repository_id = "ma-study"
  location      = var.region
  format        = "DOCKER"
  description   = "Container images for the Model Armor study harness"
}

resource "google_cloud_run_v2_job" "harness" {
  name                = "ma-study-harness"
  location            = var.region
  deletion_protection = false

  template {
    template {
      service_account = google_service_account.runner.email

      containers {
        # Placeholder image for initial apply. The orchestration script
        # updates this to the real image before executing.
        image = "us-docker.pkg.dev/cloudrun/container/hello:latest"

        env {
          name  = "GCP_PROJECT"
          value = var.project
        }
        env {
          name  = "GCP_REGION"
          value = var.region
        }
        env {
          name  = "OUTPUT_DESTINATION"
          value = "gcs"
        }
        env {
          name  = "GCS_BUCKET"
          value = google_storage_bucket.results.name
        }

        resources {
          limits = {
            cpu    = "1"
            memory = "512Mi"
          }
        }
      }

      timeout = "3600s"
    }
  }
}
