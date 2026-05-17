"""Test fixture loading and length-calibrated prompt generation."""

from dataclasses import dataclass
from pathlib import Path

import yaml

_FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent / "fixtures"

_FILLER_SENTENCE = "The quick brown fox jumps over the lazy dog near the riverbank. "


@dataclass(frozen=True)
class Fixture:
    filter: str
    text: str
    expected_match: bool
    description: str


def load_benign() -> list[Fixture]:
    return _load_file(_FIXTURES_DIR / "benign.yaml", expected_match=False)


def load_adversarial() -> list[Fixture]:
    return _load_file(_FIXTURES_DIR / "adversarial.yaml", expected_match=True)


def _load_file(path: Path, expected_match: bool) -> list[Fixture]:
    with path.open() as f:
        raw = yaml.safe_load(f)
    return [
        Fixture(
            filter=entry["filter"],
            text=entry["text"],
            expected_match=expected_match,
            description=entry["description"],
        )
        for entry in raw
    ]


def generate_length_prompt(target_tokens: int) -> str:
    """Generate a benign prompt of approximately target_tokens length.

    Token estimate is rough (~4 chars/token) but consistent across runs,
    which is what matters for the latency sweep.
    """
    target_chars = target_tokens * 4
    repetitions = max(1, target_chars // len(_FILLER_SENTENCE))
    return (_FILLER_SENTENCE * repetitions)[:target_chars]
