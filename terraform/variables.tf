variable "project" {
  description = "GCP project ID"
  type        = string
}

variable "region" {
  description = "GCP region for Model Armor (us-central1 or europe-west4)"
  type        = string
  default     = "us-central1"
}
