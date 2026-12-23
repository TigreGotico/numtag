"""id, ms and el readings and spellings of fractions (#295, #309, #839, #860, #862). Values by hand."""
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
