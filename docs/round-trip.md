# Round trip: which spellings read back

<!-- agent-hint
covers: For each writer language and number category, how many spellings of spell() tag_numbers reads back to the same value.
source: scripts/roundtrip.py, benchmarks/roundtrip.json, benchmarks/roundtrip_ceiling.json, docs/img/plot_roundtrip.py
generated: yes, the table between the roundtrip-table markers, by scripts/roundtrip.py
verify: python scripts/roundtrip.py --check && python docs/img/plot_roundtrip.py --check
see: api.md, languages/index.md
-->

This page tells you which spellings of `spell` the reader `tag_numbers` reads back to the same value. Use it before you feed the text of `spell` back into `tag_numbers`. Of 26662 spellings that `spell` writes in the 76 languages that numtag also reads, 26087 (97.8 %) read back to the same value.

![In 41 of 76 languages every spelling reads back. The lowest are ro at 78.5 %, kab at 85.1 %, id at 86.4 %.](img/roundtrip.png)

`img/plot_roundtrip.py` makes this figure from `benchmarks/roundtrip.json`. Each bar is the share of all spellings of a language that read back.

## Example

```python
>>> from numtag import spell, tag_numbers
>>> [s.text for s in spell("3/5", "ca")]
['tres cinquens']
>>> [(m.text, m.kind.value, m.value) for m in tag_numbers("tres cinquens", "ca")]
[('tres cinquens', 'fraction', '0.6')]
```

