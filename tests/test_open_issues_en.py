"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#393: en: offer bare 'hundredth' as a variant ordinal of 100, 1000, 10^6")
@pytest.mark.parametrize("number, texts", [
    ("100", ["one hundredth", "hundredth"]),
    ("1000", ["one thousandth", "thousandth"]),
    ("1000000", ["one millionth", "millionth"]),
])
def test_bare_ordinal_is_a_variant(number, texts):
    assert [s.text for s in spell(number, "en", form=SpokenForm.ORDINAL)] == texts
