"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#582: oc: «cent» after a lower scale word splits the number")
def test_cent_after_a_lower_scale_word_stays_in_the_number():
    # 2 x 10^9 + 2 x 10^6 + 100 = 2002000100
    assert values("dos miliards dos milions cent", "oc") == ["2002000100"]
