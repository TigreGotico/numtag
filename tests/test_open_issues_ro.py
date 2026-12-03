"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#548: ro fractions: writer -eceime for 13-19, «de» before a part noun, jumătate, six-digit numerators, Cincizecime")
@pytest.mark.parametrize("text, expected", [
    ("nouăzeci și nouă de sutimi", ["0.99"]),
    ("o jumătate", ["0.5"]),
    ("trei jumătăți", ["1.5"]),
])
def test_fraction_reads_as_one_mention(text, expected):
    assert values(text, "ro") == expected
