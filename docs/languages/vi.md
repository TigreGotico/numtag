# Vietnamese

<!-- agent-hint
covers: What numtag reads and writes in Vietnamese: the changed units after a ten, the word for an empty place, the regional pairs, the homographs, and the sources for each.
source: numtag/lexicon/vi.json, tests/test_grammar_vi.py
generated: no
verify: DOCS_FILES=docs/languages/vi.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, it-ro-eu-id.md, ../lexicon-format.md, ../confidence-and-homographs.md
-->

The `vi` lexicon reads and writes Vietnamese numbers. The tags `vi` and `vi-VN` read this lexicon. The reader needs the tone marks: "bon muoi" reads no number, and "bốn mươi" reads 40.

## The default of the writer

`spell` writes a number with the rule set `%spellout-cardinal` of CLDR 47, the rule set that ovos-number-parser speaks for `vi`. After "mười", 5 is "lăm". After "mươi", 1 is "mốt", 4 is "tư" and 5 is "lăm". An empty tens place after the hundreds is "lẻ", and an empty hundreds place after the thousands is "không trăm".

```python
>>> from numtag import SpokenForm, spell
>>> [spell(n, "vi", first=True)[0].text for n in ("15", "21", "24", "25")]
['mười lăm', 'hai mươi mốt', 'hai mươi tư', 'hai mươi lăm']
>>> spell("105", "vi", first=True)[0].text
'một trăm lẻ năm'
>>> spell("2026", "vi", first=True)[0].text
'hai nghìn không trăm hai mươi sáu'
```

The words of the north and of the south differ in two places. The default keeps the words of CLDR, which are "nghìn" and "lẻ". Each other choice is a named variant.

| Variant | Name | 24 | 1002 | Source |
|---|---|---|---|---|
| CLDR | default | hai mươi tư | một nghìn không trăm lẻ hai | CLDR 47 RBNF `vi`, `%spellout-cardinal` |
| Northern "linh" | `north` | hai mươi tư | một nghìn không trăm linh hai | English Wikipedia, "Vietnamese numerals", Soha Tra Từ, «linh» |
| Southern "ngàn" | `south` | hai mươi tư | một ngàn không trăm lẻ hai | English Wikipedia, "Vietnamese numerals" |
| "bốn" after a ten | `bon` | hai mươi bốn | một nghìn không trăm lẻ hai | Soha Tra Từ, «tư»: "bốn tư (bốn mươi bốn)" |

```python
>>> spell("1002", "vi", variant="north", first=True)[0].text
'một nghìn không trăm linh hai'
>>> spell("1002", "vi", variant="south", first=True)[0].text
'một ngàn không trăm lẻ hai'
```

An ordinal is "thứ" and the cardinal. The ordinals of 1, 2 and 4 are "thứ nhất", "thứ nhì" and "thứ tư". The variant `hai` writes the ordinal of 2 as "thứ hai".

```python
>>> [spell(str(n), "vi", form=SpokenForm.ORDINAL, first=True)[0].text for n in (1, 2, 3, 4, 18)]
['thứ nhất', 'thứ nhì', 'thứ ba', 'thứ tư', 'thứ mười tám']
```

## Words

