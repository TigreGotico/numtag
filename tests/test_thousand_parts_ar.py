"""Arabic and its lects: a count of a thousand or more before a part word.

Expected values by hand: "ألفان وثلاث مئة" is 2300 and "ثلث" a third, so the parts are 2300/3. A counted noun is singular
after 11 and more and plural after 3 to 10 (Wright 1896, §319 and §326).
"""
from fractions import Fraction

import pytest

from numtag import spell, tag_numbers

LECTS = ("ar", "acw", "aeb", "afb", "apc", "arq", "ars", "ary", "arz")


def read(text, lang="ar"):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("parts", (3, 6, 7, 9))
def test_the_written_fraction_reads_back(lang, parts):
    for count in (1000, 1100, 2300, 5000, 12000, 21000, 120700, 920700, 1000000):
        text = spell(f"{count}/{parts}", lang)[0].text
        assert [(t, Fraction(v)) for t, v in read(text, lang)] == [(text, Fraction(count, parts))]


@pytest.mark.parametrize("text, value", [
    ("ألف ثلث", "1000/3"), ("ألفان وثلاث مئة ثلث", "2300/3"), ("خمسة عشر ألف سدس", "2500"),
    ("ألف وعشرة أخماس", "202"), ("ألفان وثلاثة أثلاث", "2003/3"), ("مليار ثلث", "1000000000/3"), ("صفر ثلث", "0"),
])
def test_the_count_is_over_the_parts(text, value):
    assert read(text) == [(text, value)]


@pytest.mark.parametrize("text, lang, value", [
    ("ألفان وربع", "ar", "2000.25"), ("ألف وثلاثة أرباع", "ar", "1000.75"), ("ثلاث مئة وربع", "ar", "300.25"),
    ("ألفان وثلاثة أخماس", "ar", "2000.6"), ("ألف وثلث", "ar", "3001/3"), ("ألفان وثلثان", "ar", "6002/3"),
    ("مليون ونصف", "ar", "1500000"), ("ألف ونصف", "ar", "1500"), ("مليون وثلث", "ar", "3000001/3"),
    ("ألفين وربع", "arz", "2000.25"), ("ألفين وتلاتة أرباع", "arz", "2000.75"), ("ألفين وربع", "apc", "2000.25"),
])
def test_a_mixed_number_stays(text, lang, value):
    assert read(text, lang) == [(text, value)]


