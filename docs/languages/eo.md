# Esperanto

<!-- agent-hint
covers: What numtag reads and writes in Esperanto: the number words, the scale words, the ordinals, the fractions and the sources for each.
source: numtag/lexicon/eo.json, tests/gold/eo.jsonl
generated: no
verify: DOCS_FILES=docs/languages/eo.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ../lexicon-format.md, ../number-scale.md
-->

The `eo` lexicon reads and writes Esperanto numbers. It uses the long scale: "biliono" is 10^12.

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 9 | "nul", "unu", "du", "tri", "kvar", "kvin", "ses", "sep", "ok", "naŭ" | CLDR 49 RBNF eo and PMEG 23.1.1 |
| Tens and hundreds | one word with its count: "dudek" is 20, "tricent" is 300. A unit after it is a word of its own: "dudek unu" is 21 | the same |
| Scale words | "mil" (10^3), "miliono" (10^6), "miliardo" (10^9), "biliono" (10^12), up to "deciliono" (10^60) | PMEG 23.2 |
| Collectives | "deko" (10), "dekduo" (12), "cento" (100): "centon da pomoj" is 100 | PMEG 23.2 |
| Ordinals | the cardinal and "-a", with the endings "-an", "-aj" and "-ajn": "dudek unua" is 21st, "5-an" is 5th | PMEG 23.4 |
| Fractions | a count and a word in "-ono": "duono" is 1/2, "kvin okonoj" is 5/8 | PMEG 23.2 |
| Decimal and minus | "komo", "minus" | CLDR 49 RBNF eo |

PMEG is Bertilo Wennergren, *Plena Manlibro de Esperanta Gramatiko*.

```python
>>> from numtag import spell, tag_numbers, tag_vague_quantities
>>> def read(text):
...     return [(m.text, m.value) for m in tag_numbers(text, "eo")]
>>> read("Hodiaŭ estas la dudek unua tago de la monato.")
[('dudek unua', '21')]
>>> read("Kvin okonoj de la kuko restis.")
[('Kvin okonoj', '0.625')]
>>> read("La longo estas dek du komo kvin metroj.")
[('dek du komo kvin', '12.5')]
>>> spell("1887", "eo")[0].text
'mil okcent okdek sep'
>>> spell("21", "eo", form="ordinal")[0].text
'dudek unua'
```

"kelka", "kelke", "multe" and "iom" state an amount with no exact number. `tag_vague_quantities` finds them, and `tag_numbers` gives no number.

```python
>>> [q.text for q in tag_vague_quantities("Kelkaj homoj venis.", "eo")]
['Kelkaj']
```

## Limits

- `spell` writes no fraction in Esperanto. It raises `UnsupportedFormError` ([../errors.md](../errors.md)).

[../known-defects.md](../known-defects.md) lists wrong Esperanto readings and spellings, with their issues. The list is not complete.

---
[← Luxembourgish](lb.md) · [Home](../index.md) · [Albanian →](sq.md)
