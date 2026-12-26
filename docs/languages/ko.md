# Korean

<!-- agent-hint
covers: What numtag reads and writes in Korean: the Sino-Korean and the native numerals, the homographs, the forms that it does not read, and the sources for each.
source: numtag/lexicon/ko.json, tests/test_grammar_ko.py
generated: no
verify: DOCS_FILES=docs/languages/ko.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ja.md, ../lexicon-format.md, ../confidence-and-homographs.md
-->

The `ko` lexicon reads and writes Korean numbers in Hangul, and reads digits, also with a scale word ("3만"). The tags `ko` and `ko-KR` read this lexicon. Korean has two sets of numerals. The Sino-Korean numerals ("일", "이", "삼") write every number. The native numerals ("하나", "둘", "셋") count from 1 to 99.

## The default of the writer

`spell` writes a bare number with the Sino-Korean numerals: `spell("21", "ko")` gives "이십일". This is the rule set `%spellout-cardinal-sinokorean` of CLDR 47, the rule set that ovos-number-parser speaks for `ko`. The CLDR rule set `%spellout-numbering`, the form that numbers the items of a list, reads the same words from 1.

| Variant | Name | 1 | 2 | 20 | 21 | Source |
|---|---|---|---|---|---|---|
| Sino-Korean | default | 일 | 이 | 이십 | 이십일 | CLDR 47 RBNF `ko`, `%spellout-cardinal-sinokorean` |
| Native | `native` | 하나 | 둘 | 스물 | 스물하나 | CLDR 47 RBNF `ko`, `%spellout-cardinal-native` |
| Native before a unit noun | the case `attributive` | 한 | 두 | 스무 | 스물한 | CLDR 47 RBNF `ko`, `%spellout-cardinal-native-attributive` |

```python
>>> from numtag import SpokenForm, spell
>>> spell("21", "ko", first=True)[0].text
'이십일'
>>> spell("21", "ko", variant="native", first=True)[0].text
'스물하나'
>>> spell("3", "ko", case="attributive", first=True)[0].text
'세'
>>> spell("1234567898", "ko", first=True)[0].text
'십이억 삼천사백오십육만 칠천팔백구십팔'
```

A decimal is one word with "점": 3.14 is "삼점일사". The native variant writes a decimal with the same Sino-Korean words.

```python
>>> [spell(n, "ko", first=True)[0].text for n in ("3.14", "0.5", "-2.5")]
['삼점일사', '영점오', '마이너스 이점오']
```

A native number from 100 reads the Sino-Korean words, as the CLDR rule `100: =%spellout-cardinal-sinokorean=;` says. The writer puts a space after each group of "만", as 한글 맞춤법 제44항 rules: "수를 적을 적에는 ‘만(萬)’ 단위로 띄어 쓴다." The native variant writes a ten and its unit as one word ("열하나"), where the CLDR rule writes a space, because the same rule of 한글 맞춤법 makes a number below "만" one word.

The default ordinal is the native ordinal in "째", and the variant `count` is the form with "번째".

```python
>>> [spell(str(n), "ko", form=SpokenForm.ORDINAL, first=True)[0].text for n in (1, 2, 3, 12)]
['첫째', '둘째', '셋째', '열두째']
>>> spell("2", "ko", form=SpokenForm.ORDINAL, variant="count", first=True)[0].text
'두 번째'
```

## Words

