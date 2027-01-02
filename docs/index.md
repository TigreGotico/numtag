# numtag documentation

<!-- agent-hint
covers: The map of the documentation: what numtag is, a quickstart, and which page answers which question.
source: docs/*.md, numtag/__init__.py:__all__, docs/img/plot_share.py
generated: no
verify: python docs/img/plot_share.py --check && DOCS_FILES=docs/index.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k "TestDocExamples or TestReadingOrder"
see: getting-started.md, limits.md, api.md
-->

numtag finds every number in a text and gives its exact words, its character span and its exact value.

## Quickstart

```bash
uv pip install --prerelease=allow numtag
```

```python
>>> from numtag import spell, tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("Comprou duas dúzias de ovos por 2,5 euros.", "pt-PT")]
[('duas dúzias', '24'), ('2,5', '2.5')]
>>> spell("24", "pt-PT")[0].text
'vinte e quatro'
```

Read [getting-started.md](getting-started.md) next, then [limits.md](limits.md).

## How well numtag reads

![42 of 62 gold sets score 100 %. The lowest are mt at 98.4 %, th at 98.8 %, pt-BR at 98.9 %.](img/share.png)

Each bar is the share of the test sentences of a language that numtag reads right. The axis starts at 95 %. [benchmarks.md](benchmarks.md) tells how strong this evidence is, and [known-defects.md](known-defects.md) lists wrong readings. `img/plot_share.py` makes this figure from `benchmarks/results.json`.

## Pages

The footer of each page leads to the next one in this order.

### Use numtag

| Page | What you get there |
|---|---|
| [getting-started.md](getting-started.md) | The first call, then the common tasks one by one |
| [limits.md](limits.md) | What numtag does not read, with the real result: dates, times, units, E notation |
| [other-views.md](other-views.md) | A text with digits, digits that a person dictates, a measure and its half |
| [writing-numbers.md](writing-numbers.md) | `spell`: write a number as words, with ordinals, cases, decimals and variants |
| [errors.md](errors.md) | Each error, what the caller does, and `capabilities` to ask first |
| [vague-quantities.md](vague-quantities.md) | Amounts with no exact number, such as "several million" |
| [parts.md](parts.md) | The count, the scale word, the joiner and the half inside a number |
| [roman-numerals.md](roman-numerals.md) | When a Roman numeral reads, and when it is an ordinal |
| [values.md](values.md) | The three value strings, and how to convert them |
| [number-scale.md](number-scale.md) | The long and the short scale of large numbers, and how to choose one |
| [confidence-and-homographs.md](confidence-and-homographs.md) | What a low score means, and what to do with it |

### Reference

| Page | What you get there |
|---|---|
| [api.md](api.md) | Every public name: signature, arguments, result and errors |
| [reading-rules.md](reading-rules.md) | The reading rules that hold in more than one language, with their sources |
| [rulings.md](rulings.md) | A link to each reading rule |
| [benchmarks.md](benchmarks.md) | The accuracy on the public benchmark and against ovos-number-parser |
| [round-trip.md](round-trip.md) | Which spellings of `spell` the reader reads back |
| [known-defects.md](known-defects.md) | Wrong readings and spellings, each with its open issue |

### Languages

| Page | What you get there |
|---|---|
| [languages/index.md](languages/index.md) | The support table: what numtag reads and writes in each language, and its gold score |
| [languages/pt.md](languages/pt.md) | European and Brazilian Portuguese |
| [languages/ibero.md](languages/ibero.md) | Spanish, Galician, Catalan, Asturian, Aragonese, Occitan and Mirandese |
| [languages/fr.md](languages/fr.md) | French: the three lexicons, their gold scores and the reading rules |
| [languages/it-ro-eu-id.md](languages/it-ro-eu-id.md) | Italian, Romanian, Basque, Indonesian and Malay |
| [languages/germanic.md](languages/germanic.md) | German, Dutch, West Frisian, Danish, Swedish, Norwegian Bokmål and Nynorsk |
| [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md) | Greek, Arabic, Hebrew, Persian, Kabyle and Maltese |
| [languages/hi.md](languages/hi.md) | Hindi |
| [languages/bn.md](languages/bn.md) | Bengali |
| [languages/en.md](languages/en.md) | English |
| [languages/uralic-turkic.md](languages/uralic-turkic.md) | Finnish, Estonian, Hungarian, Turkish and Azerbaijani |
| [languages/baltic.md](languages/baltic.md) | Lithuanian and Latvian |
| [languages/ne.md](languages/ne.md) | Nepali |
| [languages/mwr.md](languages/mwr.md) | Marwari |
| [languages/slavic.md](languages/slavic.md) | Russian, Ukrainian, Belarusian, Bulgarian, Macedonian, Polish, Czech, Slovak, Slovene, Croatian and Serbian |
| [languages/zh.md](languages/zh.md) | Chinese |
| [languages/ja.md](languages/ja.md) | Japanese |
| [languages/ko.md](languages/ko.md) | Korean |
| [languages/sw.md](languages/sw.md) | Swahili |
| [languages/vi.md](languages/vi.md) | Vietnamese |
| [languages/th.md](languages/th.md) | Thai |
| [languages/lb.md](languages/lb.md) | Luxembourgish |
| [languages/eo.md](languages/eo.md) | Esperanto |
| [languages/sq.md](languages/sq.md) | Albanian |

### Contribute

| Page | What you get there |
|---|---|
| [adding-a-language.md](adding-a-language.md) | How to add a language: sources, gold rows, writer and test gates |
| [lexicon-format.md](lexicon-format.md) | Every key of a lexicon file, with its type, default and effect |
| [design.md](design.md) | How the reader and the writer work inside |

---
[Getting started →](getting-started.md)