| Class | Words | Source |
|---|---|---|
| Units | "một" to "chín" (1 to 9) without "năm" (5) | CLDR 47 RBNF `vi`, `%spellout-cardinal`, Soha Tra Từ |
| Units after a ten | "mốt" (1), "tư" (4), "lăm" and "nhăm" (5) | CLDR 47 RBNF `vi`, `%%teen`, `%%x-ty`, Soha Tra Từ, «lăm», «mốt», «tư», vtudien.com, «nhăm» |
| 5 in a longer number | "năm" before "mươi", "chục", "trăm" or a scale word, and beside "phẩy". "lẻ năm" and "linh năm" after a hundred | CLDR 47 RBNF `vi`, `%spellout-cardinal`, `%%after-hundred`, vtudien.com, «trăm» |
| Tens | "mười" (10), alone or before a unit. "mươi" after a unit ("hai mươi"). "chục" ("hai chục") | CLDR 47 RBNF `vi`: `10: mười[ →%%teen→];`, `20: ←← mươi[ →%%x-ty→];`, Soha Tra Từ, «chục» |
| Places | "trăm" (100), "nghìn" and "ngàn" (1000), "triệu" (10^6), "tỷ" and "tỉ" (10^9), each after a count | CLDR 47 RBNF `vi`, `%spellout-cardinal`, Soha Tra Từ, «nghìn», «ngàn», «tỉ» |
| Empty places | "lẻ" and "linh" before a unit. "không trăm" after the thousands | CLDR 47 RBNF `vi`, `%%after-hundred`, `%%after-thousand-or-more`, Soha Tra Từ, «linh» |
| Ordinals | "thứ" before a number. "thứ nhất", "thứ nhì", "thứ tư" | CLDR 47 RBNF `vi`, `%spellout-ordinal`, Soha Tra Từ, «thứ» |
| Minus | "âm" | CLDR 47 RBNF `vi`: `-x: âm →→;`, Soha Tra Từ, «âm» |
| Short form | A digit after "trăm" or a scale word takes the next lower place: "ba trăm bảy" (370), "một nghìn hai" (1200) | Soha Tra Từ, «ba»: "ba trăm bảy (ba trăm bảy mươi)" |
| Decimal word | "phẩy" | CLDR 47 RBNF `vi`: `x.x: ←← phẩy →→;`, Soha Tra Từ, «phẩy» |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("một nghìn không trăm linh hai", "vi")]
[('một nghìn không trăm linh hai', '1002')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("vua Hùng Vương đời thứ mười tám", "vi")]
[('thứ mười tám', '18', 'ordinal')]
```

## Homographs

"năm" is 5 and the noun "year". "không" is 0 and the negation. "mốt", "tư" and "lăm" are also other words. None of them reads alone. "năm" reads before a scale word and beside "phẩy", and "không" reads beside "phẩy". So "năm 2026" holds 2026 only, and "hai mươi năm" (twenty years) is 20.

A decimal that ends in "năm" after another decimal has two meanings. "ba phẩy hai năm" is 3.25, and also 3.2 years. It reads as 3.25 with the confidence 0.4.

"ba" is 3 and also "father". It is no number before "mẹ", "má", "tôi" and "ơi". "ba em" is three younger siblings and also "my father", so "ba" has the confidence 0.4 there. "chín" is 9 and also "ripe" or "cooked". It is no number after a food such as "cơm" or "cam". "Ba Lan" (Poland), "Ba Đình" and "Hai Bà Trưng" are names.

A phrase for an amount with no exact number gives no number: "vài ba người" (a few people), "một số người" (some people), "mười mấy người" (ten and some people).

```python
>>> [(m.text, m.value) for m in tag_numbers("năm 2026", "vi")]
[('2026', '2026')]
>>> [(m.text, m.value) for m in tag_numbers("hai mươi năm", "vi")]
[('hai mươi', '20')]
>>> [(m.text, m.value) for m in tag_numbers("năm mươi lăm", "vi")]
[('năm mươi lăm', '55')]
>>> [(m.text, m.value) for m in tag_numbers("không phẩy năm", "vi")]
[('không phẩy năm', '0.5')]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("ba phẩy hai năm", "vi")]
[('ba phẩy hai năm', '3.25', 0.4)]
>>> [(m.text, m.value) for m in tag_numbers("ba trăm bảy", "vi")]
[('ba trăm bảy', '370')]
>>> tag_numbers("ba tôi đi làm", "vi")
[]
```

## Limits

- "năm" alone is no 5 and "không" alone is no 0. So "năm người" and "thứ năm" give no number.
- The short forms with no "mươi" are not in the lexicon: "hai mốt" (21).
- "ba" and "chín" read as numbers in a sentence with none of the listed words beside them: "gọi cho ba" (call father) gives 3.
- "vạn" (10^4), "rưỡi" (a half) and fractions are not in the lexicon. `spell("1/3", "vi")` raises `UnsupportedFormError`.
- A weekday name is the ordinal word ("thứ hai" is Monday), and the reader gives the ordinal.

[../known-defects.md](../known-defects.md) lists wrong Vietnamese readings and spellings, with their issues. The list is not complete.

---
[← Japanese](ja.md) · [Home](../index.md) · [Adding a language →](../adding-a-language.md)
