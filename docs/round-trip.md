# Round trip: which spellings read back

<!-- agent-hint
covers: For each writer language and number category, how many spellings of spell() tag_numbers reads back to the same value.
source: scripts/roundtrip.py, benchmarks/roundtrip.json, benchmarks/roundtrip_ceiling.json, docs/img/plot_roundtrip.py
generated: yes, the table between the roundtrip-table markers, by scripts/roundtrip.py
verify: python scripts/roundtrip.py --check && python docs/img/plot_roundtrip.py --check
see: api.md, languages/index.md
-->

This page tells you which spellings of `spell` the reader `tag_numbers` reads back to the same value. Use it before you feed the text of `spell` back into `tag_numbers`.

![In 29 of 67 languages every spelling reads back. The lowest are ro at 78.5 %, el at 85.0 %, kab at 85.1 %.](img/roundtrip.png)

`img/plot_roundtrip.py` makes this figure from `benchmarks/roundtrip.json`. Each bar is the share of all spellings of a language that read back.

## Example

```python
>>> from numtag import spell, tag_numbers
>>> [s.text for s in spell("1/11", "ca")]
['un onzè']
>>> [(m.kind.value, m.value) for m in tag_numbers("un onzè", "ca")]
[('cardinal', '1'), ('ordinal', '11')]
```

The writer spells 1/11, but the reader finds two numbers. This spelling fails the round trip.

## What a pass is

`scripts/roundtrip.py` spells a fixed set of values in each language of `writer_languages()`:

| Category | Values |
|---|---|
| Cardinal | 0 to 200, 1000, 1001, 21000, 10^6, 10^9, 10^12 |
| Ordinal | 1 to 31, 100, 1000, 1001 |
| Fraction | 1/d and 3/d, for d from 2 to 40, 100 and 1000 |
| Decimal | 0.5, 3.14, 2.05, 1.50 |
| Negative | -1, -5, -21, -100, -3.5 |

The script takes every spelling that `spell` gives for a value, not only the first. It reads each spelling with `tag_numbers`. A spelling passes when the reader finds exactly one mention, the mention covers the whole spelling, and it has the same value. An ordinal spelling must give an ordinal mention. The script does not compare the kind in the other categories, so "three thirds" read as the cardinal 1 passes. A value that `spell` refuses counts as "not written". A category that the lexicon does not write shows a dash.

## Table

