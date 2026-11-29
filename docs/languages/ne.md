# Nepali

<!-- agent-hint
covers: What numtag reads and writes in Nepali: the number words, the scale words, the classifier and the sources for each.
source: numtag/lexicon/ne.json, scripts/writer_ne.py
generated: no
verify: python -c "from numtag import spell, tag_numbers; assert spell('21', 'ne')[0].text == 'एक्काइस'; assert tag_numbers('एक्काइस', 'ne')[0].value == '21'"
see: index.md, ../lexicon-format.md
-->

The `ne` lexicon reads Nepali numbers in the Devanagari script and in Devanagari digits. The tags `ne`, `ne-NP` and `ne-IN` read it. It also has a writer: `spell("21", "ne")` gives "एक्काइस".

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 99 | one word for each number: "एक्काइस" is 21, "उनान्सय" is 99 | CLDR 47 RBNF ne, %spellout-numbering, lines 26 to 125 and Peace Corps 1962, p. 14 |
| Hundreds | a count and "सय": "दुई सय" is 200 | CLDR 47 RBNF ne, line 126: "100: ←← सय[ →→]" |
| Scale words | "हजार" (10^3), "लाख" (10^5), "करोड" (10^7), "अरब" (10^9), "खरब" (10^11), "शंख" (10^13) | CLDR 47 RBNF ne, lines 127 to 132 |
| Ordinals | "पहिलो", "दोस्रो", "तेस्रो", "चौथो", "पाँचौँ", the feminine "पहिली" to "पाँचवी" and from 6 the cardinal and "-ौँ" or "-औँ" | CLDR 47 RBNF ne, %spellout-ordinal-masculine and -feminine and Turner 1931 |
| Quarters and halves | "सवा चार" is 4¼, "साढे एघार" 11½, "पौने एघार" 10¾ and "आधा" is ½ | Roberts 1966 p. 142 and Turner 1931 p. 593 and p. 35 |
| Classifier | "एउटा", "दुईटा", "तिनओटा", "चारओटा": the count before a noun | Roberts 1966 p. 144 |
| Decimal and minus | "दशमलव", "ऋणात्मक" | CLDR 47 RBNF ne, lines 23 and 24 |

These forms have no saved source and are SILVER: "शून्य" (beside the CLDR "शुन्य"), "डेढ" (1½), "अढाई" (2½), the classifier "-वटा" ("तिनवटा"), the fraction "चार भागको एक भाग" (¼), the ordinal "उनासीऔँ" (79th), and the digit marks.

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("बजेट तिन करोड पचास लाख रुपैयाँ हो।", "ne")]
[('तिन करोड पचास लाख', '35000000')]
```

## Limits

- "अरब", "खरब" and "शंख" give a mention only after a count: "अरब" alone also names the Arabs, and "शंख" a conch.
- After a scale word, the ordinal of the last word follows CLDR: "एक सय एकौँ" is 101st, not "एक सय पहिलो".

---
[← Hindi](hi.md) · [Home](../index.md) · [Slavic languages →](slavic.md)
