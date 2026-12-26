# Benchmarks

<!-- agent-hint
covers: The read floors on the public benchmark, the strength of the evidence, and the accuracy of numtag against ovos-number-parser, with the commands.
source: benchmarks/bench.py, benchmarks/numtag.json, benchmarks/parser.json, tests/gold/, docs/img/plot_benchmarks.py, docs/img/plot_benchmark_floors.py, tests/hf_benchmark_floor.json
generated: no
verify: python docs/img/plot_benchmarks.py --check && python docs/img/plot_benchmark_floors.py --check
see: design.md
-->

This page shows how well numtag reads, and how strong the evidence is. It holds the read floors on a public benchmark and a comparison with ovos-number-parser.

## Public benchmark

![Read floors on the public benchmark: 9 of 12 leader languages have a gold floor of 100 %. The lowest gold floor is de at 96.3 %.](img/benchmark-floors.png)

`img/plot_benchmark_floors.py` makes this figure from `tests/hf_benchmark_floor.json`.

The leader languages are the languages that a native speaker of the project reviews.

The public dataset [TigreGotico/numtag-benchmark](https://huggingface.co/datasets/TigreGotico/numtag-benchmark) holds sentences with their numbers, at the revision that the file pins. A row is a sentence with the numbers that a reader must find in it. A gold row cites a source. An LLM wrote and checked each silver row. The benchmark has 1611 gold rows and 3252 silver rows for reading.

The rows of a language have four kinds: cardinal, ordinal, fraction and decimal. The floor of a kind is the lowest share of its rows that CI accepts, so the true score is equal to the floor or higher. Each bar is the mean of the floors of the kinds, and a kind with more rows weighs more. The label of each language gives its count of gold rows: a gold bar of 100 % on a few rows is weak evidence.

## How strong the evidence is

- The rules were tuned on the gold rows of `tests/gold/` and on the rows of the public benchmark. Each score on this page and in the [support table](languages/index.md) is in-sample.
- 2407 source fields in 35 of the 84 lexicons are SILVER: no saved source gives the word or rule. A further 2322 source fields in 65 lexicons cite a source and mark one part SILVER.

## Comparison with ovos-number-parser

Both libraries read the same gold corpus, `tests/gold/`, in their own process. The script is `benchmarks/bench.py`, and every number of this section comes from one run of it per library. The two reports are `benchmarks/numtag.json` and `benchmarks/parser.json`.

### What was measured

| Item | Value |
|---|---|
| ovos-number-parser | 0.24.62a1 from PyPI, `extract_number_spans(text, lang, ordinals=True)` |
| Corpus | `tests/gold/`: 480 pt-PT rows, 470 pt-BR rows, 445 en rows |

The parser runs with ordinals on, because that mode finds more of the gold mentions. The reports hold no version of numtag. [languages/index.md](languages/index.md) gives the numtag gold score of each language from `benchmarks/results.json`, which `scripts/language_table.py --measure` writes for the installed code.

### Commands

Each library gets its own virtual environment, so that each run loads one library.

```bash
uv venv .venv
uv pip install --python .venv/bin/python -e .
uv venv .venv-parser
uv pip install --python .venv-parser/bin/python --prerelease=allow "ovos-number-parser==0.24.62a1"
.venv/bin/python benchmarks/bench.py numtag tests/gold benchmarks/numtag.json
.venv-parser/bin/python benchmarks/bench.py parser tests/gold benchmarks/parser.json
uv pip install --python .venv/bin/python matplotlib
.venv/bin/python docs/img/plot_benchmarks.py
```

Each run writes a JSON report and prints it. `docs/img/plot_benchmarks.py` reads the two reports, draws the figure with matplotlib and prints the rows of the accuracy table. The parser version is pinned because ovos-number-parser reads numbers with numtag from 0.25.0a1 (`numtag>=0.12.12a1`). A run of such a version gives the numtag scores in both columns.

### Accuracy

A row is right when the set of (start, end, value) that the library gives equals the gold set. A gold mention marked `low_confidence` counts when the library reports it at all. A mention is found when the library gives the same span and value.

![pt-PT: numtag 99.0 %, ovos-number-parser 80.8 %. pt-BR: numtag 98.9 %, ovos-number-parser 83.0 %. en: numtag 99.6 %, ovos-number-parser 80.4 %.](img/benchmarks.png)

`img/plot_benchmarks.py` makes this figure from `benchmarks/numtag.json` and `benchmarks/parser.json`.

| Language | Rows | numtag rows right | parser rows right | Gold mentions | numtag found | parser found |
|---|---|---|---|---|---|---|
| pt-PT | 480 | 475 | 388 | 531 | 529 | 414 |
| pt-BR | 470 | 465 | 390 | 513 | 511 | 410 |
| en | 445 | 443 | 358 | 487 | 486 | 400 |

`python docs/img/plot_benchmarks.py --check` compares each row of the table with the two reports. A script writes [languages/index.md](languages/index.md), which gives the numtag gold score of every language. [known-defects.md](known-defects.md) lists known wrong readings, with their issues. The gold values come from sources and hand arithmetic, not from either library.

The writer agreement with ovos-number-parser, per language, is in `benchmarks/writers_summary.json`. `scripts/writers_summary.py` writes it from `tests/golden/onp-writers.jsonl.gz`.

---
[← Rulings](rulings.md) · [Home](index.md) · [Round trip: which spellings read back →](round-trip.md)
