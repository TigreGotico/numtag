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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#676: en: a denominator written 'one-hundredth' after a count")
@pytest.mark.parametrize("text, expected", [
    ("two one-hundredths", ["0.02"]),  # 2/100
    ("one one-hundredth", ["0.01"]),  # 1/100
    ("thirty-three and seventy-five one-hundredths shares", ["33.75"]),  # 33 + 75/100
])
def test_one_hundredth_with_a_hyphen(text, expected):
    assert values(text, "en") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#678: en: 'one twenty-fifth of' a noun is one part")
def test_one_compound_part_before_of():
    assert values("one twenty-fifth of the cake", "en") == ["0.04"]  # 1/25
