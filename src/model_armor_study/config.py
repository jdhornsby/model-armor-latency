"""Typed configuration for the Model Armor study."""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# Template logical names -> Terraform template_id values.
# These must match the template_id fields in terraform/templates.tf.
SINGLE_FILTER_TEMPLATES: dict[str, str] = {
    "pi_jailbreak": "ma-study-pi-only",
    "rai_sexual": "ma-study-rai-sexual",
    "rai_hate_speech": "ma-study-rai-hate",
    "rai_harassment": "ma-study-rai-harassment",
    "rai_dangerous": "ma-study-rai-dangerous",
    "sdp_basic": "ma-study-sdp-basic",
    "malicious_uri": "ma-study-malicious-uri",
}

COMBO_TEMPLATES: dict[str, str] = {
    "pi_sexual": "ma-study-combo-pi-sexual",
    "pi_all_rai": "ma-study-combo-pi-all-rai",
    "pi_rai_uri": "ma-study-combo-pi-rai-uri",
    "pi_sdp_basic": "ma-study-combo-pi-sdp-basic",
    "pi_rai_sdp_basic": "ma-study-combo-pi-rai-sdp-basic",
    "all": "ma-study-combo-all",
}

ALL_TEMPLATES: dict[str, str] = {**SINGLE_FILTER_TEMPLATES, **COMBO_TEMPLATES}

# Templates that include the PI/jailbreak filter (subject to 512-token cap)
PI_TEMPLATES: set[str] = {
    "ma-study-pi-only",
    "ma-study-combo-pi-sexual",
    "ma-study-combo-pi-all-rai",
    "ma-study-combo-pi-rai-uri",
    "ma-study-combo-pi-sdp-basic",
    "ma-study-combo-pi-rai-sdp-basic",
    "ma-study-combo-all",
}


class StudyConfig(BaseSettings):
    """Configuration loaded from environment / .env file."""

    model_config = SettingsConfigDict(env_prefix="", env_file=".env", extra="ignore")

    gcp_project: str
    gcp_region: str = "us-central1"
    n_calls: int = 100
    length_buckets: list[int] = [50, 200, 500, 1500]
    output_destination: Literal["local", "gcs"] = "local"
    gcs_bucket: str | None = None

    def template_resource_name(self, template_id: str) -> str:
        return f"projects/{self.gcp_project}/locations/{self.gcp_region}/templates/{template_id}"

    def has_pi_filter(self, template_id: str) -> bool:
        return template_id in PI_TEMPLATES
