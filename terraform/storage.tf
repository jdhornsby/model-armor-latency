# GCS bucket for Cloud Run Job results.
# force_destroy = true because this is ephemeral study infrastructure.
# The documented run loop fetches results locally before terraform destroy,
# so objects in the bucket are expendable after that step.

resource "google_storage_bucket" "results" {
  name          = "ma-study-results-${var.project}"
  location      = var.region
  force_destroy = true

  uniform_bucket_level_access = true
}
