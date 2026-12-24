"""Examples of issues, read as the whole expected mention. Each expected value is typed by hand from the issue."""
import pytest
from helpers import read
from numtag import SpokenForm, spell

C, F, O = "cardinal", "fraction", "ordinal"


@pytest.mark.parametrize("text, words, value", [
    ("a nulladik lépés", "nulladik", "0"),
    ("az egymilliárdodik látogató", "egymilliárdodik", "1000000000"),
    ("kétmilliárdodik", "kétmilliárdodik", "2000000000"),
    ("egybilliomodik", "egybilliomodik", "1000000000000"),
    ("egymilliomodik", "egymilliomodik", "1000000"),
    ("hatmilliomodik", "hatmilliomodik", "6000000"),
])
def test_issue_762_hu_ordinals_of_zero_and_of_the_scale_words(text, words, value):
    assert read(text, "hu") == [(words, value, O)]


@pytest.mark.parametrize("text, value", [
    ("kaks viiendikku", "0.4"),
    ("kolm kuuendikku", "0.5"),
    ("kolm kümnendikku", "0.3"),
    ("viis kaheteistkümnendikku", "5/12"),
    ("üks viiendik", "0.2"),
    ("kaks kolmandikku", "2/3"),
])
def test_issue_773_et_counted_part_words(text, value):
    assert read(text, "et") == [(text, value, F)]


@pytest.mark.parametrize("text, value", [
    ("שתי תשיעיות", "2/9"),  # issue 783
    ("שלוש שמיניות", "0.375"),  # issue 783
    ("אחד חלקי שלוש", "1/3"),  # issue 785
])
def test_issues_783_and_785_he_fractions(text, value):
    assert read(text, "he") == [(text, value, F)]


def test_issue_366_the_bn_ordinal_of_99():
    # CLDR RBNF bn %spellout-ordinal "11: =%spellout-cardinal=তম;" with the cardinal 99, নিরানব্বই.
    # en.wiktionary «Appendix:Bengali numerals» prints the cardinal again in the ordinal column of row 99,
    # but "নব্বইতম" in row 90 and "আটানব্বইতম" in row 98
    assert [s.text for s in spell("99", "bn", form=SpokenForm.ORDINAL)] == ["নিরানব্বইতম"]
    assert read("নিরানব্বইতম", "bn") == [("নিরানব্বইতম", "99", O)]


# one and a half hundreds: 1.5 x 100 = 150
@pytest.mark.parametrize("text, lang", [
    ("pusantro šimto", "lt"),
    ("puolitoista sataa", "fi"),
    ("poolteist sada", "et"),
    ("másfél száz", "hu"),
    ("półtorej setki", "pl"),
])
def test_issue_457_one_and_a_half_hundreds(text, lang):
    assert read(text, lang) == [(text, "150", C)]
