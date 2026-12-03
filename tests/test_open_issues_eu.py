"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#418: eu: spell ordinal 1 offers lehenengo as a variant")
def test_ordinal_one_has_the_variant_lehenengo():
    texts = [s.text for s in spell("1", "eu", form=SpokenForm.ORDINAL)]
    assert texts[0] == "lehen"
    assert "lehenengo" in texts[1:]
