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


def test_eo_miliono_is_a_million():
    assert words("miliono", "eo") == [("miliono", "1000000")]


def test_mt_a_unit_with_an_apostrophe_counts_a_scale_word():
    # 7 x 10^6
    assert words("sebaʼ miljuni", "mt") == [("sebaʼ miljuni", "7000000")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#808: hu: a count of 1000 or more before «negyed» (quarter) "
                                                              "reads no fraction")
@pytest.mark.parametrize("text, value", [
    ("ezeregy negyed", "250.25"),  # 1001 / 4
    ("ezerhárom negyed", "250.75"),  # 1003 / 4
])
def test_hu_a_count_of_a_thousand_or_more_counts_quarters(text, value):
    assert words(text, "hu") == [(text, value)]


@pytest.mark.parametrize("text, value", [
    ("huszonegy negyed", "5.25"),  # 21 / 4
    ("ezeregy harmad", "1001/3"),
    ("ezeregy tized", "100.1"),
])
def test_hu_a_count_before_a_part_word_is_a_fraction(text, value):
    assert words(text, "hu") == [(text, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1030: a short scale word reads as the number before it")
@pytest.mark.parametrize("text, lang, value", [
    # 3 x 10^9, 3 x 10^6 and 5 x 10^6
    ("Sales rose to $3bn.", "en", "3000000000"), ("Es kostet 3 Mio. Euro.", "de", "3000000"),
    ("Costa 5 mln di euro.", "it", "5000000"),
])
def test_a_short_scale_word_multiplies_the_number_before_it(text, lang, value):
    assert values(text, lang) == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1041: a full scale word of CLDR reads as the number before it")
@pytest.mark.parametrize("text, lang, value", [
    # CLDR 49, long compact decimals: 10^12 "0兆", 10^3 "0 milers", 10^9 "0 milers de milions", 10^3 "0 millares",
    # 10^12 "0 هزارمیلیارد" and 10^12 "0 duilionoj"
    ("予算は1.5兆円です。", "ja", "1500000000000"), ("2 milers", "ca", "2000"), ("2 milers de milions", "ca", "2000000000"),
    ("2 millares", "ast", "2000"), ("2 هزارمیلیارد", "fa", "2000000000000"), ("2 duilionoj", "eo", "2000000000000"),
])
def test_a_full_scale_word_multiplies_the_number_before_it(text, lang, value):
    assert values(text, lang) == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#636: a Unicode fraction character reads no fraction")
@pytest.mark.parametrize("text, lang, mention", [
    # 2 + 1/2 and 1 + 1/2
    ("Add 2½ cups of milk.", "en", ("2½", "2.5")), ("Add ½ cup of oil.", "en", ("½", "0.5")),
    ("Il faut 1½ tasse de lait.", "fr", ("1½", "1.5")),
])
def test_a_fraction_character_is_a_fraction(text, lang, mention):
    assert words(text, lang) == [mention]


# https://github.com/TigreGotico/numtag/issues/1048: a year right before "millions of people" is no count of the millions
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1048")
@pytest.mark.parametrize("lang, text", [
    ("en", "in 2020 millions of people"), ("it", "nel 2020 milioni di persone"), ("es", "en 2020 millones de personas"),
    ("pt-PT", "em 2020 milhões de pessoas"), ("fr-FR", "En 2020 millions de personnes"),
    ("de", "im Jahr 2020 Millionen Menschen"), ("ro", "în 2020 milioane de oameni"), ("sr-Latn", "u 2020 milioni ljudi"),
])
def test_a_year_counts_no_plural_scale_noun(lang, text):
    assert [m.value for m in tag_numbers(text, lang)] == ["2020"]


# https://github.com/TigreGotico/numtag/issues/1048: the half after or before an Albanian scale noun
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1048")
@pytest.mark.parametrize("text, value", [("dy milion e gjysmë", "2500000"), ("gjysmë milion", "500000")])
def test_the_half_of_an_albanian_scale_noun(text, value):
    assert [m.value for m in tag_numbers(text, "sq")] == [value]
