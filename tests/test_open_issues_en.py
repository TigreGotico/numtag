"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#393: en: offer bare 'hundredth' as a variant ordinal of 100, 1000, 10^6")
@pytest.mark.parametrize("number, texts", [
    ("100", ["one hundredth", "hundredth"]),
    ("1000", ["one thousandth", "thousandth"]),
    ("1000000", ["one millionth", "millionth"]),
])
def test_bare_ordinal_is_a_variant(number, texts):
    assert [s.text for s in spell(number, "en", form=SpokenForm.ORDINAL)] == texts


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#676: en: a denominator written 'one-hundredth' after a count")
@pytest.mark.parametrize("text, expected", [
    ("two one-hundredths", ["0.02"]),  # 2/100
    ("one one-hundredth", ["0.01"]),  # 1/100
    ("thirty-three and seventy-five one-hundredths shares", ["33.75"]),  # 33 + 75/100
])
def test_one_hundredth_with_a_hyphen(text, expected):
    assert values(text, "en") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#678: en: 'one twenty-fifth of' a noun is one part")
def test_one_compound_part_before_of():
    assert values("one twenty-fifth of the cake", "en") == ["0.04"]  # 1/25


def words(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#908: en: «second» as the unit of time reads the ordinal 2")
@pytest.mark.parametrize("text, expected", [
    ("Wait a second.", []),
    ("The error was one hundredth of a second.", [("one hundredth", "0.01")]),  # the gold row en.jsonl:301
])
def test_second_as_a_unit_of_time_is_no_number(text, expected):
    assert words(text, "en") == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#161: en: a scale word after a scale word vanishes")
def test_a_million_billion_is_ten_to_the_fifteenth():
    # 10^6 x 10^9 = 10^15
    assert words("a million billion", "en") == [("a million billion", "1" + "0" * 15)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#343: en: «one million, one hundredth» splits into 1000000 and 0.01")
def test_an_ordinal_with_a_comma_before_one_hundredth():
    # 1,000,100th
    assert [(m.value, m.kind.value) for m in tag_numbers("one million, one hundredth", "en")] == [("1000100", "ordinal")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#922: en: the Roman numeral after «Pio» reads no number")
def test_the_regnal_number_after_pio():
    text = ("Pope Pius X (Italian: Pio X; born Giuseppe Melchiorre Sarto; 2 June 1835 – 20 August 1914) was head of "
            "the Catholic Church from 4 August 1903 until his death in August 1914.")  # the gold row en.jsonl:434
    assert [(m.text, m.value) for m in tag_numbers(text, "en")][:2] == [("X", "10"), ("X", "10")]
