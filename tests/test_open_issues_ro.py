"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#548: ro fractions: «de» before a part noun, jumătate, six-digit numerators, Cincizecime")
@pytest.mark.parametrize("text, expected", [
    ("nouăzeci și nouă de sutimi", ["0.99"]),
    ("o jumătate", ["0.5"]),
    ("trei jumătăți", ["1.5"]),
])
def test_fraction_reads_as_one_mention(text, expected):
    assert values(text, "ro") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/715")
def test_fraction_noun_after_de_joins_the_count():
    assert values("douăzeci de sferturi", "ro") == ["5"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/716")
def test_al_o_sutalea_is_the_ordinal_100():
    assert [(m.value, m.kind.value) for m in tag_numbers("al o sutălea", "ro")] == [("100", "ordinal")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#263: ro: «al doilea» leaves «al» out of the mention")
def test_al_doilea_is_one_ordinal_mention():
    # spell("2", "ro", form=ORDINAL) gives «al doilea»
    assert [(m.text, m.value, m.kind.value) for m in tag_numbers("al doilea", "ro")] == [("al doilea", "2", "ordinal")]
