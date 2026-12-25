# numtag documentation

<!-- agent-hint
covers: The map of the documentation: what numtag is, a quickstart, and which page answers which question.
source: docs/*.md, numtag/__init__.py:__all__, docs/img/plot_share.py, docs/img/plot_benchmark_floors.py, docs/img/plot_roundtrip.py, tests/hf_benchmark_floor.json, benchmarks/roundtrip.json
generated: no
verify: diff <(ls docs/*.md docs/languages/*.md | sed 's#docs/##' | grep -v '^index.md$' | sort) <(grep -o '^| \[[^]]*\]([a-z/-]*\.md)' docs/index.md | sed 's/.*(\(.*\))/\1/' | sort) && python docs/img/plot_benchmark_floors.py --check && python docs/img/plot_roundtrip.py --check && python docs/img/plot_share.py --check && DOCS_FILES=docs/index.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: getting-started.md, api.md
-->

numtag finds every number in a text and gives its exact words, its character span and its exact value.

![40 of 59 gold sets score 100 %. The lowest are mt at 98.4 %, lv at 98.9 %, pt-BR at 98.9 %.](img/share.png)

`img/plot_share.py` makes this figure from `benchmarks/results.json`. Each bar is the share of gold rows in `tests/gold/<lang>.jsonl` that numtag reads right. The rules were tuned on these rows, so the score is in-sample.

## Quickstart

```bash
uv pip install --prerelease=allow numtag
```

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("Comprou duas dúzias de ovos por 2,5 euros.", "pt-PT")]
[('duas dúzias', '24'), ('2,5', '2.5')]
```

## Measures and limits

![Read floors on the public benchmark: 9 of 12 leader languages have a gold floor of 100 %. The lowest gold floor is de at 96.3 %.](img/benchmark-floors.png)

`img/plot_benchmark_floors.py` makes this figure from `tests/hf_benchmark_floor.json`. The public dataset [TigreGotico/numtag-benchmark](https://huggingface.co/datasets/TigreGotico/numtag-benchmark) holds sentences with their numbers, at the revision that the file pins. A gold row cites a source. An LLM wrote and checked each silver row. The benchmark has 1611 gold rows and 3252 silver rows for reading. Each bar is the row-weighted mean of the floors of its kinds. A floor is the lowest share of rows of one kind that CI accepts, so the true score is equal to the floor or higher. The label of each language gives its count of gold rows: a gold bar of 100 % on a few rows is weak evidence. The rules were tuned on these rows too, so the floors are in-sample and not held-out.

Of 25338 spellings that `spell` writes in the 72 languages that numtag also reads, 24708 (97.5 %) read back to the same value. [round-trip.md](round-trip.md) shows the share for each language, and [known-defects.md](known-defects.md) lists the defects that a strict xfail holds, with their issues.

These limits apply:

- 2391 source fields in 35 of the 84 lexicons are SILVER: no saved source gives the word or rule. A further 2314 source fields in 64 lexicons cite a source and mark one part SILVER.
- 12 lexicons have no reader: af, am, cy, fil, ga, hy, ka, kk, km, lo, my, th. They are writer-only lexicons from CLDR RBNF ([lexicon-format.md](lexicon-format.md#writer-only-lexicons)). `tag_numbers` raises `UnsupportedLanguageError` for them, and `capabilities` gives `reader` False.

## Scope

A mention holds the exact words, their character span and an exact value as a digit string. It also holds the kind, the form, a confidence score and, where it matters, the number scale. In some languages numtag also writes the value of a number as words.

numtag reads no units, percentages, ranges, dates or clock times. A caller builds those from the mentions. The chronologia date library reads its numbers with numtag and applies its own date rules.

## Pages

Read the pages in this order.

| Page | What you get there |
|---|---|
| [getting-started.md](getting-started.md) | A walk-through: the first call, then weak mentions, digits in place of words, value conversion, scale and language tags |
| [api.md](api.md) | The public API, among them `tag_numbers`, `NumberMention`, `Kind`, `Form`, `Reason`, `Scale`, `Part`, `Role`, `is_canonical_value`, `UnsupportedLanguageError`, `tag_vague_quantities`, `VagueQuantity`, `VagueKind`, `revision` |
| [writing-numbers.md](writing-numbers.md) | `spell`: write a number as words, its arguments, the spelling variants and `NumberMention.spoken` |
| [errors.md](errors.md) | Each error of `spell`, when it comes and what the caller does, and `capabilities` to ask first |
| [vague-quantities.md](vague-quantities.md) | `tag_vague_quantities`: amounts with no exact number, such as "several million" |
| [values.md](values.md) | The three canonical value strings, conversion with `int`, `Decimal` and `Fraction`, and why a value has no length limit |
| [number-scale.md](number-scale.md) | Long and short scale, the `scale` argument and the `number_scale` field |
| [confidence-and-homographs.md](confidence-and-homographs.md) | What a low score means, articles, words with a second meaning, and what a caller does with them |
| [reading-rules.md](reading-rules.md) | The rules that hold in more than one language: ranges, splits, decimal marks, the group mark and percent phrases |
| [rulings.md](rulings.md) | Where each reading rule is, one row for each rule |
| [languages/index.md](languages/index.md) | The support table: per language, what numtag reads, whether it writes, and its gold score |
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
| [languages/slavic.md](languages/slavic.md) | Russian, Ukrainian, Bulgarian, Polish, Czech, Slovak, Slovene, Croatian and Serbian |
| [languages/zh.md](languages/zh.md) | Chinese |
| [languages/ja.md](languages/ja.md) | Japanese |
| [languages/ko.md](languages/ko.md) | Korean |
| [languages/sw.md](languages/sw.md) | Swahili |
| [languages/vi.md](languages/vi.md) | Vietnamese |
| [languages/lb.md](languages/lb.md) | Luxembourgish |
| [adding-a-language.md](adding-a-language.md) | How to add a language and its writer block: the source rule, gold rows and the test gates |
| [lexicon-format.md](lexicon-format.md) | The lexicon format: every key with its type, default and effect, the schema, and the revision |

## Inside the library

| Guide | Content |
|---|---|
| [design.md](design.md) | Principles, tokenizer, lexicon, grammar, string arithmetic and determinism |
| [benchmarks.md](benchmarks.md) | Accuracy against ovos-number-parser, with the commands |
| [round-trip.md](round-trip.md) | Which spellings of `spell` the reader reads back, per language and category |
| [known-defects.md](known-defects.md) | Wrong readings and spellings, each with its open issue, from the strict xfails of the tests |

## Terms

A **mention** is one number found in the text. Its **span** is the half-open character range `(start, end)` of its words. Its **value** is a canonical digit string such as `"1200"`, `"2.5"` or `"1/3"`. A **lexicon** is the JSON file that holds the words and settings of one language. A **scale word** is a word such as "mil", "milhão", "thousand" or "billion" that multiplies the count before it.

---
[Getting started →](getting-started.md)
