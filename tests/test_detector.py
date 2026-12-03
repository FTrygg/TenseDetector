import pytest

from tense_detector import TenseDetector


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
