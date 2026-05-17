output "results_bucket" {
  description = "GCS bucket for study results"
  value       = google_storage_bucket.results.name
}

output "artifact_registry_repo" {
  description = "Artifact Registry repository URL"
  value       = "${var.region}-docker.pkg.dev/${var.project}/${google_artifact_registry_repository.study.repository_id}"
}

output "service_account_email" {
  description = "Service account used by the Cloud Run Job"
  value       = google_service_account.runner.email
}

output "cloud_run_job_name" {
  description = "Cloud Run Job name"
  value       = google_cloud_run_v2_job.harness.name
}

output "template_ids" {
  description = "All Model Armor template IDs created by this stack"
  value = {
    pi_only                = google_model_armor_template.pi_only.template_id
    rai_sexual             = google_model_armor_template.rai_sexual.template_id
    rai_hate               = google_model_armor_template.rai_hate.template_id
    rai_harassment         = google_model_armor_template.rai_harassment.template_id
    rai_dangerous          = google_model_armor_template.rai_dangerous.template_id
    sdp_basic              = google_model_armor_template.sdp_basic.template_id
    malicious_uri          = google_model_armor_template.malicious_uri.template_id
    combo_pi_sexual        = google_model_armor_template.combo_pi_sexual.template_id
    combo_pi_all_rai       = google_model_armor_template.combo_pi_all_rai.template_id
    combo_pi_rai_uri       = google_model_armor_template.combo_pi_rai_uri.template_id
    combo_pi_sdp_basic     = google_model_armor_template.combo_pi_sdp_basic.template_id
    combo_pi_rai_sdp_basic = google_model_armor_template.combo_pi_rai_sdp_basic.template_id
    combo_all              = google_model_armor_template.combo_all.template_id
  }
}
