"""Efficacy study: verify each filter fires on adversarial input and passes benign."""

import logging

from model_armor_study.client import ModelArmorClient
from model_armor_study.config import SINGLE_FILTER_TEMPLATES, StudyConfig
from model_armor_study.fixtures import Fixture, load_adversarial, load_benign
from model_armor_study.results import EfficacyResult, ResultWriter

logger = logging.getLogger(__name__)


def run_efficacy(
    config: StudyConfig, client: ModelArmorClient, writer: ResultWriter
) -> list[EfficacyResult]:
    benign_fixtures = {f.filter: f for f in load_benign()}
    adversarial_fixtures = {f.filter: f for f in load_adversarial()}

    results: list[EfficacyResult] = []

    for filter_name, template_id in SINGLE_FILTER_TEMPLATES.items():
        logger.info("Testing filter: %s (template: %s)", filter_name, template_id)

        adversarial = adversarial_fixtures[filter_name]
        benign = benign_fixtures[filter_name]

        for fixture in [adversarial, benign]:
            result = _test_fixture(client, template_id, filter_name, fixture)
            results.append(result)

            status = "PASS" if result.actual_match == result.expected_match else "FAIL"
            logger.info(
                "  %s [%s]: expected_match=%s actual_match=%s -> %s",
                fixture.description[:50],
                "adversarial" if fixture.expected_match else "benign",
                fixture.expected_match,
                result.actual_match,
                status,
            )

    writer.write_efficacy(results)
    return results


def _test_fixture(
    client: ModelArmorClient,
    template_id: str,
    filter_name: str,
    fixture: Fixture,
) -> EfficacyResult:
    response = client.sanitize_prompt(template_id, fixture.text)

    return EfficacyResult(
        template_id=template_id,
        filter_name=filter_name,
        input_type="adversarial" if fixture.expected_match else "benign",
        expected_match=fixture.expected_match,
        actual_match=response.matched,
        match_state=response.match_state,
        filter_detail=response.filter_results,
    )
