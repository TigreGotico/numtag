"""id, ms and el readings and spellings of fractions (#295, #309, #839, #860, #862, #1011). Values by hand."""
from fractions import Fraction

import pytest

from helpers import read
from numtag import spell, tag_numbers
from numtag.writer import UnsupportedFormError

F = "fraction"


@pytest.mark.parametrize("lang", ["id", "ms"])
def test_sepuluh_takes_no_unit_so_it_is_the_whole_part(lang):
    # 11 is "sebelas": 10 + 1/3 = 31/3, 10 + 2/3 = 32/3
    assert read("sepuluh satu pertiga", lang) == [("sepuluh satu pertiga", "31/3", F)]
    assert read("sepuluh dua pertiga", lang) == [("sepuluh dua pertiga", "32/3", F)]
    assert [m.value for m in tag_numbers("sepuluh satu", lang)] == ["10", "1"]


@pytest.mark.parametrize("lang", ["id", "ms"])
def test_a_fraction_with_the_denominator_one_has_no_spelling(lang):
    with pytest.raises(UnsupportedFormError):
        spell("3/1", lang)
    assert spell("3/2", lang)[0].text == "satu setengah"


@pytest.mark.parametrize("lang", ["id", "ms"])
def test_a_half_after_a_round_thousand_takes_the_part_word(lang):
    # "seribu setengah" is 1500, so 2001/2 = 1000.5 takes "satu perdua"; after a hundred the half stays
    for value, words, total in (("2001/2", "seribu satu perdua", "1000.5"),
                                ("201/2", "seratus setengah", "100.5")):
        assert spell(value, lang)[0].text == words
        assert read(words, lang) == [(words, total, F)]


def test_el_a_count_before_a_compound_part_word():
    # 2/13 and 3/21
    assert [(m.text, m.value) for m in tag_numbers("δύο δέκατα τρίτα", "el")] == [("δύο δέκατα τρίτα", "2/13")]
    assert [(m.text, m.value) for m in tag_numbers("τρία εικοστά πρώτα", "el")] == [("τρία εικοστά πρώτα", "1/7")]


def test_el_dekata_joins_no_first_or_second():
    # 11th and 12th parts are «ενδέκατα» and «δωδέκατα»
    assert read("πέντε δέκατα πρώτα", "el") == [("πέντε δέκατα", "0.5", F), ("πρώτα", "1", "ordinal")]
    assert read("δύο δέκατα δεύτερα", "el") == [("δύο δέκατα", "0.2", F), ("δεύτερα", "2", "ordinal")]


def test_el_centimetres_and_an_ordinal_are_a_homograph():
    for text in ("δύο εκατοστά δεύτερα", "δύο εκατοστά τρίτα"):
        assert [(m.text, m.confidence) for m in tag_numbers(text, "el")] == [(text, 0.4)]


def test_el_the_millionth_part():
    # Triantafyllides: «το εκατομμυριοστό»
    assert read("ένα εκατομμυριοστό", "el") == [("ένα εκατομμυριοστό", "0.000001", F)]
    assert spell("1/1000000", "el")[0].text == "ένα εκατομμυριοστό"


TENS = {10: "δέκατο", 20: "εικοστό", 30: "τριακοστό"}
UNITS = dict(enumerate("πρώτο δεύτερο τρίτο τέταρτο πέμπτο έκτο έβδομο όγδοο ένατο".split(), 1))


@pytest.mark.parametrize("part", [*range(13, 20), *range(21, 30), 32])
def test_el_a_count_of_one_before_a_compound_part_word(part):
    text = f"ένα {TENS[part // 10 * 10]} {UNITS[part % 10]}"
    [m] = tag_numbers(text, "el")
    assert (m.text, Fraction(m.value), m.kind.value, m.confidence) == (text, Fraction(1, part), F, 1.0)


def test_el_one_part_in_a_sentence():
    # el.wikipedia, «Σημαία της Νότιας Αφρικής»: a fifteenth of the width
    [m] = tag_numbers("πλάτος ένα δέκατο πέμπτο του πλάτους της σημαίας", "el")
    assert (m.text, Fraction(m.value), m.confidence) == ("ένα δέκατο πέμπτο", Fraction(1, 15), 0.4)


