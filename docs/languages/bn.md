# Bengali

<!-- agent-hint
covers: What numtag reads and writes in Bengali: the number words, the scale words and the sources for each.
source: numtag/lexicon/bn.json, tests/gold/bn.jsonl
generated: no
verify: DOCS_FILES=docs/languages/bn.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ../lexicon-format.md
-->

The `bn` lexicon reads Bengali numbers in the Bengali script and in Bengali digits. It also has a writer: `spell("21", "bn")` gives "একুশ".

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 100 | one word for each number: "একুশ" is 21, "নিরানব্বই" is 99, "একশ" is 100 | Wiktionary, "Appendix:Bengali numerals", and Thompson, *Bengali* (2012), Appendix II |
| Hundreds, read only | a count and "শ": "দুই শ" is 200. The writer writes "দুইশো" | Thompson: "200 du so". The Bangla Academy dictionary, CLDR and Wiktionary write the hundred as one word |
| Hundreds in one word | "একশো" to "নয়শো", "দুশো", "দুইশো": "সাতশো নিরানব্বই" is 799 | CLDR RBNF `bn`: `100: <<শো[ >>];`, Thompson: "200 du so", Bangla Academy dictionary for "একশো" and "চারশো" |
| Classifiers | "-টা", "-টো", "-টে", "-টি", "-জন", "-খানা", "-খানি" on the last word of a number: "সাতচল্লিশটা" is 47, "দুটো" is 2 | Thompson, 5.2.5: "tais added to numbers with count nouns" |
| Scale words | "হাজার" (10^3), "লাখ" and "লক্ষ" (10^5), "কোটি" (10^7) | Wiktionary, and Thompson for হাজার and লাখ |
| Ordinals | "প্রথম" to "দশম", 1st to 10th | Wiktionary, and Thompson, "ordinal numbers" |
| Ordinals past 10 | the cardinal and "তম": "আটান্নতম" is 58th, "একশো আটান্নতম" is 158th, "এক হাজারতম" is 1000th | CLDR RBNF `bn`: `11: =%spellout-cardinal=তম;`, Wiktionary rows 31 to 98 |
| Sanskrit ordinals | "একাদশ" to "বিংশ", 11th to 20th, and "ত্রয়োবিংশ", "অষ্টবিংশ", "ঊনত্রিংশ", "ত্রিংশ" | Wiktionary, the Ordinal column |
| Decimals | "দশমিক" and one word for each digit: "বিশ দশমিক তিন আট" is 20.38 | CLDR RBNF `bn`: `x.x: << দশমিক >>;` |
| Half | "অর্ধেক", "আধ", "আধা" | Wiktionary, and Thompson: "adha/adh half" |
| Fractions | the denominator, "ভাগের", the numerator and "ভাগ": "দশ ভাগের ছয় ভাগ" is 6/10. "শতকরা ছয় ভাগ" is 6/100 | Thompson, 9.3.1: "x parts y parts". Bangla Academy dictionary: "তিন ভাগের এক ভাগ", "শতকরা" |
| Named parts | "তৃতীয়াংশ" (3), "চতুর্থাংশ" (4), "দশমাংশ" (10) after the numerator: "দুই-তৃতীয়াংশ" is 2/3, "এক চতুর্থাংশ" is 1/4 | Bangla Academy dictionary: "তিন-চতুর্থাংশ", "এক চতুর্থাংশ". Wiktionary for "দশমাংশ". No saved source prints "তৃতীয়াংশ" |

```python
>>> from numtag import tag_numbers
>>> [(m.text, m.value) for m in tag_numbers("বাজেট তিন কোটি পঞ্চাশ লাখ টাকা।", "bn")]
[('তিন কোটি পঞ্চাশ লাখ', '35000000')]
>>> [(m.text, m.value) for m in tag_numbers("মেলায় চারশো বিরাশিটি দোকান বসেছিল।", "bn")]
[('চারশো বিরাশিটি', '482')]
```

## Contexts

- "একটা" and "একটি" also mark an indefinite noun ("a"). Alone, each reads as 1 with the confidence 0.4. After a time of day, or before a clock word, a measure word, a time word or "করে", it reads with the full confidence. "ছটা" (6, also "glow") follows the same rule.
- The last "ভাগ" can take the emphatic "ই" and the locative "এ": "তিন ভাগের এক ভাগই" is 1/3.
- "লক্ষ" before a form of "করা" or "রাখা" is the verb "to notice" and gives no number.

## Limits

- The reader does not read "ঋণ" as minus, because "ঋণ" also means "loan": "ঋণ পাঁচ" reads as 5. The writer writes -5 as "ঋণ পাঁচ" (CLDR RBNF `bn`: `-x: ঋণ >>;`).
- The writer writes ordinals past 10 only with "তম". It reads the Sanskrit ordinals but does not write them.
- No saved Bengali source spells the digits after "দশমিক". The writer reads each digit as one cardinal.
- The writer writes 1/2 as "আধা", a fraction of 3 or 4 with the named part ("দুই-তৃতীয়াংশ"), and every other fraction with "ভাগের" ("একশো ভাগের ছয় ভাগ"). It does not write "শতকরা".
- "সাড়ে", "সওয়া" and "পৌনে" also stand before a word for whole hundreds: "সাড়ে তিনশো" is 350.

---
[← Hindi](hi.md) · [Home](../index.md) · [English →](en.md)
