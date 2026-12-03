import tomllib
from pathlib import Path

import pytest

from tense_detector import TenseDetector


CONFIG_PATH = (
    Path(__file__).parents[1]
    / "src"
    / "tense_detector"
    / "data"
    / "tense_config.toml"
)

with CONFIG_PATH.open("rb") as config_file:
    CONFIG = tomllib.load(config_file)

EXAMPLE_CASES = [
    (tense["name"], example)
    for tense in CONFIG["tenses"]
    for example in tense["examples"]
]


@pytest.fixture(scope="module")
def detector():
    return TenseDetector()


def test_list_tenses_accepts_a_string(detector):
    sentence, tenses = detector.list_tenses("I have watched the movie.")

    assert sentence == "I have watched the movie."
    assert "present_perfect" in tenses


def test_list_tenses_accepts_a_sequence(detector):
    results = detector.list_tenses(["I am watching the movie."])

    assert results[0][0] == "I am watching the movie."
    assert "present_continuous" in results[0][1]


def test_split_sentences(detector):
    assert detector.split_sentences("I am watching. It was great!") == [
        "I am watching",
        "It was great!",
    ]


@pytest.mark.parametrize(("expected_tense", "example"), EXAMPLE_CASES)
def test_config_example_sentences(detector, expected_tense, example):
    _, detected_tenses = detector.list_tenses(example)

    assert expected_tense in detected_tenses, (
        f"Expected {expected_tense!r} in {detected_tenses!r} "
        f"for example {example!r}"
    )