| Class | Words | Source |
|---|---|---|
| Sino-Korean digits | "일" to "구" (1 to 9), inside a longer number word: "이십일" | 표준국어대사전, CLDR 47 RBNF `ko`, `%spellout-cardinal-sinokorean` |
| Sino-Korean places | "십" (10), "백" (100), "천" (1000) and "만" (10^4), alone or after a digit. "억" (10^8), "조" (10^12) and "경" (10^16) after a count | 표준국어대사전, CLDR 47 RBNF `ko`: `10: 십[→→];`, `20: ←←십[→→];`, `10000: 만[ →→];`, `100000000: ←←억[ →→];` |
| Native units | "하나" to "아홉". Before a unit noun "두", and "한", "세" and "네" after a ten ("열한") | 표준국어대사전, CLDR 47 RBNF `ko`, `%spellout-cardinal-native`, `%spellout-cardinal-native-attributive` |
| Native tens | "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔". Before a unit noun "스무" | 표준국어대사전, CLDR 47 RBNF `ko`: `20: 스무;`, `21: 스물[→→];` |
| Ordinals | "첫째" to "열째". "째" after a native number ("열두째"). "첫 번째" to "아흔아홉 번째". "번째" after digits. "번째" with a particle ("세 번째로") | 표준국어대사전, 표준어 규정 제6항, CLDR 47 RBNF `ko`, `%spellout-ordinal-native-count` |
| Scale words after digits | "3만", "5백만", "12억 3456만 7898" | 한글 맞춤법 제44항 |
| Decimal word | "점", inside one word: "삼점일사" | CLDR 47 RBNF `ko`: `x.x: ←←점→→→;` |
| Minus | "마이너스" | CLDR 47 RBNF `ko`: `-x: 마이너스 →→;` |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("십이억 삼천사백오십육만 칠천팔백구십팔", "ko")]
[('십이억 삼천사백오십육만 칠천팔백구십팔', '1234567898')]
>>> [(m.text, m.value) for m in tag_numbers("1억 2천만 원", "ko")]
[('1억 2천만', '120000000')]
>>> [(m.text, m.value) for m in tag_numbers("삼점일사", "ko")]
[('삼점일사', '3.14')]
>>> [(m.text, m.value) for m in tag_numbers("열 명 내지 스무 명", "ko")]
[('열', '10'), ('스무', '20')]
```

## Homographs

Each Sino-Korean digit is one syllable, and most of them are also common words: "이" is the pronoun "this" and "일" is "work". The native "한" and "네" are also common words: "네" is the answer "yes". So these syllables read only inside a longer number word. "이 사람" (this person) and "내가 한 일" (the work that I did) hold no number. "세" is also the unit noun for years of age: "이십 세" is 20 and a unit noun.

Some numbers in one word are also common words. "구조" (9 × 10^12) is "rescue", "구경" is "sightseeing", "백조" is "swan" and "천사" (1004) is "angel". They read as numbers before a unit noun such as "원", and give no number in another sentence. "이만" (20000) is also "with this much", "백일" (101) is also the hundredth day, and "이천" (2000) is also a city. These read with the confidence 1.0 before a unit noun, and with 0.4 elsewhere. "열" (10) is also "fever" and "쉰" (50) is also "hoarse", so they follow the same rule.

A native ten takes a native unit. So "열이" is "ten" and a particle, and not 12.

The end of a number word can also be a common word, and the lexicon decides it by a rule:

- "한" after a scale word is 1 before a unit noun such as "명": "천한 명" is 1001. It is also the end of a verb or an adjective in "하다", so "구경한 영화" (a film that I saw) and "천한 신분" (a low rank) hold no number. "구조한", "구경한", "오만한" and "일조한" are words before every noun. "만두" (dumpling) follows the same rule.
- "이" after a scale word or after "점" is 2 before a unit noun. It is also the particle of the subject, so "오천만이 산다" (50 million live there) reads with 0.4.
- "세" after "백" is 3 before a unit noun and in "백세 번째" (103rd). In a sentence it is the unit noun for years of age, so "백세 시대" holds no number.

Before an age, "만" is the word for full years: "만 18세" holds only 18, "만 이십 세" only 20 and "만 5세" only 5. "만 이십 명" is 10020 people, and "만 오천 살" is 15000 years, because no age reaches 1000. A noun that starts with a scale word and stands after digits is no scale word: "3조건" (three conditions) holds 3.

"백", "천" and "만" alone are numbers. Before a unit noun of 한글 맞춤법 제43항 ("원", "명", "번") the confidence is 1.0. Elsewhere it is 0.4, with the reason `homograph`. "만" is also the particle "only": between a word and a verb such as "틀어줘" (play), it is no number ("음악 만 틀어줘"). "이만" before a verb that ends the talk ("이만 갈게요") is no number.

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("만 원", "ko")]
[('만', '10000', 1.0)]
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("백일 잔치", "ko")]
[('백일', '101', 0.4)]
>>> tag_numbers("구조 헬기", "ko")
[]
>>> tag_numbers("이 사람", "ko")
[]
>>> [(m.text, m.value) for m in tag_numbers("이십 세", "ko")]
[('이십', '20')]
```

## Limits

- A lone digit word gives no number: "이", "삼 층", "한 개", "세 개", "네 개" and "마이너스 오". The other native words read alone: "두 개" is 2 and "다섯 개" is 5.
- A numeral with a particle or a unit noun written together with it gives no number: "삼십층" and "셋이". 한글 맞춤법 제43항 permits "삼층" beside "삼 층". Digits read: "80원" holds 80.
- "서", "석", "너" and "넉" (3 and 4 before some unit nouns, 표준어 규정 제17항) are not in the lexicon.
- A lone digit after a space is not read: "이만 삼" (20003) gives 20000 with the confidence 0.4. A number that ends in "만", "억", "조" or "경" has this confidence before each lone digit word.
- "3조 2항" (article 3, paragraph 2) and "2조로 나누다" (divide into 2 teams) read "조" as 10^12.
- An amount that is not exact reads as a number: "30여만 명" (some 300000) reads 30 and "10만여 명" (over 100000) reads 100000. The range "3~5만 원" reads 3 and 50000.
- "십이" and "오십이" can be 12 and 52, or 10 and 50 with the particle "이". They read 12 and 52 with the confidence 1.0, also in "오십이 넘은" (over fifty).
- A native ten with a particle gives no number: "일흔이 넘은" (over seventy).
- "만 30원" (10030 won) reads 30, because "만" before two digits is the word for full years.
- "마이너스 만 이" (-10002) reads -10000. "천한 살" (1001 years of age) gives no number, and "3천사람" (3000 people, with no space) reads 3.
- Fractions and the half ("반") are not in the lexicon. `spell("1/3", "ko")` raises `UnsupportedFormError`.

[../known-defects.md](../known-defects.md) lists wrong Korean readings and spellings, with their issues. The list is not complete.

---
[← Japanese](ja.md) · [Home](../index.md) · [Swahili →](sw.md)
