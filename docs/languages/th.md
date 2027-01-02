# Thai

<!-- agent-hint
covers: What numtag reads and writes in Thai: the number words, how a text with no spaces is cut, the forms that give no number, and the limits.
source: numtag/lexicon/th.json, tests/test_grammar_th.py, tests/gold/th.jsonl, tests/gold/open/th.jsonl
generated: no
verify: DOCS_FILES=docs/languages/th.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, zh.md, ../lexicon-format.md
-->

The `th` lexicon reads Thai numbers written in words, in Thai digits ("๕๐๑") and in the digits 0 to 9. Thai writes no space between words, so the lexicon sets `word_spaces` to `false`: the tokenizer cuts each run of letters at the number words and at a list of other words. The lexicon also has a writer, from the rules of CLDR.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("เดือนละสี่หมื่นสองพันห้าร้อยบาท", "th")]
[('สี่หมื่นสองพันห้าร้อย', '42500')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("ศตวรรษที่ยี่สิบเอ็ด", "th")]
[('ที่ยี่สิบเอ็ด', '21', 'ordinal')]
```

## Words

| Class | Words | Source |
|---|---|---|
| Digits | "ศูนย์" (0), "หนึ่ง" to "เก้า" (1 to 9) | Dictionary of the Royal Society of Thailand |
| Last 1 | "เอ็ด" after a place word: "ยี่สิบเอ็ด" is 21, "หนึ่งร้อยเอ็ด" is 101, "พันเอ็ด" is 1001 | Royal Society of Thailand, «การอ่านตัวเลขต่างๆ» |
| Tens | "สิบ" (10), "ยี่สิบ" (20), and "ซาว" (20), a word of the north and the northeast | Dictionary of the Royal Society of Thailand |
| Places | "ร้อย" (100), "พัน" (10^3), "หมื่น" (10^4), "แสน" (10^5), "ล้าน" (10^6), "ล้านล้าน" (10^12). A bare place word counts one: "หมื่นห้าพัน" is 15000 | Dictionary of the Royal Society of Thailand |
| Ordinals | "ที่" right before a number in words: "ที่สาม" is the third | Dictionary of the Royal Society of Thailand |
| Fractions | "ครึ่ง" (a half), and "ส่วน" between two numbers: "เศษสองส่วนสาม" is 2/3 | Dictionary of the Royal Society of Thailand |
| Decimals and minus | "จุด" and "ลบ" | CLDR 44 RBNF `th` |

A word that holds the letters of a number word gives no number: "สามารถ" (can), "ห้าม" (to forbid), "เก้าอี้" (chair), "พันเอก" (colonel). The lexicon lists such words, and most of them come from the Thai word list of ICU. When a number stands before a word that completes one of them, the number still reads:

```python
>>> [(m.text, m.value) for m in tag_numbers("ห้ามเข้า", "th")]
[]
>>> [(m.text, m.value) for m in tag_numbers("อีกห้าวัน", "th")]
[('ห้า', '5')]
```

## Forms with two readings

The sources do not settle the value of these forms. The reader gives no number for them.

| Form | The readings |
|---|---|
| "หมื่นหนึ่ง", "ร้อยหนึ่ง" | One of the place (10000), or the place and one (10001) |
| "หกพันหนึ่งร้อยหนึ่ง", "ยี่สิบหนึ่ง" | A last "หนึ่ง" after a digit and a place. The standard form ends in "เอ็ด" |
| "สองสามวัน" | Two numbers, or one rough amount |
| "คนหนึ่ง", "วันหนึ่ง" | The number 1, or "a certain". The lexicon lists the nouns |
| "หนึ่งในสาม" | The fraction 1/3, or one of three |
| "ร้อยเอ็ด" alone | 101, or the name of a province |
| "ที่หก" | The sixth, or "that spilled" |
| "มือสอง", "สี่แยก", "สามเหลี่ยม", "ปัจจัยสี่" | Second-hand, crossroads, triangle and the four necessities |

`tests/gold/open/th.jsonl` holds real sentences with these forms. They are not in the gold score.

## Limits

- "ที่" and digits after a space read as a cardinal: "ที่ ๕" gives 5 and not the fifth ([#1186](https://github.com/TigreGotico/numtag/issues/1186)).
- The writer follows CLDR and spells 101 as "หนึ่งร้อยหนึ่ง", which the reader does not read ([#1182](https://github.com/TigreGotico/numtag/issues/1182)).
- "พัน" (to wrap), "หก" (to spill) and "ลบ" (to delete) read as number words where the lexicon has no cue ([#1181](https://github.com/TigreGotico/numtag/issues/1181)).

[../known-defects.md](../known-defects.md) lists wrong Thai readings and spellings, with their issues. The list is not complete.

---
[← Vietnamese](vi.md) · [Home](../index.md) · [Luxembourgish →](lb.md)
