# Marwari

<!-- agent-hint
covers: What numtag reads and writes in Marwari: the number words, the scale words, the quarters and halves, and the sources for each.
source: numtag/lexicon/mwr.json, tests/gold/mwr.jsonl
generated: no
verify: DOCS_FILES=docs/languages/mwr.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ../lexicon-format.md
-->

The `mwr` lexicon reads and writes Marwari numbers in the Devanagari script. It also reads Devanagari digits. The tags `rwr`, `dhd`, `mtr`, `swv` and `wry` read it too.

Marwari has no fixed spelling, so one number has several words. The lexicon reads the spellings that a grammar or a dictionary prints, and some spoken variants of them. Also, `spell` can give more than one spelling of a number.

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 99 | one word for each number: "इक्कीस" is 21, "अठावन" is 58 | Bahal 1964, 5.2.1, and the dictionaries of Lalas |
| Hundreds | a count and "सौ" or "सो": "दो सो बावन" is 252 | Bahal 1964, 5.2.1, and Swami for "सो" |
| Scale words | "हजार" (10^3), "लाख" (10^5), "किरोड़" and "करोड़" (10^7), "अरब" (10^9) | Bahal 1964, 5.2.5, Swami for "हजार", and Lalas for "अरब". "करोड़" is the Hindi spelling |
| Quarters and halves | "पाव" (1/4), "आधौ" (1/2), "पूणौ" (3/4), "सवा" (5/4), "डोढ" (3/2), "ढाई" (5/2), "सूटौ" (7/2), "ढचौ" (9/2) | Bahal 1964, 5.2.2 |
| A half before a count | "साढा तीन" is 3.5 | the same |
| Ordinals | "पैलौ", "दूजौ", "तीजौ", "चौथौ", then the cardinal and "मौ": "पांचमौ" is 5th, "इगियारमौ" is 11th. "छठौ" is 6th and "नमौ" is 9th | Bahal 1964, 5.2.3 |
| Decimal and minus | "दसमलव", "ऋण" | Lalas for "दसमलव". "ऋण" is the Hindi word |

Bahal 1964 is Kalicharan Bahal, *Ādhunik Rājasthānī kā Saṃracanātmak Vyākaraṇ*. Lalas is Sitaram Lalas, *Rājasthānī Sabad Kos* and *Rājasthānī-Hindī Saṅkṣipt Śabdakoś*. Swami is Narottamdas Swami, *Rājasthānī Vyākaraṇ*. In the lexicon file, a source that starts with "SILVER" marks a word that no saved Marwari text prints.

```python
>>> from numtag import spell, tag_numbers
>>> def read(text):
...     return [(m.text, m.value) for m in tag_numbers(text, "mwr")]
>>> read("मेळै में तीन लाख पच्चास हजार लोग आया।")
[('तीन लाख पच्चास हजार', '350000')]
>>> read("बो पांचमौ छोरो है।")
[('पांचमौ', '5')]
>>> read("डोढ सेर घी लावो।")
[('डोढ', '1.5')]
>>> read("२५ घर")
[('२५', '25')]
>>> [s.text for s in spell("252", "mwr")]
['दो सौ बावन', 'दोय सौ बावन']
```

## Limits

- `spell` counts large numbers in "किरोड़": 10^9 is "एक सौ किरोड़". It does not write "अरब".
- The gold file is small, so the score of [index.md](index.md) says little about texts of other kinds.

[../known-defects.md](../known-defects.md) lists wrong Marwari readings and spellings, with their issues. The list is not complete.

---
[← Nepali](ne.md) · [Home](../index.md) · [Slavic languages →](slavic.md)
