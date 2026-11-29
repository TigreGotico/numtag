# Chinese

<!-- agent-hint
covers: What numtag reads and writes in Chinese: the Han numerals, the words that hold a numeral and name no number, and the sources for each.
source: numtag/lexicon/zh.json, tests/test_grammar_zh.py
generated: no
verify: python -c "from numtag import spell, tag_numbers; assert spell('105', 'zh')[0].text == '一百零五'; assert tag_numbers('一百零五天', 'zh')[0].value == '105'"
see: index.md, ja.md, ../lexicon-format.md
-->

The `zh` lexicon reads Chinese numbers written in Han numerals and in digits. Chinese writes no space between words, so the lexicon sets `word_spaces` to `false`: the tokenizer cuts each run of characters at the number words, and every other character is a word of its own. The tags `zh`, `zh-CN`, `zh-TW`, `zh-Hans` and `zh-Hant` read this lexicon. `yue` (Cantonese) reads no lexicon. The lexicon also has a writer: `spell("2026", "zh")` gives "二千零二十六".

## Words

| Class | Words | Source |
|---|---|---|
| Digits | "〇" and "零" (0), "一" to "九" (1 to 9), "两" and "兩" (2) | CLDR 47 RBNF `zh`, `%spellout-numbering` and `%spellout-cardinal`. "两" from `%spellout-cardinal-alternate2`, "兩" from `zh_Hant` |
| Tens | "十" alone or after a digit: "十二" is 12, "二十五" is 25 | CLDR 47 RBNF `zh`: "10: 十[→→];", "20: ←←十[→→];" |
| Places | "百" (100), "千" (1000), "万" and "萬" (10^4), "亿" and "億" (10^8) | CLDR 47 RBNF `zh`, `%spellout-cardinal`. The Traditional forms from `zh_Hant` |
| Gap mark | "零" or "〇" where a place is empty: "一百零五" is 105, "一千零五十" is 1050 | CLDR 47 RBNF `zh`, `%%cardinal3`: "1: 零=%spellout-numbering=;" |
| Ordinals | "第" before a number: "第三" is 3rd, "第3" is 3rd | CLDR 47 RBNF `zh`: "0: 第=%spellout-numbering=;" |
| Minus | "负" | CLDR 47 RBNF `zh`: "-x: 负→→;" |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("我们的新书发布会定在三天后举行。", "zh")]
[('三', '3')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("第一百零五位客人", "zh")]
[('第一百零五', '105', 'ordinal')]
```

A word that holds a numeral and names no number reads nothing. The lexicon lists these words in `unspaced_word`: "一共" (altogether), "一起" (together), "一下", "一点儿", "一直", "一定", "一样", "一般", "一些", "一切", "一边", and the weekdays "星期一" to "星期六" and "礼拜一" to "礼拜六".

"十分" (very) reads no number, except after the hour word "点": "三点十分" holds 3 and 10.

```python
>>> [(m.text, m.value) for m in tag_numbers("我们一起去，一共十二万三千元。", "zh")]
[('十二万三千', '123000')]
```

## Limits

- A lone digit after a place word of 100 or more takes the next lower place: "一百五" is 150, "五万五" is 55000 and "一万一千五" is 11500. With "零" the digit is units: "一百零五" is 105.
- "点" is also the hour word, so numtag reads no decimal: "三点五" is 3 and 5.
- numtag reads no "兆" (10^12) and no "京" (10^16). The writer writes numbers below 10^12.
- The financial numerals ("壹", "贰", "拾", "佰", "仟") read no number.
- The words of `unspaced_word` are glosses after CC-CEDICT, with no saved copy quoted. They are marked SILVER in the lexicon.

---
[← Iberian languages and Occitan](ibero.md) · [Home](../index.md) · [Japanese →](ja.md)
