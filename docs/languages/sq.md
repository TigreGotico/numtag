# Albanian

<!-- agent-hint
covers: What numtag reads and writes in Albanian: the number words, the scale words, the gender of "three", the limits, and the sources for each.
source: numtag/lexicon/sq.json, tests/gold/sq.jsonl, tests/test_grammar_sq.py
generated: no
verify: DOCS_FILES=docs/languages/sq.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ../lexicon-format.md, ../number-scale.md
-->

The `sq` lexicon reads and writes Albanian cardinals and decimals. It uses the long scale: "bilion" is 10^12.

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 10 | "zero", "një", "dy", "tre" or "tri", "katër", "pesë", "gjashtë", "shtatë", "tetë", "nëntë", "dhjetë" | CLDR 49 RBNF sq |
| 11 to 19 | the unit and "mbëdhjetë" in one word: "trembëdhjetë" is 13 | the same |
| Tens | "njëzet" (20) and "dyzet" (40). The others are the unit and "dhjetë" in one word: "pesëdhjetë" is 50 | the same |
| Hundreds | the count and "qind" in one word: "dyqind" is 200. "qind" alone is 100 | the same, and en.wiktionary for "qind" alone |
| Scale words of the writer | "mijë" (10^3), "milion" (10^6), "miliar" (10^9), "bilion" (10^12), "biliar" (10^15), and the plurals "milionë", "miliarë", "bilionë", "biliarë" | CLDR 49 RBNF sq |
| More scale words of the reader | "miliard" (10^9), "trilion" (10^12), the plurals "miliardë" and "trilionë", the definite plurals such as "milionët", and "milionëve" | Fjalorthi (Fjalor i Gjuhës Shqipe, ASHSH 2006) |
| Decimal and minus | "presje", "minus" | the same |
| Digits | a no-break space or a space groups, and a comma marks the decimals: "1 000 000" | CLDR 49.0.0 numbers sq |

"e" joins each part to the next one: "dyzet e pesë" is 45. Without "e", "dy tre" is two numbers. "qind" behind "për" is the percent sign, as in "pesë për qind". "mijë" stands apart from its count: "dy mijë" is 2000. Only "njëmijë" (1000) is also one word.

```python
>>> from numtag import spell, tag_numbers
>>> def read(text):
...     return [(m.text, m.value) for m in tag_numbers(text, "sq")]
>>> read("Ai pagoi dyzet e pesë lekë për bukën.")
[('dyzet e pesë', '45')]
>>> read("Buxheti arriti dy milionë e pesëqind mijë euro.")
[('dy milionë e pesëqind mijë', '2500000')]
>>> read("dy presje pesë")
[('dy presje pesë', '2.5')]
>>> spell("1887", "sq")[0].text
'një mijë e tetëqind e tetëdhjetë e shtatë'
```

## Gender

Only "three" has two forms: "tre" is masculine and "tri" is feminine. The reader reads both. `spell` writes the masculine, unless you pass `gender="feminine"`. A plural scale noun takes the feminine count.

```python
>>> [spell("3", "sq", gender=gender)[0].text for gender in ("masculine", "feminine")]
['tre', 'tri']
>>> spell("3000000", "sq")[0].text
'tri milionë'
```

## Words with a second meaning

"një" is one and also the indefinite article ("a, an" in the English Wiktionary). Alone before a noun, it gives 1 with a low score and `Reason.ARTICLE`.

```python
>>> [(m.value, m.confidence, [r.value for r in m.reasons]) for m in tag_numbers("Dua një gotë ujë.", "sq")]
[('1', 0.3, ['article'])]
```

## Scale nouns after a count

A scale noun takes any count with or without the plural ending: "2 milion", "2 milionë" and "një milionë" are all numbers. A plural noun with no count is no number.

> Fjalorthi, "miliard": "numër i barabartë me një mijë milionë"

```python
>>> read("Buxheti ishte 2 milion euro dhe borxhi 3,5 miliardë.")
[('2 milion', '2000000'), ('3,5 miliardë', '3500000000')]
>>> read("Ka miliona njerëz.")
[]
```

"e" between two complete numbers ends the first one, with or without "midis" or "ndërmjet" before them:

```python
>>> read("midis njëqind mijë e një milion euro")
[('njëqind mijë', '100000'), ('një milion', '1000000')]
```

## Limits

- "miliona" and "miliarda" name a great quantity and are not in the lexicon: "2 miliona" gives 2.
- numtag reads and writes no ordinal in words in Albanian. It reads one fraction word, "gjysmë" (half): "një milion e gjysmë" is 1500000. It writes no fraction in words. The CLDR rules for `sq`, which are the source of the lexicon, have no ordinal and no fraction. `spell` raises `UnsupportedFormError` for both ([../errors.md](../errors.md)).

```python
>>> spell("3", "sq", form="ordinal")
Traceback (most recent call last):
    ...
numtag.writer.UnsupportedFormError: sq: no ordinal form
```

---
[← Esperanto](eo.md) · [Home](../index.md) · [Adding a language →](../adding-a-language.md)
