"""Japanese grammar rules: Han numerals in text with no spaces.

The cases come from the chronologia tests of its own Han numeral fold
(chronologia origin/dev, test/test_numfold_han.py, test/test_offset_cjk.py,
test/test_segment_cjk.py and test/test_named_day_cjk.py). The comment above
each group names the chronologia file and test. Each expected value is the
plain arithmetic of the CLDR 47 rbnf rules (common/rbnf/ja.xml), worked out
by hand; sources are in numtag/lexicon/ja.json.
"""
import pytest
from helpers import read

C, O = "cardinal", "ordinal"


def ja(text: str) -> list[tuple[str, str, str]]:
    return read(text, "ja")


def spans(text: str) -> list[tuple[str, str, tuple[int, int]]]:
    from numtag import tag_numbers
    return [(m.text, m.value, m.char_span) for m in tag_numbers(text, "ja")]


# test_numfold_han.py, test_ja_reads_cldr_spelling (the dict JA)
JA = {"〇": "0", "一": "1", "十": "10", "十二": "12", "二十五": "25",  # 10+2; 2x10+5
      "百": "100", "百五": "105", "百十": "110", "三百": "300",  # 100+5; 100+10; 3x100
      "千": "1000", "千十": "1010", "三千": "3000",  # 1000+10; 3x1000
      "一万": "10000", "十二万": "120000", "二千二十六": "2026"}  # (10+2)x10^4; 2x1000+2x10+6


@pytest.mark.parametrize("text,value", JA.items())
def test_reads_cldr_spelling(text, value):
    assert ja(text) == [(text, value, C)]


# test_numfold_han.py, test_ja_refuses_other_spelling (the list JA_NO): no
# mention covers the whole text.
JA_NO = ["一百零五", "百〇五", "两", "十十"]
# These read, with the value of their plain arithmetic.
JA_NO_READ = {
    "一十": "CLDR writes 10 as 十; numtag also reads 一十 as 10.",
    "一百": "CLDR writes 100 as 百; numtag also reads 一百 as 100.",
    "一千": "CLDR writes 1000 as 千; numtag also reads 一千 as 1000.",
    "万": "CLDR writes 10000 as 一万; numtag also reads a lone 万 as 10000.",
    "零": "CLDR ja spellout-cardinal-financial writes 0 as 零 (\"0: 零;\"), so numtag reads 0.",
}


def whole(text: str) -> bool:
    return any(m[0] == text for m in ja(text))


@pytest.mark.parametrize("text", JA_NO)
def test_other_spelling_is_no_whole_number(text):
    assert not whole(text)


@pytest.mark.parametrize("text", [pytest.param(text, marks=pytest.mark.xfail(strict=True, raises=AssertionError,
                                                                           reason=reason))
                                  for text, reason in JA_NO_READ.items()])
def test_other_spelling_that_reads(text):
    assert not whole(text)


def spell(n: int) -> str:
    """The CLDR 47 ja spelling of ``0 <= n < 10**8``: chronologia's
    numfold_ja.spell, an implementation of the rbnf rules apart from numtag."""
    digits = "〇一二三四五六七八九"
    if n < 10:
        return digits[n]
    head, rest = divmod(n, 10000) if n >= 10000 else (0, n)
    out = spell(head) + "万" if head else ""
    for place, word in ((1000, "千"), (100, "百"), (10, "十")):
        count, rest = divmod(rest, place)
        if count:
            out += (digits[count] if count > 1 else "") + word
    return out + (digits[rest] if rest else "")


# test_numfold_han.py, test_spell_and_read_agree
SAMPLE = list(range(0, 3000)) + [10 ** k + d for k in range(4, 8) for d in (0, 5, 10, 105, 1010)]


def test_every_cldr_spelling_reads_back():
    wrong = [(n, spell(n), ja(spell(n))) for n in SAMPLE if ja(spell(n)) != [(spell(n), str(n), C)]]
    assert wrong == []


# test_numfold_han.py, test_ja_numeral_before_unit_folds
def test_numeral_before_the_day_unit():
    # 2x10 + 5 = 25
    assert spans("二十五日") == [("二十五", "25", (0, 3))]


# test_numfold_han.py, test_ja_words_never_fold
# Japanese writes no zero mark, so a lone digit after a place word is units (CLDR ja.xml).
@pytest.mark.parametrize("text,value", [("百五", "105"), ("一万五", "10005")])  # 100+5; 10^4+5
def test_lone_last_digit_is_units(text, value):
    assert [v for _, v, _ in ja(text)] == [value]


@pytest.mark.parametrize("text", ["十分", "一緒", "万一の場合", "国を統一した", "万歳", "一生懸命働く"])
def test_words_with_a_numeral_read_nothing(text):
    assert ja(text) == []


# 十分 is "enough"; after the hour word 時 it is ten minutes.
def test_ju_fun_after_the_hour_word():
    assert spans("3時十分") == [("3", "3", (0, 1)), ("十", "10", (2, 3))]


