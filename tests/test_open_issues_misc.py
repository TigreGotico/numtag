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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1040: a bare m after a count of people or things is a million")
@pytest.mark.parametrize("text, value", [("Unicef has warned 1.4m children could starve to death this year.", "1400000"),
                                         ("Some cruise ships emit as much particulate matter as 1m cars.", "1000000")])
def test_a_bare_m_before_people_or_things_is_a_million(text, value):
    # Tatoeba, two English sentences
    assert values(text, "en") == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1045: a money text that the short scale words miss, or a unit that they take")
@pytest.mark.parametrize("text, lang, expected", [
    ("£3 to 5m", "en", ["3", "5000000"]), ("$3m to 5m", "en", ["3000000", "5000000"]),
    ("2 mil. pr. Kr.", "hr", ["2"]), ("2 mil. î.Hr.", "ro", ["2"]), ("55 Mn", "tr", ["55"]),
    ("R$ 999 Mi 9", "pt-BR", ["999", "9"]),
])
def test_a_short_scale_word_in_a_money_text(text, lang, expected):
    assert values(text, lang) == expected


# #1087: no line of the OPUS text on disk has these forms
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1087: a scale word directly behind digits is lost in rare forms")
@pytest.mark.parametrize("text, lang, value", [("½million", "en", "500000"), ("2½million", "en", "2500000"), ("5mila500", "it", "5500"),
                                               ("5million5hundred", "en", "5000500"), ("5 Mrd", "nl", "5000000000"),
                                               ("2-х тысячный отряд", "ru", "2000"), ("5अरब देशों", "hi", "5")])
def test_a_scale_word_behind_digits(text, lang, value):
    assert values(text, lang) == [value]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1134: a scale word with a count and a half reads a wrong value")
@pytest.mark.parametrize("text, lang, value", [
    ("dva milijona in pol", "sl", "2500000"), ("2 milijona in pol", "sl", "2500000"), ("milijarda in pol", "sl", "1500000000"),
    ("żewġ miljuni u nofs", "mt", "2500000"), ("2 miljuni u nofs", "mt", "2500000"), ("biljun u nofs", "mt", "1500000000"),
    ("du su puse milijono", "lt", "2500000"), ("2 su puse milijono", "lt", "2500000"), ("trys su puse tūkstančio", "lt", "3500"),
    ("dva i po miliona", "sr", "2500000"), ("2 i po miliona", "sr", "2500000"), ("tri i po hiljade", "sr", "3500"),
    ("jedna i po milijarda", "sr", "1500000000"), ("milijardu i pol", "hr", "1500000000"),
    ("iki milyon yarım", "az", "2500000"), ("iki yarım milyon", "az", "2500000"),
    ("2 setengah juta", "id", "2500000"), ("2 setengah juta", "ms", "2500000"), ("2 milioane jumătate", "ro", "2500000"),
    ("साढे तीन हजार", "ne", "3500"), ("साढ़े तीन हजार", "mwr", "3500"), ("sin n yimelyunen d uzgen", "kab", "2500000"),
])
def test_a_count_and_a_half_before_a_scale_word(text, lang, value):
    assert values(text, lang) == [value]
