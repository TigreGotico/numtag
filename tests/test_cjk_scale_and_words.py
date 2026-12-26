"""zh and ja: minus, 兆 and 京, financial numerals and numeral characters inside words.

Expected values are hand arithmetic. Scale and financial words: CLDR 47 rbnf ja.xml and zh.xml.
"""
import pytest

from numtag import OutOfRangeError, spell, tag_numbers
from numtag.writer import SpokenForm


def read(text, lang):
    return [(m.text, m.value) for m in tag_numbers(text, lang)]


@pytest.mark.parametrize("lang, text, mention", [
    ("ja", "マイナス一", ("マイナス一", "-1")), ("ja", "気温はマイナス三度", ("マイナス三", "-3")),
    ("ja", "一兆円", ("一兆", "1000000000000")), ("zh", "一兆元", ("一兆", "1000000000000")),
    ("ja", "五京", ("五京", "50000000000000000")), ("zh", "五京", ("五京", "50000000000000000")),
    ("zh", "五京元", ("五京", "50000000000000000")),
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
    ("zh", "我住在四川"), ("zh", "亿万富翁"), ("zh", "十分钟爱"), ("zh", "好几百"), ("zh", "几十"), ("zh", "晚上百货大楼"),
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
    ("zh", "１．５", ["1.5"]), ("ja", "１．５", ["1.5"]),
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


# "，" separates the items of a list, so it never joins two numbers
@pytest.mark.parametrize("lang, text, values", [
    ("zh", "价格分别为100，200，300元", ["100", "200", "300"]), ("zh", "答案是5，200人答对", ["5", "200"]),
    ("zh", "他今年25，100斤", ["25", "100"]), ("zh", "选1，2，3", ["1", "2", "3"]), ("zh", "周1，3，5上课", ["1", "3", "5"]),
    ("zh", "2019，2020，2021年", ["2019", "2020", "2021"]), ("zh", "2024，100人", ["2024", "100"]),
    ("ja", "価格100，200，300円", ["100", "200", "300"]), ("ja", "答えは5，200人が正解", ["5", "200"]),
    ("ja", "1，2，3を選ぶ", ["1", "2", "3"]), ("ja", "2024，100人", ["2024", "100"]),
    ("ja", "１００，２００と３００", ["300"]),
    ("zh", "周１，３，５上课", ["1", "3", "5"]), ("ja", "１，２３４円", []), ("zh", "１，２３４円", []),  # a group or a list
    ("ja", "１２，３４５，６７８", []), ("zh", "１２，３４５，６７８", []),
    ("ja", "１００，２００和３００", ["300"]), ("zh", "１００，２００和３００", ["300"]),
    ("ja", "１，２，３", ["1", "2", "3"]), ("zh", "１，２，３", ["1", "2", "3"]),
    ("zh", "１．５，２０人", ["1.5", "20"]), ("ja", "２０人", ["20"]),
    ("zh", "１．５公斤", ["1.5"]),
    # 京 counts only where the numeral is the whole text, or before a currency word or a count of 兆
    ("zh", "收复两京。", ["2"]), ("zh", "唐代两京", ["2"]), ("zh", "辽设五京", ["5"]),
    ("zh", "北宋有四京，南宋没有", ["4"]), ("ja", "国道二京", ["2"]), ("ja", "日本の三京", ["3"]),
    ("ja", "第三京", ["3"]), ("zh", "两京元老", ["2"]), ("zh", "唐代两京三万户", ["2", "30000"]),
    ("zh", "两京兆尹", ["2"]), ("ja", "一京二千兆円", ["12000000000000000"]),
    ("zh", "一百兆两万元一年", ["100", "20000", "1"]), ("zh", "一百兆元旦前免费", ["100"]),
    # 百 before a department store word or 姓
    ("zh", "五百货车司机", ["500"]), ("zh", "三百货柜", ["300"]), ("zh", "两百货架", ["200"]),
    ("zh", "五百姓名", ["500"]), ("zh", "百货大楼", []), ("zh", "第一百货商店", ["1"]), ("zh", "车上百姓", []),
    # financial numerals after 零 and 拾 before a financial digit
    ("zh", "壹佰零伍元", ["105"]), ("zh", "壹仟零伍元", ["1005"]), ("zh", "壹万零伍元", ["10005"]),
    ("zh", "贰佰零陆元", ["206"]), ("zh", "拾贰万元", ["120000"]), ("zh", "清零陆续开始", ["0"]),
    ("zh", "收拾叁间房", []),
    # 参 ends a word before 百
    ("ja", "持参百円", ["100"]), ("ja", "古参百名", ["100"]), ("ja", "日参百回", ["100"]),
    ("ja", "降参百回", ["100"]), ("ja", "新参百人", ["100"]), ("ja", "初参百日", ["100"]), ("ja", "参百円", ["300"]),
])
def test_near_misses(lang, text, values):
    assert [v for _, v in read(text, lang)] == values


# 拾 before a financial digit, and words that end in 参
@pytest.mark.parametrize("text, values", [
    ("金拾弐円", ["12"]), ("拾参円", ["13"]), ("拾伍円", ["15"]), ("拾弐万円", ["120000"]), ("金壱百拾参円", ["113"]),
    ("弐拾参円", ["23"]), ("金参拾弐万円", ["320000"]), ("拾得物", []), ("拾い", []), ("収拾", []),
    ("収拾参加", []), ("ゴミ拾参加者", []), ("事態を収拾伍日", []),
    ("人参百本", ["100"]), ("人参千切り", ["1000"]), ("朝鮮人参千円", ["1000"]), ("人参万能", ["10000"]),
    ("墓参百回", ["100"]), ("直参千人", ["1000"]), ("推参百回", ["100"]), ("見参百回", ["100"]),
    ("不参百名", ["100"]), ("代参百回", ["100"]), ("帰参百日", ["100"]), ("遅参百回", ["100"]),
    ("仏参百回", ["100"]), ("衆参百人", ["100"]),
])
def test_ja_ten_and_san_words(text, values):
    assert [v for _, v in read(text, "ja")] == values


def test_ja_ordinals_stop_below_kei():
    text = spell("9999999999999999", "ja", form=SpokenForm.ORDINAL)[0].text
    assert [m.value for m in tag_numbers(text, "ja")] == ["9999999999999999"]
    with pytest.raises(OutOfRangeError):
        spell("10000000000000000", "ja", form=SpokenForm.ORDINAL)


# a full-width negative or percentage reads no number; a range keeps both numbers
@pytest.mark.parametrize("lang", ["zh", "ja"])
@pytest.mark.parametrize("text, values", [
    ("－５", []), ("－５度", []), ("−５", []), ("-５", []), ("－１．５", []), ("５％", []), ("５%", []),
    ("５０％オフ", []), ("５－１０人", ["5", "10"]), ("２０１９－２０２０年", ["2019", "2020"]),
])
def test_full_width_sign_and_percent(lang, text, values):
    assert [v for _, v in read(text, lang)] == values


# 兆 and 京 count a digit string of any length, with or without decimals: digits x 10^12 and digits x 10^16
@pytest.mark.parametrize("lang, text, mentions", [
    ("ja", "予算は1.5兆円です。", [("1.5兆", "1500000000000")]), ("ja", "0.5兆円", [("0.5兆", "500000000000")]),
    ("ja", "10兆円", [("10兆", "10000000000000")]), ("ja", "約105兆", [("105兆", "105000000000000")]),
    ("ja", "1,200兆円", [("1,200兆", "1200000000000000")]), ("ja", "１．５兆円", [("１．５兆", "1500000000000")]),
    ("ja", "10兆2000億円", [("10兆2000億", "10200000000000")]), ("ja", "2京", [("2京", "20000000000000000")]),
    ("ja", "10京", [("10京", "100000000000000000")]), ("ja", "1.5京円", [("1.5京", "15000000000000000")]),
    ("ja", "1京2000兆円", [("1京2000兆", "12000000000000000")]),
    ("ja", "100兆分の1", [("100兆分の1", "0.00000000000001")]),
    ("zh", "1.5兆元", [("1.5兆", "1500000000000")]), ("zh", "10兆美元", [("10兆", "10000000000000")]),
    ("zh", "1.5京元", [("1.5京", "15000000000000000")]), ("zh", "2京", [("2京", "20000000000000000")]),
    ("zh", "1京2000兆元", [("1京2000兆", "12000000000000000")]),
])
def test_a_digit_string_counts_cho_and_kei(lang, text, mentions):
    assert read(text, lang) == mentions


# digits do not turn a word that starts with 兆 or 京 into a scale word
@pytest.mark.parametrize("lang, text, values", [
    ("ja", "10兆候", ["10"]), ("ja", "2京橋", ["2"]), ("ja", "国道2京", ["2"]), ("ja", "2020京都", ["2020"]),
    ("ja", "10京都府", ["10"]), ("ja", "2020京阪", ["2020"]),
    ("zh", "1.5兆瓦", ["1.5"]), ("zh", "100兆宽带", ["100"]), ("zh", "2020京城", ["2020"]),
    ("zh", "周三15次", ["15"]),
])
def test_digits_before_a_word_that_starts_with_cho_or_kei(lang, text, values):
    assert [v for _, v in read(text, lang)] == values
