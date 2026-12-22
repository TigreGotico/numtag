# Hindi

<!-- agent-hint
covers: What numtag reads and writes in Hindi: the number words, the scale words and the sources for each.
source: numtag/lexicon/hi.json, tests/gold/hi.jsonl
generated: no
verify: DOCS_FILES=docs/languages/hi.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ../lexicon-format.md
-->

The `hi` lexicon reads Hindi numbers in the Devanagari script and in Devanagari digits. It also has a writer: `spell("21", "hi")` gives "इक्कीस".

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 99 | one word for each number: "इक्कीस" is 21 | CLDR 49 RBNF hi, %spellout-cardinal: "21: इक्कीस" |
| Hundreds | a count and "सौ": "दो सौ" is 200; "सौ" alone is 100 | CLDR 49 RBNF hi, %spellout-cardinal: "100: << सौ[ >>]"; Guru 1927 §172 |
| Fractions | "एक बटा तीन" is 1/3, "तिरपन बटा सौ" 53/100, "तीसरा हिस्सा" 1/3, "पाँच भागों में से दो भाग" 2/5 | Guru 1927 §174 (अ); "बटा" is SILVER |
| Scale words | "हज़ार" and "सहस्र" (10^3), "लाख" (10^5), "करोड़" (10^7), "अरब" (10^9), "खरब" (10^11) | CLDR 49 RBNF hi, en.wikipedia "Indian numbering system", hi.wikipedia «अंक» |
| Ordinals | "पहला", "दूसरा", "पाँचवाँ" and the masculine, oblique and feminine forms | CLDR 49 RBNF hi, %spellout-ordinal-masculine, -masculine-oblique and -feminine |
| Decimal and minus | "दशमलव", "ऋण" | CLDR 49 RBNF hi, %spellout-cardinal: "x.x: << दशमलव >>" and "-x: ऋण >>" |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("बजट तीन करोड़ पचास लाख रुपये है।", "hi")]
[('तीन करोड़ पचास लाख', '35000000')]
```

## Limits

- "पाँच में से चार" gives two counts, 5 and 4, because "पाँच में से चार लोग आए" counts people. Only "भागों में से" with "भाग" after the numerator makes a fraction.
- "अरब" and "खरब" also name places and peoples, so they give a mention only after a count: "सऊदी अरब" gives no mention, and "दो अरब" is 2000000000.

[../known-defects.md](../known-defects.md) lists wrong Hindi readings and spellings, with their issues. The list is not complete.

---
[← Greek, Arabic, Hebrew, Persian, Kabyle and Maltese](el-ar-he-fa-kab.md) · [Home](../index.md) · [Bengali →](bn.md)
