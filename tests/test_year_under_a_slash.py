"""Four digits from 1001 to 2099 behind a slash are a year, not a denominator. The sentences come from the OPUS corpora."""
import pytest
from numtag import tag_numbers


def values(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("text, lang, expected", [
    ("The school year 2011/2012 begins.", "en", [("2011", "2011"), ("2012", "2012")]),
    ("dækning af valget i Egypten 2011/2012.", "da", [("2011", "2011"), ("2012", "2012")]),
    ("Das Budget beträgt für 2014/2015 232 Millionen Pfund.", "de", [("2014", "2014"), ("2015", "2015"), ("232 Millionen", "232000000")]),
    ("in 1637/1638", "nl", [("1637", "1637"), ("1638", "1638")]), ("شتاء 2004/2005", "ar", [("2004", "2004"), ("2005", "2005")]),
    # a month, an issue or a law, and its year
    ("chitarra (6/1996)", "it", [("6", "6"), ("1996", "1996")]), ("Zabytkami, 12/2008", "pl", [("12", "12"), ("2008", "2008")]),
    ("Heft 1/1929", "de", [("1", "1"), ("1929", "1929")]), ("D.Lgs. n. 267/2000", "it", [("267", "267"), ("2000", "2000")]),
    ("Real Decreto 912/2002", "es", [("912", "912"), ("2002", "2002")]), ("1500/2000 participants", "en", [("1500", "1500"), ("2000", "2000")]),
])
def test_a_year_behind_a_slash_is_no_denominator(text, lang, expected):
    assert values(text, lang) == expected


@pytest.mark.parametrize("text, lang, expected", [
    ("choć waży 1/1000 jego masy.", "pl", [("1/1000", "0.001")]), ("925/1000 zilver", "nl", [("925/1000", "0.925")]),
    ("1/3600 of a degree", "en", [("1/3600", "1/3600")]), ("1/500 s", "en", [("1/500", "0.002")]), ("3/4 of 2012", "en", [("3/4", "0.75"), ("2012", "2012")]),
    ("1\u20442000 s", "en", [("1\u20442000", "0.0005")]), ("1\u20441836 u", "en", [("1\u20441836", "1/1836")]), ("2011/12", "en", [("2011", "2011"), ("12", "12")]),
    ("12/05/2024", "en", [("12", "12"), ("05", "5"), ("2024", "2024")]),
])
def test_the_other_texts_keep_their_reading(text, lang, expected):
    assert values(text, lang) == expected
