"""Fractions and decimals of zh and ja.

Expected strings come from the saved sources, not from the writer: GB/T 15835-2011 section 4.3
("1/3 （三分之一）", "0.5（零点五）") and section 5.2.5 ("九十五点零六"); MEXT 2017 sansu-hen, printed
page 106 ("二分の一"); CLDR 47 rbnf ja.xml, spellout-cardinal "x.x: ←←・→→→".
"""
from fractions import Fraction

import pytest
from helpers import read
from numtag import spell

ISSUE = "https://github.com/TigreGotico/numtag/issues/543"


def first(value: str, lang: str) -> tuple[str, str]:
    reading = spell(value, lang)[0]
    return reading.text, reading.reason.value


class TestWriteFractions:
    @pytest.mark.parametrize("lang, value, text", [
        ("zh", "1/3", "三分之一"),  # GB/T 15835-2011 section 4.3
        ("zh", "1/2", "二分之一"), ("zh", "3/4", "四分之三"), ("zh", "7/10", "十分之七"), ("zh", "1/100", "一百分之一"),
        ("ja", "1/2", "二分の一"),  # MEXT 2017, printed page 106
        ("ja", "2/3", "三分の二"), ("ja", "3/4", "四分の三"), ("ja", "7/10", "十分の七"), ("ja", "1/100", "百分の一"),
    ])
    def test_denominator_comes_first(self, lang, value, text):
        assert first(value, lang) == (text, "standard")

    @pytest.mark.parametrize("lang", ["zh", "ja"])
    def test_no_ordinal_fallback(self, lang):
        assert all("第" not in reading.text for reading in spell("1/2", lang))


class TestKeepOtherReadings:
    @pytest.mark.parametrize("lang, text, mentions", [
        ("zh", "一", [("一", "1", "cardinal")]),
        ("zh", "十", [("十", "10", "cardinal")]),
        ("zh", "一百二十三", [("一百二十三", "123", "cardinal")]),
        ("zh", "我有三个苹果", [("三", "3", "cardinal")]),
        ("ja", "りんごを三個", [("三", "3", "cardinal")]),
    ])
    def test_cardinals_read_as_before(self, lang, text, mentions):
        assert read(text, lang) == mentions

    def test_clock_hours_stay_whole_numbers(self):
        assert read("下午三点二十分", "zh") == [("三", "3", "cardinal"), ("二十", "20", "cardinal")]


