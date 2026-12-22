"""zh and ja: minus, 兆 and 京, financial numerals and numeral characters inside words.

Expected values are hand arithmetic. Scale and financial words: CLDR 47 rbnf ja.xml and zh.xml.
"""
import pytest

from numtag import spell, tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, mention", [
    ("ja", "マイナス一", ("マイナス一", "-1")), ("ja", "気温はマイナス三度", ("マイナス三", "-3")),
    ("ja", "一兆円", ("一兆", "1000000000000")), ("zh", "一兆", ("一兆", "1000000000000")),
    ("ja", "五京", ("五京", "50000000000000000")), ("zh", "五京", ("五京", "50000000000000000")),
    ("ja", "壱万円", ("壱万", "10000")), ("ja", "参万円", ("参万", "30000")), ("zh", "壹佰", ("壹佰", "100")),
    ("zh", "叁仟伍佰元", ("叁仟伍佰", "3500")),  # 3 x 1000 + 5 x 100
    ("ja", "１２", ("１２", "12")), ("zh", "１２", ("１２", "12")),
    ("zh", "廿一", ("廿一", "21")),
    ("zh", "十分钟", ("十", "10")), ("ja", "十分間", ("十", "10")),
    ("zh", "一 百", ("一 百", "100")),
    ("zh", "几百万", ("百万", "1000000")),
])
def test_one_mention(lang, text, mention):
    assert read(text, lang) == [mention]


@pytest.mark.parametrize("lang, text", [
    ("ja", "一般的に"), ("ja", "一時停止"), ("ja", "千葉県"), ("ja", "京都"), ("ja", "参加する"),
    ("zh", "北京"), ("zh", "兆瓦"), ("zh", "大陆"), ("zh", "参加"), ("zh", "收拾一下"), ("zh", "音量调大一点"),
    ("zh", "我住在四川"), ("zh", "亿万富翁"), ("zh", "十分钟爱"), ("zh", "好几百"), ("zh", "数百"), ("zh", "上百"),
    ("zh", "几十"), ("zh", "晚上百货"),
])
def test_no_number(lang, text):
    assert read(text, lang) == []


def test_a_space_separates_two_numbers():
    assert [v for _, v in read("一百 五", "zh")] == ["100", "5"]


@pytest.mark.parametrize("lang", ["zh", "ja"])
@pytest.mark.parametrize("value", ["1000000000000", "50000000000000000", "-1"])
def test_large_and_negative_values_round_trip(lang, value):
    assert [m.value for m in tag_numbers(spell(value, lang)[0].text, lang)] == [value]
