# The parts of a number

<!-- agent-hint
covers: What the parts of a mention are, the rules that cut a number into parts, and the role of each part.
source: numtag/mention.py:Part, numtag/mention.py:Role, numtag/tagger.py, tests/test_parts.py
generated: no
verify: DOCS_FILES=docs/parts.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: api.md, roman-numerals.md
-->

This page shows how to read the pieces of a number: the count, the scale word, the joiner or the half. A clock reads the hour and the half of "às três e meia" from them.

```python
>>> from numtag import tag_numbers
>>> tag_numbers("às três e meia", "pt-PT")[0].parts
(Part(role=<Role.COUNT: 'count'>, char_span=(3, 7), text='três', value='3'), Part(role=<Role.JOINER: 'joiner'>, char_span=(8, 9), text='e', value=None), Part(role=<Role.HALF: 'half'>, char_span=(10, 14), text='meia', value='0.5'))
```

`tag_numbers` always fills `NumberMention.parts`, in reading order. [api.md](api.md#part) gives the fields of a `Part`.

## The value of a part

The mention value is the one exact answer. A caller does not add up the parts. A part value is the number that its words name alone. The half of "um milhão e meio" has the value 0.5, and the mention has 1500000. To say "66 million" from 66000000, divide the mention value by the value of the last scale part:

```python
>>> m = tag_numbers("Há sessenta e seis milhões de anos.", "pt-PT")[0]
>>> [(p.role.value, p.text, p.value) for p in m.parts]
[('count', 'sessenta e seis', '66'), ('scale', 'milhões', '1000000')]
```

## How a number is cut into parts

These rules decide the parts:

1. Every word of a mention is in exactly one part. Spaces, hyphens, the slash of a digit fraction and the comma between classes are in no part.
2. A count below the next scale word is one count part, with the joiners inside it: "sessenta e seis", "two hundred", "vigésimo primeiro".
3. A digit string is one part, with its group marks, its decimal mark and its sign: "1.234,5", "-5", "21st".
   A digit fraction is a count and a denominator: "3/4" is the count "3" and the denominator "4". A fraction character is one count: "¾" has the value 0.75.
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

## The roles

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

---
[← Vague quantities](vague-quantities.md) · [Home](index.md) · [Roman numerals →](roman-numerals.md)
