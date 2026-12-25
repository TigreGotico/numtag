# Luxembourgish

<!-- agent-hint
covers: What numtag reads and writes in Luxembourgish: the number words and their second spellings, the n rule, gender and case, years, fractions, the words that are also an article or an adverb, and the limits.
source: numtag/lexicon/lb.json, scripts/writer_lb.py, tests/test_grammar_lb.py
generated: no
verify: DOCS_FILES=docs/languages/lb.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, germanic.md, ../lexicon-format.md, ../confidence-and-homographs.md
-->

The `lb` lexicon reads and writes Luxembourgish numbers. The tags `lb`, `ltz` and `lb-LU` read this lexicon. No native speaker has checked this lexicon or its gold rows.

The words come from three sources: the official orthography (*D'Lëtzebuerger Orthografie*, 2019), the open data of the dictionary LOD, and CLDR RBNF. Where CLDR and the other two differ, numtag writes the form of the orthography and of LOD.

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 12 | "null", "eent", "zwee", "dräi", "véier", "fënnef", "sechs", "siwen", "aacht", "néng", "zéng", "eelef", "zwielef" | LOD |
| Tens | "zwanzeg", "drësseg", "véierzeg", "fofzeg", "sechzeg" or "siechzeg", "siwwenzeg", "achtzeg" or "uechtzeg", "nonzeg" | Orthography, § 4.3.4.8 |
| Unit and ten | one word, the unit first: "eenanzwanzeg" is 21, "eenafofzeg" is 51 | LOD |
| Hundreds and thousands | one word: "dräihonnertsechsasechzeg" is 366 | Orthography, § 8.6 |
| Scale words | "Millioun", "Milliard" (10^9), "Billioun" (10^12), "Billiard", "Trillioun", "Trilliard" (10^21) | CLDR RBNF; Luxembourgish Wikipedia |
| Halves | "hallef" and its forms; "annerhallef" is 1.5; "zwee an en halleft" is 2.5 | LOD; Luxembourgish Wikipedia |
| Other amounts | "Dosen" is 12; "eng hallef Dosen" is 6 | LOD |

`spell` writes "sechzeg" and "achtzeg" first. The second spellings, and those with "zing" and "ning" ("fofzing"), are variants with the reason `variant_spelling`.

```python
>>> from numtag import spell, tag_numbers
>>> [s.text for s in spell("61", "lb")]
['eenasechzeg', 'eenasiechzeg']
>>> [(m.text, m.value) for m in tag_numbers("Stell de Volume op fofzeg Prozent", "lb")]
[('fofzeg', '50')]
```

## The n rule

A final n stays before a vowel, before d, h, n, t and z, and at the end of the number. Before every other letter it goes (orthography, § 6.1.1). The joiner between a unit and a ten follows the rule: "an" before "zwanzeg", "a" before "véierzeg". The scale words and a count of seven follow it too. The reader takes both forms everywhere.

```python
>>> [spell(n, "lb", first=True)[0].text for n in ("2000000", "2000002", "2000004", "7000000")]
['zwou Milliounen', 'zwou Milliounen zwee', 'zwou Millioune véier', 'siwe Milliounen']
```

## Gender and case

1 has the forms "een", "eng", "engem" and "enger", and 2 has the feminine "zwou". Ordinals take the endings of LOD. An ordinal with no gender is the masculine form, as in a date.

```python
>>> [spell("2", "lb", first=True, gender=g)[0].text for g in ("masculine", "feminine", "neuter")]
['zwee', 'zwou', 'zwee']
>>> [spell("21", "lb", form="ordinal", first=True, gender="feminine", case=c)[0].text for c in ("nominative", "dative")]
['eenanzwanzegst', 'eenanzwanzegster']
```

## Years

`form="year"` counts the hundreds from 1100 to 1999. LOD has an entry for each of these words, from "eelefhonnert" to "nonzénghonnert".

```python
>>> [spell(y, "lb", form="year", first=True)[0].text for y in ("1984", "2026")]
['nonzénghonnertvéieranachtzeg', 'zweedausendsechsanzwanzeg']
```

## Words with a second meaning

| Word | Reading |
|---|---|
| "een", "ee", "eng", "engem", "enger" | also the article, the pronoun "one" and, for "Ee", the egg: 1 with the confidence 0.3 or 0.4. In a longer number ("eng Millioun") they are sure |
| "en", "e" | the article only: no number. "e Véierel" is one quarter |
| "éischter" | 1st after a determiner ("an der éischter Rei"). Elsewhere it may be the adverb "sooner", and the confidence is 0.4 |
| "hallef" and its forms with no article | 0.5 with the confidence 0.4: "hallef eidel" is half empty |
| "hallwer" before an hour | no number: "hallwer dräi" is 2:30, and numtag gives the 3 |
| "Véierel" with no article | no number: it is also a part of a town and a quarter of an hour |
| "puer", "zeg", "Dosende" | no exact number: "e puer dausend Euro" gives nothing |

## Limits

- `numbers_to_digits` also replaces a mention with a low confidence, as in every language: "Kann een aacht Deeg waarden?" gives "Kann 1 8 Deeg waarden?".
- German number words read nothing: "zwanzig Euro" gives no number, and "zwanzeg Euro" gives 20.
- `spell` refuses an even count of halves such as 4/2, and halves from a million on.
- "e Véierel vir aacht" (7:45) gives 0.25 and 8. A time of day is work for a date parser.
- "fir d'éischt" (at first) gives the ordinal 1.
- The name of a digit reads as the number: "zwou Aachten" gives 2 and the ordinal 8, because "Aachten" is also "the eighth".
- No source gives a part word from 11 to 19 or an ordinal of a scale word above "Millioun". Their entries follow the pattern of the sourced words and are marked SILVER.

[../known-defects.md](../known-defects.md) lists the defects of numtag, with their issues. The list is not complete.

---
[← Vietnamese](vi.md) · [Home](../index.md) · [Adding a language →](../adding-a-language.md)
