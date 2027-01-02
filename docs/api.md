# API reference

<!-- agent-hint
covers: Every public name of the package: signature, arguments, result, errors and one example, with a link to the guide.
source: numtag/__init__.py:__all__, numtag/tagger.py, numtag/mention.py, numtag/convert.py, numtag/vague.py, numtag/writer.py
generated: no
verify: DOCS_FILES=docs/api.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k "TestDocExamples or TestPublicNames"
see: getting-started.md, errors.md
-->

This page gives each public name of the package `numtag`: its signature, its arguments, what it returns and which errors it raises. Every other module is internal. The guides show how to use each one.

| Task | Names |
|---|---|
| Find numbers | [`tag_numbers`](#tag_numbers), [`tag_digit_runs`](#tag_digit_runs), [`tag_mixed_measures`](#tag_mixed_measures), [`tag_vague_quantities`](#tag_vague_quantities) |
| Write numbers | [`spell`](#spell), [`numbers_to_digits`](#numbers_to_digits) |
| Ask about a language | [`capabilities`](#capabilities), [`languages`](#languages-and-writer_languages), [`writer_languages`](#languages-and-writer_languages), [`revision`](#revision) |
| Check a value | [`is_canonical_value`](#is_canonical_value) |
| Results | [`NumberMention`](#numbermention), [`Part`](#part), [`DigitRun`](#digitrun), [`MixedMeasure`](#mixedmeasure), [`VagueQuantity`](#vaguequantity), [`Spelling`](#spelling) |
| Enums | [`Kind`](#kind), [`Form`](#form), [`Role`](#role), [`Reason`](#reason), [`Scale`](#scale), [`VagueKind`](#vaguekind), [`SpokenForm`](#spokenform), [`SpellingReason`](#spellingreason) |
| Errors | [`UnsupportedLanguageError`, `NoWriterError`, `UnsupportedFormError`, `InvalidNumberError`, `OutOfRangeError`](#errors) |

In every function, `lang` is a [language tag](getting-started.md#language-tags).

## tag_numbers

```text
tag_numbers(text: str, lang: str, *, scale: Scale | None = None, native_digits: bool = False) -> list[NumberMention]
```

`tag_numbers` returns every number in `text` as a list of `NumberMention` objects. The list is in reading order, and no two mentions overlap.

| Argument | Meaning |
|---|---|
| `text` | The text to read. numtag never changes it. |
| `lang` | The language tag of the text. |
| `scale` | `Scale.LONG`, `Scale.SHORT`, `"long"` or `"short"`. It replaces the default scale of the language ([number-scale.md](number-scale.md)). An empty value reads the default scale. |
| `native_digits` | With `True`, the Arabic-Indic and Extended Arabic-Indic digits read in every language ([other-views.md](other-views.md#read-eastern-arabic-digits-in-every-language)). Without it, every language reads 0 to 9, and some languages also read the digits of their own script. |

It raises `UnsupportedLanguageError` for a language with no lexicon and for a writer-only lexicon, and `ValueError` for a `scale` that is not a scale.

```python
>>> from numtag import Scale, tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("She paid two hundred and five euros for 3 chairs.", "en")]
[('two hundred and five', '205'), ('3', '3')]
>>> tag_numbers("one", "en", scale="medium")
Traceback (most recent call last):
  ...
ValueError: 'medium' is not a valid Scale
>>> tag_numbers("one billion", "en", scale="")[0].number_scale
<Scale.SHORT: 'short'>
```

At each position, numtag takes the longest number that its grammar can read, from left to right. A number never crosses punctuation, except a hyphen ("twenty-one") and the slash of a digit fraction ("3/4"). In English, Portuguese and Swahili, a comma after a scale word can also join two classes of one number ([languages/en.md](languages/en.md#a-comma-between-classes), [languages/pt.md](languages/pt.md#a-comma-between-classes)). A line break counts as a space, so "twenty" at the end of a line and "one" on the next line are 21. Read the lines one by one when each line stands alone. An underscore between two letters, or after a combining mark, reads as a space, and an underscore next to a digit does not.

```python
>>> [(m.text, m.value, m.char_span) for m in tag_numbers("twenty_one", "en")]
[('twenty_one', '21', (0, 10))]
```

The first call for a language and a scale loads its lexicon. Later calls use the lexicon in memory.

## tag_digit_runs

```text
tag_digit_runs(text: str, lang: str) -> list[DigitRun]
```

`tag_digit_runs` returns each run of two or more spoken digits as a [`DigitRun`](#digitrun). It raises `UnsupportedLanguageError` as `tag_numbers` does. Read [other-views.md](other-views.md#join-dictated-digits).

```python
>>> from numtag import tag_digit_runs
>>> tag_digit_runs("zero sei zero sette", "it")[0].digits
'0607'
```

## tag_mixed_measures

```text
tag_mixed_measures(text: str, lang: str) -> list[MixedMeasure]
```

`tag_mixed_measures` returns each whole number that is followed by one unit word, a joiner and a fraction below one, as a [`MixedMeasure`](#mixedmeasure). It raises `UnsupportedLanguageError` as `tag_numbers` does. Read [other-views.md](other-views.md#join-a-measure-and-its-half).

```python
>>> from numtag import tag_mixed_measures
>>> [(m.value, m.unit) for m in tag_mixed_measures("due centimetri e mezzo", "it")]
[('2.5', 'centimetri')]
```

## tag_vague_quantities

```text
tag_vague_quantities(text: str, lang: str) -> list[VagueQuantity]
```

`tag_vague_quantities` returns the words of `text` that state an amount but no exact number, in reading order, each as a [`VagueQuantity`](#vaguequantity). It raises `UnsupportedLanguageError` as `tag_numbers` does. A language whose lexicon has no vague words returns an empty list. Read [vague-quantities.md](vague-quantities.md).

```python
>>> from numtag import tag_vague_quantities
>>> [(q.text, q.scale) for q in tag_vague_quantities("Several million years ago.", "en")]
[('Several million', '1000000')]
```

## numbers_to_digits

```text
numbers_to_digits(text: str, lang: str, *, ordinals: bool = False, scale: Scale | None = None) -> str
```

`numbers_to_digits` returns `text` with each number that is written in words put in digits. With `ordinals=True`, it also writes an ordinal in digits. `scale` and the errors are as in `tag_numbers`. Read [other-views.md](other-views.md#write-a-text-with-digits).

```python
>>> from numtag import numbers_to_digits
>>> numbers_to_digits("Bring twelve cups and minus five.", "en")
'Bring 12 cups and -5.'
```

## spell

```text
spell(value: str | int | float | Decimal, lang: str, *, form=SpokenForm.CARDINAL, gender=None, case=None, scale=None, places=None, scientific=False, decimals=None, first=False, variant=None, decimal_word=None) -> tuple[Spelling, ...]
```

`spell` returns every accepted spelling of `value` in the language, best first. The first [`Spelling`](#spelling) is the default one.

| Argument | Meaning |
|---|---|
| `value` | A digit string ("21", "-2.5"), a fraction "n/m", an `int`, a `float` or a `Decimal`. A Python number is the digit string of its decimal value: 1e-05 is "0.00001" and 2.50 is "2.5". A `float` that is not finite raises `InvalidNumberError`. |
| `form` | A [`SpokenForm`](#spokenform), or its value as a string. |
| `gender` | `"masculine"`, `"feminine"`, `"neuter"`, or `"plural"` for a form whose plural has no gender. A gender that the language does not use reads the default. |
| `case` | A case name that the lexicon lists. |
| `scale` | `Scale.SHORT` or `Scale.LONG`. A lexicon with no scale rules ignores it. |
| `places` | The count of decimals to read, rounded half away from zero. **The default is 3 in every language**, so "3.14159" reads "three point one four two". A value below 0 reads as 0, also with `scientific=True`. The form `DIGITS` ignores it and reads every decimal. |
| `scientific` | With `True`, a value reads as a mantissa and an exponent. |
| `decimals` | `"digits"`, `"number"` or `"fraction"`: how the decimals read. The default is the lexicon's. |
| `first` | With `True`, the result holds only the first spelling, and `spell` renders no other. |
| `variant` | A variant name, or a tuple of names. The result holds only the spellings with that name, or the usual result when no spelling of the number has it. |
| `decimal_word` | One of the decimal words of the lexicon, in place of the first one. |

Each error is a `ValueError`. [errors.md](errors.md) gives each class, when it comes and what the caller does. [writing-numbers.md](writing-numbers.md) shows each argument with examples.

```python
>>> from decimal import Decimal
>>> from numtag import spell
>>> spell(21, "en")[0].text, spell("2.5", "en")[0].text, spell(Decimal("2.50"), "en")[0].text
('twenty-one', 'two point five', 'two point five')
>>> spell("2", "pt-PT", form="ordinal", gender="feminine", first=True)[0].text
'segunda'
```

## languages and writer_languages

```text
languages() -> tuple[str, ...]
writer_languages() -> tuple[str, ...]
```

`languages` returns the name of each lexicon that `tag_numbers` reads. `writer_languages` returns the name of each lexicon that `spell` writes. A writer-only lexicon is in the second list only.

```python
>>> from numtag import languages, writer_languages
>>> "it" in languages(), "it" in writer_languages()
(True, True)
>>> "lo" in languages(), "lo" in writer_languages()
(False, True)
```

## capabilities

```text
capabilities(lang: str) -> dict
```

`capabilities` tells what numtag reads and writes in a language, so that a caller can ask before the call. It raises no error: a tag with no lexicon gives `reader` and `writer` False. [errors.md](errors.md#ask-first-capabilities) gives each key.

```python
>>> from numtag import capabilities
>>> table = capabilities("de-AT")
>>> table["lang"], table["reader"], sorted(table["forms"])
('de', True, ['cardinal', 'ordinal', 'year'])
```

## revision

```text
revision(lang: str) -> str
```

`revision` returns the revision of the lexicon that `lang` reads: the sha256, as 64 hex digits, of the canonical bytes of that lexicon after its base lexicon is merged in. A language with no lexicon raises `UnsupportedLanguageError`. The revision changes when any word, setting or source of the lexicon or of its base changes. A package that records which rules it ran with adds the revision of each lexicon it read to its own. Read [lexicon-format.md](lexicon-format.md#revision).

```python
>>> from numtag import revision
>>> len(revision("pt")), revision("pt") == revision("pt-PT"), revision("pt") == revision("pt-BR")
(64, True, False)
```

## is_canonical_value

`is_canonical_value(value: str) -> bool` is true when `value` has one of the three canonical forms. It checks the pattern only. A whole number has no leading zero and is not "-0". A decimal has no trailing zero. A fraction has no zero part. It does not check that a fraction is in lowest terms. Read [values.md](values.md).

```python
>>> from numtag import is_canonical_value
>>> [is_canonical_value(v) for v in ("1200", "-2.5", "1/3", "007", "2.50", "-0")]
[True, True, True, False, False, False]
```

## NumberMention

A `NumberMention` is a frozen dataclass. It describes one number in the text.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open character range `(start, end)` of the words in the original text |
| `text` | `str` | The exact words: `text[start:end]` of the original text |
| `value` | `str` | The exact value as a canonical digit string. Read [values.md](values.md). |
| `kind` | `Kind` | Cardinal, ordinal, fraction or decimal |
| `form` | `Form` | Words, digits, both, or a Roman numeral |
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

A mention checks its own fields when it is made. It raises `ValueError` in these cases. The span does not fit the text, or the value is not canonical. `number_scale` is not a `Scale` or `None`, or `reasons` is not a frozenset of `Reason`. A part is not a `Part`, is not inside the mention or is not in reading order.

```python
>>> from numtag import NumberMention, Kind, Form
>>> NumberMention((0, 3), "two", "2.0", Kind.CARDINAL, Form.WORDS)
Traceback (most recent call last):
  ...
ValueError: value '2.0' is not a canonical digit string
```

Two mentions are equal when all their fields are equal, except `confidence`, `reasons`, `parts` and `lang`. Equality ignores them, so a test can compare readings without fixing a score. `number_scale` is part of equality.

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

### NumberMention.spoken

```text
NumberMention.spoken(lang=None, *, form=None, gender=None, case=None, scale=None, places=None) -> tuple[Spelling, ...]
```

`spoken` writes the value of the mention as words with `spell`, and raises the same errors. `lang` defaults to the lexicon that read the mention. A mention that you make by hand has none, and then the call raises `ValueError` without `lang`. `form` defaults to the ordinal for an ordinal mention and to the cardinal for every other kind. `gender` defaults to the gender of the mention. Read [writing-numbers.md](writing-numbers.md#speak-a-mention).

```python
>>> tag_numbers("The bus holds 21 people.", "en")[0].spoken()[0].text
'twenty-one'
```

## Part

A `Part` is a frozen dataclass: one piece of a mention, with one role. [parts.md](parts.md) gives the rules and examples.

| Field | Type | Meaning |
|---|---|---|
| `role` | `Role` | What the piece does in the number |
| `char_span` | `tuple[int, int]` | The character range in the original text, as the mention's `char_span` |
| `text` | `str` | The exact words: `text[start:end]` of the original text |
| `value` | `str` or `None` | The canonical value of the words of the part alone. `None` for a joiner, "of", a minus word or a decimal mark |

A part checks its own fields when it is made. It raises `ValueError` in these cases. The role is not a `Role`. The span does not fit the text. The value is not canonical. A role that names no number has a value, or a role that names a number has none.

```python
>>> from numtag import Part, Role
>>> Part(Role.JOINER, (0, 1), "e", "1")
Traceback (most recent call last):
  ...
ValueError: a joiner part takes no value
```

## DigitRun

A `DigitRun` is a frozen dataclass.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open extent of the run in the text |
| `text` | `str` | The words of the run |
| `digits` | `str` | Each digit in order, with the leading zeros. It is not a canonical value |
| `mentions` | `tuple[NumberMention, ...]` | The mentions of `tag_numbers` that the run joins. Left out of equality |

## MixedMeasure

A `MixedMeasure` is a frozen dataclass.

| Field | Type | Meaning |
|---|---|---|
| `char_span` | `tuple[int, int]` | The half-open extent of the measure in the text |
| `text` | `str` | The words of the measure |
| `value` | `str` | The sum of the two numbers, as a canonical digit string |
| `unit` | `str` | The word between the whole number and the joiner |
| `unit_span` | `tuple[int, int]` | The extent of the unit in the text |
| `mentions` | `tuple[NumberMention, NumberMention]` | The two mentions of `tag_numbers`. Left out of equality |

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

A `VagueQuantity` checks its fields when it is made. It raises `ValueError` in these cases. The span does not fit the text. An amount has a scale or a bound, or a magnitude has no scale. A scale or bound is not a positive whole digit string, or the bound is below the scale. The kind is not a `VagueKind`. The confidence is not a number from 0 to 1, or `reasons` is not a frozenset of `Reason`.

```python
>>> from numtag import VagueKind, VagueQuantity
>>> VagueQuantity((0, 7), "several", VagueKind.AMOUNT, "100")
Traceback (most recent call last):
  ...
ValueError: an amount takes no scale and no lower bound
```

## Spelling

A `Spelling` is a frozen dataclass: one spelling of a number.

| Field | Type | Meaning |
|---|---|---|
| `text` | `str` | The words |
| `reason` | `SpellingReason` | What kind of variant the spelling is |
| `rank` | `int` | The place in the list of the lexicon, from 0 |
| `names` | `frozenset[str]` | The names of the variant, empty for the default spelling and for a variant with no name. Left out of equality |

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

A Roman numeral is a mention with `Form.ROMAN`. [roman-numerals.md](roman-numerals.md) tells which numerals read, and when a numeral is an ordinal.

## Role

`Role` is a string enum. It says what a part does in the number: `COUNT`, `SCALE`, `COLLECTIVE`, `OF`, `JOINER`, `HALF`, `DENOMINATOR`, `MINUS`, `DECIMAL_MARK` or `DECIMALS`. The members `MANTISSA`, `TIMES`, `BASE` and `EXPONENT` are reserved, and numtag gives no part with them. [parts.md](parts.md#the-roles) gives an example of each.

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

## VagueKind

`VagueKind` is a string enum with two members: `VagueKind.MAGNITUDE` (`"magnitude"`) and `VagueKind.AMOUNT` (`"amount"`).

## SpokenForm

`SpokenForm` is a string enum.

| Member | Value | What `spell` writes |
|---|---|---|
| `SpokenForm.CARDINAL` | `"cardinal"` | "twenty-one" |
| `SpokenForm.ORDINAL` | `"ordinal"` | "twenty-first" |
| `SpokenForm.YEAR` | `"year"` | The words of a year, or the cardinal where the lexicon has no year rules |
| `SpokenForm.DIGITS` | `"digits"` | Each digit alone: "two one" |

## SpellingReason

`SpellingReason` is a string enum.

| Member | Value | The spelling |
|---|---|---|
| `SpellingReason.STANDARD` | `"standard"` | The default spelling |
| `SpellingReason.NO_CONJUNCTION` | `"no_conjunction"` | It leaves out the joiner |
| `SpellingReason.VARIANT_SPELLING` | `"variant_spelling"` | Another accepted spelling |
| `SpellingReason.STRONG` | `"strong"` | The declension with no article before the number: de "drittem" after "dritten" |

## Errors

Every error is a `ValueError`. `NoWriterError` and `UnsupportedFormError` are subclasses of `UnsupportedLanguageError`, so a caller that catches that class also catches them. `UnsupportedFormError` has the attribute `missing`, and `OutOfRangeError` has the attribute `maximum`. [errors.md](errors.md#the-error-classes) tells when each one comes and what the caller does.

---
[← Confidence and homographs](confidence-and-homographs.md) · [Home](index.md) · [Where a number starts and ends →](reading-rules.md)
