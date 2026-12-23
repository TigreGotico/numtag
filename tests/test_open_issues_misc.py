"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#853: uk: «триста тисячних» reads 300000")
def test_uk_three_hundred_thousandths_is_a_fraction():
    assert values("триста тисячних", "uk") == ["0.3"]


def words(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#911: it: «prima di» (before) reads the ordinal 1")
def test_prima_di_is_no_number():
    # Treccani, «prima» 1, 1.b: «Seguito dalla prep. di, acquista funzione di locuz. prepositiva e introduce complementi di tempo»
    assert words("Chiamami prima di cena.", "it") == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#914: es: «tres medios» reads as the cardinal 3")
def test_es_tres_medios_is_three_halves():
    assert words("tres medios", "es") == [("tres medios", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#915: de: «drei Halbe» reads 3 and 0.5")
@pytest.mark.parametrize("lang", ["de", "de-CH", "de-LI"])
def test_drei_halbe_is_three_halves(lang):
    # 3 x 1/2 = 1.5
    assert words("drei Halbe", lang) == [("drei Halbe", "1.5")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#916: ja: the minus word «マイナス» is lost")
def test_ja_mainasu_ichi_is_minus_one():
    # spell("-1", "ja") gives «マイナス一»
    assert words("マイナス一", "ja") == [("マイナス一", "-1")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#295: a fraction with a denominator over 20, or an ordinal "
                                                              "word as denominator, reads two numbers or one")
@pytest.mark.parametrize("text, lang, value", [
    ("un onzè", "ca", "1/11"), ("un undicesimo", "it", "1/11"), ("een elfde", "nl", "1/11"),
    ("un vint-e-unen", "oc", "1/21"), ("um quadragésimo", "pt-PT", "0.025"), ("hogeita baten bat", "eu", "1/21"),
    ("jedna dwudziesta pierwsza", "pl", "1/21"),
])
def test_the_fraction_spelling_reads_back_as_one_fraction(text, lang, value):
    assert words(text, lang) == [(text, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#898: eo: a singular scale noun with no count reads no number")
def test_eo_miliono_is_a_million():
    assert words("miliono", "eo") == [("miliono", "1000000")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#899: mt: a unit with U+02BC does not join the scale word after it")
def test_mt_a_unit_with_an_apostrophe_counts_a_scale_word():
    # 7 x 10^6
    assert words("sebaʼ miljuni", "mt") == [("sebaʼ miljuni", "7000000")]
