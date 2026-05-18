import os
from pathlib import Path
from unittest.mock import patch

import pytest
from pydantic import ValidationError

from model_armor_study.config import (
    ALL_TEMPLATES,
    COMBO_TEMPLATES,
    SINGLE_FILTER_TEMPLATES,
    StudyConfig,
)


@pytest.fixture
def env_vars() -> dict[str, str]:
    return {
        "GCP_PROJECT": "test-project-123",
        "GCP_REGION": "us-central1",
    }


class TestStudyConfig:
    def test_loads_from_env(self, env_vars: dict[str, str]) -> None:
        with patch.dict(os.environ, env_vars, clear=False):
            config = StudyConfig()  # type: ignore[call-arg]
        assert config.gcp_project == "test-project-123"
        assert config.gcp_region == "us-central1"

    def test_defaults(self, env_vars: dict[str, str]) -> None:
        with patch.dict(os.environ, env_vars, clear=False):
            config = StudyConfig()  # type: ignore[call-arg]
        assert config.n_calls == 100
        assert config.length_buckets == [50, 200, 500, 1500]
        assert config.output_destination == "local"

    def test_requires_project(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.delenv("GCP_PROJECT", raising=False)
        monkeypatch.chdir(tmp_path)
        with pytest.raises(ValidationError):
            StudyConfig()  # type: ignore[call-arg]

    def test_template_resource_name(self, env_vars: dict[str, str]) -> None:
        with patch.dict(os.environ, env_vars, clear=False):
            config = StudyConfig()  # type: ignore[call-arg]
        name = config.template_resource_name("ma-study-pi-only")
        assert name == "projects/test-project-123/locations/us-central1/templates/ma-study-pi-only"


class TestTemplateConstants:
    def test_single_filter_count(self) -> None:
        assert len(SINGLE_FILTER_TEMPLATES) == 7

    def test_combo_count(self) -> None:
        assert len(COMBO_TEMPLATES) == 6

    def test_all_templates_is_union(self) -> None:
        assert len(ALL_TEMPLATES) == 13
        assert set(ALL_TEMPLATES) == set(SINGLE_FILTER_TEMPLATES) | set(COMBO_TEMPLATES)
