# Japanese

<!-- agent-hint
covers: What numtag reads and writes in Japanese: the Han numerals, the words that hold a numeral and name no number, and the sources for each.
source: numtag/lexicon/ja.json, tests/test_grammar_ja.py
generated: no
verify: DOCS_FILES=docs/languages/ja.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, zh.md, ../lexicon-format.md
-->

The `ja` lexicon reads Japanese numbers written in Han numerals and in digits. Japanese writes no space between words, so the lexicon sets `word_spaces` to `false`, as the Chinese lexicon does. The tags `ja` and `ja-JP` read this lexicon. The lexicon also has a writer: `spell("2026", "ja")` gives "二千二十六".

## Words

| Class | Words | Source |
|---|---|---|
| Digits | "〇" (0), "一" to "九" (1 to 9), and "零" (0) | CLDR 47 RBNF `ja`, `%spellout-cardinal`. "零" from `%spellout-cardinal-financial` |
| Tens | "十" alone or after a digit: "十二" is 12, "二十五" is 25 | CLDR 47 RBNF `ja`: `10: 十[→→];`, `20: ←←十[→→];` |
| Places | "百" (100) and "千" (1000), alone or after a digit. "万" (10^4), "億" (10^8) and "兆" (10^12) after a count, in digits too: "1.5兆円" holds 1500000000000. "京" (10^16) after a count, where the numeral is the whole text, or before "円" or a count of "兆" | CLDR 47 RBNF `ja`: `100: 百[→→];`, `200: ←←百[→→];`, `10000: ←←万[→→];` |
| Empty places | no mark: "百五" is 105, "千十" is 1010 | CLDR 47 RBNF `ja`: `100: 百[→→];` |
| Ordinals | "第" before a number: "第三" is 3rd. The writer spells ordinals below 10^16 | CLDR 47 RBNF `ja`: `0: 第=%spellout-numbering=;` |
| Minus | "マイナス" | CLDR 47 RBNF `ja`: `-x: マイナス→→;` |
| Financial numerals | "壱", "弐", "参", "伍" and "拾", inside a number or before "円": "壱万円" holds 10000 | CLDR 47 RBNF `ja`, `%spellout-cardinal-financial` |
| Full-width digits | "１２" is 12, "１．５" is 1.5. "１，２３４" is a grouped number or a list, so it reads no number. A negative ("－５") and a percentage ("５％") in full-width digits read no number | Unicode Character Database |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("三日後に新しい図書館が開館します。", "ja")]
[('三', '3')]
>>> [(m.text, m.value) for m in tag_numbers("百五人と一緒に来ました。", "ja")]
[('百五', '105')]
```

A word that holds a numeral and names no number reads nothing. The lexicon lists these words in `unspaced_word`: "一緒" (together), "一昨日" (the day before yesterday), "一応" and "一体". "十分" (enough) reads no number, except after the hour word "時": "3時十分" holds 3 and 10.

Other such words are "一般", "一時停止", "千葉", "四国", "九州" and "持参". "十分間" (ten minutes) reads 10. A financial numeral alone reads no number, because most of them are common words ("参加"). "京" reads no number in "京都", and "兆" reads none in "兆候".

## Limits

- The writer writes numbers below 10^12.
- The words of `unspaced_word` are glosses after デジタル大辞泉, with no saved copy quoted. They are marked SILVER in the lexicon.

[../known-defects.md](../known-defects.md) lists wrong Japanese readings and spellings, with their issues. The list is not complete.

---
[← Chinese](zh.md) · [Home](../index.md) · [Korean →](ko.md)
