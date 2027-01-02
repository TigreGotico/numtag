# Digits, digit runs and measures

<!-- agent-hint
covers: How to write the numbers of a text in digits, join spoken digits, join a measure with its half, and read Eastern Arabic digits.
source: numtag/convert.py:numbers_to_digits, numtag/tagger.py:tag_digit_runs, numtag/tagger.py:tag_mixed_measures
generated: no
verify: DOCS_FILES=docs/other-views.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: api.md, parts.md
-->

`tag_numbers` gives one mention for each number. This page shows the functions that give another view of the same numbers: the text with digits, the digits that a person dictates, and a measure such as "two metres and a half".

## Write a text with digits

`numbers_to_digits` returns the text with each number word in digits.

```python
>>> from numtag import numbers_to_digits
>>> numbers_to_digits("She ran twenty-one kilometres in two and a half hours.", "en")
'She ran 21 kilometres in 2.5 hours.'
>>> numbers_to_digits("Version 2.0 is the third of five, minus five and ٠٠٧", "en")
'Version 2.0 is the third of 5, -5 and 007'
>>> numbers_to_digits("the twenty-first of march", "en", ordinals=True)
'the 21 of march'
>>> numbers_to_digits("one third of the cake", "en")
'0.3333333333333333 of the cake'
```

These rules apply:

- Digits alone stay as written: "Version 2.0", "007". Eastern Arabic digits become Western digits, and the Arabic decimal separator "٫" becomes the decimal mark of the language: de "١٢٫٥" is "12,5".
- Digits with a scale word become one number: "2 million" is "2000000".
- A decimal in words is written with a point in every language: de "zwei Komma fünf" is "2.5".
- A sign word gives the signed value.
- A Roman numeral that is a cardinal goes in digits: "page XXI" is "page 21".
- An ordinal stays as written, unless `ordinals` is true. Then "third" is "3", and "3rd" loses its ending.
- A fraction is its decimal value.
- A number that `NumberMention.number` cannot give stays as written.
- A word with a low confidence also becomes a digit. This includes the article "um" in Portuguese.

To keep the articles, build the text from the mentions. The span of a mention slices the original text. This function skips the weak mentions, the ordinals and the digits:

```python
>>> from numtag import Form, Kind, tag_numbers
>>> def clear_numbers_to_digits(text, lang):
...     pieces, last = [], 0
...     for m in tag_numbers(text, lang):
...         if m.confidence < 0.5 or m.kind is Kind.ORDINAL or m.form is Form.DIGITS:
...             continue
...         start, end = m.char_span
...         pieces += [text[last:start], m.value]
...         last = end
...     return "".join(pieces + [text[last:]])
>>> text = "Plantámos mil e duzentos pinheiros e uma oliveira."
>>> numbers_to_digits(text, "pt-PT")
'Plantámos 1200 pinheiros e 1 oliveira.'
>>> clear_numbers_to_digits(text, "pt-PT")
'Plantámos 1200 pinheiros e uma oliveira.'
>>> clear_numbers_to_digits("O terceiro dia custou 007 euros e 2,5 metros.", "pt-PT")
'O terceiro dia custou 007 euros e 2,5 metros.'
```

This function writes a fraction as its value: "one third" is "1/3".

Four rules depend on the lexicon of the language:

| Key of the lexicon | Effect | Example | Languages |
|---|---|---|---|
| `fraction_words_kept` | The counts of a fraction go in digits, and the fraction words stay | pt "dois e meio" is "2 e meio" | Portuguese |
| `half_hour` | A fraction that ends in one of these words keeps its words, so a clock time keeps its half hour. The word alone also stays | fr "cinq heures et demie" is "5 heures et demie" | Aragonese, Asturian, Catalan, French, Galician, Italian, Occitan, Spanish, Swahili and Vietnamese |
| `clock_colon_after` | A time with a point before one of these words is written with a colon | de "um 13.30 Uhr" is "um 13:30 Uhr" | German and Luxembourgish |
| `prefix_mark_before_digits` | A preposition or an article glued to the number word stays before the digits, with this mark | he "בשש" is "ב-6" | Hebrew |

