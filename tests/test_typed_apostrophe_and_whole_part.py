"""be and uk: the marks that people type for the apostrophe, and "and" after the whole part. Each expected value is
worked out by hand from the words."""
import pytest

from helpers import read
from numtag import Kind

C, F, O = Kind.CARDINAL, Kind.FRACTION, Kind.ORDINAL


# LanguageTool, UkrainianWordTokenizer: U+0060 and U+00B4 between a consonant and «є ї ю я» are the apostrophe
@pytest.mark.parametrize("lang, text", [
    ("be", "сем`я"), ("be", "сем´я"), ("be", "сям`я"), ("uk", "сім`я"), ("uk", "сім´я"),
    ("uk", "Я слухаю свою сім`ю."),  # Tatoeba 6634548
])
def test_a_family_with_a_typed_apostrophe_is_no_seven(lang, text):
    assert read(text, lang) == []


@pytest.mark.parametrize("lang, text, value", [
    ("uk", "п`ять", "5"), ("uk", "п´ять", "5"), ("uk", "дев`ятнадцять", "19"),
])
def test_a_number_word_with_a_typed_apostrophe(lang, text, value):
    assert read(text, lang) == [(text, value, C)]


def test_a_quoted_number_word_keeps_its_own_letters():
    assert read("`два` і `три`", "uk") == [("два", "2", C), ("три", "3", C)]
    assert read("`два`", "be") == [("два", "2", C)]


# uk: УДХТУ 2013, p. 22, "дві цілих і одна третя"; be: be.wikipedia «Лічэбнік», "сем цэлых і пяць дзясятых працэнта"
@pytest.mark.parametrize("lang, text, value", [
    ("be", "дзве цэлыя і пяць дзясятых", "2.5"), ("be", "дзве цэлыя пяць дзясятых", "2.5"),
    ("be", "сем цэлых і пяць дзясятых", "7.5"),
    ("uk", "дві цілих і п’ять десятих", "2.5"), ("uk", "дві цілих п’ять десятих", "2.5"),
    ("uk", "нуль цілих і п'ять десятих", "0.5"), ("uk", "дві цілих і одна третя", "7/3"),
    ("uk", "дві цілих одна третя", "7/3"), ("be", "дзве цэлыя і дзве трэція", "8/3"),
])
def test_the_joiner_after_the_whole_part(lang, text, value):
    assert [(m, v) for m, v, _ in read(text, lang)] == [(text, value)]


@pytest.mark.parametrize("lang, text, mentions", [
    ("be", "два і тры", [("два", "2", C), ("тры", "3", C)]),
    ("be", "дваццаць і пяць", [("дваццаць", "20", C), ("пяць", "5", C)]),
    ("be", "два мільёны і пяць", [("два мільёны", "2000000", C), ("пяць", "5", C)]),
    ("be", "дзве цэлыя і пяць разбітых", [("дзве", "2", C), ("пяць", "5", C)]),
    ("uk", "п'ять цілих і шість розбитих", [("п'ять", "5", C), ("шість", "6", C)]),
    ("uk", "дві цілих і третя книга", [("дві", "2", C), ("третя", "3", O)]),
    ("be", "дзве цэлыя і трэцяя кніга", [("дзве", "2", C), ("трэцяя", "3", O)]),
    ("uk", "три і одна третя", [("три", "3", C), ("одна третя", "1/3", F)]),
    ("uk", "два і три", [("два", "2", C), ("три", "3", C)]),
    ("uk", "сто і один", [("сто", "100", C), ("один", "1", C)]),
    ("uk", "два мільйони і п'ять", [("два мільйони", "2000000", C), ("п'ять", "5", C)]),
    ("uk", "перший і другий", [("перший", "1", O), ("другий", "2", O)]),
])
def test_the_joiner_joins_nothing_else(lang, text, mentions):
    assert read(text, lang) == mentions
