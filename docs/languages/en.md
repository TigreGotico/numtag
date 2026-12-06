# English

<!-- agent-hint
covers: What numtag reads in English.
source: numtag/lexicon/en.json, tests/gold/en.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/en.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"has (\\d+) rows, and numtag reads (\\d+)",Path(sys.argv[1]).read_text())\ngot=[(str(s.rows),str(s.correct)) for s in (score_file(Path("tests/gold/"+l+".jsonl")) for l in sys.argv[2:])]\nprint(rows,got)\nsys.exit(0 if rows==got and rows else 1)' docs/languages/en.md en
see: ../rulings.md, ../number-scale.md
-->

numtag reads every `en` tag with `numtag/lexicon/en.json`, apart from `en-US`. `numtag/lexicon/en-US.json` extends it and has the same reader. English reads in the short scale: "billion" is 10^9.

The writer writes British English for `en` and every other `en` tag ("two hundred and sixty-four"), and American English for `en-US` ("two hundred sixty-four"). The second reading of each is the other one. The groups have no comma: a comma is print punctuation, not a word.

```python
>>> from numtag import spell
>>> [spell("2264", lang)[0].text for lang in ("en", "en-GB", "en-US")]
['two thousand two hundred and sixty-four', 'two thousand two hundred and sixty-four', 'two thousand two hundred sixty-four']
```

```python
>>> from numtag import tag_numbers
>>> def read(text, lang="en"):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
>>> read("The company is worth two billion dollars.")
[('two billion', '2000000000')]
>>> read("The company is worth two billion pounds.", "en-GB")
[('two billion', '2000000000')]
```

> Wikipedia, "Long and short scales": "Use of the short scale is found in most English-speaking and Arabic-speaking countries"; Wikipedia, "English numerals": the short scale is "always used in American English and almost always in British English".

Pass `scale="long"` to read an older British text in the long scale. Read [../number-scale.md](../number-scale.md).

## What the lexicon reads

| Role | Entries | Examples |
|---|---|---|
| unit | 10 | "zero" to "nine" |
| decimal zero | 3 | "oh", "o", "nought" after "point" |
| ten | 18 | "ten" to "nineteen", "twenty" to "ninety" |
| hundred multiplier | 2 | "hundred", "hundreds" |
| scale noun | 208 | "thousand", "million", "billion", "vigintillion", "unvigintillion" to "novenonagintillion", "centillion", "uncentillion", and "googol" |
| collective | 4 | "dozen", "score" and their plurals |
| half | 1 | "half" |
| denominator | 50 | "half", "third", "quarter", "tenth", "hundredth" and their plurals |
| ordinal | 27 | "first" to "twentieth", the round tens to "ninetieth" |
| ordinal scale | 5 | "hundredth", "thousandth", "millionth", "billionth", "trillionth" |
| ordinal suffix | 4 | "st", "nd", "rd", "th" |

The words are case-insensitive. Tens and units join with a hyphen or a space. Digits use "," to group and "." for decimals: "1,234,567.5".

```python
>>> read("Seventy-five or seventy five people paid 1,234,567.5 dollars.")
[('Seventy-five', '75'), ('seventy five', '75'), ('1,234,567.5', '1234567.5')]
>>> read("She was 21st, then the twenty-first, then the one hundred and first.")
[('21st', '21'), ('twenty-first', '21'), ('one hundred and first', '101')]
>>> read("Add a half cup, two fifths and three quarters.")
[('a half', '0.5'), ('two fifths', '0.4'), ('three quarters', '0.75')]
```

"twelve hundred" multiplies the hundred. "a" counts one before a word that takes a count.

```python
>>> read("It cost twelve hundred dollars, a hundred more than a dozen others.")
[('twelve hundred', '1200'), ('a hundred', '100'), ('a dozen', '12')]
```

Digits around a spoken "point" make one decimal: "2 point 5" is 2.5. The digits after "point" stand alone, so a word after them starts another number. After the first group, digits take no "point", as they take no group: "2 million and 3 point 5" is two numbers.

```python
>>> read("Turn it up 2 point 5, then 2 point 5 five, then 2 million and 3 point 5.")
[('2 point 5', '2.5'), ('2 point 5', '2.5'), ('five', '5'), ('2 million', '2000000'), ('3 point 5', '3.5')]
```

## The settings