English has none of these keys, so the half of a clock time becomes a decimal there.

```python
>>> numbers_to_digits("half past two", "en")
'0.5 past 2'
>>> numbers_to_digits("dois e meio, doze vinte e cinco avos", "pt")
'2 e meio, 12 25 avos'
>>> numbers_to_digits("à cinq heures et demie", "fr")
'à 5 heures et demie'
>>> numbers_to_digits("cinco y media tazas", "es"), numbers_to_digits("media hora", "es")
('5 y media tazas', 'media hora')
>>> numbers_to_digits("um 13.30 Uhr", "de")
'um 13:30 Uhr'
>>> numbers_to_digits("הוא קם בשש", "he")
'הוא קם ב-6'
```

## Join dictated digits

A person who dictates a date or a telephone number says digits one after the other, and the leading zeros have a meaning. `tag_digit_runs` returns each run of two or more spoken digits. `tag_numbers` reads the same digits one by one.

```python
>>> from numtag import tag_digit_runs
>>> text = "zero sei zero sette duemilaventisei"
>>> [(m.text, m.value) for m in tag_numbers(text, "it")]
[('zero', '0'), ('sei', '6'), ('zero', '0'), ('sette', '7'), ('duemilaventisei', '2026')]
>>> [(run.text, run.digits, run.char_span) for run in tag_digit_runs(text, "it")]
[('zero sei zero sette', '0607', (0, 19))]
```

A digit is one cardinal word from 0 to 9 that is not an article. Only spaces stand between the digits of a run, so a comma or a word ends it. A number of two digits or more is no digit: in "venti tre duemilaventi" no run starts.

The caller groups the digits. "0607" is the sixth of July in a date and four digits in a telephone number.

## Join a measure and its half

`tag_mixed_measures` returns each whole number that is followed by one unit word, a joiner and a fraction below one. `tag_numbers` reads two numbers there.

```python
>>> from numtag import tag_mixed_measures
>>> text = "due centimetri e mezzo"
>>> [(m.text, m.value) for m in tag_numbers(text, "it")]
[('due', '2'), ('mezzo', '0.5')]
>>> [(m.text, m.value, m.unit, m.unit_span) for m in tag_mixed_measures(text, "it")]
[('due centimetri e mezzo', '2.5', 'centimetri', (4, 14))]
```

Exactly two words stand between the two mentions: the unit, and a joiner of the language ("e", "y", "et", "and"). The first number is a cardinal with a whole value that is not negative. The second is a fraction below one: "e mezzo", "e un quarto", "e tre quarti", "e un terzo".

In Vietnamese, "rưỡi" (and a half) stands right after the unit, with no joiner. The unit is then one of the lexicon list `unit_before_half`:

```python
>>> [(m.text, m.value, m.unit) for m in tag_mixed_measures("hai tháng rưỡi", "vi")]
[('hai tháng rưỡi', '2.5', 'tháng')]
```

The function does not know which words are units, so "due cani e mezzo litro" also gives a measure. A caller that has a list of units compares `unit` with it.

## Read Eastern Arabic digits in every language

Arabic, Bengali, Chinese, Hindi, Japanese, Marwari, Nepali, Persian and Thai also read the digits of their own script, and every language reads 0 to 9. With `native_digits=True`, every language reads the Arabic-Indic and the Extended Arabic-Indic digits, and the separator "٫" as its decimal mark. The `text` of the mention keeps the digits as written.

```python
>>> [(m.text, m.value) for m in tag_numbers("١٢٫٥ and ٣", "en")]
[]
>>> [(m.text, m.value) for m in tag_numbers("١٢٫٥ and ٣", "en", native_digits=True)]
[('١٢٫٥', '12.5'), ('٣', '3')]
```

---
[← What numtag does not read](limits.md) · [Home](index.md) · [Write a number as words →](writing-numbers.md)
