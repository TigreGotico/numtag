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
| Units after another number word | "mốt" (1), "tư" (4), "lăm" and "nhăm" (5): "hai mươi mốt" (21), "bốn tư" (44), "năm trăm tư" (540) | CLDR 47 RBNF `vi`, `%%teen`, `%%x-ty`, Soha Tra Từ, «lăm», «mốt», «tư», vtudien.com, «nhăm» |
| 5 in a longer number | "năm" before "mươi", "chục", "trăm" or a scale word, and beside "phẩy". "lẻ năm" and "linh năm" after a hundred or a scale word. "thứ năm" (5th) | CLDR 47 RBNF `vi`, `%spellout-cardinal`, `%%after-hundred`, vtudien.com, «trăm» |
| Tens | "mười" (10), alone or before a unit. "mươi" and "chục" after a unit: "hai mươi" and "hai chục" (20), "một trăm hai chục" (120). "hăm" (20) only before a unit: "hăm sáu" (26) | CLDR 47 RBNF `vi`: `10: mười[ →%%teen→];`, `20: ←← mươi[ →%%x-ty→];`, Soha Tra Từ, «chục» |
| Places | "trăm" (100), "nghìn" and "ngàn" (1000), "vạn" (10^4), "triệu" (10^6), "tỷ" and "tỉ" (10^9), each after a count. "trăm" before the rest of its number: "trăm sáu" (160) | CLDR 47 RBNF `vi`, `%spellout-cardinal`, Soha Tra Từ, «nghìn», «ngàn», «vạn», «tỉ» |
| Empty places | "lẻ" and "linh" before a unit. "không trăm" after the thousands | CLDR 47 RBNF `vi`, `%%after-hundred`, `%%after-thousand-or-more`, Soha Tra Từ, «linh» |
| Ordinals | "thứ" before a number. "thứ nhất", "thứ nhì", "thứ tư" | CLDR 47 RBNF `vi`, `%spellout-ordinal`, Soha Tra Từ, «thứ» |
| Minus | "âm" | CLDR 47 RBNF `vi`: `-x: âm →→;`, Soha Tra Từ, «âm» |
| Short form | A digit after "trăm" or a scale word takes the next lower place: "ba trăm bảy" (370), "một nghìn hai" (1200) | Soha Tra Từ, «ba»: "ba trăm bảy (ba trăm bảy mươi)" |
| 1 after a place | "một" right after "trăm" or a scale word starts a new number: "mười triệu một tháng" (ten million a month) is 10000000 and 1. The short form of 1 is "mốt" | Soha Tra Từ, «mốt»: "hai trăm mốt (hai trăm mười)" |
| Half | "rưỡi" and "rưởi" after a number: half of the last place word: "một trăm rưỡi" (150), "một triệu rưỡi" (1500000) | vtudien.com, «rưởi»: "để chỉ một nửa của mỗi số ấy" |
| Half after a unit | "rưỡi" after a count and a unit: 0.5, a number of its own: "một tháng rưỡi" | vtudien.com, «rưỡi»: "Từ đặt sau một đơn vị chỉ số để nói một nửa của đơn vị ấy: Một đồng rưỡi; Một tháng rưỡi" |
| Decimal word | "phẩy" | CLDR 47 RBNF `vi`: `x.x: ←← phẩy →→;`, Soha Tra Từ, «phẩy» |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("một nghìn không trăm linh hai", "vi")]
[('một nghìn không trăm linh hai', '1002')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("vua Hùng Vương đời thứ mười tám", "vi")]
[('thứ mười tám', '18', 'ordinal')]
```

## Homographs

"năm" is 5 and the noun "year". "không" is 0 and the negation. "mốt", "tư" and "lăm" are also other words. None of them reads alone. "năm" reads inside a longer number and before a counted noun ("năm người", five people), and "không" reads beside "phẩy". So "năm 2026" holds 2026 only, and "hai mươi năm" (twenty years) is 20. Before a scale word "năm" is the number: "một trăm năm nghìn" is 105000. "Linh năm nay" (Linh, this year) and "bán lẻ năm 2026" (retail in 2026) hold no 5.

"thứ năm" is the fifth, and "số tư" is number 4. "số năm" is number 5 and also "the number of years", so "năm" has the confidence 0.4 there. So a menu choice in the words "số năm" reads 5 only for a caller that accepts the confidence 0.4.

A decimal that ends in "năm" after another decimal has two meanings. "ba phẩy hai năm" is 3.25, and also 3.2 years. It reads as 3.25 with the confidence 0.4.

"ba" is 3 and also "father". It is no number before "mẹ", "má", "tôi" and "ơi", and at the start before "nói" (says). It has the confidence 0.4 where both meanings are possible: at the end after "cho" or "của" ("gọi cho ba" is call father, "chia cho ba" divide by three), before "đi", at the start before "đang", "bảo" or "với", and in "ba em", three younger siblings and also "my father". "tháng ba" (March) and "cả ba" (all three) are sure. "một mình" is "alone", so its 1 has the confidence 0.4, but after "tháng" (January) it is sure. "chín" is 9 and also "ripe" or "cooked". It is no number after a food such as "cơm" or "cam". "Ba Lan" (Poland), "Ba Vì", "Ba Đình" and "Hai Bà Trưng" are names, and "ba ba" (a turtle), "ba rọi" (pork belly) and "chín muồi" (fully ripe) are compounds. "ba lô" is a backpack and also three lots, and "ba chỉ" is pork belly and also three chỉ of gold, so "ba" has the confidence 0.4 there.

A number word after "anh", "chị", "cô", "dì", "bác", "chú" or "cậu" is a birth order and can also be a count. "anh hai" is the eldest brother, and "cho anh hai vé" gives a man two tickets. The word has the confidence 0.4, but before "tuổi" (years of age) it is sure.

A number does not end in the first word of a name: "mười triệu tư liệu" holds 10000000 and "tư liệu" (documents), and "ba triệu phú" (three millionaires) holds 3.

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
>>> [(m.text, m.value) for m in tag_numbers("một trăm hai chục", "vi")]
[('một trăm hai chục', '120')]
>>> [(m.text, m.value) for m in tag_numbers("ba triệu tư", "vi")]
[('ba triệu tư', '3400000')]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("chọn số năm", "vi")]
[('năm', '5', 0.4)]
>>> tag_numbers("ba tôi đi làm", "vi")
[]
```

