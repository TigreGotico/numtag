"""A space before "000" groups digits in every language. The sentences come from the OPUS corpora."""
import pytest
from numtag import tag_numbers


def values(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("text, lang, expected", [
    ("più di 220 000 vite.", "it", [("220 000", "220000")]), ("Han førte 2 000 kreaturer sydpå", "da", [("2 000", "2000")]),
    ("27 000 vierkante kilometer", "nl", [("27 000", "27000")]), ("Bu yıl 60 000 seyirci", "tr", [("60 000", "60000")]),
    ("5 000 000 $", "tr", [("5 000 000", "5000000")]), ("4 380 000 dolar", "tr", [("4 380 000", "4380000")]),
    ("agent 27 000 kr", "da", [("27 000", "27000")]), ("1 000 000", "en", [("1 000 000", "1000000")]),
    ("30\u202f000 km", "nl", [("30\u202f000", "30000")]), ("30\u2009000 km", "nl", [("30\u2009000", "30000")]), ("300 000 000 $", "tr", [("300 000 000", "300000000")]),
    ("136\u00a0200\u00a0000 dollari", "it", [("136\u00a0200\u00a0000", "136200000")]),
    ("20 000 o 30\u00a0000 operai", "it", [("20 000", "20000"), ("30\u00a0000", "30000")]),
    ("costa 10 000,50 euro", "it", [("10 000,50", "10000.5")]), ("about 10 000 people", "en", [("10 000", "10000")]),
    ("10 000 人", "zh", [("10 000", "10000")]), ("نزوح أكثر من 90 000 من المدنيين.", "ar", [("90 000", "90000")]),
])
def test_a_space_before_three_zeros_groups_digits(text, lang, expected):
    assert values(text, lang) == expected


@pytest.mark.parametrize("text, lang, expected", [
    # another last group can be a type, a table or a catalogue number
    ("Yamaha RD 56 350 cc", "nl", [("56", "56"), ("350", "350")]), ("(Philips 510 292)", "it", [("510", "510"), ("292", "292")]),
    ("7 10 + 7 100 + 7 1000", "tr", [("7", "7"), ("10", "10"), ("7", "7"), ("100", "100"), ("7", "7"), ("1000", "1000")]),
    # telephone numbers
    ("call 800 123 000", "en", [("800", "800"), ("123", "123"), ("000", "0")]),
    ("+351 210 000 000", "en", [("351", "351"), ("210", "210"), ("000", "0"), ("000", "0")]),
    ("tel. +48 572 400 000", "en", [("48", "48"), ("572", "572"), ("400", "400"), ("000", "0")]),
    ("136 200 000 dollari", "it", [("136", "136"), ("200", "200"), ("000", "0")]),
    ("007 000", "en", [("007", "7"), ("000", "0")]), ("2015 000", "en", [("2015", "2015"), ("000", "0")]),
    # digits before the first group, a gap of two spaces, a language that groups with a space
    ("2015 300 000 persone", "it", [("2015", "2015"), ("300", "300"), ("000", "0")]),
    ("1  000", "tr", [("1", "1"), ("000", "0")]), ("5 1/2 uur", "nl", [("5 1/2", "5.5")]),
    ("en 2015 300 personnes", "fr", [("2015", "2015"), ("300", "300")]),
])
def test_what_a_space_does_not_join(text, lang, expected):
    assert values(text, lang) == expected
