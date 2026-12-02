"""Chinese grammar rules: Han numerals in text with no spaces.

The cases come from the chronologia tests of its own Han numeral fold
(chronologia origin/dev, test/test_numfold_han.py, test/test_offset_cjk.py,
test/test_segment_cjk.py and test/test_named_day_cjk.py). The comment above
each group names the chronologia file and test. Each expected value is the
plain arithmetic of the CLDR 47 rbnf rules (common/rbnf/zh.xml), worked out
by hand; sources are in numtag/lexicon/zh.json.
"""
import pytest
from helpers import read
from numtag import tag_numbers

C, O = "cardinal", "ordinal"


def zh(text: str) -> list[tuple[str, str, str]]:
    return read(text, "zh")


def spans(text: str) -> list[tuple[str, str, tuple[int, int]]]:
    from numtag import tag_numbers
    return [(m.text, m.value, m.char_span) for m in tag_numbers(text, "zh")]


# test_numfold_han.py, test_zh_reads_cldr_spelling (the dict ZH)
ZH = {"〇": "0", "零": "0", "一": "1", "九": "9", "十": "10", "十二": "12",  # 10 + 2
      "二十": "20", "二十五": "25", "九十九": "99",  # 2x10; 2x10+5; 9x10+9
      "一百": "100", "一百〇五": "105", "一百零五": "105",  # 100 + 0 + 5
      "一百一十": "110", "一百一十二": "112", "三百": "300",  # 100+1x10; 100+10+2; 3x100
      "一千": "1000", "三千": "3000", "一千零五": "1005", "一千零一十": "1010",  # 1000+5; 1000+10
      "一千零五十": "1050", "一千一百": "1100", "两": "2",  # 1000+5x10; 1000+100
      "一万": "10000", "一万零五": "10005", "十二万": "120000",  # 10^4+5; (10+2)x10^4
      "二千零二十六": "2026"}  # 2x1000 + 2x10 + 6


@pytest.mark.parametrize("text,value", ZH.items())
def test_reads_cldr_spelling(text, value):
    assert zh(text) == [(text, value, C)]


# test_numfold_han.py, test_zh_refuses_other_spelling (the list ZH_NO): no
# mention covers the whole text.
ZH_NO = ["十十", "百", "一千五十", "二两", "零五", "一二", "五十零"]
# These read, with the value of their plain arithmetic.
ZH_NO_READ = {
    "一十二": "CLDR writes 12 as 十二; numtag also reads 一十二 as 12 (1x10 + 2).",
    "千": "CLDR writes 1000 as 一千; numtag also reads a lone 千 as 1000.",
    "一百十": "CLDR writes 110 as 一百一十; numtag also reads 一百十 as 110.",
    "两百": "CLDR zh spellout-cardinal-alternate2 writes 200 as 两百 (\"2: 两;\", \"100: ←←百\"), so numtag reads 200.",
    "万": "CLDR writes 10000 as 一万; numtag also reads a lone 万 as 10000.",
    "一百五": "CLDR writes 150 as 一百五十; numtag also reads the short form 一百五 as 150 (last_place_abbreviated).",
}


def whole(text: str) -> bool:
    return any(m[0] == text for m in zh(text))


@pytest.mark.parametrize("text", ZH_NO)
def test_other_spelling_is_no_whole_number(text):
    assert not whole(text)


@pytest.mark.parametrize("text", [pytest.param(text, marks=pytest.mark.xfail(strict=True, raises=AssertionError,
                                                                           reason=reason))
                                  for text, reason in ZH_NO_READ.items()])
def test_other_spelling_that_reads(text):
    assert not whole(text)


