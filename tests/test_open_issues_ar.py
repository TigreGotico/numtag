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
