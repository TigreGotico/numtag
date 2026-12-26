# Adding a language

<!-- agent-hint
covers: How to add a language: the lexicon JSON format, the source rule, the gold rows and the test gates.
source: numtag/lexicon/__init__.py:load, numtag/tagger.py:lexicon_name, tests/test_lexicon.py, tests/test_gold.py, tests/test_group_marks.py
generated: no
verify: diff <(python tests/gold/check_gold.py tests/gold/en.jsonl tests/gold/pt-BR.jsonl tests/gold/pt-PT.jsonl) <(awk '/^\x60\x60\x60text/{f=1;next} /^\x60\x60\x60/{f=0} f' docs/adding-a-language.md)
see: rulings.md, design.md
-->

A language in numtag is one JSON lexicon file, a gold corpus of real sentences, and tests. The grammar engine is shared. This guide gives the lexicon format, the source rule, the gold format and the gates that a language must pass.

## Find the sources first

Every word and every setting needs a source that you have read. Use the sources in this order of trust:

1. A national dictionary or grammar of the language.
2. The CLDR RBNF spellout rules, which list the number words of each language.
3. Wiktionary.

ovos-number-parser (`numbers_<lang>.py` and its tests) and the number modules of chronologia are leads and test harnesses, not authorities. They have known bugs. A rule from them needs an outside source too.

## The lexicon file

The file is `numtag/lexicon/<lang>.json`. The file name is the lexicon name. `tag_numbers` passes the language tag to `lexicon_name` in `numtag/tagger.py`, which asks linguatag for the closest file. A tag whose region has a file of its own loads that file: `pt-BR` loads `pt-BR.json` and `fr-BE` loads `fr-BE.json`. A tag whose script has a file loads that file: `sr-Latn-BA` loads `sr-Latn.json`. A tag with no script takes the likely script of CLDR from `linguatag.likely_script`, so `sr-ME` also loads `sr-Latn.json`. Any other tag loads the closest file of its own language. So `de-AT` loads `de.json`, `pt` loads `pt-PT.json`, `fr` and `fr-CA` load `fr-FR.json`, and `no` loads `nb.json`. Spelling does not matter: `PT_br` and `pt-Latn-BR` read like `pt-BR`, and `por` reads like `pt-PT`. A language with regional files needs no entry anywhere else. linguatag picks the file named by the default region of the bare tag.

A tag reads the file of its own language or of its macrolanguage when linguatag puts the two at a distance of 5 or less. Two regions of one language are 5 or less apart. A code that CLDR replaces with the code of a file is also near: `ekk` reads `et.json`, `npi` reads `ne.json` and `prs` (`fa-AF`) reads `fa.json`. The other members of a macrolanguage are near it in two cases only. An Arabic lect that writes the Arabic script is 5 from `ar`, so it reads `ar.json` when it has no file. `rwr`, `mtr`, `swv` and `wry` are 4 from `mwr`, and CLDR replaces `dhd` with `mwr`, so these five read `mwr.json`. The other macrolanguages are at 10 or more from such a member: `vro` does not read `et.json`, `dty` does not read `ne.json`, `ltg` (Latgalian) does not read `lv.json`, and `jak`, `meo`, `msi`, `orn`, `ors`, `tmw` and `zmi` do not read `ms.json`. A tag with no file near enough raises `UnsupportedLanguageError`, unless `numtag/neighbours.json` names a file for it. `neighbours.json` holds one row for each language that reads the words of another one, with the source of the choice: `bs` reads `hr.json`, `gsw` reads `de-CH.json` and `zlm` reads `ms.json`. Remove the row of a language when you add its own file. `tests/test_borrowed_lexicon.py` checks the rows, and it checks each two-letter code and each member of a macrolanguage.

[lexicon-format.md](lexicon-format.md) defines every key, its type, its default and its effect. The file is a JSON object with these keys:

