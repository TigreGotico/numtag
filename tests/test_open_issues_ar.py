"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



# #266: the words of the tables of ovos-number-parser AR_LECT_FORMS
@pytest.mark.parametrize("word, lang, value", [("تلاتة", "arz", "3"), ("اتنين", "arz", "2"), ("ربعة", "ary", "4"),
                                               ("احداش", "aeb", "11"), ("ثنعش", "afb", "12")])
def test_colloquial_numbers_read_in_their_variant(word, lang, value):
    assert values(word, lang) == [value]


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
