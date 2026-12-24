# Swahili

<!-- agent-hint
covers: What numtag reads and writes in Swahili: the number words, the count after a scale word, the forms that agree with a noun class, and the limits.
source: numtag/lexicon/sw.json, scripts/writer_rbnf.py
generated: no
verify: DOCS_FILES=docs/languages/sw.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: index.md, ../lexicon-format.md
-->

The `sw` lexicon reads and writes Swahili numbers. Every `sw` tag reads it. No native speaker has checked this lexicon or its gold rows.

## Words

| Class | Words | Source |
|---|---|---|
| 0 to 10 | "sifuri", "moja", "mbili", "tatu", "nne", "tano", "sita", "saba", "nane", "tisa", "kumi" | CLDR 47 RBNF sw, %spellout-cardinal, and the sums of Stevick, Mlela and Njenga 1968, unit 85 |
| Tens | "ishirini", "thelathini", "arobaini", "hamsini", "sitini", "sabini", "themanini", "tisini"; "na" joins a ten and its unit: "ishirini na moja" is 21 | the same |
| Hundreds | "mia" and its count after it: "mia mbili" is 200. "mia" alone is 100 | Steere 1894: "for several hundreds the numeral follows it" |
| Thousands | "elfu" and its count after it: "elfu tatu" is 3000, and "elfu kumi na tano" is 15000 | Steere 1894: "elfu tatu is three thousand"; Wikipedia ya Kiswahili, "Uwanja wa michezo wa Randi": "watu elfu kumi na tano(15,000)" |
| Larger scale words | "laki" (100000), "milioni", "bilioni" (10^9) and "trilioni" with the count after them | Wikipedia ya Kiswahili, "Laki" and "Bilioni"; CLDR 47 RBNF sw |
| Agreement | the numerals 1 to 5 and 8 with the prefix of a noun class: "watoto watatu", "vitabu viwili", "miaka mitano", "machungwa manne" | Steere 1894, the table of the numerals, and Stevick, Mlela and Njenga 1968 |
| Ordinals | "kwanza" and "pili"; a cardinal after the particle "wa", "cha" or "la": "mtu wa tatu" | Steere 1894: "The Ordinal numbers are expressed by the use of the variable particle -a." |
| Decimal and minus | "nukta", "kasoro" | CLDR 47 RBNF sw |

```python
>>> from numtag import spell, tag_numbers
>>> [spell(str(n), "sw", first=True)[0].text for n in (1, 2, 3, 21)]
['moja', 'mbili', 'tatu', 'ishirini na moja']
>>> [(m.text, m.value) for m in tag_numbers("Kila mwanafunzi atapata zaidi ya vitabu ishirini na vitano.", "sw")]
[('ishirini na vitano', '25')]
>>> [(m.text, m.value) for m in tag_numbers("Hii ni shilingi mia mbili hamsini.", "sw")]
[('mia mbili hamsini', '250')]
```

`spell` writes the counting form, with no noun class. Between two classes of a number it writes a comma, as the CLDR rule does: "elfu ishirini na moja" is 21000 and "elfu ishirini, moja" is 20001.

## Two spellings of a number above 1000

`spell` writes the CLDR form: a comma stands between the thousands and the rest. The articles of Wikipedia ya Kiswahili write no comma, and they can put "na" there. The reader takes both forms.

```python
>>> spell("1230", "sw", first=True)[0].text
'elfu moja, mia mbili na thelathini'
>>> [(m.text, m.value) for m in tag_numbers("elfu moja mia mbili na thelathini", "sw")]
[('elfu moja mia mbili na thelathini', '1230')]
>>> [(m.text, m.value) for m in tag_numbers("wanajeshi elfu nne na mia tano", "sw")]
[('elfu nne na mia tano', '4500')]
```

> Wikipedia ya Kiswahili, "UNAMIR": "Waliomba wanajeshi elfu nne na mia tano"

"elfu kumi na moja" is 11000, as CLDR writes it. The reader never gives 10001 for it.

## Limits

- Digits after a scale word do not count it: "milioni 31" gives 31. The same is true of a half ("laki sita na nusu", "saa moja na nusu") and of hundreds after a scale word ("elfu mia mbili"). So most numbers from 100000 that `spell` writes do not read back.
- A comma before a last part below 100 splits the number: "elfu moja, moja" reads as 1000 and 1, as a list does.
- "ya" makes no ordinal, because it also stands before a cardinal: "zaidi ya elfu nne" is more than 4000. So "nyumba ya nne" (the fourth house) reads as the cardinal 4.
- "elfu" with no count gives no number.
- The lexicon holds no fraction word: "robo tatu" (three quarters) reads as 3.
- `spell` writes no form that agrees with a noun class, and its ordinal holds the particle "wa", the form for a noun of the class of "mtu".
- "kwanza" with no particle before it is also the adverb "first", and "moja kwa moja" means "straight ahead". These mentions have the confidence 0.4.

[../known-defects.md](../known-defects.md) lists wrong Swahili readings and spellings, with their issues. The list is not complete.

---
[← Japanese](ja.md) · [Home](../index.md) · [Adding a language →](../adding-a-language.md)
