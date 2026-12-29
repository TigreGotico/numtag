"""Belarusian grammar rules. Each expected value is worked out by hand; sources are in numtag/lexicon/be.json."""
import pytest

from numtag import numbers_to_digits
from helpers import read, sure

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"

# The case forms are those of the Belarusian Grammar Database (Граматычная база беларускай мовы), data/M.xml.
CASES = [
    # The forms of one number: nominative, genitive, dative, instrumental, locative
    ("адзін аднаго аднаму адным", "1"), ("адна адной адною адну адно", "1"), ("два двух двум двума", "2"),
    ("дзве дзвюх дзвюм дзвюма", "2"), ("тры трох тром трыма", "3"), ("чатыры чатырох чатыром чатырма", "4"),
    ("пяць пяці пяццю", "5"), ("восем васьмі", "8"), ("адзінаццаць адзінаццаці адзінаццаццю", "11"),
    ("сорак сарака", "40"), ("пяцьдзясят пяцідзесяці", "50"), ("дзевяноста", "90"), ("сто ста", "100"),
    ("дзвесце двухсот двумстам двумастамі", "200"), ("пяцьсот пяцісот пяцістам пяццюстамі", "500"),
]


@pytest.mark.parametrize("forms, value", CASES)
def test_each_case_form_reads_as_its_number(forms, value):
    for form in forms.split():
        assert read(form, "be") == [(form, value, C)]


@pytest.mark.parametrize("text, value", [
    ("дваццаць пяць", "25"),                                                        # 20 + 5
    ("дваццаці пяці", "25"),                                                        # both parts in the genitive
    ("тысяча дзевяцьсот пяцьдзесят", "1950"),                                       # 1000 + 900 + 50
    ("дзве тысячы", "2000"), ("двух тысяч дванаццаці", "2012"),                     # 2 x 1000, + 12
    ("дваццаць адна тысяча", "21000"), ("пяцьсот тысяч", "500000"),                 # 21 x 1000, 500 x 1000
    ("два мільёны трыста сорак пяць тысяч шэсцьсот семдзесят восем", "2345678"),    # 2 x 10^6 + 345 x 10^3 + 678
    ("пяць мільярдаў", "5000000000"), ("тры трыльёны", "3000000000000"),            # 5 x 10^9, 3 x 10^12
    ("дзве сотні", "200"), ("два тузіны", "24"), ("мінус дваццаць", "-20"),
    ("паўтара мільёна", "1500000"), ("1 000 000", "1000000"), ("2,5 млн", "2500000"),
])
def test_a_cardinal(text, value):
    assert read(text, "be") == [(text, value, C)]


@pytest.mark.parametrize("text, value", [
    ("першы", "1"), ("трэцяга", "3"), ("саракавы", "40"), ("дваццаць першае", "21"), ("сто пяты", "105"),
    ("тысяча дзевяцьсот пяцьдзесят пятым", "1955"), ("двухтысячнага", "2000"), ("5-га", "5"),
    ("дзве тысячы дваццаць шостага", "2026"),
])
def test_only_the_last_word_of_an_ordinal_is_ordinal(text, value):
    assert read(text, "be") == [(text, value, O)]


@pytest.mark.parametrize("text, value, kind", [
    ("дзве трэція", "2/3", F), ("дзве трэці", "2/3", F), ("тры чвэрці", "0.75", F), ("адна дзясятая", "0.1", F),
    ("пяць сотых", "0.05", F), ("восем з паловаю", "8.5", F), ("паўтара", "1.5", F), ("паўтары", "1.5", F),
    ("два коска пяць", "2.5", D), ("дзве цэлыя пяць дзясятых", "2.5", D), ("3,14", "3.14", D),
])
def test_a_part(text, value, kind):
    assert read(text, "be") == [(text, value, kind)]


def test_the_pronoun_other_has_a_low_confidence():
    # Капылоў 2022, «другі»: the ordinal, and "Не такі, інакшы"
    assert sure("другі дзень", "be") == [("другі", "2", 0.4)]
    assert sure("першы дзень", "be") == [("першы", "1", 1.0)]


@pytest.mark.parametrize("text", [
    "Мы адзін аднаго разумеем.", "адна адной", "адно адному", "адзін за адным",     # each other, one after another
    "адзін і той чалавек", "адны і тыя падзеі",                     # the same
    "сотні тысяч людзей", "мільярды зорак", "некалькі тысяч",       # an unknown amount
    "Сарока сядзіць на дрэве.",                                     # a magpie
])
def test_no_number(text):
    assert read(text, "be") == []


# Валочка, Зелянко 2012, p. 86: the apostrophe is inside the word, "сям’я", "двух’ярусны"
@pytest.mark.parametrize("text, numbers", [
    ("члены сем'і", []), ("структура сем’яў", []), ("23 семʼі", [("23", "23", C)]), ("двух’ярусны дом", []),
    ("двух'ярусны", []), ("'два'", [("два", "2", C)]), ("’пяць’", [("пяць", "5", C)]),
])
def test_an_apostrophe_joins_the_letters_of_one_word(text, numbers):
    assert read(text, "be") == numbers


@pytest.mark.parametrize("text, numbers", [
    ("у 2014 трэці раз", [("2014", "2014", C), ("трэці", "3", O)]),
    ("4 Трэці дывізіён", [("4", "4", C), ("Трэці", "3", O)]),
    ("у 19:24 трэці энергаблок", [("19", "19", C), ("24", "24", C), ("трэці", "3", O)]),
    ("4 трэція палкі", [("4", "4", C), ("трэція", "3", O)]),
    ("3 чвэрці", [("3 чвэрці", "0.75", F)]),  # «чвэрці» is no ordinal
])
def test_an_ordinal_after_digits_is_no_part(text, numbers):
    assert read(text, "be") == numbers


@pytest.mark.parametrize("text, numbers", [
    ("дзве першыя кнігі", [("дзве", "2", C), ("першыя", "1", O)]),
    ("37 першых сакратароў", [("37", "37", C), ("першых", "1", O)]),
    ("З пачатку 1985 першыя два авіяпалка", [("1985", "1985", C), ("першыя", "1", O), ("два", "2", C)]),
    ("стаяць два другія", [("два", "2", C), ("другія", "2", O)]),
    ("адна першая", [("адна", "1", C), ("першая", "1", O)]),
])
def test_first_and_second_name_no_part(text, numbers):
    assert read(text, "be") == numbers


def test_two_numbers_stay_two():
    assert read("два і тры", "be") == [("два", "2", C), ("тры", "3", C)]
    assert read("двух-трох дзён", "be") == [("двух", "2", C), ("трох", "3", C)]
    assert read("без дваццаці дзевяць", "be") == [("дваццаці", "20", C), ("дзевяць", "9", C)]


def test_digits_replace_the_words():
    assert numbers_to_digits("Мне дваццаць пяць год.", "be") == "Мне 25 год."