A cell is "spellings that read back / all spellings". The leader languages come first. A writer-only lexicon ([lexicon-format.md](lexicon-format.md#writer-only-lexicons)) has no reader, so no spelling of it reads back: its row says "no reader".

<!-- roundtrip-table -->
| Language | Cardinal | Ordinal | Fraction | Decimal | Negative |
|---|---|---|---|---|---|
| pt-PT | 207/207 | 34/34 | 81/83 | 4/4 | 5/5 |
| pt-BR | 209/209 | 34/34 | 83/85 | 5/5 | 5/5 |
| es | 207/207 | 41/42 | 83/84 | 4/4 | 5/5 |
| fr-FR | 318/318 | 38/38 | 81/82 | 6/6 | 6/6 |
| it | 220/220 | 36/37 | 51/82 | 6/6 | 5/5 |
| de | 207/207 | 34/34 | 87/88 | 5/5 | 5/5 |
| nl | 212/212 | 34/34 | 41/84 | 6/6 | 6/6 |
| da | 207/207 | 32/34 | 82/82 | 4/4 | 5/5 |
| kab | 406/406 (1 not written) | 34/34 | 4/82 | none (4 not written) | none (5 not written) |
| hi | 218/218 | 41/41 | 83/83 | 6/6 | 5/5 |
| bn | 235/235 (1 not written) | 34/34 | 94/94 | 6/6 | 0/5 |
| mwr | 310/310 | 112/112 | 85/85 | 20/20 | 9/9 |
| acw | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| aeb | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| af | no reader | | | | |
| afb | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| am | no reader | | | | |
| an | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| apc | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| ar | 309/309 | 60/66 | 82/87 | 4/4 | 6/6 |
| arq | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| ars | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| ary | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| arz | 208/208 | 60/66 | 82/87 | 4/4 | 5/5 |
| ast | 208/208 | 54/54 | 82/82 | 7/7 | 5/5 |
| az | 207/207 | 34/34 | 81/83 | 5/5 | 5/5 |
| bg | 305/305 | 34/34 | 69/69 (37 not written) | 5/5 | 6/6 |
| ca | 207/207 | 34/34 | 47/82 | 4/4 | 5/5 |
| ca-ES-valencia | 207/207 | 34/34 | 47/82 | 4/4 | 5/5 |
| cs | 207/207 | 34/34 | 82/82 | 4/4 | 5/5 |
| de-CH | 207/207 | 34/34 | 87/88 | 5/5 | 5/5 |
| de-LI | 207/207 | 34/34 | 87/88 | 5/5 | 5/5 |
| el | 207/207 | 34/34 | 32/82 | 5/5 | 5/5 |
| en | 307/307 | 35/35 | 82/82 | 4/4 | 5/5 |
| en-US | 307/307 | 35/35 | 82/82 | 4/4 | 5/5 |
| eo | 204/207 | 34/34 | none (82 not written) | 4/4 | 5/5 |
| et | 312/312 | 34/34 | 49/49 (36 not written) | 6/6 | 6/6 |
| eu | 207/207 | 34/34 | 63/82 | 4/4 | 5/5 |
| fa | 310/310 | 69/69 | 22/22 (60 not written) | 10/10 | 7/7 |
| fi | 211/211 | 39/39 | 75/75 (8 not written) | 6/6 | 5/5 |
| fil | no reader | | | | |
| fr-BE | 319/319 | 38/38 | 81/82 | 6/6 | 6/6 |
| fr-CH | 340/340 | 38/38 | 81/82 | 6/6 | 6/6 |
| fy | 207/207 | 34/34 | 82/82 (2 not written) | 6/6 | 5/5 |
| gl | 207/207 | 34/34 | 81/82 | 8/8 | 6/6 |
| he | 215/215 | 57/57 (1 not written) | 82/82 | 6/6 | 5/5 |
| hr | 352/352 | 34/34 | 46/46 (36 not written) | 4/4 | 6/6 |
| hu | 207/207 | 34/34 | 82/82 | 10/10 | 6/6 |
| hy | no reader | | | | |
| id | 207/207 | 34/34 | 37/82 | 4/4 | 5/5 |
| ja | 206/206 (1 not written) | 34/34 | 82/82 | none (4 not written) | 0/4 (1 not written) |
| ka | no reader | | | | |
| kk | no reader | | | | |
| km | no reader | | | | |
| lo | no reader | | | | |
| lt | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| ms | 208/208 | 34/34 | 37/82 | 7/7 | 10/10 |
| mt | 238/244 | none (34 not written) | none (82 not written) | 7/8 | 8/8 |
| mwl | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| my | no reader | | | | |
| nb | 211/211 | 34/34 | 103/103 | 7/7 | 6/6 |
| ne | 207/207 | 34/34 | 82/82 | 6/6 | 5/5 |
| nn | 211/211 | 34/34 | 103/103 | 7/7 | 6/6 |
| oc | 235/235 | 39/39 | 62/82 | 4/5 | 6/6 |
| pl | 207/207 | 34/34 | 45/82 | 4/4 | 5/5 |
| ro | 207/207 | 1/35 | 46/84 | 4/4 | 5/5 |
| ru | 212/212 | 36/36 | 88/88 | 9/9 | 6/6 |
| sk | 307/307 | 34/34 | 21/21 (61 not written) | 4/4 | 5/5 |
| sl | 209/209 | 34/34 | 82/82 | 4/4 | 5/5 |
| sq | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| sr | 207/207 | 32/32 (2 not written) | none (82 not written) | 4/4 | 5/5 |
| sr-Latn | 207/207 | 32/32 (2 not written) | none (82 not written) | 4/4 | 5/5 |
| sv | 207/207 | 34/34 | 82/82 | 4/4 | 5/5 |
| th | no reader | | | | |
| tr | 207/207 | 34/34 | 80/83 | 6/6 | 5/5 |
| uk | 207/207 | 34/34 | 45/45 (37 not written) | 4/4 | 5/5 |
| zh | 220/220 (1 not written) | 35/35 | 84/84 | none (4 not written) | 4/4 (1 not written) |
<!-- /roundtrip-table -->

`benchmarks/roundtrip.json` holds each cell and the first three failed spellings with what the reader found. `tests/test_roundtrip.py` compares the file with a fresh run. `benchmarks/roundtrip_ceiling.json` holds the failure count of each cell. The test fails when a count goes above its ceiling. It also fails when a count goes below its ceiling, so a fix lowers the ceiling in the same change. A ceiling above zero is a count of open failures, not a target: the issues in [Known causes](#known-causes) are the work that remains.

## Known causes

| Languages | Spelling | What the reader finds | Issue |
|---|---|---|---|
| ca, fr, id, it, kab, ms, nl, oc, pt, ru | a fraction with a denominator over 20, or an ordinal word as denominator: "un onzè", "un onzième" | a cardinal and an ordinal | #295 |
| eu | a denominator over 20: "hogeita baten bat" | the cardinal 1 only | #295 |
| pl | a denominator over 20: "jedna dwudziesta pierwsza" | the fraction 0.05 and the ordinal 1 | #295 |
| de, de-CH, de-LI | "drei Halbe" | 3 and 0.5 | no issue |
| es, gl, pt | "tres medios", "três meios" | the cardinal 3 only | no issue |
| ro | an ordinal with its particle: "al doilea" | the ordinal without "al", so the mention does not span the spelling | #263 |
| ro | "o jumătate" | 1 and 0.5 | no issue |
| bn, ja | a negative: "ঋণ এক", "マイナス一" | a positive number | no issue |
| en | "one hundredth" as an ordinal | the fraction 0.01 | no issue |
| ar, acw, aeb, afb, apc, arq, ars, ary, arz | "العشرون", "الثلاثون", "المئة" and "الألف" as an ordinal: the ordinal of a round number has the form of the cardinal | a cardinal | #263 |
| ar, acw, aeb, afb, apc, arq, ars, ary, arz | "مئة" and "ألف" as an ordinal without the article | a cardinal: the spelling is a homograph of the cardinal, and no reader can tell the two apart | a homograph, no issue |
| ar, acw, aeb, afb, apc, arq, ars, ary, arz | the bare part word of 1/5, 1/7, 1/9 and 1/10 («خمس», «سبع», «تسع», «عشر»), and «ثمن» of 1/8 | a cardinal, or no number | #890 |
| da | "hundrede" as an ordinal | a cardinal | a ruling in the writer tests |
| eo | a singular scale noun with no count: "miliono", "biliono" | no number | #898 |
| mt | a unit that ends in U+02BC, alone or before a scale word: "erbaʼ", "erbaʼ miljuni" | the unit only, and the span stops before the apostrophe | #899 |

Run `python scripts/roundtrip.py` to measure again. The script prints the count of languages and spellings in and out, and writes the result file and the table on this page.

---
[← Benchmarks](benchmarks.md) · [Home](index.md)
