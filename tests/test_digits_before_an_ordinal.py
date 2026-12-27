"""Digits join no ordinal word after them: "in 2020 first place" is 2020 and 1st. The values are read off the text."""
import pytest

from numtag import Kind, tag_numbers


def read(text, lang):
    return [(m.text, m.value, m.kind) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, count, word, value", [
    ("en", "in 2020 first place went to Ann", "2020", "first", "1"),
    ("en", "page 40 second paragraph", "40", "second", "2"),
    ("de", "Seite 20 dritte Zeile", "20", "dritte", "3"),
    ("nl", "20 eerste prijzen", "20", "eerste", "1"),
    ("nl", "de 20 eerste deelnemers", "20", "eerste", "1"),
    ("fy", "20 earste prizen", "20", "earste", "1"),
    ("fy", "de 20 earste prizen", "20", "earste", "1"),
    ("sv", "sida 20 andra stycket", "20", "andra", "2"),
    ("da", "side 20 anden linje", "20", "anden", "2"),
    ("nb", "side 20 andre avsnitt", "20", "andre", "2"),
    ("fr", "page 20 troisième ligne", "20", "troisième", "3"),
    ("pl", "strona 20 trzeci akapit", "20", "trzeci", "3"),
    ("cs", "strana 20 třetí odstavec", "20", "třetí", "3"),
    ("hr", "stranica 20 treći redak", "20", "treći", "3"),
    ("ru", "страница 20 третий абзац", "20", "третий", "3"),
    ("uk", "сторінка 20 третій абзац", "20", "третій", "3"),
])
def test_digits_and_an_ordinal_word_are_two_numbers(lang, text, count, word, value):
    assert read(text, lang) == [(count, count, Kind.CARDINAL), (word, value, Kind.ORDINAL)]


@pytest.mark.parametrize("lang, text, mention, value", [
    ("en", "the twenty first of May", "twenty first", "21"),
    ("en", "the 100 thousandth visitor", "100 thousandth", "100000"),
    ("en", "the 21st of May", "21st", "21"),
    ("en", "the 100 and first day", "100 and first", "101"),
    ("fa", "20 و سوم", "20 و سوم", "23"),
    ("ru", "двадцать первый день", "двадцать первый", "21"),
    ("fy", "de 100 tredde", "100 tredde", "103"),
    ("nl", "de 100 derde klant", "100 derde", "103"),
    ("nl", "de 100 vijfentwintigste klant", "100 vijfentwintigste", "125"),
])
def test_one_ordinal_stays(lang, text, mention, value):
    assert read(text, lang) == [(mention, value, Kind.ORDINAL)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/1063")
@pytest.mark.parametrize("lang, text", [("en", "30 hundredth of a second"), ("de", "5 tausendste Sekunde")])
def test_digits_and_a_scale_ordinal_below_its_scale(lang, text):
    assert not any(m.value in ("3000", "5000") for m in tag_numbers(text, lang))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/1063")
@pytest.mark.parametrize("text, count", [("страница 20 трети ред", "20"), ("през 2020 трети човек", "2020")])
def test_a_bulgarian_part_word_after_a_page_or_a_year(text, count):
    # page 20, third line; in 2020 a third person: "трети" is also the part word, so 20/3
    assert read(text, "bg") == [(count, count, Kind.CARDINAL), ("трети", "3", Kind.ORDINAL)]
