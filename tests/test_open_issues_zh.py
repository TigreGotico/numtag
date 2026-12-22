"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#483: zh/ja: follow-ups to the abbreviated last place (一百五)")
def test_space_separates_two_numbers_in_zh():
    assert values("一百 五", "zh") == ["100", "5"]
