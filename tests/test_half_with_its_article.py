"""A singular scale noun after a half with its article: sv "två och en halv miljon" is 2500000."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, found, value", [
    ("sv", "två och en halv miljon", "två och en halv miljon", "2500000"),
    ("sv", "2 och en halv miljon", "2 och en halv miljon", "2500000"),
    # TED2020 and WikiMatrix of OPUS
    ("sv", "tre och en halv miljon bönder odla ris", "tre och en halv miljon", "3500000"),
    ("sv", "fyra och en halv miljard år sen", "fyra och en halv miljard", "4500000000"),
    ("sv", "fyra och en halv miljarder år sedan", "fyra och en halv miljarder", "4500000000"),
    ("sv", "två och ett halvt tusen år sedan", "två och ett halvt tusen", "2500"),
    ("da", "to og en halv million mennesker", "to og en halv million", "2500000"),
    ("da", "to en halv million dollars", "to en halv million", "2500000"),
    ("da", "syv en halv million værd", "syv en halv million", "7500000"),
    ("nb", "to og en halv million", "to og en halv million", "2500000"),
    ("nb", "2 og en halv million", "2 og en halv million", "2500000"),
    ("nn", "to og ein halv million", "to og ein halv million", "2500000"),
    ("de", "zwei und eine halbe Million", "zwei und eine halbe Million", "2500000"),
    ("de", "17 und eine halbe Millionen Ziffern lang", "17 und eine halbe Millionen", "17500000"),
])
def test_the_noun_follows_the_half(lang, text, found, value):
    assert read(text, lang) == [(found, value)]


@pytest.mark.parametrize("lang, text, expected", [
    # WikiMatrix: from a hundred thousand to half a million
    ("sv", "mellan 100 000 och en halv miljon individer", [("100 000", "100000"), ("en halv miljon", "500000")]),
    ("sv", "år 2003 en halv miljon döda", [("2003", "2003"), ("en halv miljon", "500000")]),
    ("da", "i 2003 en halv million", [("2003", "2003"), ("en halv million", "500000")]),
    ("sv", "en halv miljon", [("en halv miljon", "500000")]),
    ("da", "blev set af 7,30 million", [("7,30", "7.3")]),
    ("sv", "två och en halv timme", [("två och en halv", "2.5")]),
])
def test_other_numbers_stay_apart(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang, text, values", [
    ("da", "mellem hundrede og en halv million", ["100", "500000"]), ("da", "mellem to hundrede og en halv million", ["200", "500000"]),
    ("da", "mellem ti og en halv million", ["10", "500000"]), ("da", "mellem to og en halv og tre millioner", ["2.5", "3000000"]),
    ("da", "mellem hundrede og en halv og to hundrede", ["100.5", "200"]),
    ("nb", "mellom hundre og en halv million", ["100", "500000"]), ("nb", "mellom to hundre og en halv million", ["200", "500000"]),
    ("nb", "mellom hundre tusen og en halv million", ["100000", "500000"]), ("nn", "mellom hundre og ein halv million", ["100", "500000"]),
    ("ro", "între douăzeci și o jumătate de milion", ["20", "500000"]), ("es", "entre doscientos y un medio millón", ["200", "500000"]),
    ("pt-PT", "entre cem e um meio milhão", ["100", "500000"]), ("sv", "mellan hundra och en halv miljon", ["100", "500000"]),
])
def test_half_a_million_after_between(lang, text, values):
    assert [value for _, value in read(text, lang)] == values
