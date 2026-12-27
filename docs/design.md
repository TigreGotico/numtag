# Design

<!-- agent-hint
covers: How numtag works inside: the lexicon, the tokenizer, the grammar, the choice of a reading, the writer and the string arithmetic.
source: numtag/tokenize.py, numtag/grammar.py, numtag/tagger.py, numtag/roman.py, numtag/convert.py, numtag/writer.py, numtag/digits.py, numtag/lexicon/__init__.py
generated: no
verify: DOCS_FILES=docs/design.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k "TestDocExamples or TestContributorPages"
see: adding-a-language.md, lexicon-format.md, benchmarks.md
-->

This page is for a person who changes the code of numtag. It follows a text through the reader and a value through the writer, and it names the function that takes each decision. The docstring of the function gives the exact conditions.

numtag has one reader and one writer. Both get every fact about a language from the same JSON lexicon.

```mermaid
flowchart TD
    J[("Lexicon file of the language")] --> L["load"]
    subgraph Reader
        T(["Text"]) --> K["tokenize: words and digit strings"]
        K --> R["_runs: stretches with no punctuation"]
        R --> G["Grammar.numbers: every reading at a position"]
        G --> C["_tag_run: the longest reading, and what the words around it say"]
        C --> S["_slash_fractions and roman_numerals"]
        S --> M(["Mentions"])
        M --> V["Views: digits in the text, digit runs, measures, vague quantities"]
    end
    subgraph Writer
        N(["Value"]) --> P["spell: form, gender, case, variants"]
        P --> W["Writer.render: the rule sets"]
        W --> O(["Spellings, best first"])
    end
    L --> K
    L --> G
    L --> C
    L --> P
    M -. "NumberMention.spoken" .-> P
```

## Principles

| Principle | What it means in the code |
|---|---|
| One reader | Every number in words or digits goes through the same grammar. Every other view, such as the text with digits, starts from the mentions. |
| Language facts are data | Each language is one JSON lexicon. Each word and each setting carries the source of its rule. No module, function or branch names a language. |
| A number is a mention | Each mention holds the exact words, their character span, an exact value and a kind. |
| A value is a digit string | numtag builds the value of each mention by arithmetic on strings of digits. It never passes through `float`, `Decimal` or `Fraction`; `digits.divide_whole` uses exact `int` arithmetic. |
| The grammar decides where a number ends | A number ends where no rule takes the next word. "twenty one twenty" is 21 and 20, because "twenty" cannot follow a unit. |
| Deterministic | The same text, language and scale always give the same mentions, with the same scores. |

## The lexicon

`tagger.lexicon_name` finds the lexicon file for a language tag, and `lexicon.load` reads it. The loader applies `extends`, checks every key, and builds an index from each word to its readings. One word can have more than one reading: "quarto" is a denominator and an ordinal. `lexicon.load` keeps one lexicon for each language and scale in memory after the first call.

[lexicon-format.md](lexicon-format.md) defines every key.

## The reader

`tagger.tag_numbers` runs these steps.

### Tokens

`tokenize.tokenize` splits the text into words and digit strings. Each token keeps its character offsets and its gap, which is the text between it and the token before it. Punctuation is never a token of its own. It shows only in the gaps, and a short scale word keeps its period ("Mio." in "3 Mio.").

A digit string keeps its group and decimal marks ("1.000.000,5") and its ordinal suffix ("21st"). A minus sign belongs to it only at the start of a word, so "-5" is negative and "5-7" is two numbers. The sign negates the whole number that the digits start: "-2 milhões e meio" is -2500000. A signed digit string never stands inside a number: "2 milhões e -500 mil" is 2000000 and -500000.

These pieces of a text give no token:

| Case | Example | Reason |
|---|---|---|
| Digits glued to the end of a word, with the exceptions below | "mp3" | part of a name |
| A digit string in digits that the lexicon does not read | "٣" in a Portuguese text | The setting `native_digits` lists the digits of the language. The option `native_digits` of `tag_numbers` also reads the Arabic-Indic digits in every language. |
| A number in E notation | "2.5e-3" | It is no 2.5 and no 3. |
| A word of the list `abbreviation` with a period and no sentence end after it | "dez." in "3 dez. 2025" | an abbreviation |
| The words of a hyphenated compound with a word that is not a number word | "segunda-feira" | one noun |

```python
>>> from numtag import tag_numbers
>>> def read(text, lang="pt-PT"):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read("Ouviu o mp3 três vezes na segunda-feira, de 5-7 de março.")
[('três', '3'), ('5', '5'), ('7', '7')]
>>> read("-2 milhões e meio"), read("2 milhões e -500 mil")
([('-2 milhões e meio', '-2500000')], [('2 milhões', '2000000'), ('-500 mil', '-500000')])
```

`tokenize._links_digits` decides when digits glued to a word are a number:

| Digits after | Example |
|---|---|
| A joiner or an article that is written with the next word | ar "و500" is 500, mt "fl-1964" is 1964 |
| A letter, in a text with no spaces | ja "第3章" is 3 |
| A scale word, in a language that writes them together | ko "1만5천" is 15000 |

```python
>>> [read(text, lang) for text, lang in (("و500", "ar"), ("fl-1964", "mt"), ("第3章", "ja"), ("1만5천", "ko"))]
[[('500', '500')], [('1964', '1964')], [('第3', '3')], [('1만5천', '15000')]]
```

A lexicon can tell the tokenizer to split a word further:

| Splits | Example | From the lexicon |
|---|---|---|
| A compound into number words | de "einundzwanzig" | the number words and the joiners |
| A text with no spaces into number words | ja "三百円" | `word_spaces` |
| A joiner or an article off the front of a word | ar "وعشرون" | the prefix lists |

```python
>>> from numtag.tagger import lexicon_of
>>> from numtag.tokenize import tokenize
>>> def tokens(text, lang):
...     return [t.text for t in tokenize(text, lexicon_of(lang))]
>>> tokens("einundzwanzig Euro", "de")
['ein', 'und', 'zwanzig', 'Euro']
>>> tokens("三百円", "ja")
['三', '百', '円']
>>> tokens("خمسة وعشرون", "ar")
['خمسة', 'و', 'عشرون']
```

A part of a word is `glued` to the part before it. A number never starts or ends inside a word.

### Runs

A run is a stretch of tokens with only spaces or hyphens between them. A number never crosses punctuation, so `tagger._runs` cuts the tokens into runs and each run is read on its own. Two marks can stand inside a run. One is a comma between two classes of one number, where the setting `comma_between_classes` allows it. The other is the period between a clock word and its digits. The clock word decides where the digits alone read as a decimal: da "Pris 0.30" is 0.3, and "kl. 0.30" is a time and no number.

```python
>>> read("Vieram três, quatro e cinco.")
[('três', '3'), ('quatro', '4'), ('cinco', '5')]
>>> read("Custou dois milhões, duzentos e trinta e seis mil euros.")
[('dois milhões, duzentos e trinta e seis mil', '2236000')]
```

```python
>>> read("Pris 0.30", "da"), read("kl. 0.30", "da")
([('0.30', '0.3')], [])
```

### The grammar

`grammar.Grammar` is one engine for every language. At a token position, `grammar.Grammar.numbers` returns every way to read a number that starts there. Each reading is a parse that records its end, its value, its kind and its parts.

```text
number      := cardinal tail? | half-number | fraction | ordinal | digits-ordinal
cardinal    := group (joiner? group)*            group scales strictly descending
group       := count? multiplier | small | small-decimal | digits
multiplier  := scale-word
count       := small | small-decimal | digits | cardinal of thousands   ("mil e quinhentos" milhões)
small       := hundreds (joiner tens-units)? | tens-units      below 1000
fraction    := count part-word                   "dois terços"
             | cardinal particle count           "三分之二", the denominator first
tail        := collective-tail | of-tail | half-tail | fraction-tail | decimal-tail
             | half-collective-tail                              "cem e meia dúzia"
```

The settings of the lexicon decide where a joiner is required, optional or never. They also decide whether a unit stands before its ten, whether a scale noun agrees with its count, and which words of an ordinal are ordinal. The names of the methods follow the sketch: `grammar.Grammar.groups`, `grammar.Grammar.cardinals`, `grammar.Grammar.fraction_tail`.

Two rules end the first number before its longest reading:

| Rule | Example |
|---|---|
| After a range cue, the first number ends at a joiner that splits the words into two numbers. The first is smaller. | "entre cem mil e um milhão" is 100000 and 1000000 |
| The same words can split into two numbers at more than one joiner. The split with the fewest significant digits wins. A tie goes to the longest first number. | "mil milhões e mil e quinhentos milhões" is 10^9 and 1500000000 |

### The choice of a reading

`tagger._tag_run` walks a run from left to right. At each position it asks these questions in this order. A "no number" answer moves it on, and a mention moves it to the word after the number.

