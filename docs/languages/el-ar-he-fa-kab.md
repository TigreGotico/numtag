# Greek, Arabic, Hebrew, Persian, Kabyle and Maltese

<!-- agent-hint
covers: What numtag reads in Greek, Arabic, Hebrew, Persian, Kabyle and Maltese.
source: numtag/lexicon/{el,ar,he,fa,kab,mt}.json, the same names under tests/gold/*.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/el-ar-he-fa-kab.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/el-ar-he-fa-kab.md
see: ../rulings.md, ../adding-a-language.md
-->

numtag reads Greek, Arabic, Hebrew, Persian, Kabyle and Maltese. Arabic and Persian text can use the Arabic-Indic digits, and numtag reads them as digits.

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| Greek | every `el` tag | `numtag/lexicon/el.json` | short | 161 | 161 |
| Arabic | every `ar` tag | `numtag/lexicon/ar.json` | short | 157 | 156 |
| Hebrew | every `he` tag | `numtag/lexicon/he.json` | long | 160 | 159 |
| Persian | every `fa` tag | `numtag/lexicon/fa.json` | short | 155 | 155 |
| Kabyle | every `kab` tag | `numtag/lexicon/kab.json` | short | 204 | 204 |
| Maltese | every `mt` tag | `numtag/lexicon/mt.json` | short | 185 | 182 |

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

## Tens and units

```python
>>> from numtag import tag_numbers
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read('٣٤٥ كتابا', 'ar')
[('٣٤٥', '345')]
>>> read('خمسة وعشرون', 'ar')
[('خمسة وعشرون', '25')]
>>> read('نحو 2 مليون و500 ألف نسمة', 'ar')
[('2 مليون و500 ألف', '2500000')]
>>> read('۱۲۳ کتاب', 'fa')
[('۱۲۳', '123')]
>>> read('بیست و پنج', 'fa')
[('بیست و پنج', '25')]
>>> read('עשרים וחמישה', 'he')
[('עשרים וחמישה', '25')]
>>> read('είκοσι πέντε', 'el')
[('είκοσι πέντε', '25')]
>>> read('ħamsa u għoxrin', 'mt')
[('ħamsa u għoxrin', '25')]
```

## Spoken Arabic

The Arabic lexicon also reads the one-word teens, the tens and the hundreds of spoken Egyptian, Levantine, Moroccan and Gulf Arabic. The forms come from the Wiktionary number lists of each lect. A word that is also a Standard Arabic word stays a word: "تنين" is the dragon, "ثمن" the price and "زوج" the spouse. "ميتين" is also the plural of "dead", so it is weak alone.

```python
>>> read('عمره حداشر سنة', 'ar')
[('حداشر', '11')]
>>> read('الف وخمستعش', 'ar')
[('الف وخمستعش', '1015')]
>>> read('ثم ظهر التنين', 'ar')
[]
```

## Arabic lects

Each lect lexicon extends `ar`. It reads every word of `ar`, and it adds the words of its own table. Its writer writes the words of the table, and a number that the table does not give keeps the word of `ar`. The ordinals, the fractions and the forms of `ar` stay. The tables come from `AR_LECT_FORMS` of ovos-number-parser, and each source field quotes the citation of the table.

| Lexicon | Lect | Tags | Source of the table |
| :--- | :--- | :--- | :--- |
| `arz` | Egyptian | `arz`, `arz-EG`, `arz-Arab`, `arz-Arab-EG` | Dirr 1904 |
| `acw` | Hijazi | `acw`, `acw-SA`, `acw-Arab` | Omar 1975 |
| `afb` | Gulf | `afb`, `afb-AE`, `afb-BH`, `afb-KW`, `afb-OM`, `afb-QA`, `afb-SA`, `afb-IQ` | Qafisheh 1970 |
| `ars` | Najdi | `ars`, `ars-SA` | Ingham 1994, Van Wagoner 1977 |
| `ary` | Moroccan | `ary`, `ary-MA` | Wiktionary |
| `aeb` | Tunisian | `aeb`, `aeb-TN` | English Wikipedia |
| `arq` | Algerian | `arq`, `arq-DZ` | Ben Sedira 1882 |
| `apc` | Levantine | `apc`, `apc-SY`, `apc-LB`, `apc-PS`, `ajp` | English Wikipedia, Wikibooks, Haddad and Albright 1927 |

The tags `ar`, `arb`, every `ar-` region tag, and the lect codes with no table (`aao`, `abh`, `acm`, `ayl`, `aec`, `avl`, `acx`, `adf`, `shu`, `apd`, `acq`, `ayn`, `ayh`, `abv`, `auz`, `ayp` and `ssh`) read `ar`.

A spoken lect writes the oblique case: its `default_case` setting gives the cardinal the case `genitive`, as the grammars of Hijazi, Gulf, Egyptian and Najdi Arabic write only the -een and -iin forms. A `case` argument replaces it.

```python
>>> from numtag import spell
>>> [spell(n, 'arz-EG')[0].text for n in ('7', '42', '1234')]
['سبعة', 'اتنين وأربعين', 'ألف وميتين وأربعة وتلاتين']
>>> spell('42', 'arz', case='nominative')[0].text
'اتنين وأربعون'
>>> spell('20', 'afb')[0].text
'عشرين'
>>> read('ربعين', 'ary')
[('ربعين', '40')]
```

Hijazi writes each word as the Arabic column of Omar 1975 prints it. For 13 to 19 that column has a «ت». The transliteration of the same line has the velarized ṭ, and the letter table of the book gives «ط» for ṭ. The spelling with «ط» is the variant `emphatic`. It writes the consonants of the transliteration, but «سطعش» does not write the doubled ṭ of "siṭṭa9š". The spelling of the column comes first. A number with no teen has no `emphatic` spelling. The lexicon reads both spellings.

The transcripts of the SADA corpus print «اربعطعش», «سطعش» and «سبعطعش» for speakers that the corpus labels Hijazi. For 13 and 15 these transcripts have «ثلاثطعشر» and «خمسطعشر», with a last «ر» before a noun. No source that was read prints «تلطعش», «خمسطعش», «تمنطعش» or «تسعطعش» for Hijazi: these four words rest on the transliteration alone.

| Number | Arabic column | `emphatic` | Transliteration | SADA, Hijazi speakers |
| ---: | :--- | :--- | :--- | :--- |
| 13 | ثلثعش | تلطعش | talaṭa9š | ثلاثطعشر, before a noun |
| 14 | اربعتعش | اربعطعش | arba9ṭa9š | اربعطعش |
| 15 | خمستعش | خمسطعش | xamasṭa9š | خمسطعشر, before a noun |
| 16 | ستّعش | سطعش | siṭṭa9š | سطعش |
| 17 | سبعتعش | سبعطعش | saba9ṭa9š | سبعطعش |
| 18 | ثمنتعش | تمنطعش | tamanṭa9š | no row |
| 19 | تسعتعش | تسعطعش | tisa9ṭa9š | no row |

```python
>>> [(s.text, sorted(s.names)) for s in spell('15', 'acw')]
[('خمستعش', []), ('خمسطعش', ['colloquial', 'emphatic'])]
>>> [spell(n, 'acw', variant='emphatic')[0].text for n in ('13', '115', '15000')]
['تلطعش', 'مية وخمسطعش', 'خمسطعش ألف']
>>> read('عندي خمسطعش كتاب', 'acw')
[('خمسطعش', '15')]
```

The variant `colloquial` writes the consonants of the transliteration in a counting number, a number with no gender or with the masculine. The rule: take the word of the Arabic column, and write «ت» where the transliteration has t and «ط» where it has ṭ. The other letters are those of the column, so 8 is «تمانية». 13 to 19 are the words of `emphatic`. The book gives no feminine count of its own, so with `gender="feminine"` the call gives the standard spellings: 33 is «ثلاث وثلاثين». An ordinal has no `colloquial` spelling. In a fraction only the count changes, and the part word keeps «ث»: 3/8 is «تلاتة أثمان». In 8 and 80 the column has a long «ا» and the transliteration has a short a. A number that has none of these words has no `colloquial` spelling. No source that was read prints the words with «ت» for Hijazi, and the Hijazi rows of SADA write «ثلاثة», «اثنين» and «ثمانية».

| Number | Arabic column | `colloquial` | Transliteration |
| ---: | :--- | :--- | :--- |
| 2 | اثنين | اتنين | itneen |
| 3 | ثلاثة | تلاتة | talaata |
| 8 | ثمانية | تمانية | tamanya |
| 12 | إثنعش | إتنعش | itna9š |
| 30 | ثلاثين | تلاتين | talaatiin |
| 80 | ثمانين | تمانين | tamaniin |
| 300 | ثلثمية | تلتمية | talatmiyya |
| 800 | ثمنمية | تمنمية | tamanmiyya |

```python
>>> [spell(n, 'acw', variant='colloquial')[0].text for n in ('3', '13', '313', '3000')]
['تلاتة', 'تلطعش', 'تلتمية وتلطعش', 'تلاتة آلاف']
>>> read('عندي تلتمية وتلاتين كتاب', 'acw')
[('تلتمية وتلاتين', '330')]
```

In Levantine Arabic, 2 has the feminine «تنتين», and a number above 2 has one form for both genders. Before «آلاف» 3 is «تلتة», and 4 to 10 keep the final ة. Before «ملايين» and the plurals of the higher scale nouns, 3 to 10 drop the ة. Before the singular of each scale noun, a teen takes the ending -ar.

```python
>>> spell('2', 'apc', gender='feminine')[0].text
'تنتين'
>>> [spell(n, 'apc')[0].text for n in ('13', '3000', '13000')]
['تلتعش', 'تلتة آلاف', 'تلتعشر ألف']
>>> [spell(n, 'apc')[0].text for n in ('3000000', '8000000', '13000000')]
['تلت ملايين', 'تمن ملايين', 'تلتعشر مليون']
>>> read('ألف وتسعمية وتلاتين', 'apc')
[('ألف وتسعمية وتلاتين', '1930')]
```

Before a noun, 3 to 19 have a construct form: "The cardinal numerals between three and nineteen have special kinds of construct forms." (Cowell 1964, p. 170). The variant `attributive` gives this form for a number from 3 to 19 that stands alone. No other number has such a spelling, and `spell` then gives the form of the call with no variant. This is the case for a larger or smaller whole number, a negative number, a number with decimals and the form `digits`. The count of a fraction stands before the part word, which is a noun: "tlatt ərbāʕ 'three fourths'" (Cowell 1964, p. 318). With no variant the count of a fraction keeps the absolute form, «تلاتة أرباع» ([issue 993](https://github.com/TigreGotico/numtag/issues/993)).

```python
>>> [spell(n, 'apc', variant='attributive', first=True)[0].text for n in ('3', '8', '10', '13')]
['تلت', 'تمن', 'عشر', 'تلتعشر']
>>> [spell(n, 'apc', variant='attributive', first=True)[0].text for n in ('23', '3.5', '3/4')]
['تلاتة وعشرين', 'تلاتة فاصلة خمسة', 'تلت أرباع']
```

## Arabic numbers from 10^18

Below 10^18 the `ar` writer uses the scale words of CLDR, up to «كوادرليون». From 10^18 it counts the whole part from 10^12 up in «تريليون», so no number holds both words. Arabic Wikipedia calls 10^18 «مليون تريليون». The counts of the other numbers follow the rule of the count before a scale word, and no source that was read prints them. A count that ends in 3 to 10 after a larger part also has the singular after it, as in 103000 «مئة وثلاثة ألف» ([issue 994](https://github.com/TigreGotico/numtag/issues/994)). `spell` raises `OutOfRangeError` from 10^24. The ordinals stop below 10^18. `tag_numbers` does not read these numbers back: it gives «مليون تريليون» as two numbers ([issue 161](https://github.com/TigreGotico/numtag/issues/161)).

```python
>>> [spell(n, 'ar', first=True)[0].text for n in (10**18 - 10**15, 10**18, 10**18 + 10**15)]
['تسع مئة وتسعة وتسعون كوادرليون', 'مليون تريليون', 'مليون وألف تريليون']
>>> spell(2 * 10**18, 'ar', first=True)[0].text
'مليونا تريليون'
```

## Examples from the gold rows

```python
>>> read('Πήρα χίλια ευρώ.', 'el')
[('χίλια', '1000')]
>>> read('Η 2η θέση.', 'el')
[('2η', '2')]
>>> read('حضر ألفان شخص.', 'ar')
[('ألفان', '2000')]
>>> read('ربع ساعة.', 'ar')
[('ربع', '0.25')]
>>> read('קיבלתי אלף שקל.', 'he')
[('אלף', '1000')]
>>> read('רבע שעה.', 'he')
[('רבע', '0.25')]
>>> read('هزار تومان.', 'fa')
[('هزار', '1000')]
>>> read('اول شد.', 'fa')
[('اول', '1')]
>>> read('Amḍan-a d 2025.', 'kab')
[('2025', '2025')]
>>> read('D azgen.', 'kab')
[('azgen', '0.5')]
```

## Kabyle clock hours

Kabyle tells the time with Arabic hour nouns that carry the article: "lxemsa" is five o'clock, and "ttnac" is twelve o'clock. Each hour noun reads as its number. The hour noun opens and closes its number. A number before it does not join it, and the minutes after "u" are a number of their own. kab.wikipedia, "Tafsut n Yimaziɣen", writes "ɣef lxemsa u xemsin n ddqayeq", at five and fifty minutes.

```python
>>> read('ɣef lxemsa n tmeddit', 'kab')
[('lxemsa', '5')]
>>> read('ɣef lxemsa u xemsin n ddqayeq', 'kab')
[('lxemsa', '5'), ('xemsin', '50')]
>>> read('mya u lxemsa', 'kab')
[('mya', '100'), ('lxemsa', '5')]
>>> read('xemsa u xemsin', 'kab')
[('xemsa u xemsin', '55')]
```

## The scale

Each lexicon sets its default scale from these sources. Pass `scale="long"` or `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

Greek, short scale:

> [...] en.wiktionary page δισεκατομμύριο: "billion , thousand million ( 10 9 )" [...]

Arabic, short scale:

> en.wikipedia "Long and short scale": "Use of the short scale is found in most English -speaking and Arabic -speaking countries" [...]

Hebrew, long scale:

> CLDR RBNF, common/rbnf/he.xml (unicode-org/cldr, cldrVersion 50): "1000000000: מיליארד", "1000000000000: ביליון": the milliard is 10^9 and ביליון is 10^12. he.wikipedia "ביליון" (redirects to מיליארד): "מיליארד (1,000,000,000) הוא מספר טבעי השווה לאלף מיליונים" [...]

Persian, short scale:

> CLDR RBNF, common/rbnf/fa.xml (unicode-org/cldr, cldrVersion 50): "1000000000: << میلیارد" and "1000000000000: << هزار میلیارد": میلیارد is 10^9 and 10^12 is a thousand of them, the short-scale values.

Kabyle, short scale:

> languagesandnumbers.com, "Counting in Kabyle": "amelyun [1 million]", "amelyar [1 billion]": each word has one fixed value.

Maltese, short scale:

> CLDR RBNF mt (unicode-org/cldr release-49, common/rbnf/mt.xml): "1000000000: biljun[ u >>];" names 10^9, the short scale.

Each word and each setting in a lexicon carries the source of its rule. [../lexicon-format.md](../lexicon-format.md) describes the lexicon format.

## Kabyle: "n" between a count and a scale noun, and the decimal marker

A Kabyle count of a scale noun has "n" between the count and the noun: "kṛad n yimelyunen" is 3 x 10^6. The lexicon lists the word in `count_of`. The decimal marker "ticcert" is the Kabyle word for the comma sign. The words "tafrayt", "fasila" and "fasel" are SILVER: the leader-bench sentences write them and no saved source gives them.

```python
>>> read("Sɛiɣ kṛad n yimelyunen n yidularen.", "kab")
[('kṛad n yimelyunen', '3000000')]
>>> read("meyya d setta ticcert rebεa u sebεin", "kab")
[('meyya d setta ticcert rebεa u sebεin', '106.74')]
```

> Tatoeba sentence 14128398 "Sɛiɣ kṛad n yimelyunen n yidularen." ("I have three million dollars."), 13729949 "Sɛiɣ 13 n yimelyunen n yidulaṛen." ("I have 13 million dollars.").

> Mahrazi (2013), Lexique de didactique et des sciences du langage, Haut Commissariat à l'Amazighité, p. 111: "Virgule  ticcert / tiskert".

## A joiner prefix before a number

In Hebrew and Arabic, the conjunction "and" is one letter, ו in Hebrew and و in Arabic, written joined to the next word. A joiner inside a number stays in the span: "עשרים ושלוש" is 23. A joiner before the first word of a number is no part of it, so the span starts after the letter. A one-letter article or preposition glued to a number word ("בשלושה") stays in the span of that word. In Hebrew, `numbers_to_digits` keeps the letter and writes a hyphen before the digits: "בשלושה ימים" is "ב-3 ימים". In Arabic and Maltese the letters go with the word ([#1140](https://github.com/TigreGotico/numtag/issues/1140)).

```python
>>> read("עשרים ושלוש", "he")
[('עשרים ושלוש', '23')]
>>> read("קניתי ספר ועשרה עטים", "he")
[('עשרה', '10')]
>>> read("בשלושה ימים", "he")
[('בשלושה', '3')]
>>> read("ובשלושה ימים", "he")
[('בשלושה', '3')]
>>> read("بين 15 و20 درجة", "ar")
[('15', '15'), ('20', '20')]
```

> CLDR RBNF, common/rbnf/he.xml: "1: ו=%spellout-numbering=;", "2: ושתיים;": ו is written joined to the next word. en.wiktionary "و", usage notes: "Arabic conjunctions and prepositions that have only one letter, such as وَ ( wa ) , are written as a prefix."

## Arabic: a minus word before the article

A minus word before a number word with the article "ال" makes the number negative: "ناقص الألف" is -1000. A preposition prefix after the minus word opens a new phrase, so the number stays positive: "ناقص بثلاثة كيلوغرامات" is "less, by three kilograms". Hebrew and Maltese do the same with their prepositions and their article: "מינוס השלושה" and "minus il-ħamsa" read positive.

```python
>>> read("ناقص الألف", "ar")
[('ناقص الألف', '-1000')]
>>> read("الوزن ناقص بثلاثة كيلوغرامات", "ar")
[('بثلاثة', '3')]
>>> read("מינוס השלושה", "he")
[('השלושה', '3')]
>>> read("minus il-ħamsa", "mt")
[('il-ħamsa', '5')]
```

> SILVER: no saved source. The lexicon word `article_prefix` of ar.json lists the article; en.wikipedia "Arabic definite article": "al- is always prefixed to another word".

## Arabic: the article before a two-letter number word

The article comes off before a number word of two letters: "الست مئة" is the six hundred, 600. A lone "الست" reads nothing: it is the word "lady", and the definite numeral is "الستة". The two-letter word reads as a number only before a hundred, a scale or a teen word without the article ("الست مئة", "الست آلاف", "الست عشرة" is 16), or before a joined word that also has the article ("الست والعشرون" is 26). In every other place it is a word, which ends the number before it: "الست وعشرون" is "the lady and twenty", "مئة الست وعشرون" is 100 and 20, and a minus word before it gives no number.

```python
>>> read("الست مئة", "ar")
[('الست مئة', '600')]
>>> read("جاءت الست إلى البيت", "ar")
[]
>>> read("قالت الست لابنتها اشتري خمسة أرغفة", "ar")
[('خمسة', '5')]
>>> read("جاءت الست وعشرون طالبة", "ar")
[('عشرون', '20')]
>>> read("الست والعشرون", "ar")
[('الست والعشرون', '26')]
```

> SILVER: no saved source gives this reading. Wright, A Grammar of the Arabic Language, vol. 1, §322 Rem. c, states that the compounds 11 to 19 stay indeclinable when they take the article. The rule for a joined ten with the article extends Wright §330, which states it for the ordinal compounds. The lexicon setting `clitic_min_rest` keeps the word for "I am not" a word.

## Arabic: group words and an ordinal

The group words of a round number and the ordinal of the last two digits are one ordinal when both have the article or both have none: "المئة والثالثة والعشرون" is the 123rd. A group word without the article before a definite ordinal gives two numbers: in "مئة والثاني" the 100 and the 2nd are separate. A definite group word and one ordinal word has two readings: "المئة والثاني" is the 102nd, or the hundred and then the second of a list ("حصل الأول على المئة والثاني على التسعين"). The reader gives the 102nd as a homograph, with the low confidence of a homograph. An ordinal with its ten ("المئة والثالثة والعشرون") is one number at full confidence.

```python
>>> read("الصفحة المئة والثالثة والعشرون", "ar")
[('المئة والثالثة والعشرون', '123')]
>>> read("حصل الأول على مئة والثاني على تسعين", "ar")
[('الأول', '1'), ('مئة', '100'), ('الثاني', '2'), ('تسعين', '90')]
```

> Wright, A Grammar of the Arabic Language, vol. 1, §330 pp. 261-262: "If a compound of this sort be defined, both its parts take the article". Makkah Arabic Language Academy (مجمع اللغة العربية بمكة المكرمة), fatwa 2091: the ordinal "يأتي على صيغة اسم الفاعل ما عدا ألفاظ العقود وما فوقها من مئةٍ وألفٍ ونحو ذلك فتبقى على هيئتها", with the example "الصفحة المئة والثالثة والعشرون". CLDR RBNF ar, %spellout-ordinal-masculine: "100: المائة[ و>%%spellout-numbering-m>];" (the remainder is a cardinal there; numtag ends it in the ordinal, as the fatwa does).

## Arabic: weekday names

The names of Monday, Tuesday and Wednesday are the words for two, three and four with the article: "الاثنين" is Monday and also "the two". After the word for day ("يوم", "نهار", the same words with the prefix و, ب or ل, and "اليوم"), the form with the article is the day, and it is no number. Before "الجاي", "القادم" or "الماضي" (next, last), it is the day too. After the word for day, a hundred word after the day is a number of its own: "يوم التلات مية ريال" is Tuesday and 100 riyals. A scale word after the day makes the day a count: "يوم التلات الف" is 3000. The word for two with the article before a hundred word is always Monday, because 200 is the dual "مائتان". Alone, the form is a homograph and has a low confidence. Inside a number it is a sure number: "الاثنين والعشرون" is 22. The lects add their spellings: arz and acw "الاتنين" and "التلاتة", apc and ary "التنين" and "التلاتة", apc "الأربعة", arz and ary "الاربع".

```python
>>> read("الموعد يوم التلات الجاي", "ar")
[]
>>> read("الاثنين الجاي", "ar")
[]
>>> read("يوم التلات مية ريال", "ar")
[('مية', '100')]
>>> read("يوم التلات الف", "ar")
[('التلات الف', '3000')]
>>> read("الاثنين والعشرون", "ar")
[('الاثنين والعشرون', '22')]
>>> read("ذكرني يوم الاتنين", "arz")
[]
```

> en.wiktionary "الاثنين": "# [[Monday]]", synonym "يَوْم الاِثْنَيْن"; en.wiktionary "التلات" (Moroccan Arabic): "# [[Tuesday]]", synonyms "يوم التلات" and "نهار التلات"; Willmore, The Spoken Arabic of Egypt (1905): "the days of the week, as litnen Monday"; CLDR RBNF ar: "200: مائتان;". SILVER: no source opened shows a hundred word or the words for next and last after a day name, and the rule for a hundred word after the day comes from numtag issue #413.

## Arabic: one part of three to ten

The writer gives one part of 3, 4 and 6 with its part word: "ثلث", "ربع" and "سدس". The part words of 5, 7, 8, 9 and 10 are "خمس", "سبع", "ثمن", "تسع" and "عشر". Without vowel marks these are also the numbers 5, 7, 9 and 10 before a feminine noun, and "price". So the first spelling is a phrase with one meaning only, and the part word is the variant `fuel`. The reader takes "عشر" for the number 10, and it reads no number in "ثمن". The dual and the plural have one meaning only, so the writer uses them for a larger count. The lects do the same.

```python
>>> [spell(f, 'ar')[0].text for f in ('1/3', '1/5', '1/10', '2/5', '7/8', '3/10')]
['ثلث', 'جزء من خمسة', 'جزء من عشرة', 'خمسان', 'سبعة أثمان', 'ثلاثة أعشار']
>>> [spell(f, 'ar', variant='fuel')[0].text for f in ('1/5', '1/8', '1/10')]
['خمس', 'ثمن', 'عشر']
>>> read('جزء من عشرة', 'ar'), read('عشر', 'ar'), read('ثمن', 'ar')
([('جزء من عشرة', '0.1')], [('عشر', '10')], [])
```

> Wright, A Grammar of the Arabic Language, vol. 1, 3rd ed. (1896), §336 pp. 263-264: "The fractions, from a third up to a tenth, are expressed by words of the forms فُعْل، فُعُل".

## Arabic: a count of a thousand before a part word

Arabic and its lects read a count of a thousand or more as the count of the parts ([A count of zero or of a thousand before a part word](uralic-turkic.md#a-count-of-zero-or-of-a-thousand-before-a-part-word)). "ألفان وثلاث مئة ثلث" is 2300/3. A last count below the parts stays a mixed number: "ألف وثلاثة أرباع" is 1000 and three quarters, and "مليون ونصف" is one and a half million.

"ربع" is also a common noun, so the reading of a count with it has a low confidence, and "ألف ربع" stays two numbers. After "سنة", "عام" or "من" the count is a year or the whole. A dual such as "ثلثان" is two thirds and takes no count. A part word with a noun after it is a part of that noun, so after a count of 100 or more it is the denominator only where the words end: "دفع مئة ألف ثلث المبلغ" is 100000 and a third of the amount. A plural part word is counted only by a count that ends in 3 to 10 ("ألف وعشرة أخماس"). "أثمان" is eighths and also prices, so "دفعوا خمسة آلاف أثمان التذاكر" is 5000. The parts in "مئة وعشرون جزء من ألف شخص" keep their count. A singular one stands apart: "عام ألفين وعشرة ثلث السكان" is 2010 and a third. "ثلاثة أرباع السكان" stays three quarters.

```python
>>> read("ألفان وثلاث مئة ثلث", "ar"), read("خمسة آلاف سدس", "ar")
([('ألفان وثلاث مئة ثلث', '2300/3')], [('خمسة آلاف سدس', '2500/3')])
>>> read("ألف وثلاثة أرباع", "ar"), read("مليون ونصف", "ar")
([('ألف وثلاثة أرباع', '1000.75')], [('مليون ونصف', '1500000')])
>>> read("سنة ألفين ثلث السكان", "ar")
[('ألفين', '2000'), ('ثلث', '1/3')]
>>> read("مئة ألف ثلث", "ar"), read("دفع مئة ألف ثلث المبلغ", "ar")
([('مئة ألف ثلث', '100000/3')], [('مئة ألف', '100000'), ('ثلث', '1/3')])
```

> Wright, A Grammar of the Arabic Language, vol. 1 (1896), §319 and §326: a counted noun is singular after 11 and more ("أحد عشر ربع"), and a part word is a counted noun. SILVER: the count of a thousand or more before a part word has no saved source.
>
> Wright 1896, §336, p. 264: "نصف العشر" is 1/20, so a noun after a part word is the whole of that part. SILVER: no saved source has such a phrase after a count.

## Greek: a count before a part word of two words

After a count, a ten ordinal and a unit ordinal make one part word: "ένα δέκατο πέμπτο" is 1/15. Before other words the reading has the confidence 0.4, because "ένα δέκατο πέμπτο βραβείο" is a fifteenth prize. A comma keeps the count and the ordinal apart. "δέκατο" takes no "πρώτο" and no "δεύτερο", because 11 and 12 are one word. A hundred takes every ordinal from 1 to 12 and each round ten: "ένα εκατοστό πρώτο" is 1/101. "μηδέν" counts parts only where the words end, and "μηδέν δεύτερα" is zero seconds.

```python
>>> read('ένα δέκατο πέμπτο', 'el')
[('ένα δέκατο πέμπτο', '1/15')]
>>> [(m.text, m.confidence) for m in tag_numbers('ένα δέκατο πέμπτο του πλάτους', 'el')]
[('ένα δέκατο πέμπτο', 0.4)]
>>> read('το ένα, δέκατο τρίτο το άλλο', 'el')
[('ένα', '1'), ('δέκατο τρίτο', '13')]
>>> read('ένα εκατοστό πρώτο', 'el')
[('ένα εκατοστό πρώτο', '1/101')]
>>> read('μηδέν δέκατα τρίτα', 'el')
[('μηδέν δέκατα τρίτα', '0')]
>>> read('μηδέν δεύτερα', 'el')
[('μηδέν', '0'), ('δεύτερα', '2')]
>>> read('ένα δεκάκις χιλιοστό', 'el')
[('ένα δεκάκις χιλιοστό', '0.0001')]
```

> el.wikipedia «Σημαία της Νότιας Αφρικής» rev 11798568: "Κάθε περιχείλωση έχει πλάτος ένα δέκατο πέμπτο του πλάτους της σημαίας."

> el.wikipedia «Δύναμη του 10» rev 11550596, the table row of 10^-4: "δεκάκις χιλιοστό"

## Hebrew scale words, ordinals above ten and fractions over ten

Hebrew counts large numbers in the American scale with one change: 10^9 is "מיליארד". So 10^12 is "טריליון", 10^15 is "קוודריליון" and 10^18 is "קווינטיליון". The Academy of the Hebrew Language gave up "ביליון" in 2013, so `spell` never writes it, and the reader still reads it as 10^12. The writer goes up to 10^18 - 1.

An ordinal of 11 or more is the cardinal with the article "ה" before its first word. The bare cardinal is the second spelling. The reader reads both as the cardinal.

A fraction with a denominator above ten reads the numerator, "חלקי" and the denominator, both feminine. The writer keeps "מאית" and "אלפית" for 1/100 and 1/1000. A half after a whole part reads the whole part and "וחצי".

```python
>>> spell('1000000000000', 'he')[0].text
'טריליון'
>>> spell('3000000000000000', 'he', gender='masculine')[0].text
'שלושה קוודריליון'
>>> [s.text for s in spell('11', 'he', form='ordinal')]
['האחד עשר', 'אחד עשר']
>>> spell('1/11', 'he')[0].text
'אחת חלקי אחת עשרה'
>>> spell('23/2', 'he')[0].text
'אחת עשרה וחצי'
>>> read('שלוש עשרה חלקי עשרים', 'he')
[('שלוש עשרה חלקי עשרים', '0.65')]
>>> read('שלושה קוודריליון', 'he')
[('שלושה קוודריליון', '3000000000000000')]
```

> he.wikipedia "שמות מספרים" (revision 44323581): "ביליון (2), טריליון (3), קוודריליון (4), קווינטיליון (5)"; "יש 15 אפסים לפי השיטה האמריקנית"; "בישראל ובעברית נהוגה כיום שיטה המבוססת על השיטה האמריקאית בהבדל אחד": the quadrillion is 10^15.

[../known-defects.md](../known-defects.md) lists wrong readings and spellings of these languages, with their issues. The list is not complete.

---
[← Germanic languages](germanic.md) · [Home](../index.md) · [Hindi →](hi.md)
