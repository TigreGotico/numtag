# numtag: agent guide

<!-- agent-hint
covers: The repository map, the setup, the hard rules and the checks to run before a push.
source: numtag/, scripts/, tests/, docs/index.md, .github/workflows/build-tests.yml
generated: no
verify: python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestContributorPages
see: docs/index.md, docs/adding-a-language.md, docs/rulings.md
-->

Read this file before you change anything in the repository. It gives the map, the setup, the hard rules and the checks to run before a push. The documentation index is [docs/index.md](docs/index.md).

numtag finds every number in a text and returns one mention per number. A mention holds the exact words, the character span, an exact value as a digit string, the kind and the form. The tagger reads numbers. `spell` writes a value as words from the `writer` block of a lexicon. [docs/design.md](docs/design.md) shows how the parts work together. The one runtime dependency is linguatag, which reads language tags.

## Repository map

| Path | Holds |
|---|---|
| `numtag/__init__.py` | The public names. [docs/api.md](docs/api.md) documents each one |
| `numtag/tagger.py` | `tag_numbers`, `tag_digit_runs`, `tag_mixed_measures`, `languages`, `revision`, the choice of a reading and of a lexicon (`lexicon_name`), and the confidence constants |
| `numtag/tokenize.py`, `numtag/grammar.py`, `numtag/roman.py` | Tokens, the number grammar and Roman numerals |
| `numtag/convert.py` | `numbers_to_digits` |
| `numtag/vague.py` | `tag_vague_quantities` |
| `numtag/writer.py` | `spell`, `capabilities`, `Spelling`, `SpokenForm` and the interpreter of the `writer` block. It names no language |
| `numtag/mention.py` | `NumberMention`, `Kind`, `Form`, `Scale`, `Reason`, `is_canonical_value` |
| `numtag/digits.py` | Arithmetic on digit strings. No value passes through `float`. `divide_whole` uses exact `int` arithmetic |
| `numtag/pynumber.py` | A value as an `int` or a `float`, and a Python number as a digit string |
| `numtag/lexicon/__init__.py` | The loader and the class `Lexicon`, with each key and its default |
| `numtag/lexicon/*.json` | One lexicon for each language. This is the language data |
| `numtag/neighbours.json` | The lexicon of another language that a language with no lexicon reads, with its source |
| `scripts/regen.py` | Rebuilds every generated file, or lists the stale ones with `--check` |
| `scripts/writer_<lang>.py` | The script that writes the `writer` block of a language |
| `scripts/writer_rbnf.py`, `scripts/cldr/` | The generator of the writer-only lexicons and of the `writer` block of some lexicons with a reader, and the CLDR RBNF files that it reads. Only the scripts read the XML |
| `numtag/lexicon.schema.json` | The JSON Schema of a lexicon. [docs/lexicon-format.md](docs/lexicon-format.md) specifies the format |
| `tests/gold/<lang>.jsonl` | Gold rows of real sentences, typed by hand, one file for each language that has them. A regional or writer-only lexicon can have none |
| `tests/gold_floor.json` | The lowest accepted gold score of each language |
| `tests/golden/readings/<lexicon>.jsonl.gz` | A golden file is written by a script, and a gold file by hand. These hold every field of every mention of every gold and consumer text, at both scales. `python tests/golden.py` writes them |
| `tests/golden/onp-writers.jsonl.gz` | What the ovos-number-parser writers said, row by row. `tests/golden_writers.py` compares the rows with `numtag.spell` |
| `tests/golden/onp-writers-allow/<lang>.json` | The rows where the stored words are a known defect, each with a source |
| `tests/consumers/` | The readings that each consumer of numtag depends on |
| `benchmarks/bench.py` | The accuracy, memory and time script |
| `scripts/known_defects.py` | The generator of `docs/known-defects.md`: one row for each strict xfail of `tests/` |
| `docs/` | The documentation. `docs/index.md` sets the reading order |

## Setup and tests

```bash
unset VIRTUAL_ENV
uv venv .venv
uv pip install -p .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest tests
```

The full suite takes several minutes. `tests/test_docs.py` runs every example in `README.md` and `docs/`, so run it after any docs edit:

```bash
.venv/bin/python -m pytest tests/test_docs.py -q
```

## Hard rules

1. Language facts are data. A lexicon carries each word and each setting with a `source` ([adding-a-language.md](docs/adding-a-language.md)).
2. No module, function or branch is keyed on a language, a script or a language family. A language that needs new behaviour extends the lexicon format. The same PR raises `format_version` and moves every lexicon to it. It also changes the schema, the loader, a test and [lexicon-format.md](docs/lexicon-format.md#version-and-refusal).
3. Every quote in a block quote of `docs/` comes from a `source` field of a lexicon or a gold file. `tests/test_docs.py` checks it. Keep every quote and citation as the source writes it.
4. A reading rule has its example and its source in [docs/reading-rules.md](docs/reading-rules.md), or on a page of `docs/languages/` when it holds in one language. `python scripts/rulings.py` lists each rule in [docs/rulings.md](docs/rulings.md), from the headings of these pages.
5. A gold value comes from hand arithmetic or a quoted source, never from a run of numtag or another parser ([adding-a-language.md](docs/adding-a-language.md#gold-rows)).
6. A value is a canonical digit string ([values.md](docs/values.md)).
7. A new reader needs at least 150 gold rows, a floor in `tests/gold_floor.json`, and grammar tests that fail before the change and pass after it. Some older gold sets are smaller. Two kinds of lexicon need no gold rows. For a writer-only lexicon, the rows of `tests/golden/onp-writers.jsonl.gz` and the tests of its rules are the check. For a lexicon that only `extends` another one, such as `ca-ES-valencia`, `apc` or `arz`, cited tests, typed by hand, check every word that it adds.
8. Every example in the docs runs as a test and shows the output it gives.
9. `numtag/version.py` is never edited by hand. The release workflow bumps it from the conventional-commit prefix.
10. The docs show correct behaviour only. A defect does not go in the prose. It goes in a strict xfail whose reason names its open issue (`reason="#<issue>: ..."`). `python scripts/known_defects.py` writes each xfail to `docs/known-defects.md`.
11. A docs example whose text is a gold row gives the reading of the gold row. `tests/test_docs.py` checks it.
12. No number word vanishes. A word of a lexicon entry that a gold mention covers is also in a mention of `tag_numbers`. `tests/test_vanished_words.py` checks it.
13. A floor in `tests/gold_floor.json` or `tests/hf_benchmark_floor.json` moves only up, toward 1.0. A ceiling in `benchmarks/roundtrip_ceiling.json` moves only down, toward 0.

## Before you push

1. Run the full test suite.
2. Run `python scripts/regen.py --check`. If it lists a file, run `python scripts/regen.py`.
3. If you added, removed, renamed or moved a page of `docs/`, list it in `docs/index.md` and fix the navigation footers of its neighbours.
4. If a change moves a reading on purpose, write the golden files again with `python tests/golden.py` and name the changed rows in the commit.