def spell(n: int, zero: str = "〇") -> str:
    """The CLDR 47 zh spelling of ``0 <= n < 10**8``: chronologia's
    numfold_zh.spell, an implementation of the rbnf rules apart from numtag."""
    digits = "〇一二三四五六七八九"
    if n < 10:
        return zero if n == 0 else digits[n]
    if n < 20:
        return "十" + (digits[n - 10] if n > 10 else "")
    if n < 100:
        return digits[n // 10] + "十" + (digits[n % 10] if n % 10 else "")
    for place, word in ((10000, "万"), (1000, "千"), (100, "百")):
        if n >= place:
            head, rest = divmod(n, place)
            out = spell(head, zero) + word
            if not rest:
                return out
            if rest < place // 10:
                out += zero
                if 10 <= rest < 20:
                    out += "一"
            elif place == 100 and rest < 20:
                out += "一"
            return out + spell(rest, zero)
    raise AssertionError(n)


# test_numfold_han.py, test_spell_and_read_agree
SAMPLE = list(range(0, 3000)) + [10 ** k + d for k in range(4, 8) for d in (0, 5, 10, 105, 1010)]


@pytest.mark.parametrize("zero", ["〇", "零"])
def test_every_cldr_spelling_reads_back(zero):
    wrong = [(n, spell(n, zero), zh(spell(n, zero))) for n in SAMPLE
             if zh(spell(n, zero)) != [(spell(n, zero), str(n), C)]]
    assert wrong == []


# test_numfold_han.py, test_zh_numeral_before_unit_folds_with_offsets
def test_numeral_in_unspaced_text_has_its_span():
    # 100 + 0 + 5 = 105, characters 2 to 6 of 我们一百零五天
    assert spans("我们一百零五天") == [("一百零五", "105", (2, 6))]


# test_numfold_han.py, test_zh_liang_before_measure_word and
# test_shipped_hook_folds_before_the_day_unit
def test_liang_and_day_unit():
    assert spans("两个") == [("两", "2", (0, 1))]
    assert spans("一百零五天") == [("一百零五", "105", (0, 4))]


# test_numfold_han.py, test_zh_words_never_fold
@pytest.mark.parametrize("text", ["一共", "一起", "一下", "一点儿", "十分", "我们一起去", "十分好"])
def test_words_with_a_numeral_read_nothing(text):
    assert zh(text) == []


# Words that hold 一, 万 or 千 as no count; 万一 'in case' still reads inside a numeral.
@pytest.mark.parametrize("text", ["国家统一了", "萬一下雨怎么办", "万一下雨", "中国万岁", "千万别去", "千萬不要忘记"])
def test_more_words_with_a_numeral_read_nothing(text):
    assert zh(text) == []


@pytest.mark.parametrize("text,value", [("一万一千人", "11000"), ("三万一千", "31000"),  # 10^4+1000; 3x10^4+1000
                                        ("三千万人", "30000000"), ("千万人", "10000000")])  # 3000x10^4; 1000x10^4
def test_numeral_around_a_blocked_word(text, value):
    assert [v for _, v, _ in zh(text)] == [value]


# test_numfold_han.py, test_zh_yi_dian_folds_but_yi_dian_er_does_not
def test_yi_dian_reads_but_yi_dian_er_does_not():
    assert spans("一点") == [("一", "1", (0, 1))]
    assert zh("一点儿") == []


# test_numfold_han.py, test_scan_numeral_run_is_one_word_and_stops_at_a_surface:
# chronologia cuts 二十一月 as 二十 and 一月 only with a test dictionary that
# holds 一月; its zh locale has no month word, so the run is one numeral.
def test_numeral_run_before_month_is_one_number():
    # 2x10 + 1 = 21
    assert spans("二十一月") == [("二十一", "21", (0, 3))]
    assert spans("甲二十五乙") == [("二十五", "25", (1, 4))]


# 十分 is "very"; after the hour word 点 it is ten minutes.
def test_shi_fen_after_the_hour_word():
    assert spans("三点十分") == [("三", "3", (0, 1)), ("十", "10", (2, 3))]


# test_offset_cjk.py, test_counted_day_offset and test_counted_hour_offset (READS)
OFFSETS = [
    ("我们的读书会定在两天后举行，记得提前把那本小说读完哦。", [("两", "2", (8, 9))]),
    ("我们的新书发布会定在三天后举行，欢迎大家到时候来捧场。", [("三", "3", (10, 11))]),
    ("四天后我们全家要去海边看望外婆。", [("四", "4", (0, 1))]),
    ("我们小区的游泳池五天后就要重新开放了，孩子们都特别期待。", [("五", "5", (8, 9))]),
    ("两天后，我们小区的游泳池就要重新开放了。", [("两", "2", (0, 1))]),
    ("五天前他来了", [("五", "5", (0, 1))]),
    ("十五天后见", [("十五", "15", (0, 2))]),  # 10 + 5
    ("3天后见", [("3", "3", (0, 1))]),
    ("我们3天后见，好吗？", [("3", "3", (2, 3))]),
    ("三天后天气很好", [("三", "3", (0, 1))]),
    ("两天后天就晴了", [("两", "2", (0, 1))]),
    ("三小时后见", [("三", "3", (0, 1))]),
    ("两小时前他来了", [("两", "2", (0, 1))]),
]


@pytest.mark.parametrize("text,found", OFFSETS)
def test_count_before_a_unit(text, found):
    assert spans(text) == found


# test_offset_cjk.py, test_count_without_marker_reads_nothing (TRAPS): the
# numeral reading in each; the offset is chronologia's.
TRAPS = [
    ("他一天到晚都在工作", [("一", "1", (1, 2))]),
    ("我等了三天", [("三", "3", (3, 4))]),
    ("天气很好", []),
    ("二十五日", [("二十五", "25", (0, 3))]),  # 2x10 + 5
    ("十分好", []),
    ("五天以后出发", [("五", "5", (0, 1))]),
    ("后来他走了", []),
    ("这三天后来他一直在家", [("三", "3", (1, 2))]),
]


@pytest.mark.parametrize("text,found", TRAPS)
def test_numerals_in_offset_traps(text, found):
    assert spans(text) == found


# test_offset_cjk.py, TRAPS 第三天后, 第三天后他走了 and 第3天后: 第 makes an ordinal
@pytest.mark.parametrize("text,words", [("第三天后", "第三"), ("第三天后他走了", "第三"), ("第3天后", "第3")])
def test_di_makes_an_ordinal(text, words):
    assert zh(text) == [(words, "3", O)]


def test_di_before_a_long_numeral():
    # 100 + 0 + 5 = 105
    assert zh("第一百零五") == [("第一百零五", "105", O)]


# test_named_day_cjk.py (READS and TRAPS) and test_segment_cjk.py,
# test_extract_reads_nothing_yet and test_weekday_is_one_token_and_binds_nothing
@pytest.mark.parametrize("text", [
    "我们明天要去公园野餐，记得带上防晒霜。", "后天见", "今天天气很好", "昨天他来了", "前天他来了",
    "大后天见", "大前天他来了", "你也有今天", "春节快乐", "我们星期三见面吧"])
def test_day_words_hold_no_number(text):
    assert zh(text) == []


def test_count_before_a_day_word():
    # test_named_day_cjk.py TRAPS: 后天性 is "acquired"; 一种 is "one kind"
    assert spans("这是一种后天性疾病") == [("一", "1", (2, 3))]


def test_digits_before_the_hour_word():
    assert spans("下午3点见") == [("3", "3", (2, 3))]


# A lone digit after a place word of 100 or more takes the next lower place;
# with 零 it is units.
@pytest.mark.parametrize("text,found", [
    ("一百五", [("一百五", "150", (0, 3))]),  # 100 + 5x10
    ("五万五", [("五万五", "55000", (0, 3))]),  # 5x10^4 + 5x1000
    ("两万五", [("两万五", "25000", (0, 3))]),  # 2x10^4 + 5x1000
    ("一万一千五", [("一万一千五", "11500", (0, 5))]),  # 10^4 + 1000 + 5x100
    ("三千二", [("三千二", "3200", (0, 3))]),  # 3x1000 + 2x100
    ("一百零五", [("一百零五", "105", (0, 4))]),  # 100 + 0 + 5
    ("一万零五", [("一万零五", "10005", (0, 4))]),  # 10^4 + 0 + 5
])
def test_lone_last_digit_takes_the_next_lower_place(text, found):
    assert spans(text) == found


@pytest.mark.parametrize("text, parts", [
    ("三百五", [("三百五", "350")]),  # 3x100 + 5x10
    ("一百一", [("一百一", "110")]),  # 100 + 1x10
    ("两千三", [("两", "2"), ("千", "1000"), ("三", "300")]),  # 三 stands for 3x100
    ("一万五", [("一", "1"), ("万", "10000"), ("五", "5000")]),  # 五 stands for 5x1000
])
def test_lone_last_digit_part_takes_the_next_lower_place(text, parts):
    [mention] = tag_numbers(text, "zh")
    assert [(p.text, p.value) for p in mention.parts] == parts


def test_large_numbers():
    # (10+2)x10^4 + 3x1000 = 123000; 3x1000 x 10^4 = 30000000; 10^8 + 5
    assert zh("十二万三千") == [("十二万三千", "123000", C)]
    assert zh("三千万") == [("三千万", "30000000", C)]
    assert zh("一亿零五") == [("一亿零五", "100000005", C)]
    # CLDR %%cardinal5 "10000: =%spellout-cardinal=;": no 零 after 亿 before a rest of 10^4 or more
    # 10^8 + (100 + 7) x 10^4 = 101070000
    assert zh("一亿一百零七万") == [("一亿一百零七万", "101070000", C)]


def test_traditional_forms():
    # zh_Hant: 兩 is 2; 3 x 10^4 = 30000
    assert zh("兩個") == [("兩", "2", C)]
    assert zh("三萬") == [("三萬", "30000", C)]


def test_language_tags():
    from numtag import UnsupportedLanguageError
    # 3 x 10^4 = 30000 in every Chinese tag that numtag reads
    for tag in ("zh-CN", "zh-TW", "zh-Hans", "zh-Hant"):
        assert read("三萬", tag) == [("三萬", "30000", C)]
    # CLDR 47 has its own rbnf/yue.xml (Traditional characters, 點 for the
    # decimal); no source says the numerals are the same, so yue reads no lexicon
    with pytest.raises(UnsupportedLanguageError):
        read("三", "yue")


# test_weekday_cjk.py, test_weekday (READS), test_weekday_trap_reads_nothing
# (TRAPS) and test_mashang_is_no_last_week_marker: the Han digit of a weekday
# name 星期X or 礼拜X names a day, not a count, so no number reads.
WEEKDAY_NO_NUMBER = [
    "我们公司的新咖啡机星期三终于要装好了。", "星期天见", "星期日见", "星期二开会", "星期一开会", "下周日开会",
    "本周日开会", "这个星期三我们部门要搬到新办公楼去。", "这个星期天晚上我们去看电影。", "下星期三开会",
    "上星期三他来了", "本星期三开会", "周先生来了", "周总理", "这星期四我们去爬山", "晚上周", "上周星期一他来了",
    "下周星期三开会", "本周星期五开会", "马上星期一了"]


@pytest.mark.parametrize("text", WEEKDAY_NO_NUMBER)
def test_weekday_word_holds_no_number(text):
    assert zh(text) == []


# test_weekday_cjk.py, READS, TRAPS and test_mashang_is_no_last_week_marker:
# 周一 to 周六 are the CLDR zh abbreviated weekday names, but numtag reads
# their digit as a count only before the classifier 次 (issue #490).
WEEKDAY_ABBREVIATED = [
    "我们小区周三要停水，记得提前多接几桶水备着。", "图书馆下周一终于要重新开放了。", "下周三开会", "本周三开会",
    "本周一开会了", "上周五他来了", "上周一他来了", "这周四我们部门要去郊外爬山。", "这个周三开会", "马上周一了"]


@pytest.mark.parametrize("text", WEEKDAY_ABBREVIATED)
def test_abbreviated_weekday_holds_no_number(text):
    assert zh(text) == []


# Issue #490: a count before 次 after a week word reads; 3 times a week.
def test_count_after_zhou_reads():
    assert zh("每周三次") == [("三", "3", C)]


def test_count_after_xingqi_reads():
    assert zh("每星期三次") == [("三", "3", C)]


@pytest.mark.parametrize("text", ["每礼拜三次", "每週三次", "周三次"])
def test_count_before_ci_after_any_week_word_reads(text):
    assert zh(text) == [("三", "3", C)]


@pytest.mark.parametrize("text", ["周三回家", "星期三回来", "每周三开会", "週五見"])
def test_weekday_with_no_count_after_holds_no_number(text):
    assert zh(text) == []


@pytest.mark.parametrize("text, number, value", [
    ("每周三十次", "三十", "30"), ("星期三十次", "三十", "30"), ("周三十五次", "三十五", "35"), ("每周三百次", "三百", "300")])
def test_numeral_after_week_word_continues_the_count(text, number, value):
    assert zh(text) == [(number, value, C)]


@pytest.mark.parametrize("text", ["星期三次要", "星期三次日", "礼拜三次序", "周三次日"])
def test_word_that_starts_with_ci_after_weekday_holds_no_number(text):
    assert zh(text) == []


# Issue #495: a numeral that cannot follow the day digit starts the count, and
# the day stays whole; 十 and 几 continue the digit.
@pytest.mark.parametrize("text, expected", [
    ("星期二两次", [("两", "2", C)]), ("星期三一次", [("一", "1", C)]), ("周三两次", [("两", "2", C)]),
    ("礼拜五兩次", [("兩", "2", C)]), ("周三一千次", [("一千", "1000", C)]), ("周三几次", []),
    ("每周三十几次", [("三十", "30", C)]), ("每周三次", [("三", "3", C)]), ("每周三百次", [("三百", "300", C)])])
def test_count_that_cannot_continue_the_day_digit(text, expected):
    assert zh(text) == expected


# Issue #500: no digit from 二 to 九 continues the day digit, so the day stays
# whole; 〇 and 零 stay out, as 三〇 is a digit-by-digit year form.
@pytest.mark.parametrize("text, expected", [
    ("周三二十次", [("二十", "20", C)]), ("周三三次", [("三", "3", C)]), ("周三六次", [("六", "6", C)]),
    ("周三九次", [("九", "9", C)]), ("周一三次", [("三", "3", C)]), ("周一二十次", [("二十", "20", C)]),
    ("周四四次", [("四", "4", C)]), ("周三四十次", [("四十", "40", C)]), ("周日二十次", [("二十", "20", C)]),
    ("周三十次", [("三十", "30", C)]), ("周三十五次", [("三十五", "35", C)]), ("周三次", [("三", "3", C)]),
    ("每周两千次", [("两千", "2000", C)]), ("周三九点开会", [("九", "9", C)])])
def test_digit_that_cannot_continue_the_day_digit(text, expected):
    assert zh(text) == expected


# Issue #500: two neighbour digits before 次 are an approximate count, which the
# tagger reads as two numbers; after a weekday they read the same as alone.
@pytest.mark.parametrize("text, alone", [("每周三四次", "三四次"), ("每周三五次", "三五次"), ("周四五次", "四五次"), ("星期一二次", "一二次")])
def test_neighbour_digits_after_weekday_read_like_standalone(text, alone):
    assert zh(alone) == [(alone[0], _DIGIT[alone[0]], C), (alone[1], _DIGIT[alone[1]], C)]
    assert zh(text) == zh(alone)


_DIGIT = dict(zip("一二三四五六七八九", "123456789"))


def test_approximate_count_after_week_word_reads_like_standalone():
    assert zh("每周三十几次") == zh("三十几次")


def test_hour_after_weekday_is_no_count():
    assert zh("下周三十点开会") == [("十", "10", C)]


# A numeral after a weekday continues a count only when the run ends in 次.
@pytest.mark.parametrize("text, expected", [
    ("星期三八点", [("八", "8", C)]), ("星期二五点钟", [("五", "5", C)]), ("礼拜三四月", [("四", "4", C)]),
    ("周三九点开会", [("九", "9", C)]), ("周五两点", [("两", "2", C)]), ("周一三点半", [("三", "3", C)]),
    ("周三三天后", [("三", "3", C)]), ("周三两个人", [("两", "2", C)]), ("周三五个学生", [("五", "5", C)]),
    ("周三二十号", [("二十", "20", C)]), ("每周两千次", [("两千", "2000", C)]),
    # 三五 is no number, so the run reads 3 and 5; "5 times on Wednesdays" is
    # also a reading, and the mechanism gives the one that dev gives.
    ("每周三五次", [("三", "3", C), ("五", "5", C)])])
def test_numeral_after_weekday_without_ci(text, expected):
    assert zh(text) == expected


def test_yizao_after_weekday_reads_only_its_own_numeral():
    # 一早 "early morning" reading 1 is a separate unspaced_word gap.
    assert [m[1] for m in zh("周三一早")] == ["1"]



# A bare 百 reads only after a cue of cued_number: before a scale word or
# 余/多, or after 数/上/几. Attested rows from UD_Chinese-GSDSimp (master
# b79a1c2f, CC BY-SA 4.0): train-s1332, train-s597, train-s440. Values:
# 百 = 100; 百亿 = 100 x 10^8; 百万 = 100 x 10^4.
@pytest.mark.parametrize("text, expected", [
    ("连坐者达百余人", [("百", "100", C)]),
    ("总预算超过百亿美元", [("百亿", "10000000000", C)]),
    ("百万的坦克雄师", [("百万", "1000000", C)]),
    ("数百个", [("百", "100", C)]),
    ("上百个", [("百", "100", C)])])
def test_cued_bare_bai_reads_100(text, expected):
    assert zh(text) == expected


# With no cue, 百 is part of a word and reads nothing; 百分之 is a fraction
# marker, so only 58 reads.
@pytest.mark.parametrize("text, expected", [
    ("老百姓", []), ("百姓", []), ("百货", []), ("百度", []), ("百合", []),
    ("百分比", []), ("百家", []), ("百花齐放", []), ("千百", [("千", "1000", C)]),
    ("百分之五十八", [("五十八", "58", C)])])
def test_uncued_bai_is_no_count(text, expected):
    assert zh(text) == expected


# An Arabic digit counts the 百 after it, as a numeral word does. Rows from
# UD_Chinese-GSDSimp (master b79a1c2f, CC BY-SA 4.0): train-s2525 and
# train-s783. Values: 4百万 = 4 x 100 x 10^4; 6百万 = 6 x 100 x 10^4;
# 1亿7千6百万 = (1 x 10^4 + 7 x 1000 + 6 x 100) x 10^4; 3亿5千3百万 =
# (3 x 10^4 + 5 x 1000 + 3 x 100) x 10^4; 7千6百 = 7 x 1000 + 6 x 100.
@pytest.mark.parametrize("text, expected", [
    ("列斯联开价4百万镑但摩纳哥要求6百万镑。", [("4百万", "4000000", C), ("6百万", "6000000", C)]),
    ("缔造了1亿7千6百万美元的美国国内票房与3亿5千3百万美元的全球票房",
     [("1亿7千6百万", "176000000", C), ("3亿5千3百万", "353000000", C)]),
    ("3百", [("3百", "300", C)]),
    ("7千6百", [("7千6百", "7600", C)])])
def test_digit_counts_bai(text, expected):
    assert zh(text) == expected


# train-s2180 "该车在10年间销售了3百多万辆": 3百多万 is "more than 3 x 100 x
# 10^4". zh reads no approximate 多 inside a number, also not in 三百多万.
@pytest.mark.xfail(strict=True, reason="zh reads no approximate 多 between 百 and 万")
def test_digit_bai_duo_wan_is_approximate_3000000():
    assert [m[:2] for m in zh("该车在10年间销售了3百多万辆。")] == [("10", "10"), ("3百多万", "3000000")]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#506: a spaced 一 before 百 reads 100")
def test_zh_a_spaced_yi_before_bai_is_one_hundred():
    # 1 x 100 = 100
    assert read("一 百", "zh") == [("一 百", "100", C)]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#509: digits mixed with 百 and 十 read as one number")
def test_zh_digits_mixed_with_bai_and_shi_are_one_number():
    # 4 x 100 + 5 x 10 = 450
    assert read("4百5十", "zh") == [("4百5十", "450", C)]
