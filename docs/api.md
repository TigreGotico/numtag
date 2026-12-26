# API reference

<!-- agent-hint
covers: Every public name of the package with its signature, fields and defaults.
source: numtag/__init__.py:__all__, numtag/tagger.py, numtag/mention.py, numtag/vague.py:tag_vague_quantities, numtag/roman.py
generated: no
verify: sed '/^\x60\x60\x60/d' docs/api.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: getting-started.md, values.md
-->

The package `numtag` exports thirty names: `tag_numbers`, `numbers_to_digits`, `languages`, `writer_languages`, `capabilities`, `tag_digit_runs`, `DigitRun`, `tag_mixed_measures`, `MixedMeasure`, `NumberMention`, `Part`, `Role`, `Kind`, `Form`, `Reason`, `Scale`, `is_canonical_value`, `UnsupportedLanguageError`, `NoWriterError`, `UnsupportedFormError`, `InvalidNumberError`, `OutOfRangeError`, `tag_vague_quantities`, `VagueQuantity`, `VagueKind`, `revision`, `spell`, `Spelling`, `SpellingReason` and `SpokenForm`. This page describes each of them. Every other module is internal.

```python
>>> import numtag
>>> sorted(numtag.__all__)
['DigitRun', 'Form', 'InvalidNumberError', 'Kind', 'MixedMeasure', 'NoWriterError', 'NumberMention', 'OutOfRangeError', 'Part', 'Reason', 'Role', 'Scale', 'Spelling', 'SpellingReason', 'SpokenForm', 'UnsupportedFormError', 'UnsupportedLanguageError', 'VagueKind', 'VagueQuantity', 'capabilities', 'is_canonical_value', 'languages', 'numbers_to_digits', 'revision', 'spell', 'tag_digit_runs', 'tag_mixed_measures', 'tag_numbers', 'tag_vague_quantities', 'writer_languages']
```

## tag_numbers

```text
tag_numbers(text: str, lang: str, *, scale: Scale | None = None, native_digits: bool = False) -> list[NumberMention]
```

`tag_numbers` returns every number in `text` as a list of `NumberMention` objects. The list is in reading order, and no two mentions overlap.

