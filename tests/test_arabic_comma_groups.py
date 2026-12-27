"""The Arabic comma between groups of three digits. The sentences come from the OPUS corpora."""
import pytest
from numtag import tag_numbers


def values(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("text, lang, expected", [
    ("13،000 مدرسة", "ar", [("13،000", "13000")]), ("الحضور: 57،233 الحكم", "ar", [("57،233", "57233")]),
    ("٧،١٠٠ دولار", "ar", [("٧،١٠٠", "7100")]), ("1،200،000", "ar", [("1،200،000", "1200000")]),
    ("13،000 مدرسة", "arz", [("13،000", "13000")]),
    # a list has a space after the comma, or no group of three
    ("13، 200", "ar", [("13", "13"), ("200", "200")]), ("5،6،7", "ar", [("5", "5"), ("6", "6"), ("7", "7")]),
    ("2010،2011", "ar", [("2010", "2010"), ("2011", "2011")]),
])
def test_an_arabic_comma_groups_digits(text, lang, expected):
    assert values(text, lang) == expected
