# Adding a language

<!-- agent-hint
covers: How to add a language: the sources, the lexicon file, the gold rows, the test gates, the writer block and the generated files.
source: numtag/lexicon/__init__.py:load, numtag/tagger.py:lexicon_name, tests/test_lexicon.py, tests/test_gold.py, tests/test_group_marks.py, scripts/regen.py
generated: no
verify: python tests/gold/check_gold.py tests/gold/pt-PT.jsonl && python -m pytest -q -p no:cacheprovider tests/test_docs.py tests/test_lexicon_format.py
see: lexicon-format.md, design.md, reading-rules.md
-->

A language in numtag is one JSON lexicon file, a gold corpus of real sentences, and tests. The grammar engine is shared. This guide takes you through the work in order:

1. [Find the sources](#find-the-sources-first).
2. [Write the lexicon file](#the-lexicon-file), with a quote in [every source field](#the-source-rule).
3. [Write the gold rows](#gold-rows).
4. [Pass the gates](#the-gates).
5. [Add the writer block](#the-writer-block).
6. [Rebuild the generated files](#generated-files).

## Find the sources first

Every word and every setting needs a source that you have read. Use the sources in this order of trust:

1. A national dictionary or grammar of the language.
2. The CLDR RBNF spellout rules (the rule-based number formats of the Unicode locale data), which list the number words of each language.
3. Wiktionary.

ovos-number-parser (`numbers_<lang>.py` and its tests) and the number modules of chronologia are leads and test harnesses, not authorities. They have known bugs. A rule from them needs an outside source too.

## The lexicon file

The file is `numtag/lexicon/<lang>.json`, and the file name is the lexicon name. [lexicon-format.md](lexicon-format.md) defines every key, with its type, its default and its effect. A file has three main parts:

| Key | What you write there |
|---|---|
| `settings` | How the language builds a number: its marks, its scale, and where a joiner stands (the word between two parts of a number, such as "and") |
| `words` | Lists of words with one job, such as the joiners, the minus words and the articles |
| `entries` | The number words, each with a `role` and a value |

Each setting, list and entry has its own `source`.

### Start from a language that is close

1. Copy the lexicon of a language that builds its numbers in the same way: a joiner between tens and units, a unit before its ten, one word or several.
2. If the language is a regional form of one that has a file, write a file with `extends` and only the differences. `pt-BR.json` extends `pt-PT`.
3. Replace each word, each value and each source. A setting that you keep needs a source in your language too.
4. Load the file. The loader names each missing key and each key that it does not read. It reports one kind of fault at a time, so load the file again after each repair. It does not check the sources: `tests/test_lexicon.py` does.

```bash
python -c 'from numtag.lexicon import load; load("<lang>")'
```

A setting or a list with no default is required, except in a file with `extends`. An empty list is a valid value, and it needs a source too. An optional key that you leave out takes its default, so start with the required keys and add an optional key when a gold row needs it.

These are two entries from `pt-PT.json`:

```json
{"word": "mil", "role": "scale_numeral", "value": 3, "source": "Priberam, \"mil\": \"quantificador numeral cardinal\", \"Dez vezes cem.\"; Squarisi, Correio Braziliense: \"O numeral mil, por não ser substantivo, recebe tratamento diferente\". Priberam, \"mil\": \"ele tem mil e uma artimanhas\": the whole cardinal counts the noun after it."}
```

```json
{"word": "dúzia", "role": "collective", "value": "12", "source": "Priberam, \"dezena\": \"Grupo de dez.\"; \"dúzia\": \"Conjunto de doze.\"; \"centena\": \"Conjunto de 100 elementos.\"."}
```

This is a word list from `en.json`:

```json
{"range_cue": {"value": ["between"], "source": "Wiktionary, \"between\", sense 1: \"In the position or interval that separates (two things), or intermediate in quantity or degree\", as in \"somewhere between forty and fifty dollars\". The \"and\" joins the two limits, so it ends the first number where the words split into two numbers, the first smaller."}}
```

### Choices that need care

| Question | Where the answer goes |
|---|---|
| Does the word also mean something that is no number? | `ambiguous` on the entry. A number that rests on the word gets the confidence 0.4. |
| Do the words beside it decide the meaning? | A cue in `context` ([lexicon-format.md](lexicon-format.md#context-cues)) |
| Does the word state an amount with no exact number? | A `vague_quantifier` entry ([lexicon-format.md](lexicon-format.md#vague-quantifiers)) |
| Does the language use the long or the short scale? | The setting `scale`, and `rank` in place of `value` on each -illion word |
| Which mark groups the digits? | The setting `group_mark`, with the symbol that CLDR gives. `tests/test_group_marks.py` compares the two ([The gates](#the-gates)). |
| Is "I" a pronoun, or does every noun start with a capital letter? | `roman_pronoun_letters` and `roman_title_case_cue`, for Roman numerals |

### Language tags

A lexicon file needs no entry in the code. `lexicon_name` in `numtag/tagger.py` asks linguatag, the library that reads language tags, for the closest file:

| Tag | File | Why |
|---|---|---|
| `pt-BR`, `fr-BE` | `pt-BR.json`, `fr-BE.json` | The region has its own file. |
| `sr-Latn-BA`, `sr-ME` | `sr-Latn.json` | The script has its own file. A tag with no script takes the likely script of CLDR. |
| `de-AT`, `pt`, `fr-CA`, `no` | `de.json`, `pt-PT.json`, `fr-FR.json`, `nb.json` | The closest file of the same language |
| `por`, `PT_br` | `pt-PT.json`, `pt-BR.json` | The spelling of the tag does not matter. |
| `ekk`, `npi`, `prs`, `dhd` | `et.json`, `ne.json`, `fa.json`, `mwr.json` | CLDR replaces the code with the code of the file. |
| `rwr`, `mtr` | `mwr.json` | A member of a macrolanguage (a code that covers several close languages) that linguatag puts near it |
| `bs`, `gsw`, `zlm` | `hr.json`, `de-CH.json`, `ms.json` | A row of `numtag/neighbours.json`, with the source of the choice |
| `vro`, `ltg`, `jak` | none | The member is too far from the macrolanguage. |

A tag with no file near enough raises `UnsupportedLanguageError`. The largest distance is 5 (`SAME_LANGUAGE` in `numtag/tagger.py`). Remove the row of a language from `numtag/neighbours.json` when you add its own file. `tests/test_borrowed_lexicon.py` checks the rows, each two-letter code and each member of a macrolanguage.

## The source rule

Every `source` field quotes, word for word, a page that you opened and read. Name the work and the entry or page, then give the quote in double quotes. A short note after the quote may say what follows from it.

A quote written from memory is not a source. A paraphrase is not a quote. When no outside source decides a rule, the field says so with the words "structural, no external source", and states the reason. A decision by the project maintainer is a "maintainer ruling", and the field quotes the ruling.

Before a lexicon merges, the reviewer checks every source field against the cited pages. The repository holds no tool for this check: a language port runs it from its own audit tooling. The reviewer saves a copy of each page. It looks for each quoted piece of four characters or more on the page, after it normalises case, white space and quote marks. A field passes when every quote is on its page. The review reports the count of fields in and the count held.

## Gold rows

The gold corpus is `tests/gold/<lang>.jsonl`, one JSON object per line. [tests/gold/README.md](../tests/gold/README.md) gives the full format.

```json
{"text": "comprou duas dúzias de ovos", "mentions": [{"start": 8, "end": 19, "value": "24", "kind": "cardinal"}], "source": "Priberam, \"dúzia\", sense 1: \"Conjunto de doze.\""}
```

This row is in `tests/gold/pt-PT.jsonl`. A gold row is a real, natural sentence of the language, with a source. Each value comes from hand arithmetic or a quoted source, never from a run of numtag or ovos-number-parser. Each rule of the language has gold rows that show it in real sentences. A bare phrase in a unit test does not count as the test of a rule.

A new language needs at least 150 rows. Cover the cardinals 0 to 20, the tens, the hundreds, the thousands, the millions and the scale of the language. Also cover the ordinals, and the fractions and decimals that the language writes in words. Add digits with the marks of the language and two numbers in one sentence. Add a number word that is also an article or a noun.

Add the decimal marks of the language to `DECIMAL_MARKS` in `tests/gold/check_gold.py`, so that the checker can tell a decimal from a fraction. A word after the whole part that also stands before a common fraction, such as Russian "целых", goes in `WHOLE_PART` of that file. The checker refuses a file whose language is not there.

Then check the format of your file. The checker prints the rows in and the rows out. When a row is wrong it names the line and the fault, and it exits 1.

```bash
python tests/gold/check_gold.py tests/gold/<lang>.jsonl
```

## The gates

The tests know each reader by name. Add the language to these places before you run them:

| Place | What you add |
|---|---|
| `MILLION` in `tests/test_lexicon.py` | The language and its word for a million |
| `CLDR` in `tests/test_group_marks.py` | The group mark and the decimal mark that CLDR gives. A language with no CLDR numbers file goes in `NO_CLDR_DATA`. |
| `DOT_EXCEPTIONS` in the same test, and [reading-rules.md](reading-rules.md#the-group-mark-follows-cldr-with-four-exceptions) | Only a language whose group mark is not the one of CLDR |
| `NAMES` in `scripts/language_table.py` | The name of the language in English. The `language-table` step stops with a `KeyError` without it. |
| `tests/gold_floor.json` | The floor of the language, which is its lowest accepted gold score |
| [limits.md](limits.md#languages-with-no-reader), at the end of that section | Only while the lexicon has no `writer` block: the sentence "1 lexicons have no writer: <lang>." `scripts/regen.py` keeps the number and the names correct. Delete the sentence when each lexicon has a writer. |

Rebuild the generated files that hold the language, and then run the tests:

```bash
python scripts/regen.py --only golden-readings
python scripts/regen.py --only language-table
python scripts/regen.py --only figures
python scripts/regen.py --only revisions
python -m pytest -q tests
```

A language passes these gates before it merges.

| Gate | Pass condition |
|---|---|
| Lexicon load | The file loads in both scales, and both read the word of `MILLION`. Every entry and setting has a source. |
| Gold score | The language has a floor in `tests/gold_floor.json`, and `tests/test_gold.py` reaches it. The missed rows go to `tests/.gold-report/<lang>.txt`. |
| Other languages | The gold scores and grammar tests of every other language do not change. |
| Grammar tests | Each hard rule of the language has a test. Each test fails before the change and passes after it. |
| Mutation | For each engine mechanism that a change adds, one mutation of the engine makes the tests fail. Run it with `PYTHONDONTWRITEBYTECODE=1`, and run a control without the mutation. |
| Quote check | The reviewer finds every quote of every source field on a saved copy of the cited page. |
| Docs | `tests/test_docs.py` passes. |

## The writer block

A language that numtag also writes needs a `writer` block, which `numtag.spell` runs. A script writes the block, and a test checks that the file holds what the script writes. A hand edit of the block turns the test red.

1. Copy the script of a language that is close to yours: `scripts/writer_<lang>.py`. Its first lines say how to run it. It builds the rule sets, gives each rule set a `source`, and calls `splice` from `scripts/splice_writer.py`, which puts the block at the end of the lexicon file.
2. Run the script to write the block into `numtag/lexicon/<lang>.json`, and run it again with `--check`. The check changes nothing and exits 1 when the file differs from the script.
3. Run `python scripts/allow_list.py <lang>` for a language that has rows in `tests/golden/onp-writers.jsonl.gz`. It writes the rows where an ovos-number-parser writer says a known defect, each with the output of numtag and the source of its category. A row with no category stops the script.
4. Run `tests/test_writer.py` and `tests/test_writer_scripts.py`. The first checks the interpreter, the round trip and the stored rows of each lexicon, which `tests/golden_writers.py` runs through `numtag.spell`. The second checks that each file holds what its script writes.

A rule of the block comes from CLDR (`common/rbnf/<lang>.xml`, Unicode License v3) or from a source that you quote in its `source` field. Mark a form as SILVER when no saved source gives the word or the rule.

### A writer from CLDR RBNF alone

A language that numtag writes and does not read gets a writer-only lexicon ([lexicon-format.md](lexicon-format.md#writer-only-lexicons)). `scripts/writer_rbnf.py` makes it from the CLDR RBNF file of the language. For a language that has a reader lexicon, the script puts the `writer` block at the end of that lexicon and changes no other part of it.

1. Put the CLDR RBNF file in `scripts/cldr/<lang>.xml`, with its licence header as the file has it. Only the scripts read these files.
2. Add the language to `TABLE` in `scripts/writer_rbnf.py`: the CLDR version of the file, the rule set of the cardinal and of the ordinal, and each choice that the XML does not give, with its source. A gender of the cardinal names its rule sets, and the cardinal with no gender is the gender whose first rule set is the cardinal rule set. A writer-only lexicon also needs the scale with its reason, the decimal and group marks of `common/main/<lang>.xml` in `MARKS`, and its name in `NAMES` of `scripts/language_table.py`.
3. Run `python scripts/writer_rbnf.py <lang>`. It writes `numtag/lexicon/<lang>.json`.
4. In a venv with ovos-number-parser, run `python scripts/onp_rbnf_rows.py <lang>` with the repository first on `PYTHONPATH`. It stores what ovos-number-parser says for 0 to 1000 and for 300 seeded numbers up to 10^12, as cardinals and, where ovos-number-parser has ordinals, as ordinals, in `tests/golden/onp-writers.jsonl.gz`.
5. Run `python scripts/allow_list.py <lang>`. Each row where numtag and ovos-number-parser differ needs a category with a source in `category_rbnf`. A row that differs only by a `replace` or `round` text or by the `rulesets` of `TABLE`, or only in the endings of the `onp_words` pattern of `TABLE`, takes the source of that text.
6. For a language with a reader, read each spelling back with `tag_numbers`, as `TestReadBack` in `tests/test_writer_rbnf.py` does. Add a reader word that the writer uses and the reader lacks, with its source. A larger reader change gets an issue and a strict `xfail` test that names it.

## Generated files

A change to a gold row, a lexicon or a writer rule can leave a generated file out of date. One command rebuilds all of them:

```bash
python scripts/regen.py
```

It runs the steps in the order of this table, and prints the number of changed files and the time for each step. `--only <step>` runs one step.

| Step | Writes |
|---|---|
| `writer-blocks` | The `writer` block of each lexicon |
| `allow-lists` | `tests/golden/onp-writers-allow/` |
| `writers-summary` | `benchmarks/writers_summary.json` |
| `golden-readings` | `tests/golden/readings/`, one file for each lexicon that has gold or consumer texts |
| `language-table` | `benchmarks/results.json` and `docs/languages/index.md` |
| `roundtrip` | `benchmarks/roundtrip.json` and `docs/round-trip.md` |
| `figures` | The figures of `docs/img/`, and the sentences of the pages of `docs/` that hold their numbers. Without matplotlib, it writes the JSON data and not the PNG files. |
| `rulings` | `docs/rulings.md` |
| `revisions` | `tests/golden/revisions/`, with the revision of each lexicon that has no `writer` block |
| `known-defects` | `docs/known-defects.md` |

No step writes the floors `tests/gold_floor.json` and `tests/hf_benchmark_floor.json`.

`python scripts/regen.py --check` changes no file. It exits 1 and names each file that is out of date. A step that counts rows stops when a language has fewer writer rows or gold rows than `benchmarks/writers_summary.json` or `benchmarks/results.json` has, and it names the language and both numbers. If you removed the rows on purpose, name the languages: `python scripts/regen.py --allow-fewer <lang>`. The full check takes several minutes, and the allow lists take most of it.

### After a merge with another new language

Two branches that each add a language change the same lists and the same packed file. `scripts/regen.py` does not repair the places in this list. When git reports a conflict in a generated file, take the file of `dev`, and `scripts/regen.py` writes the entries of your language again. After the merge of `dev` into your branch, do these steps, and then run `scripts/regen.py`:

1. `tests/golden/onp-writers.jsonl.gz`: take the file of `dev`. In a venv with ovos-number-parser, run `python scripts/onp_rbnf_rows.py <lang>`.
2. `tests/test_capabilities.py`: keep both languages in `WRITER_ONLY`, if they have no reader.
3. `scripts/writer_rbnf.py`: keep both languages in `MARKS` and in `TABLE`.
4. For a language that has a reader, keep the entries of both branches in these places too: `tests/gold_floor.json`, `benchmarks/roundtrip_ceiling.json`, `MILLION` in `tests/test_lexicon.py`, the tables of `tests/test_group_marks.py` and of `tests/gold/check_gold.py`, the row of the language page in `docs/index.md`, and the footer links of the pages before and after that page.
5. `docs/limits.md`: keep one sentence that names the lexicons with no writer, if there is one ([The gates](#the-gates)). The figures step stops when the page needs the sentence and does not have it.
6. The format version: if `dev` has another `FORMAT_VERSION` in `numtag/lexicon/__init__.py`, the lexicon file of your language still has the old number, and git reports no conflict. `python scripts/writer_rbnf.py <lang>` writes the version into a writer-only lexicon. In a lexicon with a reader, change `format_version` by hand.

## Engine features

Some languages need an engine feature that Portuguese and English do not use. Examples are inverted tens ("einundzwanzig"), vigesimal counting ("quatre-vingts"), compound words ("kaksikymmentä"), case forms, a script other than Latin, or native digits. Add the feature to the engine as a general mechanism. A lexicon setting switches it on, and the default is off. The outputs of the languages that do not set it must not change.

A new key raises `FORMAT_VERSION`, and the same PR moves every lexicon to it ([lexicon-format.md](lexicon-format.md#version-and-refusal)). A new setting or word list has a line in three places:

- a field of the class `Lexicon` in `numtag/lexicon/__init__.py`, which gives the key, the type and the default
- `numtag/lexicon.schema.json`
- the table of [settings](lexicon-format.md#settings) or of [word lists](lexicon-format.md#word-lists), which says what the engine does

Four fields of the class, as an example:

```text
clock_half: bool = _setting(default=False)
joiner_unit_ten: Joiner = _setting(Joiner, default=Joiner.REQUIRED)
part_nouns: frozenset[str] = _words("part_noun", default=[])
vague_of: frozenset[str] = _words("vague_of", _folded, default=[])
```

The first argument of `_setting` and the second argument of `_words` name the converter, which makes the value of the field from the JSON value. A setting with no converter keeps its JSON value. An `Enum` such as `Joiner` is its own converter. The loader changes the words of a list to lower case before the converter gets them. A word list has one of these converters:

- none: a set of the items. Use it for marks and for words with no apostrophe.
- `tuple`: the items in the order of the file. Use it when the order has a meaning.
- `_folded`: a set of the items, with each typographic apostrophe written as `'`. The engine looks up a word of the text in this form. Use it for words that can have an apostrophe.
- `_phrases`: each item, split into its words. Use it for items that can hold more than one word.
- `_folded_phrases`: the same as `_phrases`, with the apostrophes of `_folded`.

Add a list with `_folded` or `_folded_phrases` to the set `folded` in `tests/test_lexicon_format.py`: the test fails when its field has another converter.

A setting or a word list with no `default` is required in every lexicon that reads numbers and has no `extends`.

`tests/test_lexicon_format.py` compares the keys and the defaults of the three places, and it names a key that one of them does not have.

---
[← Albanian](languages/sq.md) · [Home](index.md) · [The lexicon format →](lexicon-format.md)
