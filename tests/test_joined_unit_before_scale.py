"""Thousands, a joiner and a word for one to nine before a larger scale word: two numbers, or one count.

They are two numbers where the language writes its own word for a thousand times the noun: nobody says 1002 million
where 1002000000 is "one billion two million". The expected values are hand arithmetic."""
import pytest

from numtag import tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, first, joiner, second", [
    ("en", "a hundred thousand", "and ", "two million"), ("nl", "honderdduizend", "en ", "twee miljoen"),
    ("fa", "صد هزار", "و ", "دو میلیون"), ("it", "centomila", "e ", "due milioni"),
    ("fr-FR", "cent mille", "et ", "deux millions"), ("ro", "o sută de mii", "și ", "două milioane"),
    ("el", "εκατό χιλιάδες", "και ", "δύο εκατομμύρια"), ("da", "hundrede tusind", "og ", "to millioner"),
    ("nb", "hundre tusen", "og ", "to millioner"), ("nn", "hundre tusen", "og ", "to millionar"),
    ("he", "מאה אלף", "ו", "שני מיליון"), ("mt", "mitt elf", "u ", "żewġ miljuni"),
    ("ar", "مئة ألف", "و", "مليونان"),
    ("bg", "сто хиляди", "и ", "два милиона"), ("hr", "sto tisuća", "i ", "dva milijuna"),
    ("pt-BR", "cem mil", "e ", "dois milhões"), ("sq", "njëqind mijë", "e ", "dy milionë"),
])
def test_two_numbers_where_the_language_has_the_next_scale_word(lang, first, joiner, second):
    assert read(f"{first} {joiner}{second}", lang) == [(first, "100000"), (second, "2000000")]


@pytest.mark.parametrize("lang, text, value", [
    # no word for 10^9 in the writer, so (100000 + 2) x 10^6 has no other spelling
    ("pt-PT", "cem mil e dois milhões", "100002000000"), ("eu", "ehun mila eta bi milioi", "100002000000"),
    ("mwl", "cien mil i dous milhones", "100002000000"), ("gl", "cen mil e dous millóns", "100002000000"),
    # pt-BR has no word for a thousand times 10^63
    ("pt-BR", "mil e dois vigintilhões", "1002" + "0" * 63),
    # ar "one trillion" is the noun alone and "two trillion" its dual, so the unit belongs to 1001 and 1002
    ("ar", "ألف وواحد تريليون", "1001000000000000"), ("ar", "ألف واثنان تريليون", "1002000000000000"),
    # "lẻ" stands only inside one number
    ("vi", "một nghìn lẻ hai triệu", "1002000000"),
    # ten or more after the joiner
    ("en", "two thousand and fifty million", "2050000000"), ("pt-BR", "mil e quinhentos milhões", "1500000000"),
    ("fa", "هزار و پانصد میلیارد", "1500000000000"), ("ro", "două mii cinci sute de milioane", "2500000000"),
    # "milhões" is plural, so "um milhões" is no number, and 1001 counts it
    ("pt-BR", "mil e um milhões", "1001000000"),
    # nothing joined after the thousands
    ("sq", "një mijë milionë", "1000000000"), ("en", "a thousand million", "1000000000"),
])
def test_one_count(lang, text, value):
    assert read(text, lang) == [(text, value)]


def test_digits_after_the_joiner():
    assert read("100 thousand and 2 million", "en") == [("100 thousand", "100000"), ("2 million", "2000000")]
