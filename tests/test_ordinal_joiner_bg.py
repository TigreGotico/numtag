"""Bulgarian: "и" stands before the last word of a compound ordinal (Nitsolova 2023, p. 132, in Georgiev 2024), so a
count and a plural part word with no "и" are a fraction. Expected values by hand."""
from fractions import Fraction

import pytest

from numtag import spell, tag_numbers


def read(text):
    return [(m.text, m.value, m.kind.value) for m in tag_numbers(text, "bg")]


@pytest.mark.parametrize("text, value", [
    ("сто пети", "20"), ("десет трети", "10/3"), ("хиляда четвърти", "250"), ("сто двайсети", "5"),
    ("двайсет и една хиляди девети", "7000/3"), ("дванайсет хиляди и тринайсет шести", "12013/6"),
    ("един милион пети", "200000"), ("пет осми", "0.625"), ("нула трети", "0"),
])
def test_a_count_with_no_joiner_is_over_the_parts(text, value):
    assert [(t, v) for t, v, _ in read(text)] == [(text, value)]
    assert [(t, v) for t, v, _ in read(f"Отговорът е {text}.")] == [(text, value)]


@pytest.mark.parametrize("text, value", [
    ("сто и пети", "105"), ("двайсет и трети", "23"), ("хиляда и четвърти", "1004"), ("сто и двайсети", "120"),
    ("петстотин и трети", "503"), ("хиляда деветстотин деветдесет и пети", "1995"), ("две хиляди и трети", "2003"), ("тридесет и втори", "32"),
    # after a ten the joiner is left out, in place of a count of parts
    ("двайсет трети", "23"), ("петдесет пети", "55"), ("сто двайсет пети", "125"),
    # these forms name no parts
    ("сто пета", "105"), ("двайсет първи", "21"), ("сто третите", "103"), ("двайсет третия", "23"),
])
def test_a_compound_ordinal(text, value):
    assert read(text) == [(text, value, "ordinal")]


@pytest.mark.parametrize("text, words, value", [
    ("на двайсет пети май", "двайсет пети", "25"), ("глава двайсет пета", "двайсет пета", "25"), ("двайсет трети ред", "двайсет трети", "23"),
    ("стая сто пета", "сто пета", "105"), ("глава сто трета", "сто трета", "103"), ("сто пето място", "сто пето", "105"),
    ("той е сто пети в списъка", "сто пети", "105"),
    ("тридесет втори конгрес", "тридесет втори", "32"), ("сто десети участник", "сто десети", "110"),
    ("през хиляда деветстотин осемдесет девета година", "хиляда деветстотин осемдесет девета", "1989"),
    ("през две хиляди трети човек", "две хиляди трети", "2003"),
])
def test_in_ordinary_text_the_ordinal_stays_without_its_joiner(text, words, value):
    assert read(text) == [(words, value, "ordinal")]


@pytest.mark.parametrize("text, words, value, confidence", [
    # the words can stand for the 1004th too
    ("Днес е двайсет пети.", "двайсет пети", "25", 1.0), ("хиляда четвърти", "хиляда четвърти", "250", 0.4),
    ("десет трети", "десет трети", "10/3", 1.0), ("пет осми", "пет осми", "0.625", 1.0),
])
def test_a_text_with_two_readings_has_a_low_confidence(text, words, value, confidence):
    assert [(m.text, m.value, m.confidence) for m in tag_numbers(text, "bg")] == [(words, value, confidence)]


@pytest.mark.parametrize("text, value", [
    ("двайсет и три четвърти", "5.75"), ("хиляда и две трети", "3002/3"), ("шест хиляди и пет десети", "6000.5"),
    ("сто стотни", "1"), ("пет цяло и двайсет и пет стотни", "5.25"),
])
def test_other_fractions_keep_their_reading(text, value):
    assert [(t, v) for t, v, _ in read(text)] == [(text, value)]


@pytest.mark.parametrize("parts", range(3, 20))
def test_the_written_fraction_reads_back(parts):
    for count in (100, 700, 1000, 1100, 5000, 21000, 120700, 1000000):
        text = spell(f"{count}/{parts}", "bg")[0].text
        assert [(t, Fraction(v)) for t, v, _ in read(text)] == [(text, Fraction(count, parts))]


@pytest.mark.parametrize("text, value", [
    ("сто и една трета от хората", "301/3"), ("двайсет и една четвърт от хората", "20.25"), ("хиляда и три четвърти от хората", "1000.75"),
    ("сто хилядни от секундата", "0.1"), ("двеста хилядни от милиметъра", "0.2"), ("сто и двайсет хилядни души", "0.12"),
])
def test_a_fraction_before_a_noun_keeps_its_count(text, value):
    assert [m.value for m in tag_numbers(text, "bg")] == [value]
