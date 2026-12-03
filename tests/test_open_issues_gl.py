"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#573: gl: read the two-word denominator «dez milésimas» (0.0183)")
def test_two_word_denominator_reads_as_one_fraction():
    # one hundred eighty-three ten-thousandths = 0.0183
    assert values("cento oitenta e tres dez milésimas", "gl") == ["0.0183"]
