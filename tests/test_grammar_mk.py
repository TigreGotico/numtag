"""Macedonian grammar rules. Each expected value is worked out by hand; sources are in numtag/lexicon/mk.json."""
import pytest

from numtag import numbers_to_digits
from helpers import read, sure

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"


@pytest.mark.parametrize("text, value", [
    # Правопис на македонскиот јазик (2017), § 170
    ("дваесет и еден", "21"), ("сто и еден", "101"), ("сто и дванаесет", "112"), ("триста дваесет и пет", "325"),
    ("петстотини дваесет и осум", "528"), ("илјада и дваесет", "1020"), ("илјада дваесет и пет", "1025"),
    ("седум илјади двесте дваесет и три", "7223"),
    ("триста осумдесет и еден милион четиристотини и една илјада сто педесет и два", "381401152"),
    # The joiner before a last round hundred, and none before the last part
    ("илјада и петстотини", "1500"), ("сто седум", "107"),
    ("две илјади", "2000"), ("сто педесет илјади", "150000"), ("3 милиони", "3000000"), ("2,5 милијарди", "2500000000"),
    ("билион", "1000000000000"), ("минус пет", "-5"), ("1.000.000", "1000000"), ("четири и пол илјади", "4500"),
])
def test_a_cardinal(text, value):
    assert read(text, "mk") == [(text, value, C)]


@pytest.mark.parametrize("text, value", [
    ("два", "2"), ("две", "2"), ("двата", "2"), ("двете", "2"), ("двајца", "2"), ("двајцата", "2"), ("тројца", "3"),
    ("четворица", "4"), ("петмина", "5"), ("дваесет и петмина", "25"), ("сто дваесет и седуммина", "127"),
    ("сто и петнаесеттемина", "115"), ("петте", "5"),
])
def test_the_gender_the_article_and_the_count_of_men(text, value):
    assert read(text, "mk") == [(text, value, C)]


@pytest.mark.parametrize("text, value", [
    # Правопис (2017), § 164 and § 171
    ("дваесет и први", "21"), ("сто и први", "101"), ("сто дваесет и трети", "123"),
    ("илјада двесте четириесет и трети", "1243"), ("двестоти", "200"), ("двестотен", "200"), ("двеилјадити", "2000"),
    ("вториот", "2"), ("третата", "3"), ("осумнаесеттиот", "18"), ("16-тиот", "16"), ("2000-та", "2000"),
])
def test_an_ordinal(text, value):
    assert read(text, "mk") == [(text, value, O)]


@pytest.mark.parametrize("text, value, kind", [
    ("две третини", "2/3", F), ("три четвртини", "0.75", F), ("две петтини", "0.4", F), ("осум и пол", "8.5", F),
    ("една половина", "0.5", F), ("два запирка пет", "2.5", D), ("3,14", "3.14", D),
])
def test_a_part(text, value, kind):
    assert read(text, "mk") == [(text, value, kind)]


def test_a_word_of_two_meanings_has_a_low_confidence():
    # «еден» is also the article, «пол» is also a sex and a pole, «второ» is also the adverb "secondly"
    assert sure("со еден бик", "mk") == [("еден", "1", 0.3)]
    assert sure("Северниот пол", "mk") == [("пол", "0.5", 0.4)]
    assert sure("второ пиво", "mk") == [("второ", "2", 0.4)]
    assert sure("втор пат", "mk") == [("втор", "2", 1.0)]
    # «четврт» is also a district of a town and a quarter: "градска четврт", "четврт кило" (drmj.eu)
    assert sure("старата градска четврт", "mk") == [("четврт", "4", 0.4)]
    assert sure("четврт кило", "mk") == [("четврт", "4", 0.4)]
    assert sure("четврти ден", "mk") == [("четврти", "4", 1.0)]
    assert sure("дваесет и четврт", "mk") == [("дваесет и четврт", "24", 1.0)]


@pytest.mark.parametrize("text", [
    "пред триесетина минути", "има десетина љубовници",          # about 30, about 10
    "милијарди мали клетки", "стотици километри",                # an unknown amount
    "сакаат еден друг",                                          # each other
])
def test_no_number(text):
    assert read(text, "mk") == []


def test_two_numbers_stay_two():
    assert read("два и три", "mk") == [("два", "2", C), ("три", "3", C)]
    assert read("пет часот и дваесет минути", "mk") == [("пет", "5", C), ("дваесет", "20", C)]


def test_digits_replace_the_words():
    assert numbers_to_digits("Том има триесет и две години.", "mk") == "Том има 32 години."


def test_the_neuter_600th_is_also_the_sixth():
    assert read("шестото дете", "mk") == [("шестото", "6", O)]
