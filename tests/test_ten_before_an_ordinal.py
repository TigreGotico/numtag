"""Ten and a unit ordinal are two numbers where the ordinals from 11th to 19th are words of their own.

Each value is written by hand. The setting ``ten_joins_unit_ordinal`` of each lexicon quotes the word for 11th."""
import pytest

from numtag import Kind, tag_numbers

C, O = Kind.CARDINAL, Kind.ORDINAL


def read(text, lang):
    return [(m.text, m.value, m.kind) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, ten, ordinal, value", [
    ("ru", "десять первых лет", "десять", "первых", "1"),
    ("be", "дзесяць першых гадоў", "дзесяць", "першых", "1"),
    ("be", "дзесяць другіх", "дзесяць", "другіх", "2"),
    ("uk", "десять перших років", "десять", "перших", "1"),
    ("pl", "dziesięć pierwszych lat", "dziesięć", "pierwszych", "1"),
    ("cs", "deset prvních let", "deset", "prvních", "1"),
    ("sk", "desať prvých rokov", "desať", "prvých", "1"),
    ("sl", "deset prvih let", "deset", "prvih", "1"),
    ("hr", "u deset prvi put", "deset", "prvi", "1"),
    ("sr", "десет првих година", "десет", "првих", "1"),
    ("sr", "deset prvih godina", "deset", "prvih", "1"),
    ("bg", "десет първи години", "десет", "първи", "1"),
    ("mk", "десет први години", "десет", "први", "1"),
    ("lt", "dešimt pirmų dienų", "dešimt", "pirmų", "1"),
    ("lv", "desmit pirmie gadi", "desmit", "pirmie", "1"),
    ("hi", "दस दूसरे लोग", "दस", "दूसरे", "2"),
    ("ne", "दस पहिलो", "दस", "पहिलो", "1"),
    ("mwr", "दस दूजौ", "दस", "दूजौ", "2"),
    ("bn", "দশ প্রথম", "দশ", "প্রথম", "1"),
])
def test_ten_and_a_unit_ordinal_are_two_numbers(lang, text, ten, ordinal, value):
    assert read(text, lang) == [(ten, "10", C), (ordinal, value, O)]


@pytest.mark.parametrize("lang, text, mentions", [
    ("ru", "сто десять первых", [("сто десять", "110", C), ("первых", "1", O)]),
    ("cs", "sto deset prvních", [("sto deset", "110", C), ("prvních", "1", O)]),
    ("pl", "dziesiąty pierwszy", [("dziesiąty", "10", O), ("pierwszy", "1", O)]),
])
def test_a_ten_inside_a_number_and_an_ordinal_ten(lang, text, mentions):
    assert read(text, lang) == mentions


@pytest.mark.parametrize("lang, text, value, kind", [
    ("ru", "двадцать первых", "21", O), ("ru", "сто первых", "101", O), ("ru", "сто двадцать первый", "121", O),
    ("be", "дваццаць першых", "21", O), ("uk", "двадцять перших", "21", O), ("sl", "sto prvi", "101", O),
    ("pl", "dwudziesty pierwszy", "21", O), ("cs", "dvacátý první", "21", O), ("sk", "dvadsiaty prvý", "21", O),
    ("bg", "двадесет и първи", "21", O), ("lv", "divdesmit pirmais", "21", O), ("lt", "dvidešimt pirmas", "21", O),
    ("ru", "одиннадцатый", "11", O), ("pl", "jedenasty", "11", O),
    # a fraction with a count of ten: "друга" and "вторая" name the half
    ("ru", "десять вторых", "5", C), ("uk", "десять других", "5", C),
])
def test_one_number_stays_one_number(lang, text, value, kind):
    assert read(text, lang) == [(text, value, kind)]
