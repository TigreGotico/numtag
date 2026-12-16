"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#276: en, pt-BR: a spoken digit sequence reads as separate numbers and the informal digit words read no digit")
@pytest.mark.parametrize("text, lang, expected", [
    ("nine six three", "en", ["963"]),
    ("nineteen oh five", "en", ["1905"]),
    ("nought point five", "en", ["0.5"]),
    ("três meia dois", "pt-BR", ["362"]),
])
def test_spoken_digit_sequence_reads_as_one_number(text, lang, expected):
    assert values(text, lang) == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#853: uk: «триста тисячних» reads 300000")
def test_uk_three_hundred_thousandths_is_a_fraction():
    assert values("триста тисячних", "uk") == ["0.3"]


def words(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#911: it: «prima di» (before) reads the ordinal 1")
def test_prima_di_is_no_number():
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#917: da, ar: an ordinal that is also the cardinal reads the cardinal")
@pytest.mark.parametrize("text, lang, value", [
    ("hundrede", "da", "100"), ("tusinde", "da", "1000"), ("مئة", "ar", "100"), ("ألف", "ar", "1000"),
])
def test_the_ordinal_spelling_reads_back_as_an_ordinal(text, lang, value):
    assert [(m.value, m.kind.value) for m in tag_numbers(text, lang)] == [(value, "ordinal")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#295: a fraction with a denominator over 20, or an ordinal "
                                                              "word as denominator, reads two numbers or one")
@pytest.mark.parametrize("text, lang, value", [
    ("un onzè", "ca", "1/11"), ("un undicesimo", "it", "1/11"), ("een elfde", "nl", "1/11"),
    ("satu kedua puluh satu", "id", "1/21"), ("satu kedua puluh satu", "ms", "1/21"), ("yiwen wis xemsa", "kab", "0.2"),
    ("un vint-e-unen", "oc", "1/21"), ("um quadragésimo", "pt-PT", "0.025"), ("hogeita baten bat", "eu", "1/21"),
    ("jedna dwudziesta pierwsza", "pl", "1/21"),
])
def test_the_fraction_spelling_reads_back_as_one_fraction(text, lang, value):
    assert words(text, lang) == [(text, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#898: eo: a singular scale noun with no count reads no number")
def test_eo_miliono_is_a_million():
    assert words("miliono", "eo") == [("miliono", "1000000")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#899: mt: the span of a unit stops before U+02BC")
def test_mt_the_apostrophe_is_part_of_the_unit():
    assert words("erbaʼ", "mt") == [("erbaʼ", "4")]
