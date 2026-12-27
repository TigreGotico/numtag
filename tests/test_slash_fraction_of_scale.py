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
    # a word for 10^3, 10^4 or 10^5 that is also a number alone
    ("1/2 tausend Euro", "de", "1/2 tausend", "500"), ("1/2 mil euros", "es", "1/2 mil", "500"), ("2 1/2 mil euros", "pt-PT", "2 1/2 mil", "2500"),
    ("1/2 duizend euro", "nl", "1/2 duizend", "500"), ("1/2 tusen kronor", "sv", "1/2 tusen", "500"), ("3/4 mille euros", "fr", "3/4 mille", "750"),
    ("3/4 ezer forint", "hu", "3/4 ezer", "750"), ("1/2 bin lira", "tr", "1/2 bin", "500"), ("1/2 tysiąca złotych", "pl", "1/2 tysiąca", "500"),
    ("1/2 ألف", "ar", "1/2 ألف", "500"), ("1/2 هزار", "fa", "1/2 هزار", "500"), ("1/2 हज़ार", "hi", "1/2 हज़ार", "500"),
    ("1/2万円", "ja", "1/2万", "5000"), ("3/4万", "zh", "3/4万", "7500"), ("1/2 만 원", "ko", "1/2 만", "5000"), ("1/2 लाख", "hi", "1/2 लाख", "50000"),
    # two scale words
    ("1/2 thousand million", "en", "1/2 thousand million", "500000000"), ("3/4 mil milhões", "pt-PT", "3/4 mil milhões", "750000000"),
    ("1/2 mil millones", "es", "1/2 mil millones", "500000000"),
    # the text of a date before a thousand is the same text
    ("el 3/4 mil personas", "es", "3/4 mil", "750"),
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
    # the denominator starts a longer number
    ("tarehe 3/4 elfu mbili", "sw", ["0.75", "2000"]), ("3/4 mil doscientos", "es", ["3", "4200"]), ("1/2万五千", "ja", ["1", "25000"]),
    ("1/2 million thousand", "en", ["500000"]), ("1/2, thousand", "en", ["0.5"]),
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
