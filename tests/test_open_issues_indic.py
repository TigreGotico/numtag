"""The Nepali three in its two spellings. OPUS has तीन 1641 times and तिन 129 times; CLDR writes तिन."""
import pytest

from numtag import tag_numbers


@pytest.mark.parametrize("text, value", [("तीन", "3"), ("साढे तीन", "3.5"), ("तिन", "3")])
def test_ne_three_with_long_vowel(text, value):
    assert [m.value for m in tag_numbers(text, "ne")] == [value]