# test_offset_cjk.py, test_counted_day_offset and test_counted_hour_offset (READS)
OFFSETS = [
    ("三日後に新しい図書館がついに開館するそうです。", [("三", "3", (0, 1))]),
    ("借りた本の返却期限は四日後だから、急いで読み終えなきゃ。", [("四", "4", (10, 11))]),
    ("六日後に、弟がようやく留学先から帰ってくるんだ。", [("六", "6", (0, 1))]),
    ("3 日後に会いましょう", [("3", "3", (0, 1))]),
    ("3日後に会いましょう", [("3", "3", (0, 1))]),
    ("五日前に会った", [("五", "5", (0, 1))]),
    ("一日後に会いましょう", [("一", "1", (0, 1))]),
    ("三日後日本へ帰る", [("三", "3", (0, 1))]),
    ("二時間後に会いましょう", [("二", "2", (0, 1))]),
    ("五時間前に会った", [("五", "5", (0, 1))]),
]


@pytest.mark.parametrize("text,found", OFFSETS)
def test_count_before_a_unit(text, found):
    assert spans(text) == found


# test_offset_cjk.py, test_count_without_marker_reads_nothing (TRAPS): the
# numeral reading in each; the offset is chronologia's.
TRAPS = [
    ("二十五日に会いましょう", [("二十五", "25", (0, 3))]),  # 2x10 + 5
    ("一日に会いましょう", [("一", "1", (0, 1))]),
    ("一日中雨でした", [("一", "1", (0, 1))]),
    ("日本へ行きます", []),
    ("星期日", []),
    ("時間がない", []),
    ("十分です", []),
]


@pytest.mark.parametrize("text,found", TRAPS)
def test_numerals_in_offset_traps(text, found):
    assert spans(text) == found


# test_offset_cjk.py, TRAPS 第三日後: 第 makes an ordinal
def test_dai_makes_an_ordinal():
    assert ja("第三日後") == [("第三", "3", O)]


# test_named_day_cjk.py (READS and TRAPS) and test_segment_cjk.py,
# test_extract_reads_nothing_yet and test_weekday_is_one_token_and_binds_nothing
@pytest.mark.parametrize("text", [
    "明日は駅前の小さな本屋でサイン会が開かれるらしいよ。", "明後日会いましょう", "今日は雨です",
    "昨日は雨でした", "一昨日は雨でした", "一昨日来た", "今日日の若者は忙しい", "明日香", "明日香さんに会った",
    "明日葉", "一昨日来い", "一昨日来やがれ", "一昨日きやがれ", "昨日今日の話ではない",
    "来週の月曜日に会いましょう。", "水曜日に会いましょう"])
def test_day_words_hold_no_number(text):
    assert ja(text) == []


def test_digit_date():
    assert spans("2017年6月27日") == [("2017", "2017", (0, 4)), ("6", "6", (5, 6)), ("27", "27", (7, 9))]


def test_large_numbers():
    # (10+2)x10^4 + 3x1000 = 123000; 3x1000 x 10^4 = 30000000; 10^8 + 5
    assert ja("十二万三千") == [("十二万三千", "123000", C)]
    assert ja("三千万") == [("三千万", "30000000", C)]
    assert ja("一億五") == [("一億五", "100000005", C)]


# test_weekday_cjk.py, test_weekday (READS) and
# test_weekday_trap_reads_nothing (TRAPS): ja weekday names X曜日 hold no Han
# digit, and 今週, 来週, 先週 and 今度 hold no number.
@pytest.mark.parametrize("text", [
    "日曜日に会いましょう", "月曜日に会いましょう", "今週の木曜日に、駅前の新しいパン屋がようやく開店するらしいよ。",
    "今週の日曜日は雨でした", "今週の土曜日に会いましょう", "来週の月曜日、駅前に新しいパン屋がようやく開店するらしいよ。",
    "来週の日曜日に会いましょう", "先週の金曜日に会った", "先週の日曜日に会った",
    "今度の土曜日、駅前の広場で小さな夏祭りが開かれるらしいよ。", "駅前の古本屋が今度の水曜日に閉店セールを始めるらしい。",
    "今度の火曜日に会いましょう", "今度の日曜日に行ったら楽しいよ", "先生に会った", "今度引っ越してきた田中です",
    "今度の旅行は楽しかった", "来週", "来週水曜日に会いましょう", "今週木曜日に会いましょう", "先週金曜日に会った",
    "今度の日曜日に行った", "今度の日曜日に行きました", "今度の日曜日は雨でした", "今度の日曜日に本を読んだよ"])
def test_week_words_hold_no_number(text):
    assert ja(text) == []


# test_weekday_cjk.py, TRAPS 週に一回: "once a week", the count 1.
def test_count_in_once_a_week():
    assert spans("週に一回") == [("一", "1", (2, 3))]
