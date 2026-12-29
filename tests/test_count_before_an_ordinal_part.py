"""A count in words before a plural part word that is also an ordinal form: a fraction, or two numbers. Each expected
value is worked out by hand from the words."""
import pytest

from helpers import read
from numtag import Kind, numbers_to_digits

C, F, O = Kind.CARDINAL, Kind.FRACTION, Kind.ORDINAL


# Горох, «другий»: "тільки мн. Інші з числа однорідних", "others of the same kind"
@pytest.mark.parametrize("text, count, value, second", [
    ("дві другі книги", "дві", "2", "другі"),
    ("стоять два другі", "два", "2", "другі"),
    ("дві другі", "дві", "2", "другі"),
    ("десять других місць", "десять", "10", "других"),
    ("три других дівчат", "три", "3", "других"),
    ("п'ятьом другим людям", "п'ятьом", "5", "другим"),
    ("з трьома другими дівчатами", "трьома", "3", "другими"),
])
def test_a_ukrainian_count_of_others_is_two_numbers(text, count, value, second):
    assert read(text, "uk") == [(count, value, C), (second, "2", O)]


@pytest.mark.parametrize("text, value, kind", [
    ("десять других", "5", C), ("п'ять других", "2.5", F), ("три других", "1.5", F), ("одна друга", "0.5", F),
    ("дві третіх", "2/3", F), ("дві треті", "2/3", F),
])
def test_a_ukrainian_count_of_parts(text, value, kind):
    assert read(text, "uk") == [(text, value, kind)]


def test_a_part_before_a_noun_stays_where_the_word_means_no_other():
    assert read("дві третіх депутатів", "uk") == [("дві третіх", "2/3", F)]
    assert read("одна друга яблука", "uk") == [("одна друга", "0.5", F)]


def test_the_digits_of_a_count_of_others():
    assert numbers_to_digits("десять других місць", "uk") == "10 других місць"


# «трэці» is the ordinal, and the nominative plural of the feminine noun «трэць»: after «дзве, тры, чатыры» only
@pytest.mark.parametrize("text, mentions", [
    ("у дзве тысячы чатырнаццаць трэці раз", [("дзве тысячы чатырнаццаць", "2014", C), ("трэці", "3", O)]),
    ("дваццаць два трэці", [("дваццаць два", "22", C), ("трэці", "3", O)]),
    ("дзесяць трэці раз", [("дзесяць", "10", C), ("трэці", "3", O)]),
])
def test_a_belarusian_count_that_does_not_agree_is_two_numbers(text, mentions):
    assert read(text, "be") == mentions


@pytest.mark.parametrize("text, value, kind", [
    ("дзве трэці", "2/3", F), ("чатыры трэці", "4/3", F), ("дваццаць дзве трэці", "22/3", F), ("пяць трацей", "5/3", F),
    ("дзве трэція", "2/3", F),
])
def test_a_belarusian_count_of_thirds(text, value, kind):
    assert read(text, "be") == [(text, value, kind)]


def test_a_ukrainian_ordinal_of_two_words():
    assert read("на двадцять других Олімпійських іграх", "uk") == [("двадцять других", "22", O)]


def test_a_belarusian_ordinal_of_two_words():
    assert read("дваццаць трэці дзень", "be") == [("дваццаць трэці", "23", O)]
