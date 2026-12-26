"""A slash fraction counts the scale word after it: "3/4 million" is 3/4 x 10^6."""
import pytest

from helpers import sure
from numtag import Form, Kind, Role, Scale, tag_numbers


@pytest.mark.parametrize("text, lang, found, value", [
    ("1/2 million", "en", "1/2 million", "500000"), ("3/4 billion people", "en", "3/4 billion", "750000000"),
    ("about 2 1/2 million users", "en", "2 1/2 million", "2500000"), ("a 1/2-million grant", "en", "1/2-million", "500000"),
    ("1/2 bn", "en", "1/2 bn", "500000000"), ("$1/2 bn", "en", "1/2 bn", "500000000"), ("$1/2 BN", "en", "1/2 BN", "500000000"),
    ("1/2 Million Euro", "de", "1/2 Million", "500000"), ("3/4 Mio. Euro", "de", "3/4 Mio.", "750000"),
    ("2 1/2 Millionen", "de", "2 1/2 Millionen", "2500000"), ("1/2 thousand", "en", "1/2 thousand", "500"),
    ("1/2 million d'euros", "fr", "1/2 million", "500000"), ("1/2 milliard d'euros", "fr", "1/2 milliard", "500000000"),
    ("1/2 millón de euros", "es", "1/2 millón", "500000"), ("3/4 milhão de votos", "pt-PT", "3/4 milhão", "750000"),
    ("1/2 milione di euro", "it", "1/2 milione", "500000"), ("1/2 miljoen euro", "nl", "1/2 miljoen", "500000"),
    ("1/2 million kroner", "da", "1/2 million", "500000"), ("1/2 miljon kronor", "sv", "1/2 miljon", "500000"),
    ("1/2 miljoonaa euroa", "fi", "1/2 miljoonaa", "500000"), ("1/2 miliona ludzi", "pl", "1/2 miliona", "500000"),
    ("1/2 миллиона рублей", "ru", "1/2 миллиона", "500000"), ("1/2 млн рублей", "ru", "1/2 млн", "500000"),
    ("1/2 milyon lira", "tr", "1/2 milyon", "500000"), ("1/2 Tsd. Euro", "de", "1/2 Tsd.", "500"), ("3/4 tis. Kč", "cs", "3/4 tis.", "750"),
    ("1/2 tys. zł", "pl", "1/2 tys.", "500"), ("1/2 тыс. рублей", "ru", "1/2 тыс.", "500"),
])
def test_a_slash_fraction_counts_the_scale_word(text, lang, found, value):
    assert [m for m in sure(text, lang) if m[0] != "a"] == [(found, value, 1.0)]


@pytest.mark.parametrize("text, lang, values", [
    ("24/7 million", "en", ["24", "7000000"]), ("03/04 million", "en", ["3", "4000000"]), ("1/2/3 million", "en", ["1", "2", "3000000"]),
    ("1/2 the million", "en", ["0.5"]), ("1/2, million", "en", ["0.5"]), ("1/2 cup", "en", ["0.5"]), ("$1/2 m", "en", ["0.5"]),
    ("1/2 m", "en", ["0.5"]), ("1 million 1/2 million", "en", ["1000000", "500000"]),
    # a price for a length
    ("The cable costs £15/2m", "en", ["15", "2"]), ("€12/5m cable", "en", ["12", "5"]), ("£1/2m cable", "en", ["0.5"]), ("$3/4m", "en", ["0.75"]),
    ("$15/2bn", "en", ["15", "2"]), ("24/7 bn", "en", ["24", "7"]), ("03/04 bn", "en", ["3", "4"]), ("1/2/3 bn", "en", ["1", "2", "3"]),
    # a date and a thousand people
    ("el 3/4 mil personas", "es", ["3", "4000"]),
])
def test_the_other_slashes_keep_their_reading(text, lang, values):
    assert [v for _, v, _ in sure(text, lang)] == values


def test_a_year_is_no_whole_part_of_a_scaled_fraction():
    assert sure("In 2023 1/2 million people came.", "en") == [("2023", "2023", 1.0), ("1/2 million", "500000", 1.0)]


def test_the_mention_of_a_scaled_fraction():
    [m] = tag_numbers("2 1/2 billion", "en", scale=Scale.LONG)
    assert (m.value, m.kind, m.form, m.number_scale) == ("2500000000000", Kind.CARDINAL, Form.MIXED, Scale.LONG)
    assert [(p.role, p.text, p.value) for p in m.parts] == [
        (Role.COUNT, "2", "2"), (Role.COUNT, "1", "1"), (Role.DENOMINATOR, "2", "2"), (Role.SCALE, "billion", "1000000000000")]


def test_a_third_of_a_million_is_a_fraction():
    # 10^6 / 3
    [m] = tag_numbers("1/3 million", "en")
    assert (m.value, m.kind) == ("1000000/3", Kind.FRACTION)
