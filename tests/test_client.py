import os
from unittest.mock import patch

from model_armor_study.client import CHARS_PER_TOKEN, GENERAL_TOKEN_CAP, PI_TOKEN_CAP
from model_armor_study.config import StudyConfig


class TestTruncationDetection:
    def test_short_text_not_truncated_for_non_pi(self) -> None:
        text = "a" * (PI_TOKEN_CAP * CHARS_PER_TOKEN - 10)
        estimated_tokens = len(text) / CHARS_PER_TOKEN
        assert estimated_tokens <= GENERAL_TOKEN_CAP

    def test_long_text_truncates_pi(self) -> None:
        text = "a" * (PI_TOKEN_CAP * CHARS_PER_TOKEN + 100)
        estimated_tokens = len(text) / CHARS_PER_TOKEN
        assert estimated_tokens > PI_TOKEN_CAP

    def test_long_text_under_general_cap(self) -> None:
        text = "a" * (1000 * CHARS_PER_TOKEN)
        estimated_tokens = len(text) / CHARS_PER_TOKEN
        assert estimated_tokens <= GENERAL_TOKEN_CAP
        assert estimated_tokens > PI_TOKEN_CAP

    def test_exceeds_general_cap(self) -> None:
        text = "a" * (GENERAL_TOKEN_CAP * CHARS_PER_TOKEN + 100)
        estimated_tokens = len(text) / CHARS_PER_TOKEN
        assert estimated_tokens > GENERAL_TOKEN_CAP

    def test_config_has_pi_filter(self) -> None:
        with patch.dict(os.environ, {"GCP_PROJECT": "test", "GCP_REGION": "us-central1"}):
            config = StudyConfig()  # type: ignore[call-arg]
        assert config.has_pi_filter("ma-study-pi-only")
        assert not config.has_pi_filter("ma-study-rai-sexual")
