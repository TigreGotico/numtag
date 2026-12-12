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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#857: ru writer: a fraction whose words are also an ordinal reads as the ordinal")
@pytest.mark.parametrize("value", ["100/22", "20/3", "20/2", "250/3"])
def test_a_fraction_spelled_like_an_ordinal_reads_back(value):
    for spelling in spell(value, "ru"):
        mention, = tag_numbers(spelling.text, "ru")
        assert Fraction(mention.value) == Fraction(value), spelling.text


def test_ten_thirds_before_a_noun_is_a_fraction():
    # 13 is «тринадцатый», so «десять третьих» is no ordinal
    assert values("десять третьих выборов", "ru") == ["10/3"]
