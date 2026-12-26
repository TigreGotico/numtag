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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#636: a Unicode fraction character reads no fraction")
@pytest.mark.parametrize("text, lang, mention", [
    # 2 + 1/2 and 1 + 1/2
    ("Add 2½ cups of milk.", "en", ("2½", "2.5")), ("Add ½ cup of oil.", "en", ("½", "0.5")),
    ("Il faut 1½ tasse de lait.", "fr", ("1½", "1.5")),
])
def test_a_fraction_character_is_a_fraction(text, lang, mention):
    assert words(text, lang) == [mention]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1040: a thousand that is a number alone takes the denominator as its count")
@pytest.mark.parametrize("text, lang", [("1/2 tausend Euro", "de"), ("1/2 mil euros", "es")])
def test_half_a_thousand_after_a_slash_fraction(text, lang):
    assert values(text, lang) == ["500"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1040: a bare m after a count of people or things is a million")
@pytest.mark.parametrize("text, value", [("Unicef has warned 1.4m children could starve to death this year.", "1400000"),
                                         ("Some cruise ships emit as much particulate matter as 1m cars.", "1000000")])
def test_a_bare_m_before_people_or_things_is_a_million(text, value):
    # Tatoeba, two English sentences
    assert values(text, "en") == [value]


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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1045: a money text that the short scale words miss, or a unit that they take")
@pytest.mark.parametrize("text, lang, expected", [
    ("USD 3m", "en", ["3000000"]), ("€3-5m", "en", ["3", "5000000"]), ("£3 to 5m", "en", ["3", "5000000"]), ("$5 M", "en", ["5000000"]),
    ("a $3bn-plus deal", "en", ["3000000000"]), ("3BN dollars", "en", ["3000000000"]), ("3 bi de reais", "pt-BR", ["3000000000"]),
    ("3 Mio. 500 Tsd. Euro", "de", ["3500000"]), ("2 mil. pr. Kr.", "hr", ["2"]), ("2 mil. î.Hr.", "ro", ["2"]), ("55 Mn", "tr", ["55"]),
    ("R$ 999 Mi 9", "pt-BR", ["999", "9"]), ("£.50", "en", ["0.5"]),
])
def test_a_short_scale_word_in_a_money_text(text, lang, expected):
    assert values(text, lang) == expected
