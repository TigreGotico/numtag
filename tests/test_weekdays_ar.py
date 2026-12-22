"""Arabic weekday names hold no number (#413, #160). Each expected value is
worked out by hand from the meaning of the sentence; the sources of each
weekday form and cue are in numtag/lexicon/ar.json and the lect files."""
import pytest

from numtag import Reason, tag_numbers

LECTS = ("ar", "arz", "acw", "apc", "ary")


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]


# #413: Tuesday after يوم; "يوم التلات مية ريال" is Tuesday and 100 riyals
@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("text, expected", [
    ("يوم التلات", []),
    ("الموعد يوم التلات الجاي", []),
    ("يوم التلات مية ريال", ["100"]),
])
def test_tuesday_after_the_word_for_day(text, expected, lang):
    assert values(text, lang) == expected


# #160: "يوم الاثنين" is Monday; "موعدك يوم الاثنين الساعة عشرة" is "your appointment is Monday at ten"
@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("text, expected", [
    ("يوم الاثنين", []),
    ("موعدك يوم الاثنين الساعة عشرة", ["10"]),
])
def test_monday_after_the_word_for_day(text, expected, lang):
    assert values(text, lang) == expected


# ovos-number-parser tests/test_number_parser_ar_homographs.py, AS_WRITTEN (origin/dev 0efb755 and
# refactor/drop-ar cd9fb74), the weekday rows; the module cites en.wiktionary for "التلات" "Tuesday"
# (Moroccan) and "الاثنين" "Monday" (Arabic, Hijazi). test_no_number_in_the_lects runs them in arz, acw,
# apc and ary.
@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("text", [
    "يوم التلات", "الاثنين الجاي", "الموعد يوم التلات الجاي", "يوم الاثنين",
    "يوم الاتنين", "ويوم التلاتة", "ذكرني يوم الاتنين", "موعدنا يوم التلاتة",
])
def test_the_weekday_rows_of_ovos_number_parser_hold_no_number(text, lang):
    assert values(text, lang) == []


@pytest.mark.parametrize("text, lang", [
    # Willmore 1905, The Spoken Arabic of Egypt: "the days of the week, as litnen Monday"
    ("يوم الاتنين", "arz"), ("يوم الاتنين", "acw"), ("الموعد يوم الاتنين الجاي", "arz"),
    # en.wiktionary "التلاتة" (North Levantine Arabic) "Tuesday", "نهار التلاتة"; Dirr 1904 "yōm ettelāte, Tuesday"
    ("نهار التلاتة", "apc"), ("يوم التلاتة", "arz"), ("يوم التلاتة", "ary"), ("يوم التلاتة", "acw"),
    # en.wiktionary "التنين" (Moroccan, North Levantine Arabic) "Monday", "يوم التنين"
    ("يوم التنين", "apc"), ("يوم التنين", "ary"),
    # en.wiktionary "الاربع" (Moroccan Arabic) "Wednesday", "يوم الاربع"; "الأربعة" (North Levantine) "Wednesday"
    ("يوم الاربع", "ary"), ("يوم الأربعة", "apc"),
    # Willmore 1905: "Wednesday (yom, nahar) il arba'"
    ("يوم الاربع", "arz"),
])
def test_a_lect_weekday_after_the_word_for_day(text, lang):
    assert values(text, lang) == []


@pytest.mark.parametrize("lang", ("arz", "acw"))
def test_monday_before_a_hundred_word(lang):
    # 200 is the dual مائتان (CLDR "200: مائتان;"), so "الاتنين مية ريال" is Monday and 100 riyals
    assert values("الاتنين مية ريال", lang) == ["100"]


@pytest.mark.parametrize("text, lang", [("الاثنين", "ar"), ("الإثنين", "ar"), ("الاثنين", "ary"),
                                        ("التنين", "apc"), ("الاتنين", "arz")])
def test_a_lone_weekday_form_is_a_homograph(text, lang):
    # en.wiktionary "الاثنين": "Monday"; alone the form is also "the two"
    assert [(m.value, round(m.confidence, 1), m.reasons) for m in tag_numbers(text, lang)] == [
        ("2", 0.4, frozenset({Reason.HOMOGRAPH}))]


@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("text, expected", [
    # inside a number the form stays a sure number: 2 + 20 = 22
    ("الاثنين والعشرون", [("22", "cardinal", 1.0)]),
    # before a scale word it counts it (#413): 3 x 1000, 2 x 1000
    ("يوم التلات الف", [("3000", "cardinal", 1.0)]),
    ("دفعت الاثنين الف", [("2000", "cardinal", 1.0)]),
    # no weekday form: three days, the third day, day three
    ("ثلاثة أيام", [("3", "cardinal", 1.0)]),
    ("في اليوم الثالث", [("3", "ordinal", 1.0)]),
    ("يوم ثلاثة", [("3", "cardinal", 1.0)]),
    # chronologia reads the month names تشرين الأول (October) and كانون الثاني (January), and صفر
    ("تشرين الأول", [("1", "ordinal", 1.0)]),
    ("كانون الثاني", [("2", "ordinal", 1.0)]),
    ("صفر", [("0", "cardinal", 1.0)]),
])
def test_other_readings_stay(text, expected, lang):
    assert [(m.value, m.kind.value, round(m.confidence, 1)) for m in tag_numbers(text, lang)] == expected
