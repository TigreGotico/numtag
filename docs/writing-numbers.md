# Write a number as words
<!-- agent-hint
covers: How spell writes a value as words, its arguments, the spelling variants, the year rules and NumberMention.spoken.
source: numtag/writer.py:spell, numtag/writer.py:Spelling, numtag/mention.py:NumberMention.spoken, numtag/lexicon/*.json (the writer blocks)
generated: no
verify: sed '/^\x60\x60\x60/d' docs/writing-numbers.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: errors.md, round-trip.md
-->

This page shows how `spell` writes a number as words in a language, and how to pick a spelling variant. [errors.md](errors.md) gives each error that `spell` raises and how to ask first with `capabilities`.

## The arguments

```text
spell(value: str | int | float | Decimal, lang: str, *, form=SpokenForm.CARDINAL, gender=None, case=None, scale=None, places=None, scientific=False, decimals=None, first=False, variant=None, decimal_word=None) -> tuple[Spelling, ...]
```

`spell` writes a number as words. It returns every accepted spelling of `value` in the language, best first. The first spelling is the default one. `value` is a canonical digit string ("21", "-2.5") or a fraction "n/m". `lang` works as in `tag_numbers`. A language with a lexicon and no `writer` block raises `NoWriterError`. A language with a writer and no rules for the requested form raises `UnsupportedFormError`. Both are subclasses of `UnsupportedLanguageError`, so a caller that falls back on that class keeps working. [lexicon-format.md](lexicon-format.md#the-writer-block) says what a block holds and how its rules run.

| Argument | Meaning |
|---|---|
| `form` | A `SpokenForm`: `CARDINAL` ("twenty-one"), `ORDINAL`, `YEAR` (the cardinal where the lexicon has no year rules) or `DIGITS` (each digit alone, with every zero of a string: "007" reads "zero zero seven" and "1.00" reads "one point zero zero". A fraction "n/m" reads as a fraction) |
| `gender` | `"masculine"`, `"feminine"` or `"neuter"`, or `"plural"` for a form whose plural has no gender (the Russian ordinal: "пятых"). It selects a reading where the lexicon lists one, and a lexicon that lists none reads the default. Any other value raises `ValueError` |
| `case` | A case name that the lexicon lists. Any other case raises `ValueError` |
| `scale` | `Scale.SHORT` or `Scale.LONG`. A lexicon with no scale rules ignores it |
| `places` | The count of decimals read, rounded half away from zero. The default is the lexicon's |
| `scientific` | Read a large or small value as a mantissa and an exponent. A lexicon with no words for it raises `UnsupportedFormError` |
| `decimals` | `"digits"` reads one word for each decimal, and `"number"` reads the decimals as one number ("dois vírgula vinte e cinco"). Both keep the trailing zeros as written: "1.80" reads "um vírgula oito zero" and "um vírgula oitenta". Decimals that are all zeros are not read, except in the form `DIGITS`: "3.00" reads "três". `"fraction"` reads the whole part with a whole word and the decimals as a fraction of a power of ten (ru "две целых двадцать пять сотых"). The power of ten follows the decimals as written: "2.50" reads "две целых пятьдесят сотых" and "2.5" reads "две целых пять десятых", also with `places=2`. `places` rounds, and a rounded value keeps its last zeros: "2.504" with `places=2` reads "две целых пятьдесят сотых". Another value raises `ValueError`. The default is the lexicon's, and a lexicon can list more reads as variant spellings |
| `first` | `True` returns only the first spelling, and `spell` renders no other |
| `variant` | A variant name, or a tuple of names. `spell` returns only the spellings whose `names` hold it. See [Spelling](#spelling) |
| `decimal_word` | The word between the whole part and the decimals: one of the decimal words of the lexicon. Any other word raises `UnsupportedFormError`, and the message lists the words of the lexicon |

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

A fraction reads its numerator and its denominator in the nominative. For another case, spell the two numbers: the cardinal in the case, and the ordinal with `gender="plural"` in the same case.

```python
>>> spell("2/5", "ru")[0].text
'две пятых'
>>> f'{spell("2", "ru", gender="feminine", case="instrumental")[0].text} {spell("5", "ru", form=SpokenForm.ORDINAL, gender="plural", case="instrumental")[0].text}'
'двумя пятыми'
```

A whole number, a negative ordinal, or a term of a fraction above the largest value that the scale words of the lexicon name raises `OutOfRangeError`. The message names the language and that value, and `spell` never drops digits to fit. `scientific=True` reads the exponent form instead.

## Spelling

A `Spelling` is a frozen dataclass of `text`, `reason`, `rank` and `names`. The `rank` is the place in the list of the lexicon, from 0. The `names` are a frozenset of short words that say what the variant is, empty for the default spelling and for a variant that the lexicon does not name. Equality ignores `names`. The `reason` is a `SpellingReason`: `standard`, `no_conjunction`, `variant_spelling` or `strong` (the declension with no article before the number: de "drittem" after "dritten"). A lexicon lists the spellings of a form in the order that its sources set, and numtag computes no score. A difference of region ("dezasseis" and "dezesseis") is a different lexicon and not a rank.

To pick a named variant, filter on `names`, and not on the text. Arabic names the one-word hundreds `joined` and the spelling مائة with an alif `alif`:

```python
>>> [s.text for s in spell("900", "ar") if "joined" in s.names]
['تسعمئة', 'تسعمائة']
>>> [s.text for s in spell("900", "ar") if s.names == {"joined"}]
['تسعمئة']
>>> [(s.text, sorted(s.names)) for s in spell("900", "ar") if "alif" in s.names]
[('تسع مائة', ['alif']), ('تسعمائة', ['alif', 'joined'])]
```

`variant` does this filter in the call. A number with no spelling of that name gets the spellings of the call with no `variant`. A tuple of names gives the spellings that hold each name. The names apply in order, and a name that no spelling left holds is skipped: 2300 has no trillion, so `yaa` does not apply to it.

```python
>>> spell("900", "ar", variant="joined", first=True)[0].text, spell("45", "ar", variant="joined", first=True)[0].text
('تسعمئة', 'خمسة وأربعون')
>>> [(s.text, sorted(s.names)) for s in spell("2000000000300", "ar", variant=("joined", "yaa"))]
[('تريليونان وثلاثمئة', ['joined', 'yaa']), ('تريليونان وثلاثمائة', ['alif', 'joined', 'yaa'])]
>>> spell("2300", "ar", variant=("joined", "yaa"), first=True)[0].text
'ألفان وثلاثمئة'
```

A lexicon can hold more than one decimal word. The first one is the default, and `decimal_word` selects one of them. Arabic has «فاصل» and «فاصلة»:

```python
>>> [s.text for s in spell("2.5", "ar")]
['اثنان فاصل خمسة', 'اثنان فاصلة خمسة']
>>> spell("2.25", "ar", decimal_word="فاصلة", decimals="number", first=True)[0].text
'اثنان فاصلة خمسة وعشرون'
>>> spell("2.5", "en", decimal_word="comma")
Traceback (most recent call last):
  ...
numtag.writer.UnsupportedFormError: en: no decimal word 'comma'; it has ['point']
```

Swiss French writes "huitante" first, the word of Vaud, Fribourg and Valais, and names the spelling of Geneva, Neuchâtel and Jura `quatrevingts`. A number with no 80 in it has no such spelling:

```python
>>> [(s.text, sorted(s.names)) for s in spell("1980", "fr-CH") if "traitdunion" not in s.names]
[('mille neuf cent huitante', []), ('mille neuf cent quatre-vingts', ['quatrevingts'])]
>>> [s.text for s in spell("1970", "fr-CH") if "quatrevingts" in s.names]
[]
```

French writes the ordinal of a hundred plus one with no "et" first. The spelling with "et", which the Académie 9e allows («souvent précédé de et»), is named `etunieme`:

```python
>>> [(s.text, sorted(s.names)) for s in spell("301", "fr-FR", form="ordinal") if "etunieme" in s.names]
[('trois cent et unième', ['etunieme'])]
```

The 1990 rectifications join every part of a French number with a hyphen, the nouns "million" and "milliard" included (OQLF BDL 23163). Each number and each ordinal has this spelling after the traditional one, under the name `traitdunion`. A negative sign and the word of a decimal stay apart:

```python
>>> [(s.text, sorted(s.names)) for s in spell("31822", "fr-FR")]
[('trente et un mille huit cent vingt-deux', []), ('trente-et-un-mille-huit-cent-vingt-deux', ['traitdunion'])]
>>> [s.text for s in spell("-2700000", "fr-FR") if "traitdunion" in s.names]
['moins deux-millions-sept-cent-mille']
>>> [s.text for s in spell("21.5", "fr-FR") if "traitdunion" in s.names]
['vingt-et-un virgule cinq']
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

---
[← API reference](api.md) · [Home](index.md) · [Errors and capabilities →](errors.md)
