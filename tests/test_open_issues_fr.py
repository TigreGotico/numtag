"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#679: fr: 'demis' after a count is no fraction")
@pytest.mark.parametrize("lang", ["fr", "fr-FR", "fr-BE", "fr-CH"])
def test_trois_demis_is_three_halves(lang):
    # 3/2 = 1.5
    assert [(m.text, m.value) for m in tag_numbers("trois demis", lang)] == [("trois demis", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#687: fr: 'un' and an ordinal before 'de' read no fraction")
def test_un_onzieme_de_la_somme_is_one_eleventh():
    # 1/11
    assert [(m.text, m.value) for m in tag_numbers("un onzième de la somme", "fr-FR")] == [("un onzième", "1/11")]
