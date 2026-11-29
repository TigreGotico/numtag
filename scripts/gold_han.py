"""Write tests/gold/zh.jsonl and tests/gold/ja.jsonl.

usage: python scripts/gold_han.py tests/gold

The spellings come from the CLDR 47 rbnf rules (scripts/cldr/zh.xml,
scripts/cldr/ja.xml), coded here by hand: zh counts take %spellout-cardinal,
where 零 marks a gap. A zh ordinal is 第 and the same words: English Wikipedia,
Chinese numerals (revision 1382475013), says "Usually 零 is preferred" and spells
205 as 二百零五. Each zh count below 10^4 stands before a measure word, where 2 is
两 (zh.xml %spellout-cardinal-alternate2, "2: 两;"). A larger zh count is a city
population, which takes no measure word, or above 10^8 a sum of money.
This script imports nothing from numtag, so the gold stays independent of the engine.
"""
import json
import random
import sys

DIGITS = "一二三四五六七八九"
PLACES = ((1000, "千"), (100, "百"), (10, "十"), (1, ""))


def zh_group(n: int, first: bool) -> str:
    """One group below 10000. 零 marks an empty place; 一十 is 十 only at the start."""
    text, gap, started = "", False, False
    for place, word in PLACES:
        digit = n // place % 10
        if digit:
            if gap and started:
                text += "零"
            if not (place == 10 and digit == 1 and first and not started):
                text += DIGITS[digit - 1]
            text += word
            started, gap = True, False
        elif started:
            gap = True
    return text


def zh(n: int) -> str:
    text, first, empty_group = "", True, False
    for scale, word in ((10**8, "亿"), (10**4, "万"), (1, "")):
        group = n // scale % 10000
        if group:
            if text and (empty_group or group < 1000):
                text += "零"
            text += zh_group(group, first) + word
            first, empty_group = False, False
        elif text:
            empty_group = True
    return text


def ja_group(n: int) -> str:
    """One group below 10000. No zero mark; 一 drops before 十, 百 and 千."""
    return "".join(("" if digit == 1 and place > 1 else DIGITS[digit - 1]) + word
                   for place, word in PLACES if (digit := n // place % 10))


def ja(n: int) -> str:
    text = ""
    for scale, word in ((10**8, "億"), (10**4, "万"), (1, "")):
        group = n // scale % 10000
        if group:
            text += ("一" if group == 1000 and scale > 1 else "") + ja_group(group) + word
    return text


ZH = ["他买了{}本书。", "教室里有{}个学生。", "我们走了{}公里。", "院子里有{}只猫。", "今年公司卖出{}台电脑。",
      "桌上有{}张纸。", "这本书一共{}页。", "价格是{}元。"]
ZH_LARGE = ((10**8, "这家公司去年的收入是{}元。"), (10**4, "这个城市有{}人。"))
ZH_ORDINAL = ["他得了第{}名。", "这是第{}次会议。", "请看第{}章。"]
JA = ["本が{}冊あります。", "この町には{}人が住んでいます。", "鉛筆が{}本あります。", "値段は{}円です。",
      "今年は車を{}台売りました。", "切手が{}枚あります。"]
JA_ORDINAL = ["第{}回の大会です。", "彼は第{}位でした。", "第{}章を読んでください。"]


def zh_count(n: int) -> str:
    return "两" if n == 2 else zh(n)


def rows(lang, spell, spell_ordinal, cardinal, ordinal_templates, large, seed):
    rnd = random.Random(seed)
    numbers = (list(range(1, 21)) + rnd.sample(range(21, 100), 30) + rnd.sample(range(100, 1000), 30)
               + [rnd.choice(r) for r in [range(1000, 10**4)] * 30 + [range(10**4, 10**8)] * 30
                  + [range(10**8, 10**10)] * 12])
    for i, n in enumerate(numbers):
        ordinal = i % 5 == 4 and n < 1000
        templates = ordinal_templates if ordinal else cardinal
        template = next((t for bound, t in large if n > bound), None) if not ordinal else None
        template = template or templates[i % len(templates)]
        words, before = (spell_ordinal if ordinal else spell)(n), template.split("{}")[0]
        mention = {"start": len(before) - ordinal, "end": len(before) + len(words), "value": str(n),
                   "kind": "ordinal" if ordinal else "cardinal"}
        yield {"text": template.format(words), "mentions": [mention],
               "source": f"arithmetic; spelling per CLDR 47 rbnf {'spellout-ordinal' if ordinal and lang == 'ja' else 'spellout-cardinal'} ({lang}.xml)"
                         + ("; 零 in an ordinal per English Wikipedia, Chinese numerals, rev 1382475013"
                            if ordinal and lang == "zh" else "")}


if __name__ == "__main__":
    for lang, spell, spell_ordinal, cardinal, ordinal, large, seed in (("zh", zh_count, zh, ZH, ZH_ORDINAL, ZH_LARGE, 7),
                                                                 ("ja", ja, ja, JA, JA_ORDINAL, (), 11)):
        with open(f"{sys.argv[1]}/{lang}.jsonl", "w", encoding="utf-8") as f:
            for row in rows(lang, spell, spell_ordinal, cardinal, ordinal, large, seed):
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
