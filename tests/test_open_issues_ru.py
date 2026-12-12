"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
from fractions import Fraction

import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



def test_feminine_count_with_genitive_ordinal_is_a_fraction():
    # three thousandths = 3/1000
    assert values("три тысячных", "ru") == ["0.003"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#857: ru writer: «сто двадцать вторых» is 120/2 and 100/22")
def test_a_hundred_over_twenty_two_reads_back():
    for spelling in spell("100/22", "ru"):
        mention, = tag_numbers(spelling.text, "ru")
        assert Fraction(mention.value) == Fraction(100, 22), spelling.text


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#858: ru: «десять третьих выборов» reads as the ordinal 13")
def test_ten_thirds_before_a_noun_is_a_fraction():
    assert values("десять третьих выборов", "ru") == ["10/3"]