The reader finds one mention that covers the whole spelling, with the value 3/5. This spelling passes the round trip. [known-defects.md](known-defects.md) lists the spellings that fail and have a strict xfail, such as "un onzè" for 1/11 in Catalan.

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
| es | 207/207 | 42/42 | 83/84 | 4/4 | 5/5 |
| fr-FR | 318/318 | 38/38 | 81/82 | 6/6 | 6/6 |
| it | 220/220 | 36/37 | 51/82 | 6/6 | 5/5 |
| de | 207/207 | 34/34 | 88/88 | 5/5 | 5/5 |
| nl | 212/212 | 34/34 | 72/84 | 6/6 | 6/6 |
| da | 207/207 | 32/34 | 82/82 | 4/4 | 5/5 |
| kab | 406/406 (1 not written) | 34/34 | 4/82 | none (4 not written) | none (5 not written) |
| hi | 218/218 | 41/41 | 83/83 | 6/6 | 5/5 |
| bn | 237/237 (1 not written) | 35/35 | 96/96 | 6/6 | 0/5 |
| mwr | 316/316 | 112/112 | 86/86 | 20/20 | 9/9 |
| acw | 306/306 | 60/66 | 123/128 | 12/12 | 8/8 |
| aeb | 208/208 | 60/66 | 82/87 | 8/8 | 6/6 |
| af | no reader | | | | |
| afb | 208/208 | 60/66 | 82/87 | 8/8 | 6/6 |
| am | no reader | | | | |
| an | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| apc | 225/225 | 60/66 | 123/128 | 4/4 | 5/5 |
| ar | 309/309 | 60/66 | 82/87 | 8/8 | 7/7 |
| arq | 208/208 | 60/66 | 82/87 | 8/8 | 6/6 |
| ars | 208/208 | 60/66 | 82/87 | 8/8 | 6/6 |
| ary | 208/208 | 60/66 | 82/87 | 8/8 | 6/6 |
| arz | 208/208 | 60/66 | 82/87 | 8/8 | 6/6 |
| ast | 208/208 | 54/54 | 82/82 | 7/7 | 5/5 |
| az | 207/207 | 34/34 | 81/83 | 5/5 | 5/5 |
| be | 207/207 | 34/34 | none (82 not written) | 4/4 | 5/5 |
| bg | 305/305 | 34/34 | 69/69 (37 not written) | 5/5 | 6/6 |
| bs | 352/352 | 34/34 | 46/46 (36 not written) | 4/4 | 6/6 |
| ca | 207/207 | 34/34 | 47/82 | 4/4 | 5/5 |
| ca-ES-valencia | 207/207 | 34/34 | 47/82 | 4/4 | 5/5 |
| cs | 207/207 | 34/34 | 82/82 | 4/4 | 5/5 |
| cy | no reader | | | | |
| de-CH | 207/207 | 34/34 | 88/88 | 5/5 | 5/5 |
| de-LI | 207/207 | 34/34 | 88/88 | 5/5 | 5/5 |
| el | 207/207 | 34/34 | 82/82 | 5/5 | 5/5 |
| en | 307/307 | 35/35 | 82/82 | 4/4 | 5/5 |
| en-US | 307/307 | 35/35 | 82/82 | 4/4 | 5/5 |
| eo | 207/207 | 34/34 | none (82 not written) | 4/4 | 5/5 |
| et | 312/312 | 34/34 | 49/49 (36 not written) | 6/6 | 6/6 |
| eu | 207/207 | 34/34 | 63/82 | 4/4 | 5/5 |
| fa | 310/310 | 69/69 | 22/22 (60 not written) | 10/10 | 7/7 |
| fi | 211/211 | 39/39 | 75/75 (8 not written) | 6/6 | 5/5 |
| fil | no reader | | | | |
| fr-BE | 319/319 | 38/38 | 81/82 | 6/6 | 6/6 |
| fr-CH | 340/340 | 38/38 | 81/82 | 6/6 | 6/6 |
| fy | 207/207 | 34/34 | 82/82 (2 not written) | 6/6 | 5/5 |
| ga | no reader | | | | |
| gl | 207/207 | 34/34 | 81/82 | 8/8 | 6/6 |
| he | 215/215 | 58/58 | 82/82 | 6/6 | 5/5 |
| hr | 352/352 | 34/34 | 46/46 (36 not written) | 4/4 | 6/6 |
| hu | 207/207 | 34/34 | 82/82 | 10/10 | 6/6 |
| hy | no reader | | | | |
| id | 207/207 | 34/34 | 37/82 | 4/4 | 5/5 |
| is | no reader | | | | |
| ja | 207/207 | 34/34 | 82/82 | none (4 not written) | 4/4 (1 not written) |
| ka | no reader | | | | |
| kk | no reader | | | | |
| km | no reader | | | | |
| ko | 296/306 | 68/68 | none (82 not written) | 4/4 | 6/8 |
| lb | 281/281 | 34/34 | 82/82 | 6/6 | 5/5 |
| lo | no reader | | | | |
| lt | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| lv | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| mk | 207/207 | 34/34 | none (82 not written) | 4/4 | 5/5 |
| ms | 208/208 | 34/34 | 37/82 | 7/7 | 10/10 |
| mt | 238/244 | none (34 not written) | none (82 not written) | 4/4 | 7/7 |
| mwl | 207/207 | 16/16 (24 not written) | 85/85 | 4/4 | 5/5 |
| my | no reader | | | | |
| nb | 211/211 | 34/34 | 103/103 | 7/7 | 6/6 |
| ne | 207/207 | 34/34 | 82/82 | 6/6 | 5/5 |
| nn | 211/211 | 34/34 | 103/103 | 7/7 | 6/6 |
| oc | 235/235 | 39/39 | 62/82 | 4/5 | 6/6 |
| pl | 207/207 | 34/34 | 45/82 | 4/4 | 5/5 |
| ro | 207/207 | 1/35 | 46/84 | 4/4 | 5/5 |
| ru | 212/212 | 36/36 | 88/88 | 9/9 | 6/6 |
| sk | 307/307 | 34/34 | 21/21 (61 not written) | 4/4 | 5/5 |
| sl | 207/207 | 34/34 | 82/82 | 4/4 | 5/5 |
| sq | 207/207 | none (34 not written) | none (82 not written) | 4/4 | 5/5 |
| sr | 207/207 | 32/32 (2 not written) | none (82 not written) | 4/4 | 5/5 |
| sr-Latn | 207/207 | 32/32 (2 not written) | none (82 not written) | 4/4 | 5/5 |
| sv | 207/207 | 34/34 | 82/82 | 4/4 | 5/5 |
| sw | 207/207 | 34/34 | none (82 not written) | 4/4 | 5/5 |
| ta | no reader | | | | |
| th | 205/207 | 32/34 | none (82 not written) | 4/4 | 5/5 |
| tr | 207/207 | 34/34 | 80/83 | 6/6 | 5/5 |
| uk | 207/207 | 34/34 | 45/45 (37 not written) | 4/4 | 5/5 |
| vi | 235/237 | 35/35 | none (82 not written) | 4/4 | 5/5 |
| zh | 220/220 (1 not written) | 35/35 | 84/84 | none (4 not written) | 4/4 (1 not written) |
<!-- /roundtrip-table -->

`benchmarks/roundtrip.json` holds each cell and the first three failed spellings with what the reader found. `tests/test_roundtrip.py` compares the file with a fresh run. `benchmarks/roundtrip_ceiling.json` holds the failure count of each cell. The test fails when a count goes above its ceiling. It also fails when a count goes below its ceiling, so a fix lowers the ceiling in the same change. A ceiling above zero is a count of open failures, not a target. [known-defects.md](known-defects.md) lists the failed spellings that a strict xfail holds, with their issues.

Run `python scripts/roundtrip.py` to measure again. The script prints the count of languages and spellings in and out, and writes the result file and the table on this page.

---
[← Benchmarks](benchmarks.md) · [Home](index.md) · [Known defects →](known-defects.md)
