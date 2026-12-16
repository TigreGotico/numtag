"""Strict xfails for open issues that have no test yet. Each expected value is typed by hand from the issue."""
import pytest

from numtag import tag_numbers, spell
from numtag.writer import SpokenForm


def values(text, lang):
    return [m.value for m in tag_numbers(text, lang)]



@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#483: zh/ja: follow-ups to the abbreviated last place (一百五)")
def test_space_separates_two_numbers_in_zh():
    assert values("一百 五", "zh") == ["100", "5"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#927: ja, zh: «兆» and «京» read no number")
@pytest.mark.parametrize("lang", ["ja", "zh"])
@pytest.mark.parametrize("text, words, value", [("一兆円", "一兆", "1" + "0" * 12), ("五京", "五京", "5" + "0" * 16)])
def test_cho_and_kei_are_scale_words(text, words, value, lang):
    # CLDR ja.xml and zh.xml %spellout-cardinal: "1000000000000: ←←兆", "10000000000000000: ←←京"
    assert [(m.text, m.value) for m in tag_numbers(text, lang)] == [(words, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#928: ja, zh: the financial numerals read no number")
@pytest.mark.parametrize("text, lang, words, value", [("壱万円", "ja", "壱万", "10000"), ("壹佰", "zh", "壹佰", "100")])
def test_a_financial_numeral_reads_its_value(text, lang, words, value):
    # CLDR ja.xml %spellout-cardinal-financial "1: 壱;"; zh.xml "1: 壹;", "100: ←←佰"
    assert [(m.text, m.value) for m in tag_numbers(text, lang)] == [(words, value)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#543: zh: «点» as the decimal mark reads 3 and 5")
def test_san_dian_wu_is_three_point_five():
    # GB/T 15835-2011 decimal: «三点五» is 3.5
    assert [(m.text, m.value) for m in tag_numbers("三点五", "zh")] == [("三点五", "3.5")]