def test_el_a_count_of_one_and_an_ordinal_stay_apart():
    ordinal = "ordinal"
    assert read("το ένα, δέκατο τρίτο το άλλο", "el")[1:] == [("δέκατο τρίτο", "13", ordinal)]
    assert read("το δέκατο τρίτο κεφάλαιο", "el") == [("δέκατο τρίτο", "13", ordinal)]
    assert read("ένας δέκατος τρίτος μισθός", "el")[-1] == ("δέκατος τρίτος", "13", ordinal)
    # 11 is «ενδέκατο», and «πρώτων» is a genitive
    assert read("ένα δέκατο πρώτο", "el") == [("ένα δέκατο", "0.1", F), ("πρώτο", "1", ordinal)]
    assert read("ένα εικοστό πρώτων υλών", "el")[0] == ("ένα εικοστό", "0.05", F)


def test_el_zero_parts():
    # a whole value is a cardinal, as he «אפס חמישיות»
    assert read("μηδέν πέμπτα", "el") == [("μηδέν πέμπτα", "0", "cardinal")]


def test_el_ten_thousandths_and_hundred_thousandths():
    # el.wikipedia, «Δύναμη του 10»: 10^-4 «δεκάκις χιλιοστό», 10^-5 «εκατοντάκις χιλιοστό»
    for value, words, total in (("1/10000", "ένα δεκάκις χιλιοστό", "0.0001"), ("1/100000", "ένα εκατοντάκις χιλιοστό", "0.00001"),
                                ("3/10000", "τρία δεκάκις χιλιοστά", "0.0003")):
        assert spell(value, "el")[0].text == words
        assert read(words, "el") == [(words, total, F)]
    with pytest.raises(UnsupportedFormError):
        spell("1/10001", "el")


@pytest.mark.parametrize("text, value, confidence", [
    ("ένα εκατοστό πρώτο", "1/101", 1.0),
    ("ένα εκατοστό δέκατο", "1/110", 1.0),
    ("ένα διακοσιοστό πεντηκοστό", "1/250", 1.0),
    ("ένα εκατοστό εικοστό όγδοο", "1/128", 1.0),
    ("δύο εκατοστά πεντηκοστά", "2/150", 0.4),
    ("τρία τριακοσιοστά δέκατα", "3/310", 0.4),
])
def test_el_part_words_with_a_hundred(text, value, confidence):
    [m] = tag_numbers(text, "el")
    assert (m.text, Fraction(m.value), m.kind.value, m.confidence) == (text, Fraction(value), F, confidence)


def test_el_one_centimetre_before_an_ordinal():
    # before other words, or in another case or number, the centimetre stays a reading
    assert [(m.text, m.confidence) for m in tag_numbers("ένα εκατοστό πρώτο βραβείο", "el")] == [("ένα εκατοστό πρώτο", 0.4)]
    assert read("ένα εκατοστό πρώτων υλών", "el")[0] == ("ένα εκατοστό", "0.01", F)
    assert read("ένα εκατοστό, δεύτερο μέτρο", "el")[0] == ("ένα εκατοστό", "0.01", F)


def test_el_zero_parts_of_two_words():
    # a whole value has the kind cardinal
    assert read("μηδέν δέκατα τρίτα", "el") == [("μηδέν δέκατα τρίτα", "0", "cardinal")]
    assert read("μηδέν τριακοστά δεύτερα", "el") == [("μηδέν τριακοστά δεύτερα", "0", "cardinal")]


def test_el_zero_before_an_ordinal_that_counts_no_parts():
    # zero seconds; and a zero in a sentence stands apart from the ordinal
    assert read("μηδέν δεύτερα", "el") == [("μηδέν", "0", "cardinal"), ("δεύτερα", "2", "ordinal")]
    assert read("μηδέν δέκατα τρίτα βραβεία", "el") == [("μηδέν", "0", "cardinal"), ("δέκατα τρίτα", "13", "ordinal")]


@pytest.mark.xfail(strict=True, reason="#1011: a thousandth takes no unit ordinal after a count of one")
def test_el_one_part_of_a_thousand_and_one():
    assert read("ένα χιλιοστό πρώτο", "el") == [("ένα χιλιοστό πρώτο", "1/1001", F)]
