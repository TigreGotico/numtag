"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#266: ar: the variety codes (arz, apc, ary, aeb, arq, ars, acw) have no lexicon of their own: colloquial units and teens read no number")
@pytest.mark.parametrize("word, value", [("تلاتة", "3"), ("اتنين", "2"), ("ربعة", "4"), ("احداش", "11"), ("ثنعش", "12")])
def test_colloquial_numbers_read_in_their_variant(word, value):
    assert values(word, "arz") == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#413: ar: يوم التلات (Tuesday) is read as the number 3")
@pytest.mark.parametrize("text, expected", [
    ("يوم التلات", []),
    ("الموعد يوم التلات الجاي", []),
    ("يوم التلات مية ريال", ["100"]),
])
def test_weekday_name_is_not_a_number(text, expected):
    assert values(text, "ar") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/263")
@pytest.mark.parametrize("word, value", [("العشرون", "20"), ("الثلاثون", "30"), ("المئة", "100"), ("الألف", "1000")])
def test_a_definite_round_number_is_an_ordinal(word, value):
    assert [(m.value, m.kind.value) for m in tag_numbers(word, "ar")] == [(value, "ordinal")]
