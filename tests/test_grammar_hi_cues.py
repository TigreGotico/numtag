"""hi: पहले after a pronoun with से, and पहले से."""
import pytest

from numtag import tag_numbers


@pytest.mark.parametrize("text", ["इससे पहले", "उससे पहले", "जिससे पहले"])
def test_before_this_is_no_ordinal(text):
    assert tag_numbers(text, "hi") == []


def test_already_is_weak():
    assert [m.confidence for m in tag_numbers("पहले से", "hi")] == [0.4]