class TestReadFractions:
    """The denominator comes first, then 分之 (zh) or 分の (ja), then the numerator."""

    @pytest.mark.parametrize("lang, text, value", [
        ("zh", "三分之一", "1/3"), ("zh", "四分之三", "3/4"), ("zh", "十分之一", "1/10"), ("zh", "百分之五", "5/100"),
        ("zh", "二十一分之五", "5/21"), ("zh", "一千分之三", "3/1000"), ("zh", "两分之一", "1/2"),
        ("zh", "一百分之一", "1/100"), ("zh", "二分之三", "3/2"),
        ("ja", "三分の一", "1/3"), ("ja", "四分の三", "3/4"), ("ja", "二十分の一", "1/20"), ("ja", "百分の一", "1/100"),
        ("ja", "二分の一", "1/2"),
        ("zh", "百分之百", "1"), ("zh", "百分之一百", "1"),
    ])
    def test_denominator_first_fraction_is_one_mention(self, lang, text, value):
        mentions = read(text, lang)
        assert [(t, kind) for t, _, kind in mentions] == [(text, "fraction")]
        assert Fraction(mentions[0][1]) == Fraction(value)

    @pytest.mark.parametrize("lang, value", [("zh", "3/4"), ("ja", "2/3")])
    def test_written_fraction_reads_back(self, lang, value):
        text = first(value, lang)[0]
        mentions = read(text, lang)
        assert [(t, kind) for t, _, kind in mentions] == [(text, "fraction")]
        assert Fraction(mentions[0][1]) == Fraction(value)

    @pytest.mark.parametrize("lang, text, mentions", [
        ("zh", "三分钟", [("三", "3", "cardinal")]),  # three minutes
        ("zh", "十分好", []),  # very good
        ("ja", "三分", [("三", "3", "cardinal")]),  # three minutes
        ("ja", "五分五分", [("五", "5", "cardinal"), ("五", "5", "cardinal")]),
    ])
    def test_minutes_and_words_stay(self, lang, text, mentions):
        assert read(text, lang) == mentions

    def test_a_fraction_inside_a_sentence(self):
        assert read("他百分之百同意", "zh") == [("百分之百", "1", "fraction")]

    @pytest.mark.parametrize("lang, text, mentions", [
        ("zh", "百分之几", []), ("zh", "百分之多少", []), ("zh", "增长了百分之", []),
        ("zh", "千分之", [("千", "1000", "cardinal")]), ("zh", "万分之几", [("万", "10000", "cardinal")]),
        ("zh", "三分之后", [("三", "3", "cardinal")]), ("zh", "五分之后出发", [("五", "5", "cardinal")]),
        ("zh", "九十分之后", [("九十", "90", "cardinal")]), ("zh", "三分之差", [("三", "3", "cardinal")]),
        ("zh", "差三分之多", [("三", "3", "cardinal")]),
        ("zh", "三点十五分之前", [("三", "3", "cardinal"), ("十五", "15", "cardinal")]),
        ("zh", "十分之难", []),
        # 百 after 之 with no fraction before it is a word: 总之 'in short', 百姓 'common people'
        ("zh", "总之百姓", []), ("zh", "之百年", []), ("zh", "其中之百人", []), ("zh", "分之百", []),
        ("zh", "十之百倍", [("十", "10", "cardinal")]),
        ("zh", "百分之百分之百", [("百分之百", "1", "fraction")]),
        ("zh", "百分之零点五", [("零", "0", "cardinal"), ("五", "5", "cardinal")]),
        ("ja", "三分の遅れ", [("三", "3", "cardinal")]), ("ja", "五分の休憩", [("五", "5", "cardinal")]),
        ("ja", "十分の休み", []), ("ja", "二十分の遅刻", [("二十", "20", "cardinal")]),
        ("ja", "一分の隙", [("一", "1", "cardinal")]), ("ja", "何分の一", [("一", "1", "cardinal")]),
    ])
    def test_no_fraction_without_a_count(self, lang, text, mentions):
        assert read(text, lang) == mentions

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="zh reads no decimal marker (点 is also the hour word); "
                       + ISSUE)
    @pytest.mark.parametrize("text, value", [("百分之零点五", "0.005"), ("百分之三点五", "0.035"), ("千分之一点五", "0.0015")])
    def test_decimal_count(self, text, value):
        mentions = read(text, "zh")
        assert [(t, kind) for t, _, kind in mentions] == [(text, "fraction")]
        assert Fraction(mentions[0][1]) == Fraction(value)


class TestDecimals:
    @pytest.mark.xfail(strict=True, raises=(AssertionError, ValueError), reason=ISSUE)
    @pytest.mark.parametrize("lang, value, text", [
        ("zh", "0.5", "零点五"), ("zh", "95.06", "九十五点零六"), ("zh", "3.14", "三点一四"),  # GB/T 15835-2011
        ("ja", "1.5", "一・五"),  # CLDR 47 ja.xml spellout-cardinal
    ])
    def test_write_decimals_without_spaces(self, lang, value, text):
        assert first(value, lang)[0] == text

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE)
    @pytest.mark.parametrize("lang, text, value", [("zh", "三点一四", "3.14"), ("zh", "九十五点零六", "95.06"),
                                                   ("ja", "一・五", "1.5")])
    def test_read_decimals_as_one_mention(self, lang, text, value):
        assert read(text, lang) == [(text, value, "decimal")]
