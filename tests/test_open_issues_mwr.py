"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



def test_doad_reads_one_and_a_half():
    assert values("डोड", "mwr") == ["1.5"]


@pytest.mark.parametrize("variant", ["साढौ च्यार", "साढा च्यार"])
def test_three_halves_offers_the_mixed_variants(variant):
    assert variant in [s.text for s in spell("9/2", "mwr")][1:]