@pytest.mark.parametrize("text, expected", [
    ("في سنة ألفين ربع السكان", [("ألفين", "2000"), ("ربع", "0.25")]),
    ("سنة ألفين ثلث السكان", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("بعام ألفين ثلث السكان", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("من ألفين ثلث للأول", [("ألفين", "2000"), ("ثلث", "1/3"), ("للأول", "1")]),
    ("ألفان، ثلث منهم", [("ألفان", "2000"), ("ثلث", "1/3")]),
    ("حضر ألف شخص ثلثهم نساء", [("ألف", "1000")]),
    ("ألفان ثلثان", [("ألفان", "2000"), ("ثلثان", "2/3")]),
    # "ربع" is also a noun: a thousand quarters are things
    ("ألف ربع دينار", [("ألف", "1000"), ("ربع", "0.25")]),
    ("ثلاثة آلاف ربع كيلو", [("ثلاثة آلاف", "3000"), ("ربع", "0.25")]),
    ("ألفان وخمس مئة نصف كيلو", [("ألفان وخمس مئة", "2500"), ("نصف", "0.5")]),
    ("الساعة الثانية وربع", [("الثانية", "2"), ("ربع", "0.25")]),
    ("ربع ساعة", [("ربع", "0.25")]), ("ربع مليون", [("ربع", "0.25"), ("مليون", "1000000")]),
    ("السعر ألف ونصف", [("ألف ونصف", "1500")]), ("الثمن ألفان إلا ربع", [("ألفان", "2000"), ("ربع", "0.25")]),
])
def test_ordinary_text_keeps_its_numbers(text, expected):
    assert read(text) == expected


@pytest.mark.parametrize("teen, value", [("حدعشر", 11), ("تلتعشر", 13), ("ثلاتعشر", 13), ("ثلاتعش", 13), ("خمستعشر", 15), ("تسعتعشر", 19)])
def test_the_levantine_teens_count_the_thousands(teen, value):
    text = f"{teen} ألف ثلث"
    assert [(t, Fraction(v)) for t, v in read(text, "apc")] == [(text, Fraction(value * 1000, 3))]


@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("text, expected", [
    ("دفع مئة ألف ثلث المبلغ", [("مئة ألف", "100000"), ("ثلث", "1/3")]),
    ("دفعت الشركة مليونين ثلث الديون", [("مليونين", "2000000"), ("ثلث", "1/3")]),
    ("بلغ عدد النازحين مليونين ثلث سكان البلاد", [("مليونين", "2000000"), ("ثلث", "1/3")]),
    ("دفع خمسة آلاف سدس المبلغ", [("خمسة آلاف", "5000"), ("سدس", "1/6")]),
    ("خسر ألفين ثلث ماله", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("في ألفين ثلث السكان", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("حوالي ألفين ثلث منهم نساء", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("ألفين ثلث هؤلاء", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("ألفين ثلث هذه الأسر", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("ألفين ثلث لي وثلث لك", [("ألفين", "2000"), ("ثلث", "1/3"), ("ثلث", "1/3")]),
    ("ألفين ثلث منن", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("وسنة ألفين ثلث السكان", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("ومن ألفين ثلث", [("ألفين", "2000"), ("ثلث", "1/3")]),
    ("ألف ثلث دينار", [("ألف", "1000"), ("ثلث", "1/3")]),
    ("ألف ربع دينار", [("ألف", "1000"), ("ربع", "0.25")]),
    ("دفع مئة ثلث المبلغ", [("مئة", "100"), ("ثلث", "1/3")]),
    ("دفع 1000 ثلث المبلغ", [("1000", "1000"), ("ثلث", "1/3")]),
    # the count goes on after a joiner
    ("في عام ألفين وعشرين ثلث السكان", [("ألفين وعشرين", "2020"), ("ثلث", "1/3")]),
    ("عام ألفين وعشرة ثلث السكان", [("ألفين وعشرة", "2010"), ("ثلث", "1/3")]),
    ("عام ألفين وواحد ثلث السكان", [("ألفين وواحد", "2001"), ("ثلث", "1/3")]),
    ("ألفين وثلاثمئة ثلث منهم", [("ألفين وثلاثمئة", "2300"), ("ثلث", "1/3")]),
    ("مئة وخمسين ثلث منهم", [("مئة وخمسين", "150"), ("ثلث", "1/3")]),
    # a small count counts the parts
    ("ثلاثة أرباع السكان", [("ثلاثة أرباع", "0.75")]),
    ("ألف وثلاثة أرباع المبلغ", [("ألف وثلاثة أرباع", "1000.75")]),
    ("ألف وعشرة أخماس المبلغ", [("ألف وعشرة أخماس", "202")]),
])
def test_before_a_noun_a_large_count_takes_no_part_word(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("count, value", [("ألفين", "2000"), ("مئة ألف", "100000")])
def test_a_fraction_character_after_a_thousand_and_a_joiner_stands_apart(lang, count, value):
    """"ألفين ونصف" is 2500, so the text does not show which number the character joins."""
    assert read(f"{count} و½", lang) == [(count, value), ("½", "0.5")]


@pytest.mark.parametrize("text, lang, value", [
    ("مئة جزء من ألف جزء", "ar", "0.1"), ("مئة وعشرون جزء من ألف شخص", "ar", "0.12"),
    ("مئة وعشرين جزء من مليون من الرصاص", "ar", "0.00012"), ("ألف جزء من مليون جزء", "ar", "0.001"),
    ("مئة وعشرة أجزاء من ألف جزء", "ar", "0.11"), ("مية وعشرين جزء من ألف جزء", "arz", "0.12"),
])
def test_a_fraction_with_its_own_denominator_keeps_its_count(text, lang, value):
    assert [m.value for m in tag_numbers(text, lang)] == [value]


@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("value", ("3/20", "11/20", "120/1000", "7/100", "3/4", "5/6", "3/10", "120/13", "2300/13", "1000/1000000"))
def test_the_written_fraction_reads_back_before_a_noun(lang, value):
    for form in spell(value, lang):
        mentions = tag_numbers(f"{form.text} شخص", lang)
        assert [Fraction(m.value) for m in mentions] == [Fraction(value)], form.text


def test_a_singular_part_word_stands_apart_from_a_year_that_ends_in_three():
    assert read("عام ألف وتسعمئة وثلاثة ثلث السكان") == [("ألف وتسعمئة وثلاثة", "1903"), ("ثلث", "1/3")]


@pytest.mark.parametrize("text, value", [
    ("دفعوا خمسة آلاف أثمان التذاكر", "5000"), ("دفع ألفين أثمان الكتب", "2000"), ("دفع ألفين اثمان الكتب", "2000"),
    ("زاد ألفين اتساع الفجوة", "2000"), ("دفع مئة أثمان الكتب", "100"), ("دفع مئتين أثمان الكتب", "200"),
    ("دفع 2000 أثمان الكتب", "2000"), ("حضر ألف أرباع الطلاب", "1000"), ("بلغ ألف اتساع", "1000"),
    ("ألف وعشرة أخماس المبلغ", "202"), ("ألف وعشرة أثمان", "126.25"),
])
def test_a_plural_part_word_is_counted_only_by_3_to_10(text, value):
    assert tag_numbers(text, "ar")[0].value == value


def test_an_accusative_million_takes_no_part_word_before_a_noun():
    assert read("خسرت الشركة مليونا ثلث أرباحها") == [("مليونا", "1000000"), ("ثلث", "1/3")]


def test_a_joined_count_of_quarters_has_a_low_confidence():
    mention, = tag_numbers("ألفان وثلاث مئة ربع", "ar")
    assert (mention.text, mention.value, mention.confidence) == ("ألفان وثلاث مئة ربع", "575", 0.4)
