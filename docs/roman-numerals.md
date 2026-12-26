# Roman numerals

<!-- agent-hint
covers: When a Roman numeral reads as a number, when it is an ordinal, and which letters are no numeral.
source: numtag/roman.py, tests/test_roman.py, the roman_ word lists and settings of numtag/lexicon/*.json
generated: no
verify: DOCS_FILES=docs/roman-numerals.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: api.md, confidence-and-homographs.md
-->

This page tells which Roman numerals numtag reads, and when a numeral is an ordinal, a cardinal or no number.

A Roman numeral is a mention with `Form.ROMAN`. Its value is a digit string, as for any other mention. The numeral is one count part. numtag reads a numeral only where no number word or digit string stands. So pt "MIL" and fr "DIX" keep their word reading.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("Luís XIV morreu em 1715.", "pt-PT")]
[('XIV', '14', 'ordinal'), ('1715', '1715', 'cardinal')]
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("see page XXI", "en")]
[('XXI', '21', 'cardinal', 0.4)]
>>> tag_numbers("Can I play the CD?", "en")
[]
```

The numeral must be well formed: 1 to 3999 in the standard subtractive form, all in upper case or all in lower case. "IIII", "IC" and "Xiv" are no numeral. The Unicode Roman numeral characters U+2160 to U+2188, except U+2183 and U+2184, are always numerals, and their value comes from the Unicode Standard.

## The cues

A cue makes the numeral a sure ordinal:

| Cue | Example |
|---|---|
| A series noun before the numeral (`roman_series_noun`) | "século XIX", "World War II", "capítulo xii" |
| A series noun after a numeral that is no word | "the XXI century" |
| A title-case word before an upper-case numeral below 100 that is no word | "Luís XIV", "Edition XIV" |
| A regnal title (`roman_title`), then a name | "King Henry I", "D. João I", "Papst Benedikt XVI" |
| A cued numeral before it in a list, after a comma or a joiner, for a numeral that is no single letter: a word of the `roman_word` list counts here | "séculos XI, XII e XIII", fr "les chapitres XCIX et CC" |
| An ordinal suffix in lower case glued to an upper-case numeral of two letters or more, where the language sets `roman_ordinal_suffix`. A single letter with a suffix also needs one of the other cues | fr "au XXe siècle", "François Ier", "la Ve République" |

German and Luxembourgish write every noun in title case, so there a title-case word is no cue (setting `roman_title_case_cue`): de "Größe XIV" is a cardinal with `Reason.HOMOGRAPH`. A capitalised word at the start of a sentence is a cue in the other languages too.

A cue word needs a list in the lexicon of the language:

- Series nouns: English, French, German, Luxembourgish, Portuguese and Spanish.
- Regnal titles: English, French, German, Italian, Luxembourgish, Portuguese and Spanish.
- Ordinal suffixes: French.

A language that is in none of these lists has two cues: a title-case word, and a cued numeral before it in a list. So ru "XIX век" is a cardinal with `Reason.HOMOGRAPH`. So is it "secolo XIX", because the Italian lexicon has no series nouns.

A title-case word is no cue for a numeral of 100 or more. Regnal numbers and the places of a named series stay below 100, so a larger numeral after a name is a year, a code or an abbreviation, and it reads as a cardinal with `Reason.HOMOGRAPH`. A regnal title or a series noun is still a cue for it.

```python
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("In MMXXIV we moved.", "en")]
[('MMXXIV', '2024', 'cardinal', 0.4)]
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("Le PDG de Total MDCC", "fr")]
[('MDCC', '1700', 'cardinal', 0.4)]
>>> [(m.text, m.value, m.kind.value, m.confidence) for m in tag_numbers("Super Bowl LVIII", "en")]
[('LVIII', '58', 'ordinal', 1.0)]
```

## With no cue

A numeral next to a digit is part of a code, and is not read: "Mazda CX5" gives no mention, and "3XL" gives only the 3.

With no cue, an upper-case numeral is a cardinal with `Reason.HOMOGRAPH` ("XIV" alone, "page XXI"). A lower-case numeral with no cue reads only as a list item at the start of a line (pt "ii)", "(iv)"). It gives no mention elsewhere, because most lower-case numerals are words ("mi", "vi").

## Single letters and words

A single letter is a numeral only as I, V or X. L, C, D and M alone are labels ("Part D", "Vitamin C"), and give no mention.

A single letter or a numeral in the language's `roman_word` list ("CD", "MIX", "IV") is far more often a pronoun, an initial or a label. It reads only in upper case, and only after one of two cues:

- a series noun before it ("World War I", "Part I"), or, for a listed word of two letters or more, a cued numeral before it in a list ("les chapitres XCIX et CC")
- a regnal title, then a name of one or two words on the same line: "King Henry I", "Queen Elizabeth I", "Pope John Paul I", "D. João I", "Papa Pio X". Only a one-letter title ends in a period ("D."), so "I met the King. Then I left." gives no mention.

A hyphenated name is one title-case word, as "Jean-Paul" in "Jean-Paul II" and "le pape Jean-Paul I".

A name alone, two names and a list are no cue. So these give no mention for the pronoun: "Can I get a math fact", "Play CD", "Give IV fluids" and "Henry I died". "tell John I am late", "I told Mary Jane I would come" and "After World War I, I moved" give none either. A capital letter before a name is an initial, not a numeral: "General D K Arya".

A word in the `roman_lower_word` list is a word only in lower case. So pt, es and it "vi" give no mention, and "Felipe VI" or "Paolo VI" read like any other numeral. All-caps text such as "EU VI UMA CENA" gives a cardinal with `Reason.HOMOGRAPH`, because an all-caps word is no title-case cue.

In English "I" is a pronoun, so a series noun before a single letter or a listed word counts only in title case (setting `roman_pronoun_letters`): "Part I" reads, "the part I like" and "which chapter I should read" do not. Other languages keep the lower-case noun: "século I", "siglo V".

## How to say a numeral

numtag gives the value and the kind. How a numeral is said, "Luís XIV" as "catorze" or "D. João VI" as "sexto", is a rule of the speaking language and belongs to text2spoken.

---
[← The parts of a number](parts.md) · [Home](index.md) · [Values →](values.md)
