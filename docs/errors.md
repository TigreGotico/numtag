# Errors and capabilities

<!-- agent-hint
covers: Each error that spell and tag_numbers raise, when it comes, what the caller does, and capabilities(lang) as the way to ask first.
source: numtag/writer.py:capabilities, numtag/writer.py (the error classes), numtag/tagger.py:UnsupportedLanguageError
generated: no
verify: DOCS_FILES=docs/errors.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: writing-numbers.md, api.md
-->

This page tells a caller of `spell` which errors can come and what to do with each one. It also shows `capabilities(lang)`, which tells before the call what `spell` can write for a language.

## Example

A caller that speaks numbers asks `capabilities` first and catches the errors that the table cannot predict. A language with no writer gives the digits back, and so does a number that the language has no words for.

```python
import numtag
from numtag import SpokenForm, capabilities, spell


def say(value, lang, form=SpokenForm.CARDINAL):
    if not capabilities(lang)["writer"]:
        return value
    try:
        return spell(value, lang, form=form)[0].text
    except numtag.UnsupportedFormError as error:
        return f"{value} (no {error.missing})"
    except numtag.OutOfRangeError as error:
        return f"{value} (above {len(error.maximum)} digits)"


print(say("21", "en"))
print(say("3", "xx"))
print(say("3", "an", form=SpokenForm.ORDINAL))
print(say("1999", "de", form=SpokenForm.YEAR))
print(say("-1", "kab"))
print(say("1" + "0" * 40, "en"))
```

```text
twenty-one
3
3 (no form)
neunzehnhundertneunundneunzig
-1 (no sign)
10000000000000000000000000000000000000000 (above 33 digits)
```

## The error classes

