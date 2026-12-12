"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#276: en, pt-BR: a spoken digit sequence reads as separate numbers and the informal digit words read no digit")
@pytest.mark.parametrize("text, lang, expected", [
    ("nine six three", "en", ["963"]),
    ("nineteen oh five", "en", ["1905"]),
    ("nought point five", "en", ["0.5"]),
    ("três meia dois", "pt-BR", ["362"]),
])
def test_spoken_digit_sequence_reads_as_one_number(text, lang, expected):
    assert values(text, lang) == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#853: uk: «триста тисячних» reads 300000")
def test_uk_three_hundred_thousandths_is_a_fraction():
    assert values("триста тисячних", "uk") == ["0.3"]
