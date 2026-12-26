# Getting started

<!-- agent-hint
covers: A walk-through from the first call to the common tasks: read a mention, filter weak mentions, replace numbers with digits, convert values, choose a scale, pass a language tag.
source: numtag/tagger.py:tag_numbers, numtag/mention.py
generated: no
verify: sed '/^\x60\x60\x60/d' docs/getting-started.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin
see: limits.md, other-views.md, api.md
-->

This walk-through starts with one call and its output, then adds one task per step. Every example on this page runs as a test, so each output is the output that numtag gives.

## Install

numtag needs Python 3.11 or later. Its one dependency is linguatag, which reads language tags.

```bash
uv pip install --prerelease=allow numtag
```

## Terms

A **mention** is one number found in the text. Its **span** is the half-open character range `(start, end)` of its words. Its **value** is a canonical digit string such as `"1200"`, `"2.5"` or `"1/3"`. A **lexicon** is the JSON file that holds the words and settings of one language. A **scale word** is a word such as "mil", "milhão", "thousand" or "billion" that multiplies the count before it. A **writer** is the part of a lexicon that `spell` uses.

## The first call

Give `tag_numbers` a text and a language tag. It returns a list of mentions in reading order, and the mentions never overlap.

```python
>>> from numtag import tag_numbers
>>> mention = tag_numbers("The tower is one hundred and twenty-five point five metres tall.", "en")[0]
>>> mention.text, mention.char_span, mention.value
('one hundred and twenty-five point five', (13, 51), '125.5')
>>> mention.kind, mention.form
(<Kind.DECIMAL: 'decimal'>, <Form.WORDS: 'words'>)
```

The span slices the original text, so `text[start:end]` is always `mention.text`. Use the span to replace or mark the number in place.

## Read a full mention

A mention also holds the gender of the words, a confidence score, the scale and the parts of the number.

```python
>>> mentions = tag_numbers("A viagem custou mil e duzentos euros.", "pt-PT")
>>> mentions
[NumberMention(char_span=(16, 30), text='mil e duzentos', value='1200', kind=<Kind.CARDINAL: 'cardinal'>, form=<Form.WORDS: 'words'>, gender='masculine', confidence=1.0, number_scale=None, reasons=frozenset(), parts=(Part(role=<Role.SCALE: 'scale'>, char_span=(16, 19), text='mil', value='1000'), Part(role=<Role.JOINER: 'joiner'>, char_span=(20, 21), text='e', value=None), Part(role=<Role.COUNT: 'count'>, char_span=(22, 30), text='duzentos', value='200')))]
```

[parts.md](parts.md) explains the parts.

A text with no number gives an empty list.

```python
>>> tag_numbers("Hoje está sol.", "pt-PT")
[]
```

A text can hold many numbers of different kinds and forms.

```python
>>> for m in tag_numbers("Ganhou o 2.º prémio: 2,5 milhões e três quartos de um bolo.", "pt-PT"):
...     print(m.text, "|", m.value, m.kind.value, m.form.value)
2.º | 2 ordinal digits
2,5 milhões | 2500000 cardinal mixed
três quartos | 0.75 fraction words
um | 1 cardinal words
```

The last mention, "um", is an article in this sentence. numtag gives it a low confidence. The next section shows how to drop it.

## Drop weak mentions

The confidence is a fixed score, not a probability. A number for certain scores 1.0. An article alone before a noun scores 0.3. A number that rests on a word with a common meaning that is not a number scores 0.4. Keep the mentions at 0.5 or above when you want only clear numbers.

```python
>>> text = "Comprei uma casa com dois andares."
>>> [(m.text, m.confidence) for m in tag_numbers(text, "pt-PT")]
[('uma', 0.3), ('dois', 1.0)]
>>> [m.text for m in tag_numbers(text, "pt-PT") if m.confidence >= 0.5]
['dois']
```

Read [confidence-and-homographs.md](confidence-and-homographs.md) for the full rules. [roman-numerals.md](roman-numerals.md) tells when a Roman numeral is a number.

## Replace number words with digits

`numbers_to_digits` returns the text with its number words in digits.

