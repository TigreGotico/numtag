"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#518: ms: reader does not read 'koma' as a decimal mark")
def test_koma_is_a_decimal_mark():
    assert values("dua koma lima", "ms") == ["2.5"]
