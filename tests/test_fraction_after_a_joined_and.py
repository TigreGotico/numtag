"""A fraction character after the "and" that Arabic and Hebrew write as a prefix: "3 و½" is 3.5."""
import pytest

from numtag import Form, Kind, Role, tag_numbers


def values(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, value", [
    ("ar", "3 و½", "3.5"), ("ar", "٣ و½", "3.5"), ("ar", "ثلاثة و¾", "3.75"), ("ar", "ستة عشر و¼", "16.25"), ("ar", "مئة و½", "100.5"),
    ("ar", "3 و⅓", "10/3"), ("ar", "-3 و½", "-3.5"), ("ar", "سالب ثلاثة و½", "-3.5"), ("ar", "ثلاثة و½ مليون", "3500000"),
    ("arz", "تلاتة و½", "3.5"), ("ar-SA", "ثلاثة و½", "3.5"),
    ("he", "3 ו½", "3.5"), ("he", "שלושה ו½", "3.5"), ("he", "3 ו-½", "3.5"), ("he", "שלושה ו¾ מיליון", "3750000"),
])
def test_the_whole_number_and_the_character_are_one(lang, text, value):
    assert values(text, lang) == [(text, value)]


@pytest.mark.parametrize("lang, text, found", [
    ("ar", "و½ كيلو", [("½", "0.5")]), ("he", "ו½ קילו", [("½", "0.5")]),
    # "مليون ونصف" is 1500000, and "ألفين ونصف" is 2500
    ("ar", "مليون و½", [("مليون", "1000000"), ("½", "0.5")]), ("ar", "ألفين و½", [("ألفين", "2000"), ("½", "0.5")]),
    # a year, an ordinal, a fraction
    ("ar", "في 2023 و½", [("2023", "2023"), ("½", "0.5")]), ("ar", "الثالثة و½", [("الثالثة", "3"), ("½", "0.5")]), ("ar", "½ و½", [("½", "0.5"), ("½", "0.5")]),
    ("ar", "2 و½ و3", [("2 و½", "2.5"), ("3", "3")]),
    # the letter ends another word
    ("ar", "هو½", []), ("he", "הו½", []),
])
def test_the_other_texts(lang, text, found):
    assert values(text, lang) == found


def test_the_mention_has_a_joiner_part():
    mention, = tag_numbers("وزنه 3 و½ كيلو", "ar")
    assert (mention.char_span, mention.kind, mention.form) == ((5, 9), Kind.FRACTION, Form.DIGITS)
    assert [(p.role, p.text, p.value) for p in mention.parts] == [(Role.COUNT, "3", "3"), (Role.JOINER, "و", None), (Role.COUNT, "½", "0.5")]
