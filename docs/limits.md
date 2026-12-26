# What numtag does not read

<!-- agent-hint
covers: The texts that numtag does not read, or reads as plain numbers, with the real result of each, and the languages with no reader.
source: numtag/tagger.py:tag_numbers, numtag/tokenize.py, docs/img/plot_benchmark_floors.py:facts
generated: no
verify: DOCS_FILES=docs/limits.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: getting-started.md, other-views.md, vague-quantities.md
-->

numtag finds numbers, and nothing else. This page shows what you get for a date, a clock time, a unit, a percentage or a language that numtag does not read.

## What comes back

This script prints each text with the numbers that numtag finds in it.

```python
from numtag import tag_numbers

texts = [
    ("The meeting is on 3/5/2025.", "en"),
    ("The train leaves at 12:30.", "en"),
    ("Der Zug fährt um 12.30 Uhr.", "de"),
    ("Sales rose by 5% to $3.50.", "en"),
    ("Read pages 5-7.", "en"),
    ("The mass is 9.1e-31 kg.", "en"),
    ("The result is 2^10.", "en"),
    ("Play the mp3 on the CX5.", "en"),
    ("It has several million users.", "en"),
    ("dois mil euros", "en"),
]
for text, lang in texts:
    print(text, "|", ", ".join(m.value for m in tag_numbers(text, lang)) or "nothing")
```

```text
The meeting is on 3/5/2025. | 3, 5, 2025
The train leaves at 12:30. | 12, 30
Der Zug fährt um 12.30 Uhr. | nothing
Sales rose by 5% to $3.50. | 5, 3.5
Read pages 5-7. | 5, 7
The mass is 9.1e-31 kg. | nothing
The result is 2^10. | 2, 10
Play the mp3 on the CX5. | nothing
It has several million users. | nothing
dois mil euros | nothing
```

| You have | What you get | What to do |
|---|---|---|
| A date in digits | One mention for each number, with no day, month or year | Parse the date first, or use a date library such as chronologia |
| A clock time | The hour and the minute as two numbers. With a point between them, in a language that writes decimals with a comma, nothing | Parse the time first |
| A unit, a currency or a percent sign | The number alone. The sign or the unit is outside the span | Read the text next to the span |
| A range | One mention for each limit | Join the two mentions |
| E notation | Nothing, so that "9.1e-31" never reads as 9.1 | Convert it with `float` or `Decimal` |
| A power or a formula | One mention for each number | Parse the formula |
| Digits glued to a word, such as a model name | Nothing | Read the name as a whole |
| An amount with no exact number | Nothing | Call [`tag_vague_quantities`](vague-quantities.md) |
| A text in another language than `lang` | Often nothing. numtag does not detect the language | Give the language of the text |

A word that has a second meaning, such as "second" or "um", gives a mention with a low confidence. [confidence-and-homographs.md](confidence-and-homographs.md) tells how to filter it.

## Languages with no reader

12 lexicons have no reader: af, am, cy, fil, ga, hy, ka, kk, km, lo, my, th. `spell` writes these languages, and `tag_numbers` raises `UnsupportedLanguageError` for them. The same error comes for a language with no lexicon. The two messages differ:

```python
>>> for lang in ("th", "mn"):
...     try:
...         tag_numbers("3", lang)
...     except ValueError as error:
...         print(error)
no reader for language 'th': its lexicon holds a writer only
no lexicon for language 'mn'
```

`capabilities(lang)["reader"]` tells before the call whether numtag reads a language ([errors.md](errors.md#ask-first-capabilities)). The [support table](languages/index.md) shows what numtag reads and writes in each language.

## Known defects

[known-defects.md](known-defects.md) lists wrong readings and spellings of each language, with their issues.

---
[← Getting started](getting-started.md) · [Home](index.md) · [Digits, digit runs and measures →](other-views.md)
