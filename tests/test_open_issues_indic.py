"""Strict xfails for open issues that need a source. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#544: no saved source prints bare तीन for 3; CLDR writes तिन")
@pytest.mark.parametrize("text, value", [("तीन", "3"), ("साढे तीन", "3.5")])
def test_ne_three_with_long_vowel(text, value):
    assert [m.value for m in tag_numbers(text, "ne")] == [value]
