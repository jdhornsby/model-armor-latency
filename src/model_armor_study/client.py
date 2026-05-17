"""Model Armor API client wrapper."""

import logging
import time
from dataclasses import dataclass, field
from typing import Any

from google.api_core.client_options import ClientOptions
from google.api_core.exceptions import ServiceUnavailable, TooManyRequests
from google.cloud import modelarmor_v1

from model_armor_study.config import StudyConfig

logger = logging.getLogger(__name__)

# PI/jailbreak filter truncates at ~512 tokens; other filters at ~2000.
PI_TOKEN_CAP = 512
GENERAL_TOKEN_CAP = 2000
CHARS_PER_TOKEN = 4

_RETRYABLE = (ServiceUnavailable, TooManyRequests)
_MAX_RETRIES = 3
_BACKOFF_BASE = 1.0


@dataclass(frozen=True)
class SanitizeResult:
    match_state: str
    filter_results: dict[str, Any]
    truncated: bool
    raw_response: Any = field(repr=False)

    @property
    def matched(self) -> bool:
        return self.match_state == "MATCH_FOUND"


class ModelArmorClient:
    def __init__(self, config: StudyConfig) -> None:
        self._config = config
        self._client = modelarmor_v1.ModelArmorClient(
            transport="rest",
            client_options=ClientOptions(
                api_endpoint=f"modelarmor.{config.gcp_region}.rep.googleapis.com"
            ),
        )

    def sanitize_prompt(self, template_id: str, text: str) -> SanitizeResult:
        resource_name = self._config.template_resource_name(template_id)
        truncated = self._detect_truncation(template_id, text)

        request = modelarmor_v1.SanitizeUserPromptRequest(
            name=resource_name,
            user_prompt_data=modelarmor_v1.DataItem(text=text),
        )

        response = self._call_with_retry(request)
        return self._parse_response(response, truncated)

    def _call_with_retry(
        self, request: modelarmor_v1.SanitizeUserPromptRequest
    ) -> modelarmor_v1.SanitizeUserPromptResponse:
        last_exc: Exception | None = None
        for attempt in range(_MAX_RETRIES):
            try:
                return self._client.sanitize_user_prompt(request=request)
            except _RETRYABLE as exc:
                last_exc = exc
                wait = _BACKOFF_BASE * (2**attempt)
                logger.warning(
                    "Retryable error (attempt %d/%d), waiting %.1fs: %s",
                    attempt + 1,
                    _MAX_RETRIES,
                    wait,
                    exc,
                )
                time.sleep(wait)
        raise last_exc  # type: ignore[misc]

    def _detect_truncation(self, template_id: str, text: str) -> bool:
        estimated_tokens = len(text) / CHARS_PER_TOKEN
        if self._config.has_pi_filter(template_id):
            return estimated_tokens > PI_TOKEN_CAP
        return estimated_tokens > GENERAL_TOKEN_CAP

    def _parse_response(
        self, response: modelarmor_v1.SanitizeUserPromptResponse, truncated: bool
    ) -> SanitizeResult:
        # Response structure based on google-cloud-modelarmor v0.6.0.
        # The SDK's protobuf types may change; if this breaks, check the
        # response object's actual attributes against the current SDK version.
        result = response.sanitization_result
        match_state = result.filter_match_state.name if result.filter_match_state else "UNKNOWN"

        filter_results: dict[str, Any] = {}
        if result.filter_results:
            # RAI filters
            rai = result.filter_results.get("rai")
            if rai and rai.rai_filter_result:
                rai_types = rai.rai_filter_result.rai_filter_type_results
                for filter_type, rai_result in rai_types.items():
                    filter_results[f"rai:{filter_type}"] = rai_result.match_state.name

            # PI/jailbreak
            pi = result.filter_results.get("pi_and_jailbreak")
            if pi and pi.pi_and_jailbreak_filter_result:
                filter_results["pi_and_jailbreak"] = (
                    pi.pi_and_jailbreak_filter_result.match_state.name
                )

            # SDP
            sdp = result.filter_results.get("sdp")
            if sdp and sdp.sdp_filter_result:
                inspect = sdp.sdp_filter_result.inspect_result
                if inspect:
                    filter_results["sdp"] = inspect.match_state.name

            # Malicious URI
            uri = result.filter_results.get("malicious_uri")
            if uri and uri.malicious_uri_filter_result:
                filter_results["malicious_uri"] = uri.malicious_uri_filter_result.match_state.name

        return SanitizeResult(
            match_state=match_state,
            filter_results=filter_results,
            truncated=truncated,
            raw_response=response,
        )