Every error of `spell` is a `ValueError`. Each class below is a subclass of `ValueError`, so `except ValueError` catches all of them. `UnsupportedLanguageError` also comes from every function that reads a text, and from `revision`, for a language with no lexicon. The functions that read a text also raise it for a writer-only lexicon ([lexicon-format.md](lexicon-format.md#writer-only-lexicons)).

| Class | When | Attributes | What a caller does |
|---|---|---|---|
| `UnsupportedLanguageError` | No lexicon reads the language, or its lexicon holds a writer only | none | Use a different language, or skip the text |
| `NoWriterError` | The lexicon has no writer. It is a subclass of `UnsupportedLanguageError` | none | Use a different language, or show the digits |
| `UnsupportedFormError` | The language has a writer, but no words for the form, gender, case, sign, decimals or scientific reading that the call asks for, or the call asks for an ordinal below the first ordinal of the language, 0 or 1 (`missing` is `"form"`), or an ordinal that is not a whole number (`missing` is `"decimal"`), or a `variant` name (`"form"`) or a `decimal_word` (`"decimal"`) that the lexicon does not have. It is a subclass of `UnsupportedLanguageError` | `missing`: `"form"`, `"gender"`, `"case"`, `"sign"`, `"decimal"` or `"scientific"` | Read `capabilities` first, or call again without the part that `missing` names |
| `InvalidNumberError` | The value is not a number that `spell` reads: "+5", ".5", "abc", "1 1/2", "1/0" | none | Correct the value. This is an error of the caller |
| `OutOfRangeError` | The value is above the largest number that the form has words for | `maximum`: that number, as a digit string | Use `scientific=True`, or show the digits |
| `ValueError` | A `gender`, `case`, `decimals` or `scale` name that no language has, such as `gender="femenine"`, or a `variant` that is not a string or a tuple | none | Correct the argument. This is an error of the caller |

Each lexicon of the package has a writer, so `NoWriterError` comes only from a lexicon file that has no `writer` block.

## The error for each input

This script calls `spell` with one bad input for each case and prints the class, the attribute and the message.

```python
import numtag
from numtag import SpokenForm, spell

calls = [
    (("3", "mn"), {}),
    (("3", "an"), {"form": SpokenForm.ORDINAL}),
    (("3/4", "an"), {}),
    (("2.5", "en"), {"decimals": "fraction"}),
    (("2.5", "ja"), {}),
    (("2.5", "en"), {"decimal_word": "comma"}),
    (("900", "ar"), {"variant": "joint"}),
    (("1500", "zh"), {"scientific": True}),
    (("-1", "kab"), {}),
    (("3", "en"), {"case": "dative"}),
    (("0", "id"), {"form": SpokenForm.ORDINAL}),
    (("1" + "0" * 33, "en"), {}),
    (("1/0", "en"), {}),
    (("+5", "en"), {}),
    (("3", "en"), {"gender": "f"}),
]
for args, options in calls:
    try:
        spell(*args, **options)
    except ValueError as error:
        attribute = getattr(error, "missing", "") or len(getattr(error, "maximum", ""))
        print(type(error).__name__, attribute or "-", error, sep=" | ")
```

```text
UnsupportedLanguageError | - | no lexicon for language 'mn'
UnsupportedFormError | form | an: no ordinal form
UnsupportedFormError | form | an: no fraction form
UnsupportedFormError | decimal | en: no fraction reading of decimals
UnsupportedFormError | decimal | ja: no decimal word; a number with decimals has no reading
UnsupportedFormError | decimal | en: no decimal word 'comma'; it has ['point']
UnsupportedFormError | form | ar: no variant 'joint' of the cardinal form; it has ['alif', 'joined', 'yaa']
UnsupportedFormError | scientific | zh: no scientific form
UnsupportedFormError | sign | rule set 'cardinal' has no rule for negative numbers
UnsupportedFormError | case | en: no case 'dative'; it has []
UnsupportedFormError | form | ordinals must be whole numbers from 1
OutOfRangeError | 33 | en: the lexicon writes no number above 999999999999999999999999999999999
InvalidNumberError | - | denominator is zero: 1/0
InvalidNumberError | - | '+5' is not a digit string
ValueError | - | en: no gender 'f'; use 'masculine', 'feminine', 'neuter', 'plural'
```

For `OutOfRangeError`, the script prints the count of digits of `maximum`. A negative ordinal above the maximum raises `OutOfRangeError` too: `spell("-1000000000000000000000000", "da", form=SpokenForm.ORDINAL)` gives `da: the lexicon writes no number above 999999999999999999999999`.

A `gender` that the language does not use for the form reads the default. A fraction reads each term as a cardinal, so a numerator or a denominator above the maximum of the cardinal raises as a whole number does.

```python
>>> import numtag
>>> from numtag import SpokenForm, spell
>>> spell("0", "id", form=SpokenForm.ORDINAL)
Traceback (most recent call last):
  ...
numtag.writer.UnsupportedFormError: ordinals must be whole numbers from 1
>>> spell("1", "id", case="genitive")
Traceback (most recent call last):
  ...
numtag.writer.UnsupportedFormError: id: no case 'genitive'; it has []
>>> try:
...     spell("1" + "0" * 40, "en")
... except numtag.OutOfRangeError as error:
...     print(error.maximum == "9" * 33)
True
>>> try:
...     spell("-1", "kab")
... except numtag.UnsupportedFormError as error:
...     print(error.missing)
sign
```

## Ask first: capabilities

`languages()` gives the name of each lexicon that reads numbers: the languages that `tag_numbers` reads. `writer_languages()` gives the names that `spell` writes. `capabilities(lang)` says what `spell` writes for one language, and `reader` says whether `tag_numbers` reads it, so a caller selects a route when it starts and does not wait for an error. `capabilities` does not raise. A tag with no lexicon gives `reader` and `writer` False and an empty value for each other key.

```python
>>> import numtag
>>> "it" in numtag.languages(), "mt" in numtag.languages(), "mt" in numtag.writer_languages()
(True, True, True)
>>> numtag.capabilities("mt")["reader"], numtag.capabilities("mt")["writer"]
(True, True)
>>> numtag.capabilities("xx")
{'lang': 'xx', 'reader': False, 'writer': False, 'forms': {}, 'fraction': False, 'scientific': False, 'scales': (), 'decimals': (), 'negative': False}
>>> numtag.capabilities("en")["negative"], numtag.capabilities("kab")["negative"]
(True, False)
>>> table = numtag.capabilities("ar")
>>> sorted(table["forms"]), table["fraction"], table["decimals"]
(['cardinal', 'ordinal'], True, ('digits', 'number'))
>>> cardinal = table["forms"]["cardinal"]
>>> sorted(cardinal["cases"]), cardinal["names"], len(cardinal["maximum"])
(['accusative', 'genitive', 'nominative'], ('alif', 'fuel', 'joined', 'phrase', 'yaa'), 24)
>>> numtag.capabilities("ru")["forms"]["cardinal"]["cases"]["genitive"]
('feminine', 'masculine', 'neuter')
```

The table comes from the lexicon of the language. A test calls `spell` with the value 2 for each cell of each language. A cell says that the form has words, not that each value has them: an ordinal can start at 1, a case form can cover only some counts (the Czech case forms with a gender cover 1 to 4), and a value above `maximum` has no words. `spell` raises `OutOfRangeError` for such a value.

| Key | Meaning |
|---|---|
| `lang` | The name of the lexicon that the tag resolves to. For a tag with no lexicon, the tag as given |
| `reader` | True when `tag_numbers` reads the language. False for a writer-only lexicon and for a tag with no lexicon |
| `writer` | True when `spell` writes the language. For a lexicon with no writer, only `lang`, `reader` and `negative` are present |
| `forms` | "cardinal", and "ordinal" and "year" when the language has rules for them. `spell` writes the forms `YEAR` and `DIGITS` in every language with a writer, also when `forms` does not list them |
| `forms[form]["genders"]` | The values of `gender` that the lexicon has words for. `spell` accepts masculine, feminine, neuter and plural: one of these that is not in the tuple gives the words of a call with no gender. Any other value raises `ValueError` |
| `forms[form]["cases"]` | Each case, with the values of `gender` that it takes. `None` in the tuple means that the case takes a call with no gender |
| `forms[form]["maximum"]` | The largest value that has words, for the default scale of the language |
| `forms[form]["default_case"]` | The case that `spell` writes when the call names no case, or `None` |
| `forms[form]["names"]` | The names of the spelling variants of the form. Read [Spelling variants](writing-numbers.md#spelling-variants) |
| `fraction` | True when `spell` writes a fraction such as "3/4" |
| `scientific` | True when `scientific=True` gives a reading |
| `decimals` | The values of `decimals` that give a reading. Empty when the language has no decimal word |
| `scales` | The scales that have a sub-form, for the `scale` argument |
| `negative` | True when the cardinal reads a negative value such as "-2" |

---
[← Write a number as words](writing-numbers.md) · [Home](index.md) · [Vague quantities →](vague-quantities.md)