| Function | The question |
|---|---|
| `lexicon.Lexicon.name_at` | Does a name that holds a number word start here? fa "سه شنبه" is Tuesday. |
| `tagger._full_years` | Is this the word "full" before an age? ko "만 서른 살" is 30 full years. |
| `tagger._is_minus` | Is this a minus word that starts a number? A word of `minus_alone`, such as sw "kasoro", does so only when the number is the whole text. |
| `tagger._longest_number` | Which reading is the longest one that ends at the end of a word? |
| `tagger._part_of_a_fraction` | Is the word a number only inside a larger fraction? |
| `tagger._part_of_vague` | Is the number part of a vague quantity? tr "birkaç on bin" is "some tens of thousands". |
| `tagger._starts_after_a_word` | Is the first word no number, so that the number starts after it? |
| `tagger._percent_word` | Is this the "cento" of "por cento"? |
| `tagger._not_a_single` | Is this the word for one after a negative particle? ru "ни одного" is "not a single one". |
| `tagger._verdict` | What do the [cues](lexicon-format.md#context-cues) of the lexicon say about the words before and after? |
| `tagger._reason` | Is the number sure? If not, is it an article or a [homograph](confidence-and-homographs.md)? |

Beside `tagger._not_a_single` stands one more question, with no function of its own. Is the word right after a sure cardinal the noun that the cardinal counts? The list `noun_after_count` holds such words: hu "öt hét" is five weeks, so it is only 5, and "hét" alone is 7.

`tagger._mention` then makes the mention. The kind comes from the parse and the value, and the form from the tokens. The gender comes from the last word that shows one. The confidence comes from the reason, and the number scale from the scale words.

```python
>>> read("Subiu 20 por cento em dois anos.")
[('20', '20'), ('dois', '2')]
>>> read("Quarta-feira chegaram pelo menos dois barcos.")
[('dois', '2')]
```

[reading-rules.md](reading-rules.md) and the language pages give the rules with their sources.

### Slash fractions and Roman numerals

Two steps need the mentions of the whole text, so they run after all runs:

- `tagger._slash_fractions` joins two digit strings with a slash into one fraction, with a whole number before it: "5 1/2" is 5.5. A chain of slashes stays separate numbers. A fraction character ("½") is a token of its own, and the same step reads it.
- `roman.roman_numerals` reads the words that no mention covers. A cue beside the numeral, such as a series noun or the name of a king, makes it a sure ordinal.

```python
>>> read("Correu 5 1/2 km no século XXI, a 12/05/2024.")
[('5 1/2', '5.5'), ('XXI', '21'), ('12', '12'), ('05', '5'), ('2024', '2024')]
```

### The other views

Each view starts from the mentions of `tag_numbers`.

| Function | What it adds |
|---|---|
| `convert.numbers_to_digits` | Puts the number of each mention in the text |
| `tagger.tag_digit_runs` | Joins digits that a person says one after the other |
| `tagger.tag_mixed_measures` | Joins a whole number, a unit and a fraction: "due metri e mezzo" |
| `vague.tag_vague_quantities` | Finds the vague words in the text that no mention covers |

`pynumber.to_number` makes the Python number of `NumberMention.number`. It is the one place where a value leaves the digit strings. Only `convert.numbers_to_digits` reads its result.

## The writer

`writer.spell` turns a value into words with the `writer` block of the lexicon. It has no word and no rule of a language in the code.

1. The form, the gender, the case and the scale select a list of variants. Each variant names a rule set. The first variant is the default spelling.
2. `writer.Writer.render` reads a whole number in a rule set. It takes the rule with the largest base value that is not above the number. It divides the number by the divisor of that rule. The quotient and the remainder fill the slots of the rule text, each through a rule set again.
3. Decimals, fractions, negative numbers and exponents have their own keys in the block. `spell` puts their parts together from whole numbers that `writer.Writer.render` reads.
4. The result holds each different spelling one time, best first, with the reason for its rank.

The rule texts use the syntax of the CLDR number-spelling rules. [lexicon-format.md](lexicon-format.md#the-writer-block) gives the syntax and every key. A script in `scripts/` writes the block of each language ([adding-a-language.md](adding-a-language.md#the-writer-block)).

The reader reads the entries of the lexicon and the writer reads its `writer` block, so a word can be in one and not in the other. [round-trip.md](round-trip.md) shows how many spellings of the writer the reader reads back.

## Values

`numtag/digits.py` does the arithmetic. A magnitude is a string of ASCII digits. A `digits.Rational` is a sign, a numerator and a denominator, each a magnitude. The module adds, subtracts, multiplies, divides with a remainder and finds the greatest common divisor. A scale word appends zeros: "três centenas de milhões" appends six zeros to 300 and never multiplies two large numbers.

`digits.Rational.canonical` writes the value string. It reduces a fraction to lowest terms, and it writes a fraction whose denominator divides a power of ten as a decimal ([values.md](values.md)).

The tests of `digits.py` compare each operation with Python's own `int` and `Fraction` on random inputs, up to 1000 digits long.

## Time

The time to tag a text grows in a straight line with its length. The grammar keeps the readings of each position in memory. The search for a split after a joiner stops at the end of the longest reading. `tests/test_growth.py` reads each test text at n and at 8n copies. It fails when the time grows 12 times or more.

`benchmarks/bench.py` measures the time and the memory.

## Determinism

numtag holds no model and no random state. The output depends only on the text, the language, the scale and the options of the call. The confidence is a fixed score for each `Reason`, not a probability.

Two mentions are equal when their span, text, value, kind, form, gender and number scale are equal. The confidence, the reasons, the parts and the language do not count, so a test can compare readings without them.

---
[← The lexicon format](lexicon-format.md) · [Home](index.md)
