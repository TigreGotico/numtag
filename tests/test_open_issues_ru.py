"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#362: ru reader: 'три тысячных' reads 3000; compound denominators split")
def test_feminine_count_with_genitive_ordinal_is_a_fraction():
    # three thousandths = 3/1000
    assert values("три тысячных", "ru") == ["0.003"]
