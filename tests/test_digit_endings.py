"""A case ending behind a hyphen changes no value: pl "30-stu" (#1090) and et "2 mln-i" (#1075)."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, expected", [
    ("pl", "Ali Baba i 40-stu rozbójników", [("40", "40")]),
    ("pl", "grupa 20-stu osób", [("20", "20")]),
    ("pl", "16-sto letni chłopak", [("16", "16")]),
    ("pl", "20-tu żołnierzy", [("20", "20")]),
    ("pl", "z 5-ciu 200 osób", [("5", "5"), ("200", "200")]),
    ("pl", "wypłatę 10-ciu miliardów dolarów", [("10-ciu miliardów", "10000000000")]),
    ("pl", "I co z tymi 5-ma milionami?", [("5-ma milionami", "5000000")]),
    ("pl", "ponad 30-stu tysięcy ludzi", [("30-stu tysięcy", "30000")]),
    ("et", "2 mln-i eurot", [("2 mln", "2000000")]),
    ("et", "2 mln-it", [("2 mln", "2000000")]),
    ("et", "2 mld-i eurot", [("2 mld", "2000000000")]),
    ("et", "2,52 miljonit elanikku (23 % Mali ca 10,8 mln-st)", [("2,52 miljonit", "2520000"), ("23", "23"),
                                                                 ("10,8 mln", "10800000")]),
    ("et", "10 mld-t eurot", [("10 mld", "10000000000")]),
    ("et", "25-le uue kaardi omanikule", [("25", "25")]),
])
def test_an_ending_is_no_number(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang, text, expected", [
    ("pl", "dla stu osób", [("stu", "100")]),
    ("pl", "40-tysięczny tłum", [("40-tysięczny", "40000")]),
    ("pl", "miasto 100-tysięczne", [("100-tysięczne", "100000")]),
    ("pl", "30 stu", [("30", "30"), ("stu", "100")]),
    ("et", "2 mln eurot", [("2 mln", "2000000")]),
    ("et", "2 mln-aastane", [("2 mln", "2000000")]),
])
def test_other_words_behind_a_number_stay(lang, text, expected):
    assert read(text, lang) == expected
