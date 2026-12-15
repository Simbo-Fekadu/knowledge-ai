import pytest

from evaluation.ocr_metrics import (
    character_error_rate,
    word_error_rate
)


def test_perfect_recognition():

    assert character_error_rate(
        "Hello",
        "Hello"
    ) == 0


def test_character_substitution():

    assert character_error_rate(
        "500",
        "5OO"
    ) == pytest.approx(2 / 3)


def test_word_substitution():

    assert word_error_rate(
        "Vitamin C",
        "Vitamin D"
    ) == 0.5


def test_missing_reference():

    with pytest.raises(ValueError):

        character_error_rate("", "text")