| Setting | Value | Source |
|---|---|---|
| `joiner_tens_units` | never | Wikipedia, "English numerals" |
| `joiner_after_hundred` | optional | CLDR 49 RBNF en and Wikipedia, "English numerals" |
| `joiner_between_groups` | optional | the same |
| `joiner_before_last_group` | optional | the same |
| `joiner_before_round_hundred` | false | CLDR 49 RBNF en %spellout-cardinal-verbose |
| `comma_between_classes` | true | Wikipedia, "English numerals" and CLDR 49 RBNF en |
| `plural_scale_needs_count` | true | Wiktionary, "million" |
| `scale_noun_agrees` | false | Wiktionary, "million", usage notes |
| `ordinal_style` | last_word | CLDR 49 RBNF en %spellout-ordinal |
| `ten_joins_unit_ordinal` | false | Wikipedia, "English numerals" |
| `part_after_joiner_needs_article` | true | Wikipedia, "English numerals" |
| `fraction_of_scale` | true | Cambridge Dictionary and Merriam-Webster, "quarter" |

The sections below quote each source and show each rule at work.

> CLDR 49 RBNF en %spellout-ordinal: "20: twent[y->>|ieth];", "100: <%spellout-numbering< hundred[ >>|th];".

In these rules the words before the last are cardinal. Only the last word of an ordinal is ordinal: "twenty-first", "one hundred and first".

A unit ordinal joins a ten from twenty up, with a hyphen or a space and no "and", as a unit does in a cardinal. So "ten fifth" is 10 and 5th, and "forty and first" is 40 and 1st.

```python
>>> read("The school sent ten fifth graders to the science fair.")
[('ten', '10'), ('fifth', '5')]
>>> read("He turned forty and first visited Japan that spring.")
[('forty', '40'), ('first', '1')]
```

> Wikipedia, "English numerals": "if a number is in the range 21 to 99, and the second digit is not zero, the number is typically written as two words separated by a hyphen".

> Wiktionary, "million", numeral sense 2: "(colloquial, hyperbolic) An unspecified very large number".

So a plural scale word with no count, as in "millions of people", names no number. With a count, as in "two million people", it does.

## Word lists

| List | Words | Use |
|---|---|---|
| `joiner` | "and" | joins the parts of a number |
| `decimal_marker` | "point" | starts the fraction part |
| `minus` | "minus", "negative" | makes the number negative |
| `article_one` | "a", "an" | counts one before a word that takes a count |
| `fraction_of` | "of" | "one third of a dozen" |
| `lone_decimal_mark` | "." | ".5" |
| `range_cue` | "between" | "between forty and fifty dollars" (source: Wiktionary, "between") |

The lists `minus_idioms`, `of`, `denominator_particle`, `class_noun`, `half_unit` and `abbreviation` are empty in English. Each empty list carries its source too.

```python
>>> read("It was minus forty, negative two, or between forty and fifty dollars.")
[('minus forty', '-40'), ('negative two', '-2'), ('forty', '40'), ('fifty', '50')]
>>> read("I ate one third of a dozen eggs.")
[('one third of a dozen', '4')]
```

## Year pairs

numtag reads "nineteen ninety nine" as two numbers, 19 and 99. A year grammar joins two adjacent cardinals into a year. That is a date rule, and it belongs to the caller.

```python
>>> read("She was born in nineteen ninety nine.")
[('nineteen', '19'), ('ninety nine', '99')]
```

## Known misreadings

The English gold corpus has 444 rows, and numtag reads 442 of them right. One miss is "second" as a time unit. The other is the second "X" of a papal name.

```python
>>> [(m.text, m.value, m.confidence) for m in tag_numbers("The error was one hundredth of a second.", "en")]
[('one hundredth', '0.01', 1.0), ('second', '2', 0.4)]
```

The gold row has one mention, 0.01. numtag also gives "second" as the ordinal 2, at the low score 0.4. Read [../confidence-and-homographs.md](../confidence-and-homographs.md).

The Roman numeral after a name needs a cue. numtag reads the "X" after "Pius" and leaves the "X" after "Pio" in the same sentence:

```python
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("Pope Pius X (Italian: Pio X; born Giuseppe Melchiorre Sarto)", "en")]
[('X', '10', 'ordinal')]
```

The gold row expects both, as 10 and 10.

