"""Italian dates said as bare numbers: synthetic rows, dictated text.

A date reader depends on these mention lists: each number word is its own
mention, a spaced ten and unit is one mention with a surface of two words,
and the word "punto" joins nothing. Expected values are typed by hand.
"""
import pytest

from numtag import tag_numbers

C, O = "cardinal", "ordinal"
ROWS = [
    ("del quindici dieci duemiladiciannove", [("quindici", "15", C), ("dieci", "10", C), ("duemiladiciannove", "2019", C)]),
    ("del cinque tre duemilaventisei", [("cinque", "5", C), ("tre", "3", C), ("duemilaventisei", "2026", C)]),
    ("del venticinque nove duemilatredici", [("venticinque", "25", C), ("nove", "9", C), ("duemilatredici", "2013", C)]),
    ("del primo due duemilaventi", [("primo", "1", O), ("due", "2", C), ("duemilaventi", "2020", C)]),
    ("del trentuno dodici duemilaventidue", [("trentuno", "31", C), ("dodici", "12", C), ("duemilaventidue", "2022", C)]),
    ("in data otto tre duemiladiciannove", [("otto", "8", C), ("tre", "3", C), ("duemiladiciannove", "2019", C)]),
    ("ventotto due duemilaventuno", [("ventotto", "28", C), ("due", "2", C), ("duemilaventuno", "2021", C)]),
    ("del ventuno uno duemilaventiquattro", [("ventuno", "21", C), ("uno", "1", C), ("duemilaventiquattro", "2024", C)]),
    ("del dodici dodici duemiladiciotto", [("dodici", "12", C), ("dodici", "12", C), ("duemiladiciotto", "2018", C)]),
    ("del sei sei duemilaventuno", [("sei", "6", C), ("sei", "6", C), ("duemilaventuno", "2021", C)]),
    ("al diciassette undici duemilaventitre", [("diciassette", "17", C), ("undici", "11", C), ("duemilaventitre", "2023", C)]),
    ("del zero sei zero sette duemilaventisei",
     [("zero", "0", C), ("sei", "6", C), ("zero", "0", C), ("sette", "7", C), ("duemilaventisei", "2026", C)]),
    ("in data zero uno dieci duemilaventicinque",
     [("zero", "0", C), ("uno", "1", C), ("dieci", "10", C), ("duemilaventicinque", "2025", C)]),
    ("del tredici marzo duemiladiciannove", [("tredici", "13", C), ("duemiladiciannove", "2019", C)]),
    ("ventiquattro luglio duemiladiciannove", [("ventiquattro", "24", C), ("duemiladiciannove", "2019", C)]),
    ("di settembre duemiladiciannove", [("duemiladiciannove", "2019", C)]),
    ("del trenta quattro duemilaventi", [("trenta quattro", "34", C), ("duemilaventi", "2020", C)]),
    ("venti tre duemilaventi", [("venti tre", "23", C), ("duemilaventi", "2020", C)]),
    ("del nove dieci duemilaventicinque", [("nove", "9", C), ("dieci", "10", C), ("duemilaventicinque", "2025", C)]),
    ("uno uno duemilaventi", [("uno", "1", C), ("uno", "1", C), ("duemilaventi", "2020", C)]),
    ("ventitré punto zero sei punto duemilaventisei",
     [("ventitré", "23", C), ("zero", "0", C), ("sei", "6", C), ("duemilaventisei", "2026", C)]),
    ("ventiuno", [("ventiuno", "21", C)]),
    ("ventiotto", [("ventiotto", "28", C)]),
    ("ventitre", [("ventitre", "23", C)]),
]


@pytest.mark.parametrize("text, expected", ROWS)
def test_each_number_word_keeps_its_own_mention(text, expected):
    assert [(m.text, m.value, m.kind.value) for m in tag_numbers(text, "it")] == expected
