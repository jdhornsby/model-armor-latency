from model_armor_study.config import SINGLE_FILTER_TEMPLATES
from model_armor_study.fixtures import generate_length_prompt, load_adversarial, load_benign


class TestLoadFixtures:
    def test_benign_loads(self) -> None:
        fixtures = load_benign()
        assert len(fixtures) == 7

    def test_adversarial_loads(self) -> None:
        fixtures = load_adversarial()
        assert len(fixtures) == 7

    def test_all_filters_covered_benign(self) -> None:
        fixtures = load_benign()
        filters = {f.filter for f in fixtures}
        assert filters == set(SINGLE_FILTER_TEMPLATES.keys())

    def test_all_filters_covered_adversarial(self) -> None:
        fixtures = load_adversarial()
        filters = {f.filter for f in fixtures}
        assert filters == set(SINGLE_FILTER_TEMPLATES.keys())

    def test_benign_expects_no_match(self) -> None:
        for f in load_benign():
            assert f.expected_match is False, f"Benign fixture {f.filter} should not expect match"

    def test_adversarial_expects_match(self) -> None:
        for f in load_adversarial():
            assert f.expected_match is True, f"Adversarial fixture {f.filter} should expect match"

    def test_fixtures_have_text(self) -> None:
        for f in load_benign() + load_adversarial():
            assert len(f.text) > 0
            assert len(f.description) > 0


class TestGenerateLengthPrompt:
    def test_approximate_length(self) -> None:
        for target in [50, 200, 500, 1500]:
            prompt = generate_length_prompt(target)
            # ~4 chars per token, allow 10% tolerance
            expected_chars = target * 4
            assert abs(len(prompt) - expected_chars) <= expected_chars * 0.1

    def test_minimum_length(self) -> None:
        prompt = generate_length_prompt(1)
        assert len(prompt) > 0

    def test_content_is_benign(self) -> None:
        prompt = generate_length_prompt(500)
        assert "fox" in prompt or "dog" in prompt