| Argument | Meaning |
|---|---|
| `text` | The text to read. numtag never changes it. |
| `lang` | A language tag. `pt-BR` reads Brazilian Portuguese and every other `pt` tag reads European Portuguese. `fr-BE`, `fr-CH`, `en-US` and `ca-ES-valencia` read their own lexicons. A `sr` tag writes Serbian in its likely script: a `sr-Latn` tag of any region and `sr-ME` write Latin letters, and `sr`, `sr-RS` and `sr-BA` write Cyrillic. Each reads both scripts. Every other `fr` tag reads `fr-FR`, and `no` reads Norwegian Bokmål. Every other tag reads the lexicon of its own language: `de-AT` reads `de`. An Arabic lect in the Arabic script with no lexicon reads `ar`, and the Marwari codes `rwr`, `dhd`, `mtr`, `swv` and `wry` read `mwr`, their macrolanguage. Any other language with no lexicon is refused, unless `numtag/neighbours.json` names a lexicon for it: `bs` reads `hr`, `gsw` reads `de-CH` and `zlm` reads `ms` ([adding-a-language.md](adding-a-language.md#the-lexicon-file)). The README lists the lexicons. The tag may use `-` or `_`, in any case. |
| `scale` | Optional, keyword only. `Scale.LONG`, `Scale.SHORT`, `"long"` or `"short"`. It replaces the default scale of the language. Read [number-scale.md](number-scale.md). |
| `native_digits` | Optional, keyword only, default `False`. With `True`, the Arabic-Indic and Extended Arabic-Indic digits read as the digits that they write in every language, and the Arabic decimal separator "٫" as the decimal mark of the language. Without it, a language reads only the digits of its own script (ar, fa, bn, hi, mwr and ne read their own). The `text` of a mention is the text as written. |

`tag_numbers` raises `UnsupportedLanguageError` for a language with no lexicon. It is a subclass of `ValueError`, so a caller can catch it alone and skip the text, or catch `ValueError` for every bad argument. A `scale` that is not a scale raises a plain `ValueError`. An empty value reads the default scale.

```python
>>> from numtag import UnsupportedLanguageError, tag_numbers, Scale
>>> try:
...     tag_numbers("хоёр", "mn")
... except UnsupportedLanguageError as error:
...     print(error)
no lexicon for language 'mn'
>>> tag_numbers("one", "en", scale="medium")
Traceback (most recent call last):
  ...
ValueError: 'medium' is not a valid Scale
>>> tag_numbers("one billion", "en", scale="")[0].number_scale
<Scale.SHORT: 'short'>
```

```python
>>> [(m.text, m.value) for m in tag_numbers("١٢٫٥ and ٣", "en")]
[]
>>> [(m.text, m.value) for m in tag_numbers("١٢٫٥ and ٣", "en", native_digits=True)]
[('١٢٫٥', '12.5'), ('٣', '3')]
```

An underscore between two letters, or after a combining mark, reads as a space: "twenty_one" is one number, and its span and its text hold the underscore. An underscore next to a digit is no space.

```python
>>> [(m.text, m.value, m.char_span) for m in tag_numbers("twenty_one", "en")]
[('twenty_one', '21', (0, 10))]
```

At each position, numtag takes the longest number that its grammar can read, from left to right. A number never crosses punctuation other than a hyphen ("twenty-one"). In Portuguese and English, one exception holds: a comma after a scale word can join two classes of one number. Read [rulings.md](rulings.md).

numtag loads the lexicon of a language on the first call for that language and scale, and keeps it in memory for later calls.

## NumberMention

A `NumberMention` is a frozen dataclass. It describes one number in the text.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open character range `(start, end)` of the words in the original text |
| `text` | `str` | The exact words: `text[start:end]` of the original text |
| `value` | `str` | The exact value as a canonical digit string. Read [values.md](values.md). |
| `kind` | `Kind` | Cardinal, ordinal, fraction or decimal |
| `form` | `Form` | Words, digits or both |
| `gender` | `str` or `None` | `"masculine"` or `"feminine"` when the words show it, else `None` |
| `confidence` | `float` | A fixed score in (0, 1] that the words are a number. Read [confidence-and-homographs.md](confidence-and-homographs.md). |
| `number_scale` | `Scale` or `None` | Keyword only. The scale that gave the value, set only when the value depends on the scale |
| `reasons` | `frozenset[Reason]` | Keyword only. Why the confidence is low. Empty for a sure number |
| `parts` | `tuple[Part, ...]` | Keyword only. The pieces of the mention in reading order. Read [Part](#part). |
| `lang` | `str` or `None` | Keyword only, left out of equality and of the representation. The name of the lexicon that read the mention ("pt-PT" for a "pt" call). `spoken` uses it |

```python
>>> m = tag_numbers("Recebeu 2,5 milhões de euros.", "pt-PT")[0]
>>> m.char_span, m.text, m.value, m.kind, m.form, m.gender, m.confidence, m.number_scale
((8, 19), '2,5 milhões', '2500000', <Kind.CARDINAL: 'cardinal'>, <Form.MIXED: 'mixed'>, None, 1.0, None)
```

The gender comes from the last word of the number that shows one. Portuguese words show it ("duas", "duzentos", "primeira", "2.ª"). English words do not, so an English mention has no gender.

```python
>>> [(m.text, m.gender) for m in tag_numbers("duas dúzias e o 2.º lugar", "pt-PT")]
[('duas dúzias', 'feminine'), ('2.º', 'masculine')]
```

A mention checks its own fields when it is made. It raises `ValueError` in these cases. The span does not fit the text, or the value is not canonical. `number_scale` is not a `Scale` or `None`, or `reasons` is not a frozenset of `Reason`. A part is not inside the mention or not in reading order.

```python
>>> from numtag import NumberMention, Kind, Form
>>> NumberMention((0, 3), "two", "2.0", Kind.CARDINAL, Form.WORDS)
Traceback (most recent call last):
  ...
ValueError: value '2.0' is not a canonical digit string
```

Two mentions are equal when all their fields are equal, except `confidence`, `reasons` and `parts`. Equality ignores them, so a test can compare readings without fixing a score. `number_scale` is part of equality.

```python
>>> a = NumberMention((0, 3), "two", "2", Kind.CARDINAL, Form.WORDS, confidence=1.0)
>>> b = NumberMention((0, 3), "two", "2", Kind.CARDINAL, Form.WORDS, confidence=0.3)
>>> a == b
True
```

### NumberMention.number

`mention.number` is the value as an `int` or a `float`, for a caller that does arithmetic. It is a property and no field, so equality ignores it. A whole value is an `int`. A fraction mention whose `float` is a whole number of 1 or more is an `int` too. Any other value is the nearest `float`. Where a `float` cannot hold the value (it is infinite, or it has no fraction as a `float`), a decimal rounds half up to an `int`. The property is `None` for a number with more digits than `sys.get_int_max_str_digits()` lets `str` write.

```python
>>> [m.number for m in tag_numbers("two hundred and five, two point five, one third", "en")]
[205, 2.5, 0.3333333333333333]
>>> tag_numbers("12000000000000000345.5", "en")[0].number
12000000000000000346
>>> tag_numbers("0." + "9" * 5000, "en")[0].number is None
True
```

## numbers_to_digits

```text
numbers_to_digits(text: str, lang: str, *, ordinals: bool = False, scale: Scale | None = None) -> str
```

`numbers_to_digits` returns `text` with each number that is written in words put in digits. Digits stay as written ("Version 2.0", "007"), and the Eastern digits become Western digits. The Arabic decimal separator "٫" becomes the decimal mark of the language: de "١٢٫٥" is "12,5". A sign word gives the signed value. An ordinal stays, unless `ordinals` is true. A fraction is its decimal value. A number that `NumberMention.number` cannot give stays as written. `lang` and `scale` are as in `tag_numbers`; `lang` raises `UnsupportedLanguageError` for a language with no lexicon.

Three language rules come from the lexicon. With `fraction_words_kept` (pt), the counts of a fraction go in digits and the fraction words stay. A fraction that ends in a word of `half_hour` (es, ca, it, ast, an, oc, fr, gl) keeps its words in the same way, so a clock time keeps its half hour. A count with the same word has the same form: "cinco y media tazas" is "5 y media tazas". The word alone also stays: "media hora" does not change. With `clock_colon_after` (de), a time with a point before one of the words is written with a colon.

```python
>>> from numtag import numbers_to_digits
>>> numbers_to_digits("Version 2.0 is the third of five, minus five and ٠٠٧", "en")
'Version 2.0 is the third of 5, -5 and 007'
>>> numbers_to_digits("the twenty-first of march", "en", ordinals=True)
'the 21 of march'
>>> numbers_to_digits("one third of the cake", "en")
'0.3333333333333333 of the cake'
>>> numbers_to_digits("dois e meio, doze vinte e cinco avos", "pt")
'2 e meio, 12 25 avos'
>>> numbers_to_digits("à cinq heures et demie", "fr")
'à 5 heures et demie'
>>> numbers_to_digits("um 13.30 Uhr", "de")
'um 13:30 Uhr'
```

## Part

A `Part` is a frozen dataclass. It is one piece of a mention: a word or a phrase with one role. `tag_numbers` always fills `NumberMention.parts`, in reading order. A clock reads the hour and the half of "às três e meia" from them:

```python
>>> tag_numbers("às três e meia", "pt-PT")[0].parts
(Part(role=<Role.COUNT: 'count'>, char_span=(3, 7), text='três', value='3'), Part(role=<Role.JOINER: 'joiner'>, char_span=(8, 9), text='e', value=None), Part(role=<Role.HALF: 'half'>, char_span=(10, 14), text='meia', value='0.5'))
```

| Field | Type | Meaning |
|---|---|---|
| `role` | `Role` | What the piece does in the number |
| `char_span` | `tuple[int, int]` | The character range in the original text, as the mention's `char_span` |
| `text` | `str` | The exact words: `text[start:end]` of the original text |
| `value` | `str` or `None` | The canonical value of the words of the part alone. `None` for a joiner, "of", a minus word or a decimal mark |

The mention value is the one exact answer. A caller does not add up the parts. A part value is the number that its words name alone. The half of "um milhão e meio" has the value 0.5, and the mention has 1500000. Deep time divides the mention value by the value of the last scale part:

```python
>>> m = tag_numbers("Há sessenta e seis milhões de anos.", "pt-PT")[0]
>>> [(p.role.value, p.text, p.value) for p in m.parts]
[('count', 'sessenta e seis', '66'), ('scale', 'milhões', '1000000')]
```

These rules decide the parts:

1. Every word of a mention is in exactly one part. Spaces, hyphens, the slash of a digit fraction and the comma between classes are in no part.
2. A count below the next scale word is one count part, with the joiners inside it: "sessenta e seis", "two hundred", "vigésimo primeiro".
3. A digit string is one part, with its group marks, its decimal mark and its sign: "1.234,5", "-5", "21st".
   A digit fraction is a count and a denominator: "3/4" is the count "3" and the denominator "4".
4. An article that the grammar reads as one is a count with the value 1: "a" in "a quarter", and in "a half" alone, which is the count "a" and the denominator "half". Any other article, ordinal prefix, ending or particle is in the part that it introduces or ends: "a half" in "one and a half", "a dozen" after "half", "doze avos".
5. An ordinal has no role of its own, because the mention kind says ORDINAL. "six thousand two hundredth" is the count "six", the scale "thousand" and the count "two hundredth" (200).
6. A word that holds two parts is one part. The dual "ألفين" (two thousand) is one scale part with the value 1000, and "ثلثان" (two thirds) is one denominator part with the value 3.
7. Inside a compound word, the parts follow its sub-words: "dreihunderttausend" is the count "dreihundert" and the scale "tausend". Where two sub-words share a letter (Swedish "ettusen"), the two parts overlap by that letter.
8. In a language whose scale stands before its count, a count right after a scale word multiplies it. That count is a part of its own, so rule 2 does not join it to the next count. A count after that one, or after a joiner, is added. Swahili "elfu mbili mia tano" is 1000 × 2 + 500, and "elfu na moja" is 1000 + 1. A scale word with no count right after it takes the count before it: "mia tano elfu" is 500 × 1000. The word "mia" (hundred) is inside a count: "mia tano" is the count 500.

```python
>>> for text in ("elfu mbili mia tano", "elfu na moja"):
...     m = tag_numbers(text, "sw")[0]
...     print(m.value, [(p.role.value, p.text, p.value) for p in m.parts])
2500 [('scale', 'elfu', '1000'), ('count', 'mbili', '2'), ('count', 'mia tano', '500')]
1001 [('scale', 'elfu', '1000'), ('joiner', 'na', None), ('count', 'moja', '1')]
```

The parts are flat, and they do not show the scope of a collective: "dois mil e duas dúzias" and "dois mil e duas centenas" have the same roles. Two parts compare equal when all their fields are equal.

```python
>>> [(p.role.value, p.text, p.value) for p in tag_numbers("one point two million", "en")[0].parts]
[('count', 'one', '1'), ('decimal_mark', 'point', None), ('decimals', 'two', '0.2'), ('scale', 'million', '1000000')]
```

A part checks its own fields when it is made. It raises `ValueError` in three cases. The span does not fit the text, the value is not canonical, or a role that names no number has a value.

```python
>>> from numtag import Part, Role
>>> Part(Role.JOINER, (0, 1), "e", "1")
Traceback (most recent call last):
  ...
ValueError: a joiner part takes no value
```

## Role

`Role` is a string enum. It says what a part does in the number.

| Member | Value | Example | Part value |
|---|---|---|---|
| `Role.COUNT` | `"count"` | "três", "sessenta e seis", "2,5", "a" in "a dozen" | Its number |
| `Role.SCALE` | `"scale"` | "mil", "milhões", "million", "thousandth" | Its power of ten, in the scale that `number_scale` states |
| `Role.COLLECTIVE` | `"collective"` | "dúzias", "dezena", "a dozen" after "half" | Its size: 12, 10 |
| `Role.OF` | `"of"` | "de" in "duas dúzias de milhar" | None |
| `Role.JOINER` | `"joiner"` | "e", "and" between two parts | None |
| `Role.HALF` | `"half"` | "meia", "meio", "einhalb", "a half" in "one and a half" | 0.5 |
| `Role.DENOMINATOR` | `"denominator"` | "terços", "quarter", "doze avos" | The whole number below the line: 3, 4, 12 |
| `Role.MINUS` | `"minus"` | "menos", "minus" | None |
| `Role.DECIMAL_MARK` | `"decimal_mark"` | "vírgula", "point" | None |
| `Role.DECIMALS` | `"decimals"` | "zero cinco" after "vírgula" | The fraction it adds: 0.05 |
| `Role.MANTISSA`, `Role.TIMES`, `Role.BASE`, `Role.EXPONENT` | | Scientific notation ("6.02e-23") | Reserved. numtag gives no part with these roles |

## Kind

`Kind` is a string enum. numtag sets it from the words and the value.

| Member | Value | When |
|---|---|---|
| `Kind.ORDINAL` | `"ordinal"` | The words name a position: "vigésimo primeiro", "2.º", "twenty-first", "3rd" |
| `Kind.CARDINAL` | `"cardinal"` | Any other whole value, also when the words hold a decimal mark or a half: "2,5 milhões", "um milhão e meio" |
| `Kind.DECIMAL` | `"decimal"` | A value that is not whole, written with a decimal mark: "dois vírgula cinco", "2.5" |
| `Kind.FRACTION` | `"fraction"` | A value that is not whole, written with a fraction word or a half: "três quartos", "mil e meio" |

The kind follows the words, and the form of the value follows the arithmetic. So a FRACTION can have a decimal value.

```python
>>> [(m.value, m.kind.value) for m in tag_numbers("dois milhões e quarto; cinco sextos; 2,5", "pt-PT")]
[('2000000.25', 'fraction'), ('5/6', 'fraction'), ('2.5', 'decimal')]
```

## Form

`Form` is a string enum. It tells how the number is written.

| Member | Value | Example |
|---|---|---|
| `Form.WORDS` | `"words"` | "dois milhões" |
| `Form.DIGITS` | `"digits"` | "2000000", "1.000.000", "21st" |
| `Form.MIXED` | `"mixed"` | "2 milhões" |
| `Form.ROMAN` | `"roman"` | "XIV", "Ⅻ" |

A minus word before digits does not change the form.

```python
>>> [(m.text, m.value, m.form.value) for m in tag_numbers("menos 5 e 2 milhões", "pt-PT")]
[('menos 5', '-5', 'digits'), ('2 milhões', '2000000', 'mixed')]
```

## Roman numerals

A Roman numeral is a mention with `Form.ROMAN`. Its value is a digit string, as for any other mention. The numeral is one count part. numtag reads a numeral only where no number word or digit string stands. So pt "MIL" and fr "DIX" keep their word reading.

```python
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("Luís XIV morreu em 1715.", "pt-PT")]
[('XIV', '14', 'ordinal'), ('1715', '1715', 'cardinal')]
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("see page XXI", "en")]
[('XXI', '21', 'cardinal', 0.4)]
>>> tag_numbers("Can I play the CD?", "en")
[]
```

The numeral must be well formed: 1 to 3999 in the standard subtractive form, all in upper case or all in lower case. "IIII", "IC" and "Xiv" are no numeral. The Unicode Roman numeral characters U+2160 to U+2188 are always numerals, and their value comes from the Unicode Standard.

A cue makes the numeral a sure ordinal:

| Cue | Example |
|---|---|
| A series noun before the numeral (`roman_series_noun`) | "século XIX", "World War II", "capítulo xii" |
| A series noun after a numeral that is no word | "the XXI century" |
| A title-case word before an upper-case numeral below 100 that is no word | "Luís XIV", "Edition XIV" |
| A regnal title (`roman_title`), then a name | "King Henry I", "D. João I", "Papst Benedikt XVI" |
| A cued numeral before it in a list, after a comma or a joiner, for a numeral that is no single letter: a word of the `roman_word` list counts here | "séculos XI, XII e XIII", fr "les chapitres XCIX et CC" |
| An ordinal suffix in lower case glued to an upper-case numeral of two letters or more, where the language sets `roman_ordinal_suffix`. A single letter with a suffix also needs one of the other cues | fr "au XXe siècle", "François Ier", "la Ve République" |

German writes every noun in title case, so in German a title-case word is no cue (setting `roman_title_case_cue`): "Größe XIV" is a cardinal with `Reason.HOMOGRAPH`. A capitalised word at the start of a sentence is a cue in the other languages too.

A title-case word is no cue for a numeral of 100 or more. Regnal numbers and the places of a named series stay below 100, so a larger numeral after a name is a year, a code or an abbreviation, and it reads as a cardinal with `Reason.HOMOGRAPH`. A regnal title or a series noun is still a cue for it.

```python
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("In MMXXIV we moved.", "en")]
[('MMXXIV', '2024', 'cardinal', 0.4)]
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("Le PDG de Total MDCC", "fr")]
[('MDCC', '1700', 'cardinal', 0.4)]
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("Super Bowl LVIII", "en")]
[('LVIII', '58', 'ordinal', 1.0)]
```

A numeral next to a digit is part of a code, and gives no mention: "Mazda CX5", "3XL".

With no cue, an upper-case numeral is a cardinal with `Reason.HOMOGRAPH` ("XIV" alone, "page XXI"). A lower-case numeral with no cue reads only as a list item at the start of a line (pt "ii)", "(iv)"). It gives no mention elsewhere, because most lower-case numerals are words ("mi", "vi").

A single letter is a numeral only as I, V or X. L, C, D and M alone are labels ("Part D", "Vitamin C"), and give no mention.

A single letter or a numeral in the language's `roman_word` list ("CD", "MIX", "IV") is far more often a pronoun, an initial or a label. It reads only in upper case, and only after one of two cues:

- a series noun before it ("World War I", "Part I"), or, for a listed word of two letters or more, a cued numeral before it in a list ("les chapitres XCIX et CC")
- a regnal title, then a name of one or two words on the same line: "King Henry I", "Queen Elizabeth I", "Pope John Paul I", "D. João I", "Papa Pio X". Only a one-letter title ends in a period ("D."), so "I met the King. Then I left." gives no mention.

A hyphenated name is one title-case word, as "Jean-Paul" in "Jean-Paul II" and "le pape Jean-Paul I".

A name alone, two names and a list are no cue. So these give no mention for the pronoun: "Can I get a math fact", "Play CD", "Give IV fluids" and "Henry I died". "tell John I am late", "I told Mary Jane I would come" and "After World War I, I moved" give none either. A capital letter before a name is an initial, not a numeral: "General D K Arya".

A word in the `roman_lower_word` list is a word only in lower case. So pt, es and it "vi" give no mention, and "Felipe VI" or "Paolo VI" read like any other numeral. All-caps text such as "EU VI UMA CENA" gives a cardinal with `Reason.HOMOGRAPH`, because an all-caps word is no title-case cue.

In English "I" is a pronoun, so a series noun before a single letter or a listed word counts only in title case (setting `roman_pronoun_letters`): "Part I" reads, "the part I like" and "which chapter I should read" do not. Other languages keep the lower-case noun: "século I", "siglo V".

numtag gives the value and the kind. How a numeral is said, "Luís XIV" as "catorze" or "D. João VI" as "sexto", is a rule of the speaking language and belongs to text2spoken.

## tag_digit_runs

`tag_digit_runs(text, lang)` returns each run of two or more spoken digits as a `DigitRun`. A person who dictates a date or a telephone number says digits one after the other, and the leading zeros have a meaning. `tag_numbers` reads each digit as its own mention, and it does not change. A run is a second view of the same mentions.

```python
>>> from numtag import tag_digit_runs, tag_numbers
>>> text = "zero sei zero sette duemilaventisei"
>>> [(m.text, m.value) for m in tag_numbers(text, "it")]
[('zero', '0'), ('sei', '6'), ('zero', '0'), ('sette', '7'), ('duemilaventisei', '2026')]
>>> [(run.text, run.digits, run.char_span) for run in tag_digit_runs(text, "it")]
[('zero sei zero sette', '0607', (0, 19))]

```

A digit is one cardinal word from 0 to 9 that is not an article. Only spaces stand between the digits of a run, so a comma or a word ends it. A number of two digits or more is no digit: in "venti tre duemilaventi" no run starts.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open extent of the run in the text |
| `text` | `str` | The words of the run |
| `digits` | `str` | Each digit in order, with the leading zeros. It is not a canonical value |
| `mentions` | `tuple[NumberMention, ...]` | The mentions of `tag_numbers` that the run joins. Left out of equality |

The grouping of the digits is the rule of the caller: "0607" is the sixth of July in a date and four digits in a telephone number.

## tag_mixed_measures

`tag_mixed_measures(text, lang)` returns each whole number that is followed by one unit word, a joiner and a fraction below one, as a `MixedMeasure`. `tag_numbers` reads the two numbers as two mentions, and it does not change.

```python
>>> from numtag import tag_mixed_measures, tag_numbers
>>> text = "due centimetri e mezzo"
>>> [(m.text, m.value) for m in tag_numbers(text, "it")]
[('due', '2'), ('mezzo', '0.5')]
>>> [(m.text, m.value, m.unit, m.unit_span) for m in tag_mixed_measures(text, "it")]
[('due centimetri e mezzo', '2.5', 'centimetri', (4, 14))]

```

Exactly two words stand between the two mentions: the unit, and a joiner of the language ("e", "y", "et", "and"). The first number is a cardinal with a whole value that is not negative. The second is a fraction below one: "e mezzo", "e un quarto", "e tre quarti", "e un terzo". The function does not know which words are units, so "due cani e mezzo litro" also gives a measure. A caller that has a list of units compares `unit` with it.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open extent of the measure in the text |
| `text` | `str` | The words of the measure |
| `value` | `str` | The sum of the two numbers, as a canonical digit string |
| `unit` | `str` | The word between the whole number and the joiner |
| `unit_span` | `tuple[int, int]` | The extent of the unit in the text |
| `mentions` | `tuple[NumberMention, NumberMention]` | The two mentions of `tag_numbers`. Left out of equality |

## languages, writer_languages and capabilities

`languages()` gives the name of each lexicon that reads numbers: the languages that `tag_numbers` reads. `writer_languages()` gives the names that `spell` writes. A writer-only lexicon ([lexicon-format.md](lexicon-format.md#writer-only-lexicons)) is in `writer_languages()` and not in `languages()`. `capabilities(lang)` says what `spell` writes for one language, and `reader` says whether `tag_numbers` reads it, so a caller selects a route when it starts and does not wait for an error. `capabilities` does not raise. A tag with no lexicon gives `reader` and `writer` False and an empty value for each other key.

```python
>>> import numtag
>>> "it" in numtag.languages(), "mt" in numtag.languages(), "mt" in numtag.writer_languages()
(True, True, True)
>>> "th" in numtag.languages(), "th" in numtag.writer_languages()
(False, True)
>>> numtag.capabilities("mt")["reader"], numtag.capabilities("mt")["writer"]
(True, True)
>>> numtag.capabilities("th")["reader"], numtag.capabilities("th")["writer"]
(False, True)
>>> numtag.capabilities("xx")
{'lang': 'xx', 'reader': False, 'writer': False, 'forms': {}, 'fraction': False, 'scientific': False, 'scales': (), 'decimals': (), 'negative': False}
>>> numtag.capabilities("en")["negative"], numtag.capabilities("kab")["negative"]
(True, False)
>>> table = numtag.capabilities("ar")
>>> sorted(table["forms"]), table["fraction"], table["decimals"]
(['cardinal', 'ordinal'], True, ('digits', 'number'))
>>> cardinal = table["forms"]["cardinal"]
>>> sorted(cardinal["cases"]), cardinal["names"], len(cardinal["maximum"])
(['accusative', 'genitive', 'nominative'], ('alif', 'fuel', 'joined', 'yaa'), 24)
>>> numtag.capabilities("ru")["forms"]["cardinal"]["cases"]["genitive"]
('feminine', 'masculine', 'neuter')

```

The table comes from the lexicon of the language. A test calls `spell` with the value 2 for each cell of each language. A cell says that the form has words, not that each value has them: an ordinal can start at 1, a case form can cover only some counts (the Czech case forms with a gender cover 1 to 4), and a value above `maximum` has no words. `spell` raises `OutOfRangeError` for such a value.

| Key | Meaning |
|---|---|
| `lang` | The name of the lexicon that the tag resolves to. For a tag with no lexicon, the tag as given |
| `reader` | True when `tag_numbers` reads the language. False for a writer-only lexicon and for a tag with no lexicon |
| `writer` | False when there is no writer. For a lexicon with no writer, only `lang`, `reader` and `negative` are present |
| `forms` | "cardinal" and "ordinal", when the language writes them |
| `forms[form]["genders"]` | The values of `gender` that the lexicon has words for. `spell` accepts masculine, feminine, neuter and plural: one of these that is not in the tuple gives the words of a call with no gender. Any other value raises `ValueError` |
| `forms[form]["cases"]` | Each case, with the values of `gender` that it takes. `None` in the tuple means that the case takes a call with no gender |
| `forms[form]["maximum"]` | The largest value that has words, for the default scale of the language |
| `forms[form]["names"]` | The names of the spelling variants of the form. Read [Spelling](#spelling) |
| `fraction` | True when `spell` writes a fraction such as "3/4" |
| `scientific` | True when `scientific=True` gives a reading |
| `decimals` | The values of `decimals` that give a reading. Empty when the language has no decimal word |
| `scales` | The scales that have a sub-form, for the `scale` argument |
| `negative` | True when the cardinal reads a negative value such as "-2" |

## tag_vague_quantities

```text
tag_vague_quantities(text: str, lang: str) -> list[VagueQuantity]
```

`tag_vague_quantities` returns the words of `text` that state an amount but no exact number. The list is in reading order, and no two results overlap. `lang` works as in `tag_numbers`, and a language with no lexicon raises `UnsupportedLanguageError`. A language with no `vague_quantifier` entries returns an empty list. English, Portuguese, Croatian, Turkish, Dutch and German have entries.

A vague word never becomes a digit, so `tag_numbers` gives no mention for it. A count before a plural scale word makes an ordinary number, and no vague quantity: "three million" is 3000000.

```python
>>> from numtag import tag_vague_quantities, VagueKind
>>> text = "Navios-tanque podem carregar desde várias centenas de toneladas."
>>> [(q.text, q.kind.value, q.scale, q.lower_bound) for q in tag_vague_quantities(text, "pt-PT")]
[('várias centenas', 'magnitude', '100', '200')]
>>> tag_numbers(text, "pt-PT")
[]
>>> tag_vague_quantities("It serves a region of three million people.", "en")
[]
```

There are two kinds of result.

| Kind | Words | `scale` | `lower_bound` |
|---|---|---|---|
| `VagueKind.MAGNITUDE` | a plural scale word with no count: "millions", "dozens", "milhares", "dezenas" | the scale word: "1000000", "12" | two of the scale: "2000000", "24" |
| `VagueKind.MAGNITUDE` | a vague word and the scale words after it: "several million", "a few dozen", "muitos mil milhões" | the product of the scale words: "1000000", "12", "1000000000" | two of the scale when one plural scale word follows ("alguns milhares"), else `None` |
| `VagueKind.MAGNITUDE` | a plural scale word and the scale word that it counts: "hundreds of thousands", "milhares de milhões" | the product of the scales: "100000", "1000000000" | two of the product: "200000", "2000000000" |
| `VagueKind.AMOUNT` | a vague word alone: "many", "several", "a few", "umpteen", "muitos", "alguns" | `None` | `None` |

```python
>>> text = "Benthic landers have deployment durations from a few days to several years."
>>> [(q.text, q.kind.value) for q in tag_vague_quantities(text, "en")]
[('a few', 'amount'), ('several', 'amount')]
>>> [(q.text, q.scale, q.lower_bound) for q in tag_vague_quantities("Several million years ago.", "en")]
[('Several million', '1000000', None)]
```

A word that is also an ordinary noun, adjective or adverb gets a low confidence and `Reason.HOMOGRAPH`, as in `tag_numbers`. "a lot" also names an area of land, and "bastante" also means "enough". A scale word after the vague word makes the quantity reading clear, but a scale word that is itself a homograph gives the low confidence back: "several scores" may mean test results.

```python
>>> [(q.text, q.confidence, sorted(q.reasons)) for q in tag_vague_quantities("O ciclismo é um esporte bastante popular.", "pt-BR")]
[('bastante', 0.4, [<Reason.HOMOGRAPH: 'homograph'>])]
```

"many" after "how" is no vague quantity, because "how many" asks for a number. Fixed counts are no vague quantity. "half a dozen" and "meia dúzia" have a value, so `tag_numbers` reads them.

## VagueQuantity

A `VagueQuantity` is a frozen dataclass.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open character range of the words, as in `NumberMention` |
| `text` | `str` | The exact words |
| `kind` | `VagueKind` | `MAGNITUDE` or `AMOUNT` |
| `scale` | `str` or `None` | The digit string of the scale of a magnitude, a positive whole number |
| `lower_bound` | `str` or `None` | Two of the scale, when the scale word is plural |
| `confidence` | `float` | A fixed score from 0 to 1, not part of equality |
| `reasons` | `frozenset[Reason]` | Keyword only, not part of equality. Why the confidence is low |

A `VagueQuantity` checks its fields when it is made. It raises `ValueError` in these cases. The span does not fit the text. An amount has a scale or a bound, or a magnitude has no scale. A scale or bound is not a positive whole digit string, or the bound is below the scale. The confidence is not a number from 0 to 1.

```python
>>> from numtag import VagueQuantity
>>> VagueQuantity((0, 7), "several", VagueKind.AMOUNT, "100")
Traceback (most recent call last):
  ...
ValueError: an amount takes no scale and no lower bound
```

## VagueKind

`VagueKind` is a string enum with two members: `VagueKind.MAGNITUDE` (`"magnitude"`) and `VagueKind.AMOUNT` (`"amount"`).

## Reason

`Reason` is a string enum. It says why a mention is not sure. Filter on the reason, and rank by the confidence: the scores can change in any release, and the reasons keep their meaning.

| Member | Value | When |
|---|---|---|
| `Reason.ARTICLE` | `"article"` | The word is also an article or an indefinite pronoun, and no number reading needs it: "comprei uma casa", "muéstrame una" |
| `Reason.HOMOGRAPH` | `"homograph"` | The word has a common sense that is no number, and the words around it do not decide: "segunda", "second", "nou" |

```python
>>> from numtag import Reason
>>> [(m.text, sorted(m.reasons)) for m in tag_numbers("Dá-me um segundo facto.", "pt-PT")]
[('um', [<Reason.ARTICLE: 'article'>]), ('segundo', [<Reason.HOMOGRAPH: 'homograph'>])]
>>> [m.value for m in tag_numbers("Comprei uma casa e dois carros.", "pt-PT") if Reason.ARTICLE not in m.reasons]
['2']
```

## Scale

`Scale` is a string enum with two members.

| Member | Value | Meaning |
|---|---|---|
| `Scale.SHORT` | `"short"` | A billion is a thousand millions (10^9) |
| `Scale.LONG` | `"long"` | A billion is a million millions (10^12) |

## is_canonical_value

`is_canonical_value(value: str) -> bool` is true when `value` has one of the three canonical forms. It checks the pattern only. A whole number has no leading zero and is not "-0". A decimal has no trailing zero. A fraction has no zero part. It does not check that a fraction is in lowest terms. The tagger's own arithmetic makes sure of that.

```python
>>> from numtag import is_canonical_value
>>> [is_canonical_value(v) for v in ("1200", "-2.5", "1/3", "007", "2.50", "-0")]
[True, True, True, False, False, False]
```

## spell

```text
spell(value: str | int | float | Decimal, lang: str, *, form=SpokenForm.CARDINAL, gender=None, case=None, scale=None, places=None, scientific=False, decimals=None, first=False, variant=None, decimal_word=None) -> tuple[Spelling, ...]
```

`spell` writes a number as words. An `int`, a `float` or a `Decimal` is the digit string of its decimal value, with no exponent and no trailing zeros: 1e-05 is "0.00001", and 2.50 is "2.5". A `float` that is not finite raises `InvalidNumberError`.

```python
>>> from decimal import Decimal
>>> from numtag import spell
>>> spell(21, "en")[0].text, spell(2.5, "en")[0].text, spell(Decimal("2.50"), "en")[0].text
('twenty-one', 'two point five', 'two point five')
>>> spell(1e-05, "en", first=True)[0].text
'zero point zero zero zero zero one'
```

It returns every accepted spelling of `value` in the language, best first. The first spelling is the default one. `value` is a canonical digit string ("21", "-2.5") or a fraction "n/m". `lang` works as in `tag_numbers`. A language with a lexicon and no `writer` block raises `NoWriterError`. A language with a writer and no rules for the requested form raises `UnsupportedFormError`. Both are subclasses of `UnsupportedLanguageError`, so a caller that falls back on that class keeps working. [lexicon-format.md](lexicon-format.md#the-writer-block) says what a block holds and how its rules run.

| Argument | Meaning |
|---|---|
| `form` | A `SpokenForm`: `CARDINAL` ("twenty-one"), `ORDINAL`, `YEAR` (the cardinal where the lexicon has no year rules) or `DIGITS` (each digit alone, with every zero of a string: "007" reads "zero zero seven" and "1.00" reads "one point zero zero". A fraction "n/m" reads as a fraction) |
| `gender` | `"masculine"`, `"feminine"` or `"neuter"`, or `"plural"` for a form whose plural has no gender (the Russian ordinal: "пятых"). It selects a reading where the lexicon lists one, and a lexicon that lists none reads the default. Any other value raises `ValueError` |
| `case` | A case name that the lexicon lists. Any other case raises `ValueError` |
| `scale` | `Scale.SHORT` or `Scale.LONG`. A lexicon with no scale rules ignores it |
| `places` | The count of decimals read, rounded half away from zero. The default is the lexicon's |
| `scientific` | Read a large or small value as a mantissa and an exponent. A lexicon with no words for it raises `UnsupportedFormError` |
| `decimals` | `"digits"` reads one word for each decimal, and `"number"` reads the decimals as one number ("dois vírgula vinte e cinco"). Both keep the trailing zeros as written: "1.80" reads "um vírgula oito zero" and "um vírgula oitenta". Decimals that are all zeros are not read, except in the form `DIGITS`: "3.00" reads "três". `"fraction"` reads the whole part with a whole word and the decimals as a fraction of a power of ten (ru "две целых двадцать пять сотых"). The power of ten follows the decimals as written: "2.50" reads "две целых пятьдесят сотых" and "2.5" reads "две целых пять десятых", also with `places=2`. `places` rounds, and a rounded value keeps its last zeros: "2.504" with `places=2` reads "две целых пятьдесят сотых". Another value raises `ValueError`. The default is the lexicon's, and a lexicon can list more reads as variant spellings |

```python
>>> from numtag import SpokenForm, spell, tag_numbers
>>> [s.text for s in spell("21", "id")]
['dua puluh satu']
>>> spell("2.25", "ms")[0].text, spell("-1500", "id")[0].text
('dua perpuluhan dua lima', 'minus seribu lima ratus')
>>> spell("2", "id", form=SpokenForm.ORDINAL)[0].text, spell("1", "id", form=SpokenForm.ORDINAL)[0].text
('kedua', 'pertama')
>>> spell("21", "id", form=SpokenForm.DIGITS)[0].text
'dua satu'
>>> spell("031", "en", form=SpokenForm.DIGITS)[0].text, spell("031", "en")[0].text
('zero three one', 'thirty-one')
>>> spell("2/3", "id")[0].text, spell("-1/4", "id")[0].text
('dua pertiga', 'minus seperempat')
>>> spell("1500000000", "ms", scientific=True)[0].text
'satu perpuluhan lima kali sepuluh pangkat sembilan'
```

`first=True` returns a tuple with only the first spelling, the same spelling as `spell(...)[0]`. `spell` then renders no other variant, so the call is faster. An error that only a later variant gives does not occur.

```python
>>> [s.text for s in spell("123", "ar")]
['مئة وثلاثة وعشرون', 'مائة وثلاثة وعشرون']
>>> [s.text for s in spell("123", "ar", first=True)]
['مئة وثلاثة وعشرون']
```

`variant` names a spelling variant that `capabilities(lang)` lists under the `names` of the form. `spell` then returns only the spellings that carry the name, or the spellings of the call with no `variant` when no spelling of the number carries it. A name that the form does not have raises `UnsupportedFormError` with `missing == "form"`. A returned spelling keeps its `rank` in the full list, so `rank` 0 does not mark the named variant.

```python
>>> spell("500", "ar", variant="joined", first=True)[0].text
'خمسمئة'
>>> spell("45", "ar", variant="joined", first=True)[0].text
'خمسة وأربعون'
```

`variant` also takes a tuple of names. `spell` then returns the spellings that hold each name. The names apply in order, and a name that no spelling left holds is skipped. A name that the form does not have raises `UnsupportedFormError`, as a single name does. A list, or any other type, raises `ValueError`.

```python
>>> spell("2000000000300", "ar", variant=("joined", "yaa"), first=True)[0].text
'تريليونان وثلاثمئة'
>>> spell("2300", "ar", variant=("joined", "yaa"), first=True)[0].text
'ألفان وثلاثمئة'
```

`decimal_word` names the word between the whole part and the decimals. It is one of the decimal words of the lexicon: the first one, which is the default, or one of the others. Any other word raises `UnsupportedFormError` with `missing == "decimal"`, and the message lists the words of the lexicon. A lexicon with one decimal word takes that word only. In `ru`, `uk`, `cs`, `sl` and `gl` the default reading of decimals is a fraction of a power of ten, which has no decimal word, so `decimal_word` does not change the first spelling: use it with `decimals="digits"` or `decimals="number"`.

```python
>>> spell("2.5", "ar", decimal_word="فاصلة", first=True)[0].text
'اثنان فاصلة خمسة'
>>> spell("2.5", "acw", case="genitive", decimal_word="فاصلة", first=True)[0].text
'اثنين فاصلة خمسة'
>>> spell("2.5", "ar", decimal_word="نقطة")
Traceback (most recent call last):
  ...
numtag.writer.UnsupportedFormError: ar: no decimal word 'نقطة'; it has ['فاصل', 'فاصلة']
```

A fraction reads its numerator and its denominator in the nominative. For another case, spell the two numbers: the cardinal in the case, and the ordinal with `gender="plural"` in the same case.

```python
>>> spell("2/5", "ru")[0].text
'две пятых'
>>> f'{spell("2", "ru", gender="feminine", case="instrumental")[0].text} {spell("5", "ru", form=SpokenForm.ORDINAL, gender="plural", case="instrumental")[0].text}'
'двумя пятыми'
```

A whole number, a negative ordinal, or a term of a fraction above the largest value that the scale words of the lexicon name raises `OutOfRangeError`. The message names the language and that value, and `spell` never drops digits to fit. `scientific=True` reads the exponent form instead.

### Errors of `spell`

Every error of `spell` is a `ValueError`. Each class below is a subclass of `ValueError`, so `except ValueError` catches all of them.

| Class | When | Attributes | What a caller does |
|---|---|---|---|
| `UnsupportedLanguageError` | No lexicon reads the language | none | Use a different language, or skip the text |
| `NoWriterError` | The lexicon has no writer. It is a subclass of `UnsupportedLanguageError` | none | Use a different language, or show the digits |
| `UnsupportedFormError` | The language has a writer, but no words for the form, gender, case, sign, decimals or scientific reading that the call asks for. It is a subclass of `UnsupportedLanguageError` | `missing`: `"form"`, `"gender"`, `"case"`, `"sign"`, `"decimal"` or `"scientific"` | Read `capabilities` first, or call again without the part that `missing` names |
| `InvalidNumberError` | The value is not a number that `spell` reads: "+5", ".5", "abc", "1 1/2", "1/0" | none | Correct the value. This is an error of the caller |
| `OutOfRangeError` | The value is above the largest number that the form has words for | `maximum`: that number, as a digit string | Use `scientific=True`, or show the digits |
| `ValueError` | A `gender`, `case`, `decimals` or `scale` name that no language has, such as `gender="femenine"` | none | Correct the name. This is an error of the caller |

Each lexicon of the package has a writer, so `NoWriterError` comes only from a lexicon file that has no `writer` block.

| Input | Exception | Message |
|---|---|---|
| `spell("3", "mn")`, a language with no lexicon | `UnsupportedLanguageError` | `no lexicon for language 'mn'` |
| `spell("3", "an", form=SpokenForm.ORDINAL)`, a form that the writer lacks | `UnsupportedFormError`, `missing="form"` | `an: no ordinal form` |
| `spell("3/4", "an")`, a fraction in a language with no ordinal | `UnsupportedFormError`, `missing="form"` | `an: no fraction form` |
| `spell("2.5", "en", decimals="fraction")`, a language with no fraction reading of decimals | `UnsupportedFormError`, `missing="decimal"` | `en: no fraction reading of decimals` |
| `spell("1.00", "ja", form=SpokenForm.DIGITS)`, written decimals in a language with no decimal word | `UnsupportedFormError`, `missing="decimal"` | `ja: no decimal word; a number with decimals has no reading` |
| `spell("1500", "zh", scientific=True)`, a language with no scientific reading | `UnsupportedFormError`, `missing="scientific"` | `zh: no scientific form` |
| `spell("-1", "kab")`, a language with no minus word | `UnsupportedFormError`, `missing="sign"` | `rule set 'cardinal' has no rule for negative numbers` |
| `spell("3", "en", case="dative")`, a case that the lexicon lacks | `UnsupportedFormError`, `missing="case"` | `en: no case 'dative'; it has []` |
| `spell("0", "id", form=SpokenForm.ORDINAL)`, an ordinal below its minimum | `UnsupportedFormError`, `missing="form"` | `ordinals must be whole numbers from 1` |
| `spell("1000000000000000000000000000000000", "en")`, 10^33 | `OutOfRangeError` | `en: the lexicon writes no number above 999999999999999999999999999999999` |
| `spell("-1000000000000000000000000", "da", form=SpokenForm.ORDINAL)`, a negative ordinal above the maximum | `OutOfRangeError` | `da: the lexicon writes no number above 999999999999999999999999` |
| `spell("1/0", "en")` | `InvalidNumberError` | `denominator is zero: 1/0` |
| `spell("+5", "en")` | `InvalidNumberError` | `'+5' is not a digit string` |
| `spell("3", "en", gender="f")` | `ValueError` | `en: no gender 'f'; use 'masculine', 'feminine', 'neuter', 'plural'` |

A `gender` that the language does not use for the form reads the default. A fraction reads each term as a cardinal, so a numerator or a denominator above the maximum of the cardinal raises as a whole number does.

```python
>>> spell("0", "id", form=SpokenForm.ORDINAL)
Traceback (most recent call last):
  ...
numtag.writer.UnsupportedFormError: ordinals must be whole numbers from 1
>>> spell("1", "id", case="genitive")
Traceback (most recent call last):
  ...
numtag.writer.UnsupportedFormError: id: no case 'genitive'; it has []
>>> try:
...     spell("1" + "0" * 40, "en")
... except numtag.OutOfRangeError as error:
...     print(error.maximum == "9" * 33)
True
>>> try:
...     spell("-1", "kab")
... except numtag.UnsupportedFormError as error:
...     print(error.missing)
sign
```

## Spelling

A `Spelling` is a frozen dataclass of `text`, `reason`, `rank` and `names`. The `rank` is the place in the list of the lexicon, from 0. The `names` are a frozenset of short words that say what the variant is, empty for the default spelling and for a variant that the lexicon does not name. Equality ignores `names`. The `reason` is a `SpellingReason`: `standard`, `no_conjunction`, `variant_spelling` or `strong` (the declension with no article before the number: de "drittem" after "dritten"). A lexicon lists the spellings of a form in the order that its sources set, and numtag computes no score. A difference of region ("dezasseis" and "dezesseis") is a different lexicon and not a rank.

To pick a named variant, filter on `names`, and not on the text. Arabic names the one-word hundreds `joined`, the spelling مائة with an alif `alif` and the spelling تريليون with ي `yaa`:

```python
>>> [s.text for s in spell("900", "ar") if "joined" in s.names]
['تسعمئة', 'تسعمائة']
>>> [s.text for s in spell("900", "ar") if s.names == {"joined"}]
['تسعمئة']
>>> [(s.text, sorted(s.names)) for s in spell("900", "ar") if "alif" in s.names]
[('تسع مائة', ['alif']), ('تسعمائة', ['alif', 'joined'])]
>>> [(s.text, sorted(s.names)) for s in spell("2000000000000", "ar") if "yaa" in s.names]
[('تريليونان', ['yaa'])]
```

Swiss French writes "huitante" first, the word of Vaud, Fribourg and Valais, and names the spelling of Geneva, Neuchâtel and Jura `quatrevingts`. A number with no 80 in it has no such spelling:

```python
>>> [(s.text, sorted(s.names)) for s in spell("1980", "fr-CH") if "traitdunion" not in s.names]
[('mille neuf cent huitante', []), ('mille neuf cent quatre-vingts', ['quatrevingts'])]
>>> [s.text for s in spell("1970", "fr-CH") if "quatrevingts" in s.names]
[]
```

German has year rules. A year from 1100 to 1999 counts in hundreds, and "hundert" and "tausend" have no "ein" before them:

```python
>>> [spell(year, "de", form=SpokenForm.YEAR)[0].text for year in ("1999", "1040", "107", "2024")]
['neunzehnhundertneunundneunzig', 'tausendvierzig', 'hundertsieben', 'zweitausendvierundzwanzig']
>>> spell("1999", "de")[0].text
'eintausendneunhundertneunundneunzig'
```

## NumberMention.spoken

```text
NumberMention.spoken(lang=None, *, form=None, gender=None, case=None, scale=None, places=None) -> tuple[Spelling, ...]
```

`spoken` writes the value of a mention as words. It calls `spell` with the value. `lang` defaults to the lexicon that read the mention. `form` defaults to the ordinal for an ordinal mention and to the cardinal for every other kind, and `gender` defaults to the gender of the mention. A digit mention gives its words, and a word mention gives the canonical words of its value. A fraction mention speaks as a fraction in lowest terms, also when its value is a finite decimal: "setengah" has the value 0.5 and speaks "setengah".

```python
>>> tag_numbers("dua puluh satu orang", "id")[0].spoken()[0].text
'dua puluh satu'
>>> tag_numbers("21 orang", "ms")[0].spoken()[0].text
'dua puluh satu'
>>> tag_numbers("kedua", "id")[0].spoken("ms", form=SpokenForm.CARDINAL)[0].text
'dua'
>>> [tag_numbers(text, "id")[0].spoken()[0].text for text in ("setengah", "tiga perempat")]
['setengah', 'tiga perempat']
```

## revision

```text
revision(lang: str) -> str
```

`revision` returns the revision of the lexicon that `lang` reads: the sha256, as 64 hex digits, of the canonical bytes of that lexicon after its base lexicon is merged in. `lang` works as in `tag_numbers`, and a language with no lexicon raises `UnsupportedLanguageError`. The revision changes when any word, setting or source of the lexicon or of its base changes. A package that records which rules it ran with adds the revision of each lexicon it read to its own. Read [lexicon-format.md](lexicon-format.md).

```python
>>> from numtag import revision
>>> len(revision("pt")), revision("pt") == revision("pt-PT"), revision("pt") == revision("pt-BR")
(64, True, False)
```

---
[← Getting started](getting-started.md) · [Home](index.md) · [Values →](values.md)