## Prices

A short form before a noun has two meanings. "một triệu hai vé" is 1200000 tickets, and also a million for two tickets. It has the confidence 0.4, and so have "một trăm hai người" and "ba mươi nghìn mười quả" (30000 for ten eggs). The short form is sure at the end of a phrase and before "đồng", "một", "mỗi", "là", "thôi" and "và".

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("lương mười triệu một tháng", "vi")]
[('mười triệu', '10000000', 1.0), ('một', '1', 1.0)]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("thuê nhà một triệu rưỡi mỗi tháng", "vi")]
[('một triệu rưỡi', '1500000', 1.0)]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("một triệu hai vé", "vi")]
[('một triệu hai', '1200000', 0.4)]
```

## Limits

- "năm" alone is no 5 and "không" alone is no 0. "năm giờ" (five o'clock) and "năm phút" (five minutes) give 5, and so does "năm" before a counted noun such as "người", "lần", "loại" and "tuần": "năm người" (five people) gives 5. The list leaves out "con", "căn", "đội", "tháng" and "ngày", because "năm con Rồng" is the year of the Dragon, Năm Căn is a place and "năm tháng" is years and months. After a count, "hàng", "những" or "tháng", the word is the year: "hai mươi năm người" gives 20. After a number, the 5 has the confidence 0.4 ("thứ ba năm giờ chiều" is Tuesday at five). Before "giờ mới" and "giờ đã", "năm" is the year: "hai năm giờ mới gặp" gives 2.
- A scale word needs a count, and "trăm" needs a count or the rest of its number: "trăm sáu" is 160, and "trăm người" gives no number. "trăm năm" gives no number, because it is also a hundred years.
- "cả trăm hai mươi người" (a full 120 people) gives 20, because "cả trăm" is a vague quantity. "trăm sáu phẩy năm" gives 106.5. "hăm hai trăm" gives 2200, and "một triệu trăm hai" gives 1000120. "5 trăm sáu" gives 6, because a digit does not count "trăm".
- "hăm ba người" gives 23. It can also mean to threaten three people.
- "băm" (30) is not in the lexicon, because "băm" is also "to chop": "băm hai miếng thịt" is to chop two pieces of meat. So "băm sáu" (36) gives 6.
- "3 triệu 5" (3500000) gives 3000000 and 5, because "3 triệu 5 cái" is also 3 million for five things.
- A half after a unit is a number of its own: "hai tháng rưỡi" (two months and a half) gives 2 and 0.5, and `tag_mixed_measures` gives 2.5 with the unit. The units are those of the lexicon list `unit_before_half`. "giờ" is not one of them, because "ba giờ rưỡi" is the time 3:30, so it gives 3. "một thế kỷ rưỡi" (a century and a half) gives 1.
- "một trăm mấy" (a hundred and some) gives 100.
- "hai mươi ba lô" is 23 lots and also 20 backpacks. It reads 23.
- "hai trăm nghìn một trăm gam" (200000 for 100 grams) reads 200100, because "một nghìn một trăm người" is 1100 people.
- "ba tư" (34) and "năm tư" (54) give no number, because Ba Tư is Persia and "năm tư" is the fourth year.
- No written source gives "hai mươi năm nghìn". The reader takes it as 25000, because no other reading fits. The standard form is "hai mươi lăm nghìn".
- "ba" and "chín" read as numbers in a sentence with none of the listed words beside them: "hôm qua ba nói" (yesterday father said) gives 3.
- Fractions with "phần" are not in the lexicon: "ba phần tư" (3/4) gives 3. `spell("1/3", "vi")` raises `UnsupportedFormError`.
- A weekday name is the ordinal word ("thứ hai" is Monday), and the reader gives the ordinal.

[../known-defects.md](../known-defects.md) lists wrong Vietnamese readings and spellings, with their issues. The list is not complete.

---
[← Swahili](sw.md) · [Home](../index.md) · [Luxembourgish →](lb.md)