```python
>>> from numtag import numbers_to_digits
>>> numbers_to_digits("She ran twenty-one kilometres in two and a half hours.", "en")
'She ran 21 kilometres in 2.5 hours.'
```

Read [other-views.md](other-views.md) for ordinals, fractions and articles, and for digits that a person dictates.

## Convert a value

A value is a string. Convert it at the point where your code needs a number. `fractions.Fraction` reads every value form, so it is the safe default.

```python
>>> from fractions import Fraction
>>> from decimal import Decimal
>>> [Fraction(m.value) for m in tag_numbers("one third and two point five", "en")]
[Fraction(1, 3), Fraction(5, 2)]
>>> Decimal(tag_numbers("one point two five", "en")[0].value)
Decimal('1.25')
>>> int(tag_numbers("um bilião", "pt-PT")[0].value)
1000000000000
```

Read [values.md](values.md) for the three forms and their rules.

## Choose the scale

Each language has a default scale. Pass `scale` to read the large scale words in the other scale. The mention states the scale that gave its value.

```python
>>> m = tag_numbers("one billion", "en", scale="long")[0]
>>> m.value, m.number_scale
('1000000000000', <Scale.LONG: 'long'>)
```

Read [number-scale.md](number-scale.md).

## Write a number as words

`spell` goes the other way. It takes a value and a language tag, and returns the spellings of the number, best first. Every language of the support table has a writer.

```python
>>> from numtag import SpokenForm, spell
>>> [s.text for s in spell("1234", "pt-PT")]
['mil duzentos e trinta e quatro']
>>> spell("3", "pt-PT", form=SpokenForm.ORDINAL, gender="feminine")[0].text
'terceira'
>>> spell("2.5", "en")[0].text
'two point five'
```

`spell` rounds to three decimals unless you pass `places`. Read [writing-numbers.md](writing-numbers.md) for ordinals, cases, decimals and spelling variants, and [errors.md](errors.md) for a number or a language that has no words.

## Language tags

A tag may use `-` or `_`, in any case. `capabilities(tag)["lang"]` names the lexicon that a tag reads.

```python
>>> from numtag import capabilities
>>> for tag in ("pt_AO", "pt-BR", "fr-CA", "de-AT", "sr-ME", "no", "bs"):
...     print(tag, "->", capabilities(tag)["lang"])
pt_AO -> pt-PT
pt-BR -> pt-BR
fr-CA -> fr-FR
de-AT -> de
sr-ME -> sr-Latn
no -> nb
bs -> hr
```

These rules choose the lexicon:

1. A tag with its own lexicon reads that lexicon: `pt-BR`, `fr-CH`, `en-US`.
2. Every other region reads the default lexicon of its language: every other `pt` tag reads European Portuguese.
3. A Serbian tag follows the likely script of its region: `sr` writes Cyrillic, and `sr-Latn` and `sr-ME` write Latin letters. Each reads both scripts.
4. An Arabic lect in the Arabic script with no lexicon reads `ar`, and the Marwari codes `rwr`, `dhd`, `mtr`, `swv` and `wry` read `mwr`.
5. A few languages read the lexicon of another language: `bs` reads `hr`, `gsw` reads `de-CH` and `zlm` reads `ms`.

A language with no lexicon raises `UnsupportedLanguageError`, a subclass of `ValueError`. The [support table](languages/index.md) lists the lexicons.

```python
>>> tag_numbers("хоёр", "mn")
Traceback (most recent call last):
  ...
numtag.lexicon.UnsupportedLanguageError: no lexicon for language 'mn'
```

## What numtag does not read

numtag reads numbers only. It gives the number of a unit, a percentage or a price, and leaves the unit, the sign or the currency outside the span. It builds no date, time or range.

```python
>>> [(m.text, m.value) for m in tag_numbers("Subiu 5% para dois ou três euros.", "pt-PT")]
[('5', '5'), ('dois', '2'), ('três', '3')]
```

Read [limits.md](limits.md) before you build on numtag: it shows the real result for dates, times, E notation and more.

---
[Home](index.md) · [What numtag does not read →](limits.md)