| Key | Content |
|---|---|
| `format_version` | The integer `41`, the one version that the loader reads ([lexicon-format.md](lexicon-format.md#version-and-refusal)). Required. The loader refuses any other version, and any key it does not read. |
| `extends` | Optional. The name of a base lexicon. The file then holds only what differs from the base. |
| `settings` | An object. Each key is a setting, and each value is an object with `value` and `source`. |
| `words` | An object. Each key is a word list, and each value is an object with `value` (a list of words) and `source`. |
| `entries` | A list of word entries. Each entry has `word`, `role` and `source`, and more keys by role. |

A file with `extends` takes every setting, word list and entry of its base. Its own settings and word lists replace those of the base. Its own entry replaces the base entry with the same word and role. Its own writer rule sets replace the base rule sets with the same name. `pt-BR.json` is a full example: it extends `pt-PT` and changes two settings. `arz.json` extends `ar` and changes only the rule sets that hold an Egyptian word.

The loader reads every setting and every word list below. A file that leaves one out raises a `ValueError` that names the lexicon and the missing keys. An empty list is a valid value, and it needs a source too.

### Settings

| Setting | Type | Meaning |
|---|---|---|
| `scale` | `"long"` or `"short"` | The default scale of the language |
| `group_mark` | string | The mark that groups digits: "." in pt, "," in en. It is the CLDR group symbol of the language (`tests/test_group_marks.py` checks it against the CLDR table). A language that keeps another mark names the exception in `docs/rulings.md` and in `DOT_EXCEPTIONS` of that test. A lexicon needs a row in the table, or a name in `NO_CLDR_DATA` when CLDR has no numbers file for it. |
| `decimal_mark` | string | The mark before the decimals: "," in pt, "." in en |
| `space_groups` | bool | A single space groups digits ("1 000 000") |
| `plural_scale_needs_count` | bool | A plural scale word with no count is no number ("milhões de pessoas") |
| `scale_noun_agrees` | bool | A singular scale noun takes only the count one ("um milhão", not "cem mil e um milhão") |
| `joiner_tens_units` | `"required"`, `"optional"` or `"never"` | The joiner between tens and units ("vinte e um", "twenty-one") |
| `joiner_after_hundred` | the same | The joiner after the hundreds ("cento e vinte", "one hundred and twenty") |
| `joiner_between_groups` | the same | The joiner between two classes ("mil e duzentos") |
| `joiner_before_last_group` | the same | The joiner before a last group below a hundred or a round hundred. Where it is required, "mil duzentos" is two numbers. |
| `joiner_before_round_hundred` | bool | A round hundred may follow the joiner after a thousand, so "mil e quinhentos" counts a larger scale noun |
| `comma_between_classes` | bool | A comma after a scale word may link two classes of one number |
| `ordinal_style` | `"every_word"` or `"last_word"` | Every word of an ordinal is ordinal ("vigésimo primeiro"), or only the last ("twenty-first") |

Two optional settings tune Roman numerals. `roman_pronoun_letters` (default false) is true where "I" is a pronoun. A series noun before a single letter then counts only in title case ("Part I", not "the part I like"). `roman_title_case_cue` (default true) is false where every noun is in title case, as in German. A title-case word before a numeral is then no cue.

### Word lists

| List | Content | pt | en |
|---|---|---|---|
| `joiner` | The word that joins parts of a number | "e" | "and" |
| `decimal_marker` | The words that start the fraction part | "vírgula" | "point" |
| `whole_part_noun` | A noun that ends the whole part before a joiner and a fraction (eu "unitate"): the whole number and the fraction make one decimal when the denominator is a power of ten | empty | empty |
| `whole_marker` | The decimal markers after which a part word can name a place, so a decimal counts no parts (bg "цяло", "запетая") | empty | empty |
| `minus` | The words that make a number negative | "menos" | "minus", "negative" |
| `minus_idioms` | Phrases where a minus word is no sign | "pelo menos" | empty |
| `percent_phrase` | Phrases whose last word is the percent sign after a number | empty | empty |
| `percent_before` | Percent words that stand before the number (tr "yüzde"): the number after one is the amount, with no homograph score | empty | empty |
| `negative_particle` | Particles after which the word for one means "not a single" and counts nothing (ru "ни одного") | empty | empty |
| `number_noun` | Nouns that name a number, so the article word after them is the number ("o número um") | "número" | empty |
| `number_name` | Names and set phrases that start with a number word and hold no number (fa "سه شنبه" for Tuesday, ru "одно и то же" for the same) | empty | empty |
| `vague_before_count` | Vague words that take a word of `vague_count`, with an optional scale word, after them into the vague quantity (tr "birkaç on bin") | empty | empty |
| `vague_after_count` | Vague words that take a word of `vague_count` before them into the vague quantity (tr "yüz binlerce") | empty | empty |
| `vague_count` | The number words that the two lists above take (tr "on", "yüz") | empty | empty |
| `article_one` | Articles that also mean one | "um", "uma" | "a", "an" |
| `of` | The word after which a plural noun multiplies a scale noun | "de" | empty |
| `fraction_of` | The word between a fraction and a collective | "de" | "of" |
| `denominator_particle` | A particle after a denominator | "avos" | empty |
| `fraction_over`, `fraction_over_one`, `fraction_over_two` | A word or phrase between two cardinals that reads "a/b" aloud (eu "zati", ar "أجزاء من"); a phrase that stands for a numerator of 1 or 2 (ar "جزء من") | empty | empty |
| `fraction_parts_of`, `fraction_part`, `fraction_per_hundred` | The words of a fraction that names the denominator first (bn "তিন ভাগের দুই ভাগ", "শতকরা দশ ভাগ") | empty | empty |
| `class_noun` | A singular noun that names a class after a collective | "milhar" | empty |
| `vague_of` | The word that joins a plural scale word to the scale word it counts, in `tag_vague_quantities` | "de", "of" | empty |
| `half_unit` | Units of measure that a half before them halves | "quilo", "hora" | empty |
| `abbreviation` | Number words that a period makes an abbreviation | "dez" | empty |
| `lone_decimal_mark` | Marks that make the digits after them decimals at the start of a number | ",", "." | "." |
| `range_cue` | The word that opens a range | "entre" | "between" |
| `roman_series_noun` | Nouns that mark a place in a series, so a Roman numeral beside them is an ordinal | "século", "capítulo" | "century", "war" |
| `roman_title` | Regnal titles, before the name that a numeral follows | "rei", "d" | "king", "pope" |
| `roman_word` | Roman numerals that are also a word or a common abbreviation | "cd", "cv" | "cd", "mix" |
| `roman_lower_word` | Roman numerals that are a word only in lower case, so the upper-case numeral reads as usual | "vi" | empty |

### Entries

Each entry has a `word`, a `role` and a `source`. The role decides the other keys.

| Role | `value` | Example |
|---|---|---|
| `unit`, `ten`, `hundred` | the digit string of the word | "dois" is "2", "vinte" is "20", "cem" is "100" |
| `collective` | the digit string of the group | "dúzia" is "12" |
| `article_collective` | the digit string of the group, read only after the indefinite article. A count before the word reads alone | en "couple" is "2" in "a couple", and "one couple" is 1 |
| `denominator` | the digit string of the denominator, or `scale_of`, a scale word whose power of ten is the denominator | "terço" is "3", and "billionth" has `scale_of` "billion" |
| `ablative_denominator` | the digit string of the denominator; the count follows the word | eu "hamarretik" is "10", so "hamarretik zazpi" is 7/10 |
| `ordinal` | the digit string of the position | "primeiro" is "1" |
| `hundred_multiplier`, `scale_numeral`, `scale_noun` | a power of ten, as an integer | "mil" is 3 |
| `scale_noun` of the -illion series | no `value`. `rank` gives the place in the series | "milhão" is rank 1, "bilião" rank 2 |
| `ordinal_scale` | the cardinal scale word that it names | "milésimo" names "mil" |
| `half` | none | "meio" |
| `ordinal_suffix` | none | "º", "st" |
| `vague_quantifier` | none | "nekoliko" |

A `vague_quantifier` entry is the one list per language of words that state an amount with no exact number, such as "nekoliko" or "several". The `word` may hold several words ("a lot"). The entry may carry `"ambiguous": true` where the word is also an ordinary noun or adverb.

A scale word, a collective or a hundred word worth one hundred ("yüz") right after such a word reads no number. So "nekoliko milijuna ljudi" and "birkaç yüz kişi" hold no number. A hundred word that takes no count ("cento", "cem") still reads when it goes on as a number. It reads in a bound form ("alguns cento e vinte" is 120) or before a scale word ("algumas cem mil" is 100000). A plural scale word of the list ("centenas", "dezenas") counts only the scale word after its `of` word. So "centenas de milhar" holds no number, and "dezenas mil" still reads "mil".

The effect carries through a chain of scale words ("nekoliko stotina tisuća"). It also carries past a clitic listed in the optional word list `vague_clitic` ("nekoliko je tisuća"). Only a space or a hyphen joins the words, so a comma or a full stop ends it.

A number word before the vague word cancels it: "milijun više milijun" is two numbers, as "više" there means "plus". A digit string before it does not, except before a plural scale word. "3 milhões" is a count and a scale, so "3 milhões mil" is two numbers. A group that a joiner adds after the scale words keeps the number: "alguns mil e duzentos" is 1200, and "muitos mil milhões e duzentos mil" is 1000200000.

The same entries feed `tag_vague_quantities` (read [api.md](api.md)). An entry whose word is a plural scale word or collective of the lexicon ("millions", "dezenas") gives a magnitude with the scale of that word. Every other entry gives an amount ("several", "muitos"). The flag `"ambiguous": true` gives the result a low confidence and `Reason.HOMOGRAPH`, and so does an ambiguous scale word in it ("several scores"). A vague word that stands before a scale word loses its own flag, because the scale word makes the quantity reading clear. The optional list `"not_after"` of an entry holds the words that make the entry no vague quantity when they stand right before it: en "many" lists "how". A plural scale word and the scale word after a `vague_of` word make one magnitude with the product of both scales: "milhares de milhões" is 10^9.

These optional keys hold facts that the word form shows:

| Key | Meaning |
|---|---|
| `gender` | `"masculine"` or `"feminine"` |
| `plural` | `true` for a plural form ("dúzias", "milhões") |
| `ambiguous` | `true` when the word has a common meaning that is not a number. A number that rests on the word gets the confidence 0.4. An ordinal scale word with this flag is weak only when no count stands before it. sl "tisoče" alone is also the plural noun. "dvatisoče" is the ordinal 2000. |
| `weak_at_end` | `true` when the word has another meaning at the end of a clause, or before a joiner: fr "neuf" ("un manteau neuf"). The word gets the confidence 0.4 there. When the word is the whole text, it gets the full score. |
| `joined_count` | with `weak_at_end`: `true` when a joiner before digits or a cardinal word does not end the clause. hu "hat és hét" lists two numbers. fr "neuf" leaves it out, because an adjective can also stand before "et deux chapeaux". An article, an ordinal or a word in `ambiguous_forms` after the joiner is no number here. |
| `weak_after`, `weak_before` | `weak_after` lists the words right before the word when it has another meaning. `weak_before` lists the words right after it. hu "hat" has "nem" in `weak_after` ("nem hat"). It has "rám", "rá" and "rájuk" in `weak_before` ("hat rám"). |
| `weak_forms` | the inflected forms that the three keys above apply to. Without it, they apply to every form. hu "hat" lists only "hat", so "hatkor" stays sure. |
| `number_after` | the words after which an `ambiguous` or weak word has only its number reading. hu "hat" lists request verbs ("kérek hat", "legyen hat"). Catalan "nou" ("new") lists "els" and "les": the adjective there is "nous" or "noves", so "a les nou" is nine o'clock. |
| `addend` | `true` when a cardinal may follow the collective after the joiner ("four score and seven") |
| `bound` | `true` for a form that stands only before the rest of the number ("cento" in "cento e um") |
| `case` | the grammatical cases of a unit or ten form, as the CLDR rule sets that write it name them. A ten with no `"nominative"` in its list takes only a unit that shares a case with it: ru "двадцати девяти" is 29, and "без двадцати девять" is 20 and 9. A ten with a nominative form takes any unit, so the animate accusative "двадцать одного" stays 21. |
| `cardinal` | on a `denominator`: the cardinal word that the form ends in when its last word takes a suffix. eu "hamarren" has "hamar". So "hogeita hamarren bat" is one part of 30. It gets the confidence 0.4 because "-(r)en bat" also means "about". |
| `weak_alone` | `true` for a denominator that is also one part, with no count, no article and no one after it, at the confidence 0.4. eu "laurden" is 1/4 and also starts the compound "final laurden". A number, a decimal marker or a joiner before the word cancels it. |

A scale noun with a `rank` gets its power of ten from the scale: 10^(3 × rank + 3) in the short scale, 10^(6 × rank) in the long scale. A mention with such a word states its `number_scale`.

Two entries from `pt-PT.json`:

```json
{"word": "mil", "role": "scale_numeral", "value": 3, "source": "Priberam, \"mil\": \"quantificador numeral cardinal\", \"Dez vezes cem.\"; Squarisi, Correio Braziliense: \"O numeral mil, por não ser substantivo, recebe tratamento diferente\". Priberam, \"mil\": \"ele tem mil e uma artimanhas\": the whole cardinal counts the noun after it."}
```

```json
{"word": "dúzia", "role": "collective", "value": "12", "source": "Priberam, \"dezena\": \"Grupo de dez.\"; \"dúzia\": \"Conjunto de doze.\"; \"centena\": \"Conjunto de 100 elementos.\"."}
```

A setting from `en.json`:

```json
{"range_cue": {"value": ["between"], "source": "Wiktionary, \"between\", sense 1: \"In the position or interval that separates (two things), or intermediate in quantity or degree\", as in \"somewhere between forty and fifty dollars\". The \"and\" joins the two limits, so it ends the first number where the words split into two numbers, the first smaller."}}
```

## The source rule

Every `source` field quotes, word for word, a page that you opened and read. Name the work and the entry or page, then give the quote in double quotes. A short note after the quote may say what follows from it.

A quote written from memory is not a source. A paraphrase is not a quote. When no outside source decides a rule, the field says so with the words "structural, no external source", and states the reason. A decision by the project maintainer is a "maintainer ruling", and the field quotes the ruling.

Before a lexicon merges, the reviewer checks every source field against the cited pages. The repository holds no tool for this check: a language port runs it from its own audit tooling. The reviewer saves a copy of each page. It looks for each quoted piece of four characters or more on the page, after it normalises case, white space and quote marks. A field passes when every quote is on its page. The review reports the count of fields in and the count held.

## Gold rows

The gold corpus is `tests/gold/<lang>.jsonl`, one JSON object per line. [tests/gold/README.md](../tests/gold/README.md) gives the full format.

```json
{"text": "comprou duas dúzias de ovos", "mentions": [{"start": 8, "end": 19, "value": "24", "kind": "cardinal"}], "source": "Priberam, \"dúzia\", sense 1: \"Conjunto de doze.\""}
```

This row is line 191 of `tests/gold/pt-PT.jsonl`. A gold row is a real, natural sentence of the language, with a source. Each value comes from hand arithmetic or a quoted source, never from a run of numtag or ovos-number-parser. Each rule of the language has gold rows that show it in real sentences. A bare phrase in a unit test does not count as the test of a rule.

A language needs at least 150 rows. Cover the cardinals 0 to 20, the tens, the hundreds, the thousands, the millions and the scale of the language. Also cover the ordinals, and the fractions and decimals that the language writes in words. Add digits with the marks of the language and two numbers in one sentence. Add a number word that is also an article or a noun.

Check the format of each file. The checker prints the rows in and the rows out, and the two counts must be equal.

```bash
python tests/gold/check_gold.py tests/gold/en.jsonl tests/gold/pt-BR.jsonl tests/gold/pt-PT.jsonl
```

```text
en.jsonl: 444 in, 444 out
pt-BR.jsonl: 470 in, 470 out
pt-PT.jsonl: 479 in, 479 out
```

Add the decimal marks of the language to `DECIMAL_MARKS` in `tests/gold/check_gold.py`, so that the checker can tell a decimal from a fraction.

## The gates

A language passes these gates before it merges.

| Gate | Pass condition |
|---|---|
| Lexicon load | `tests/test_lexicon.py` lists the file, and the file loads in both scales. Every entry and setting has a source. |
| Gold score | The language has a floor in `tests/gold_floor.json`, and `tests/test_gold.py` reaches it. The missed rows go to `tests/.gold-report/<lang>.txt`. |
| Other languages | The gold scores and grammar tests of every other language do not change. |
| Grammar tests | Each hard rule of the language has a test. Each test fails before the change and passes after it. |
| Mutation | For each engine mechanism that a change adds, one mutation of the engine makes the tests fail. Run it with `PYTHONDONTWRITEBYTECODE=1`, and run a control without the mutation. |
| Quote check | The reviewer finds every quote of every source field on a saved copy of the cited page. |
| Docs | `tests/test_docs.py` passes. |

## The writer block

A language that numtag also writes needs a `writer` block, which `numtag.spell` runs. A script writes the block, and a test checks that the file holds what the script writes. A hand edit of the block turns the test red.

1. Copy the script of a language that is close to yours: `scripts/writer_<lang>.py`. Its first lines say how to run it. It builds the rule sets, gives each rule set a `source`, and calls `splice` from `scripts/splice_writer.py`, which puts the block at the end of the lexicon file.
2. Run the script to write the block into `numtag/lexicon/<lang>.json`, and run it again with `--check`. The check changes nothing and exits 1 when the file differs from the script. A language that has a `writer` block takes format version 2 or later ([lexicon-format.md](lexicon-format.md#the-writer-block)).
3. Run `python scripts/allow_list.py <lang>` for a language that has rows in `tests/golden/onp-writers.jsonl.gz`. It writes the rows where an ovos-number-parser writer says a known defect, each with the output of numtag and the source of its category. A row with no category stops the script.
4. Run `tests/test_writer.py` and `tests/test_writer_scripts.py`. The first checks the interpreter, the round trip and the stored rows of each lexicon, which `tests/golden_writers.py` runs through `numtag.spell`. The second checks that each file holds what its script writes.

A rule of the block comes from CLDR (`common/rbnf/<lang>.xml`, Unicode License v3) or from a source that you quote in its `source` field. Mark a form that no source supports as SILVER.

### A writer from CLDR RBNF alone

A language that numtag writes and does not read gets a writer-only lexicon ([lexicon-format.md](lexicon-format.md#writer-only-lexicons)). `scripts/writer_rbnf.py` makes it from the CLDR RBNF file of the language. For a language that has a reader lexicon, the script puts the `writer` block at the end of that lexicon and changes no other part of it.

1. Put the CLDR RBNF file in `scripts/cldr/<lang>.xml`, with its licence header as the file has it. Only the scripts read these files.
2. Add the language to `TABLE` in `scripts/writer_rbnf.py`: the CLDR version of the file, the rule set of the cardinal and of the ordinal, and each choice that the XML does not give, with its source. A gender of the cardinal names its rule sets, and the cardinal with no gender is the gender whose first rule set is the cardinal rule set. A writer-only lexicon also needs the scale with its reason, and the decimal and group marks of `common/main/<lang>.xml` in `MARKS`.
3. Run `python scripts/writer_rbnf.py <lang>`. It writes `numtag/lexicon/<lang>.json`.
4. In a venv with ovos-number-parser, run `python scripts/onp_rbnf_rows.py <lang>` with the repository first on `PYTHONPATH`. It stores what ovos-number-parser says for 0 to 1000 and for 300 seeded numbers up to 10^12, as cardinals and as ordinals, in `tests/golden/onp-writers.jsonl.gz`.
5. Run `python scripts/allow_list.py <lang>`. Each row where numtag and ovos-number-parser differ needs a category with a source in `category_rbnf`. A row that differs only by a `replace` or `round` text or by the `rulesets` of `TABLE`, or only in the endings of the `onp_words` pattern of `TABLE`, takes the source of that text.
6. For a language with a reader, read each spelling back with `tag_numbers`, as `TestReadBack` in `tests/test_writer_rbnf.py` does. Add a reader word that the writer uses and the reader lacks, with its source. A larger reader change gets an issue and a strict `xfail` test that names it.

## Generated files

A change to a gold row, a lexicon or a writer rule can leave a generated file out of date. One command rebuilds all of them:

```bash
python scripts/regen.py
```

It runs the steps in this order, and prints the number of changed files and the time for each step: the writer blocks of the lexicons, the allow lists, `tests/golden/readings.jsonl.gz`, `benchmarks/results.json` with `docs/languages/index.md`, the figures of `docs/img/` with the sentences of `docs/index.md`, `docs/round-trip.md`, `docs/benchmarks.md` and `docs/languages/index.md` that hold their numbers, and the stored revisions in `tests/golden/revisions/`. Without matplotlib, the figures step writes the JSON data and not the PNG files. The floors `tests/gold_floor.json` and `tests/hf_benchmark_floor.json` are never generated.

`python scripts/regen.py --check` changes no file. It exits 1 and names each file that is out of date. A step that counts rows stops when a language has fewer writer rows or gold rows than `benchmarks/writers_summary.json` or `benchmarks/results.json` has, and it names the language and both numbers. If you removed the rows on purpose, name the languages: `python scripts/regen.py --allow-fewer <lang>`. `--only <step>` runs one step. The step names are `writer-blocks`, `allow-lists`, `writers-summary`, `golden-readings`, `language-table`, `roundtrip`, `figures`, `revisions` and `known-defects`. The full check takes about eight minutes, and the allow lists take most of it.

### After a merge with another new language

Two branches that each add a language change the same lists and the same packed file. `scripts/regen.py` does not repair the places in this list. When git reports a conflict in a generated file, take the file of `dev`, and `scripts/regen.py` writes the entries of your language again. After the merge of `dev` into your branch, do these steps, and then run `scripts/regen.py`:

1. `tests/golden/onp-writers.jsonl.gz`: take the file of `dev`. In a venv with ovos-number-parser, run `python scripts/onp_rbnf_rows.py <lang>`, or the row script of your language.
2. `tests/test_capabilities.py`: keep both languages in `WRITER_ONLY`, if they have no reader.
3. `scripts/writer_rbnf.py`: keep both languages in `MARKS` and in `TABLE`.
4. For a language that has a reader, keep the entries of both branches in these places too: `tests/gold_floor.json`, `benchmarks/roundtrip_ceiling.json`, `MILLION` in `tests/test_lexicon.py`, the tables of `tests/test_group_marks.py` and of `tests/gold/check_gold.py`, the row of the language page in `docs/index.md`, and the footer links of the pages before and after that page.
5. For a lexicon with a reader and no writer, `docs/index.md` needs the sentence "1 lexicons have no writer: <lang>." in its list of limits. The figures step stops when the page does not have it. Add the sentence by hand, and the step keeps the number and the names correct. Delete it by hand when each lexicon has a writer.
6. The format version: if `dev` has another `FORMAT_VERSION` in `numtag/lexicon/__init__.py`, the lexicon file of your language still has the old number, and git reports no conflict. `python scripts/writer_rbnf.py <lang>` writes the version into a writer-only lexicon. In a lexicon with a reader, change `format_version` by hand.

## Engine features

Some languages need an engine feature that Portuguese and English do not use. Examples are inverted tens ("einundzwanzig"), vigesimal counting ("quatre-vingts"), compound words ("kaksikymmentä"), case forms, a script other than Latin, or native digits. Add the feature to the engine as a general mechanism. A lexicon setting switches it on, and the default is off. The outputs of the languages that do not set it must not change.

A new setting or word list has a line in three places:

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

A setting or a word list with no `default` is required in every lexicon.

`tests/test_lexicon_format.py` compares the keys and the defaults of the three places, and it names a key that one of them does not have.

---
[← Luxembourgish](languages/lb.md) · [Home](index.md) · [The lexicon format →](lexicon-format.md)