```python
>>> from numtag import tag_vague_quantities
```

## The joiner "and"

In English, "and" is optional between groups and after "hundred". Both forms read the same number.

```python
>>> read("The war ended in two thousand and one.", "en")
[('two thousand and one', '2001')]
>>> read("The war ended in two thousand one.", "en")
[('two thousand one', '2001')]
>>> read("The book has one hundred and one pages.", "en")
[('one hundred and one', '101')]
```

> CLDR 49 RBNF en: %spellout-cardinal writes no "and" ("100: << hundred[ >>];", "1000: << thousand[ >>];") and %spellout-cardinal-verbose writes one before a last group below 100.

> Wikipedia, "English numerals": in American English "many students are taught [...] not to use the word and anywhere in the whole part of a number, so it is not used before the tens and ones"; "Despite this rule, some Americans use the and in reading numbers containing tens and ones as an alternative".

## A comma between classes

In English, a comma after a scale word also links the next class, when that class is a hundred or more. Before a smaller group the comma ends the number, because English writes "and" there, not a comma.

```python
>>> read("The city has one million, two hundred thousand people.", "en")
[('one million, two hundred thousand', '1200000')]
>>> read("They printed two thousand, five of which were signed.", "en")
[('two thousand', '2000'), ('five', '5')]
```

> Wikipedia, "English numerals", the table of spoken forms: "One thousand, two hundred (and) twenty-five" for 1225, "One thousand, nine hundred" for 1900, and "One thousand (and) fifty" for 1050, with no comma before a group below a hundred.

## "one hundredth": a fraction or an ordinal

In English "one hundredth" is a fraction or an ordinal. After "the" it is the ordinal. With no article it is the fraction.

```python
>>> read("We celebrated the one hundredth anniversary.", "en")
[('one hundredth', '100')]
>>> read("Each coin is worth one hundredth of a dollar.", "en")
[('one hundredth', '0.01')]
```

> Wikipedia, "English numerals": "In spoken English, ordinal numerals and partitive numerals are identical with a few exceptions. Thus 'fifth' can mean the element between fourth and sixth, or the fraction created by dividing the unit into five pieces".

## Two or a few: "a couple"

In English, "a couple" and "a couple of" give two at the score of a homograph, 0.4, with `Reason.HOMOGRAPH`. The dictionaries give the phrase two senses: two, and a small number. numtag cannot tell the senses apart from the text. So it gives two and marks the mention as weak. Only the article makes "couple" a number. With a count before it, "couple" is the noun "two persons paired", and the count counts couples: "one couple" is 1, and "three couple dances" is 3. "The couple" names two persons and has no count, so it gives no number.

```python
>>> read("Roll a couple of dice.", "en")
[('a couple', '2')]
>>> [(m.value, m.confidence) for m in tag_numbers("Take a picture in a couple of seconds.", "en")]
[('2', 0.4)]
>>> read("The couple walked in.", "en")
[]
>>> read("One couple said they had waited for hours.", "en")
[('One', '1')]
```

> Merriam-Webster, "couple", adjective: "two also : few"; noun sense 4: "an indefinite small number : few"; noun sense 1a: "two persons married, engaged, or otherwise romantically paired". Cambridge Dictionary, "couple", noun (SOME): "two or a few things that are similar or the same, or two or a few people who are in some way connected".

Before a scale word or a collective, "a couple" and "a couple of" stand where the count would, as "a few" does. The words give no number, and `tag_vague_quantities` gives a magnitude: "a couple hundred" is a magnitude of a hundred. numtag has no weak count before a scale word. So it does not give 200 at the score of a homograph.

```python
>>> from numtag import tag_vague_quantities
>>> read("It cost a couple hundred dollars.", "en")
[]
>>> [(q.text, q.kind.value, q.scale) for q in tag_vague_quantities("It cost a couple hundred dollars.", "en")]
[('a couple hundred', 'magnitude', '100')]
```

> Merriam-Webster, usage guide: "It is most frequently used with periods of time a couple weeks and numbers. a couple hundred a couple dozen".

A skill that needs one count can take the weak mention of "a couple" as 2. "een paar", "ein paar" and "a few" give no number: the skill uses its own default or asks the user for a number.

---
[← Bengali](bn.md) · [Home](../index.md) · [Uralic and Turkic languages →](uralic-turkic.md)
