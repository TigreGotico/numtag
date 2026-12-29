# Write a number as words

<!-- agent-hint
covers: How spell writes a value as words: ordinals, digits, years, gender, case, decimals, fractions, large numbers, spelling variants and NumberMention.spoken.
source: numtag/writer.py:spell, numtag/writer.py:Spelling, numtag/mention.py:NumberMention.spoken, numtag/lexicon/*.json (the writer blocks)
generated: no
verify: DOCS_FILES=docs/writing-numbers.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: api.md, errors.md, round-trip.md
-->

`spell` writes a number as words. It takes a value and a language tag, and returns every accepted spelling, best first. This page shows one task in each section. [api.md](api.md#spell) lists the arguments, and [errors.md](errors.md) tells what to do when a language lacks a form.

```python
>>> from numtag import SpokenForm, spell, tag_numbers
>>> spell("1234", "pt-PT")[0].text
'mil duzentos e trinta e quatro'
>>> spell("-1500", "id")[0].text
'minus seribu lima ratus'
>>> spell(21, "en", first=True)[0].text
'twenty-one'
```

`first=True` returns only the first spelling. The call is faster, because `spell` renders no other variant. An error that only a later variant gives does not come.

## Ordinals, digits and years

`form` selects what the words say about the number.

```python
>>> spell("21", "en", form=SpokenForm.ORDINAL)[0].text
'twenty-first'
>>> spell("031", "en", form=SpokenForm.DIGITS)[0].text, spell("031", "en")[0].text
('zero three one', 'thirty-one')
>>> spell("1.00", "en", form=SpokenForm.DIGITS)[0].text
'one point zero zero'
```

`SpokenForm.DIGITS` reads each digit alone, with every zero of the string. A fraction "n/m" still reads as a fraction.

`SpokenForm.YEAR` uses the year rules of the lexicon. A language with no year rules reads the cardinal: en "1999" is "one thousand nine hundred and ninety-nine". These languages have year rules: German, Hungarian, Icelandic and Luxembourgish. In Icelandic, a year is neuter, and a year from 1100 to 1999 counts in hundreds: is "1944" is "nítján hundruð fjörutíu og fjögur". In German, a year from 1100 to 1999 counts in hundreds, and "hundert" and "tausend" have no "ein" before them:

```python
>>> [spell(year, "de", form=SpokenForm.YEAR)[0].text for year in ("1999", "1040", "107", "2024")]
['neunzehnhundertneunundneunzig', 'tausendvierzig', 'hundertsieben', 'zweitausendvierundzwanzig']
>>> spell("1999", "de")[0].text
'eintausendneunhundertneunundneunzig'
```

## Gender and case

`gender` and `case` select a reading where the lexicon lists one. A gender that the language does not use reads the default. `gender="plural"` is for a form whose plural has no gender, such as the Russian ordinal.

```python
>>> spell("2", "pt-PT")[0].text, spell("2", "pt-PT", gender="feminine")[0].text
('dois', 'duas')
>>> spell("5", "ru", gender="masculine", case="instrumental")[0].text
'пятью'
>>> spell("5", "ru", form=SpokenForm.ORDINAL, gender="plural")[0].text
'пятые'
```

`capabilities(lang)["forms"]` lists the genders and the cases of each form, and which case needs a gender ([errors.md](errors.md#ask-first-capabilities)).

## Decimals

`decimals` selects how the decimals read. The default is the choice of the lexicon.

| Value | How the decimals read |
|---|---|
| `"digits"` | One word for each decimal |
| `"number"` | The decimals as one number. In Kazakh the word of the power of ten comes first: «үш бүтін жүзден он төрт» is 3.14 |
| `"fraction"` | The whole part with a whole word, and the decimals as a fraction of a power of ten |

```python
>>> spell("2.25", "pt-PT", decimals="digits")[0].text, spell("2.25", "pt-PT", decimals="number")[0].text
('dois vírgula dois cinco', 'dois vírgula vinte e cinco')
>>> spell("2.25", "ru", decimals="fraction")[0].text
'две целых двадцать пять сотых'
```

`"digits"` and `"number"` keep the trailing zeros as written. Decimals that are all zeros do not read, except in the form `DIGITS`. With `"fraction"`, the power of ten follows the decimals as written.

```python
>>> spell("1.80", "pt-PT", decimals="digits")[0].text, spell("1.80", "pt-PT", decimals="number")[0].text
('um vírgula oito zero', 'um vírgula oitenta')
>>> spell("3.00", "pt-PT")[0].text
'três'
>>> spell("2.50", "ru", decimals="fraction")[0].text, spell("2.5", "ru", decimals="fraction")[0].text
('две целых пятьдесят сотых', 'две целых пять десятых')
```

### `spell` rounds to three decimals

**`spell` reads at most three decimals unless you pass `places`.** This holds in every language. `places` sets the count of decimals, rounded half away from zero. A `places` below 0 reads as 0, also with `scientific=True`.

```python
>>> spell("3.14159", "en")[0].text
'three point one four two'
>>> spell("3.14159", "en", places=5)[0].text
'three point one four one five nine'
>>> spell("3.14159", "en", places=2)[0].text
'three point one four'
>>> spell("2.504", "ru", decimals="fraction", places=2)[0].text
'две целых пятьдесят сотых'
```

With `"digits"` and `"number"`, a rounded value drops its last zeros: "2.504" with two places is "two point five". With `"fraction"` it keeps them. A value that would round to zero keeps its first digit: "0.001" with two places is "zero point zero zero one". The form `DIGITS` ignores `places` and reads every decimal.

### The decimal word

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

In Czech, Galician, Hungarian, Russian, Slovene and Ukrainian the default reading of decimals is a fraction of a power of ten, which has no decimal word. There, use `decimal_word` with `decimals="digits"` or `decimals="number"`.

## Fractions

```python
>>> spell("2/3", "en")[0].text, spell("-1/4", "id")[0].text
('two thirds', 'minus seperempat')
```

A fraction reads its numerator and its denominator in the nominative. For another case, spell the two numbers: the cardinal in the case, and the ordinal with `gender="plural"` in the same case.

```python
>>> spell("2/5", "ru")[0].text
'две пятых'
>>> f'{spell("2", "ru", gender="feminine", case="instrumental")[0].text} {spell("5", "ru", form=SpokenForm.ORDINAL, gender="plural", case="instrumental")[0].text}'
'двумя пятыми'
```

## Large numbers

A number above the largest value that the scale words of the lexicon name raises `OutOfRangeError`. `spell` never drops digits of a whole number to fit. `scientific=True` reads a mantissa and an exponent.

```python
>>> spell("1500000000", "ms", scientific=True)[0].text
'satu perpuluhan lima kali sepuluh pangkat sembilan'
```

`scale` selects the long or the short scale in a language whose lexicon has both ([number-scale.md](number-scale.md)).

```python
>>> spell("1000000000", "pt-PT")[0].text, spell("1000000000", "pt-PT", scale="short")[0].text
('mil milhões', 'um bilião')
```

## Spelling variants

A lexicon lists the spellings of a number in the order that its sources set, and numtag computes no score. A variant can have names, and [api.md](api.md#spelling) gives the fields of a `Spelling`. A difference of region ("dezasseis" and "dezesseis") is a different lexicon.

To pick a named variant, filter on `names`, and not on the text. Arabic names the one-word hundreds `joined` and the spelling مائة with an alif `alif`, and the spelling تريليون with ي `yaa`:

```python
>>> [s.text for s in spell("900", "ar") if "joined" in s.names]
['تسعمئة', 'تسعمائة']
>>> [s.text for s in spell("900", "ar") if s.names == {"joined"}]
['تسعمئة']
>>> [(s.text, sorted(s.names)) for s in spell("900", "ar") if "alif" in s.names]
[('تسع مائة', ['alif']), ('تسعمائة', ['alif', 'joined'])]
```

`variant` does this filter in the call. A number with no spelling of that name gets the spellings of the call with no `variant`. A tuple of names gives the spellings that hold each name. The names apply in order, and a name that no spelling left holds is skipped: 2300 has no trillion, so `yaa` does not apply to it. A returned spelling keeps its `rank` in the full list. A name that the form does not have raises `UnsupportedFormError`.

```python
>>> spell("900", "ar", variant="joined", first=True)[0].text, spell("45", "ar", variant="joined", first=True)[0].text
('تسعمئة', 'خمسة وأربعون')
>>> [(s.text, sorted(s.names)) for s in spell("2000000000300", "ar", variant=("joined", "yaa"))]
[('تريليونان وثلاثمئة', ['joined', 'yaa']), ('تريليونان وثلاثمائة', ['alif', 'joined', 'yaa'])]
>>> spell("2300", "ar", variant=("joined", "yaa"), first=True)[0].text
'ألفان وثلاثمئة'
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

## Speak a mention

`NumberMention.spoken` writes the value of a mention as words. A digit mention gives its words, and a word mention gives the canonical words of its value. A fraction mention speaks as a fraction in lowest terms, also when its value is a finite decimal: "setengah" has the value 0.5 and speaks "setengah".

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
[← Digits, digit runs and measures](other-views.md) · [Home](index.md) · [Errors and capabilities →](errors.md)
