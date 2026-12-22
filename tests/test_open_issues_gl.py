"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""

import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



def test_two_word_denominator_reads_as_one_fraction():
    """#573: gl: read the two-word denominator «dez milésimas» (0.0183)."""
    # one hundred eighty-three ten-thousandths = 0.0183
    assert values("cento oitenta e tres dez milésimas", "gl") == ["0.0183"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#852: gl: 10^-7 and 10^-8 read «unha millonésima», 10^-6")
@pytest.mark.parametrize("value, places", [("0.0000001", 7), ("0.00000001", 8)])
def test_a_decimal_below_ten_to_the_minus_six_is_not_a_millionth(value, places):
    spellings = [s.text for s in spell(value, "gl", places=places, decimals="fraction")]
    assert "unha millonésima" not in spellings
    for text in spellings:
        assert values(text, "gl") == [value], text


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#854: gl: «tres cen milésimas» reads as two numbers")
def test_a_count_before_cen_milesimas_reads_as_one_fraction():
    assert values("tres cen milésimas", "gl") == ["0.00003"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#868: gl: «tres medios» reads as the cardinal 3")
def test_tres_medios_is_three_halves():
    assert [(m.text, m.value) for m in tag_numbers("tres medios", "gl")] == [("tres medios", "1.5")]
