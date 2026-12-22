"""zh and ja: minus, 兆 and 京, financial numerals and numeral characters inside words.

Expected values are hand arithmetic. Scale and financial words: CLDR 47 rbnf ja.xml and zh.xml.
"""
import pytest

from numtag import spell, tag_numbers


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, mention", [
    ("ja", "マイナス一", ("マイナス一", "-1")), ("ja", "気温はマイナス三度", ("マイナス三", "-3")),
    ("ja", "一兆円", ("一兆", "1000000000000")), ("zh", "一兆元", ("一兆", "1000000000000")),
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
    ("zh", "我住在四川"), ("zh", "亿万富翁"), ("zh", "十分钟爱"), ("zh", "好几百"), ("zh", "几十"), ("zh", "晚上百货"),
])
def test_no_number(lang, text):
    assert read(text, lang) == []


def test_a_space_separates_two_numbers():
    assert [v for _, v in read("一百 五", "zh")] == ["100", "5"]


@pytest.mark.parametrize("lang, value", [
    ("ja", "1000000000000"), ("ja", "50000000000000000"), ("ja", "-1"), ("zh", "-1"),
])
def test_large_and_negative_values_round_trip(lang, value):
    assert [m.value for m in tag_numbers(spell(value, lang)[0].text, lang)] == [value]


# words and names that hold a numeral character, and the clock and count readings beside the new cues
@pytest.mark.parametrize("lang, text, values", [
    ("zh", "收拾整齐", []), ("zh", "队伍整齐", []), ("zh", "队伍整顿", []), ("zh", "中国大陆整体经济", []),
    ("zh", "大陆元首", []), ("zh", "大陆元旦", []), ("zh", "伍佰的歌很好听", []),
    ("zh", "登陆万州", ["10000"]), ("zh", "入伍万人", ["10000"]),
    ("ja", "五万参拝者", ["50000"]), ("ja", "三百万参拝", ["3000000"]),
    ("ja", "会員数五千参加", ["5000"]), ("ja", "三万参列", ["30000"]), ("ja", "三拾った", ["3"]),
    ("ja", "第三京浜道路", ["3"]), ("ja", "第二京浜", ["2"]), ("ja", "第二京葉線", ["2"]), ("ja", "二京橋", ["2"]),
    ("zh", "两京十三省", ["2", "13"]), ("zh", "国道一京港线", ["1"]), ("ja", "〇兆円", ["0"]),
    ("zh", "一百兆的宽带", ["100"]), ("zh", "五兆流量", ["5"]), ("zh", "4兆内存", ["4"]),
    ("zh", "千兆网卡", ["1000"]), ("zh", "十兆字节", ["10"]), ("zh", "三兆欧", ["3"]),
    ("zh", "１．５", ["1.5"]), ("ja", "１．５", ["1.5"]), ("ja", "１，２３４円", ["1234"]), ("zh", "１，２３４円", ["1234"]),
    ("zh", "五 百姓", ["5"]), ("zh", "第一 百货商店", ["1"]),
    ("zh", "今晚一点开会", ["1"]), ("zh", "明晚一点见", ["1"]), ("zh", "今晚一点钟见", ["1"]),
    ("zh", "今晚一点半", ["1"]), ("zh", "明早一点出发", ["1"]),
    ("ja", "人数十人", ["10"]), ("ja", "総数十名", ["10"]), ("ja", "回数十回", ["10"]), ("ja", "点数十点", ["10"]),
    ("ja", "数十人", ["10"]), ("ja", "数百人", ["100"]), ("zh", "岁数十岁", ["10"]), ("zh", "次数十次", ["10"]),
    ("zh", "车上百人", ["100"]), ("zh", "数百个", ["100"]), ("zh", "上百个", ["100"]), ("zh", "数百千米", ["1000"]),
    # 万亿 is 10^4 x 10^8
    ("zh", "一万亿", ["1000000000000"]), ("zh", "一萬億", ["1000000000000"]), ("zh", "两万亿元", ["2000000000000"]),
])
def test_values(lang, text, values):
    assert [v for _, v in read(text, lang)] == values
