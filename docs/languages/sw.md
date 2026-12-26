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
| Nine | "kenda", also "he has gone", so alone it gives 9 with the confidence 0.4; "kumi na kenda" is 19 | Madan 1903: "Kenda, n. and a., nine.", "Kenda, v. for kaenda, he has gone" |
| Tens | "ishirini", "thelathini", "arobaini", "hamsini", "sitini", "sabini", "themanini", "tisini"; "na" joins a ten and its unit: "ishirini na moja" is 21 | the same |
| Hundreds | "mia" and its count after it: "mia mbili" is 200. "mia" alone is 100 | Steere 1894: "for several hundreds the numeral follows it" |
| Thousands | "elfu", also "alfu", and its count after it: "elfu tatu" is 3000, "elfu kumi na tano" is 15000 and "elfu mia mbili" is 200000. "elfu" alone is 1000 | Steere 1894: "elfu tatu is three thousand"; Wikipedia ya Kiswahili, "Uwanja wa michezo wa Randi": "watu elfu kumi na tano(15,000)" |
| Larger scale words | "laki" (100000), "milioni", "bilioni" (10^9), "trilioni" (10^12) and "kvadrilioni" (10^15) with the count after them, in words or in digits: "milioni 31" | Wikipedia ya Kiswahili, "Laki" and "Bilioni"; CLDR 47 RBNF sw |
| Agreement | the numerals 1 to 5 and 8 with the prefix of a noun class: "watoto watatu", "vitabu viwili", "miaka mitano", "machungwa manne" | Steere 1894, the table of the numerals, and Stevick, Mlela and Njenga 1968 |
| Ordinals | "kwanza" and "pili"; a cardinal after the particle "wa", "cha", "la" or "ya": "mtu wa tatu", "nyumba ya nne" | Steere 1894: "The Ordinal numbers are expressed by the use of the variable particle -a." |
| Decimal, minus and half | "nukta"; "hasi" and "kasoro"; "nusu": "laki sita na nusu" is 650000 | CLDR 47 RBNF sw; Wikipedia ya Kiswahili, "Namba hasi" and "Laki" |
| Parts | "theluthi" or "thuluthi" (1/3), "robo" (1/4), "humusi" (1/5), "sudusi" (1/6), "subui" (1/7), "thumuni" (1/8), "tusui" (1/9), "ushuri" (1/10), with the count of parts after the word: "robo tatu" is 3/4 | University of Kansas, Kiswahili lesson 14, "Fractions [akisami]" |
| A quarter less | "kasoro robo", "kasa robo" and "kasorobo" take 1/4 from the number before them: "saa sita kasa robo" is 5.75 | Madan 1903: "a quarter to twelve o'clock (lit. six hours less a quarter)" |

```python
>>> from numtag import spell, tag_numbers
>>> [spell(str(n), "sw", first=True)[0].text for n in (1, 2, 3, 21)]
['moja', 'mbili', 'tatu', 'ishirini na moja']
>>> [(m.text, m.value) for m in tag_numbers("Kila mwanafunzi atapata zaidi ya vitabu ishirini na vitano.", "sw")]
[('ishirini na vitano', '25')]
>>> [(m.text, m.value) for m in tag_numbers("Hii ni shilingi mia mbili hamsini.", "sw")]
[('mia mbili hamsini', '250')]
>>> [(m.text, m.value) for m in tag_numbers("Wanafunzi robo tatu wa KU ni wanawake.", "sw")]
[('robo tatu', '0.75')]
>>> [(m.text, m.value, m.kind.value) for m in tag_numbers("nyumba ya nne", "sw")]
[('ya nne', '4', 'ordinal')]
```

`spell` writes the counting form, with no noun class. Between two classes of a number it writes a comma, as the CLDR rule does. Two rules are not from CLDR. From 1001 to 9999, "na" stands before a last part below 100, and before a hundred with nothing after it.

## Two spellings of a number above 1000

CLDR puts a comma between the thousands and the rest: "elfu mbili, sita" for 2006. The article "Ugaidi Kusini kwa Sahara" of Wikipedia ya Kiswahili writes 17 years with "na" and gives the digits beside them: "elfu mbili na sita (2006)". The page "Elfu" links "Elfu moja na moja" to 1001. So `spell` writes "na" before a last part below 100, from 1001 to 9999.

`spell` also writes "na" before a hundred with nothing after it, from 1100 to 9900: "elfu moja na mia moja" is 1100. The evidence is a teaching book and Wikipedia, and no grammar. A hundred with a rest keeps the comma: "elfu moja, mia mbili na thelathini" is 1230.

From 10000 `spell` writes the CLDR comma before every last part: "elfu kumi na moja" is 11000 and "elfu kumi, moja" is 10001. No page that was read writes a number such as 10001. The forms from 10000 are open in [#998](https://github.com/TigreGotico/numtag/issues/998).

The reader takes the comma before a hundred, "na" and no word at all.

```python
>>> [spell(n, "sw", first=True)[0].text for n in ("2006", "4500", "1230", "10001")]
['elfu mbili na sita', 'elfu nne na mia tano', 'elfu moja, mia mbili na thelathini', 'elfu kumi, moja']
>>> [(m.text, m.value) for m in tag_numbers("elfu moja mia mbili na thelathini", "sw")]
[('elfu moja mia mbili na thelathini', '1230')]
>>> [(m.text, m.value) for m in tag_numbers("wanajeshi elfu nne na mia tano", "sw")]
[('elfu nne na mia tano', '4500')]
```

> Wikipedia ya Kiswahili, "UNAMIR": "Waliomba wanajeshi elfu nne na mia tano"

> Simba and others 1994, *Kiswahili Book for Peace Corps Tanzania*, ERIC ED402737, PDF page 68 (printed 60): "shilingi elfu moja na mia moja"; PDF page 256 (printed 256): "elfu sita na mia tano"

"elfu kumi na moja" is 11000, as CLDR writes it. The reader never gives 10001 for it.

## The count after the scale word

A scale word takes the longest count after it. "elfu mia moja na hamsini" is 150000, and not 100050. The count can hold "elfu": "milioni elfu moja" is 10^9. A scale word with no count after it takes the number before it ("mia tano elfu" is 500000, as Wikipedia ya Kiswahili glosses "laki tano").

```python
>>> [(m.text, m.value) for m in tag_numbers("Bei ni shilingi elfu mia moja na hamsini.", "sw")]
[('elfu mia moja na hamsini', '150000')]
>>> [(m.text, m.value) for m in tag_numbers("wakazi takriban milioni 31", "sw")]
[('milioni 31', '31000000')]
```

## Limits

- A comma before a last part below 100 splits the number: "elfu kumi, moja" reads as 10000 and 1, as a list does. `spell` writes this comma from 10000.
- "mia" takes no count in digits: "mia 5" reads as 100 and 5. "elfu 5" is 5000.
- "nukta" after a scale word and its count starts the decimals of the whole number: "milioni moja nukta tano" is 1000000.5, as `spell` writes it. For 1.5 million, "milioni 1.5" reads as 1500000.
- "kasoro" is also a noun, a defect. It is a minus sign only where it and its number are the whole text. "hasi" is always one.
- "ya" makes an ordinal only after a noun of the list `ordinal_noun`, and only of a number below 1000: "siku ya nne" is the fourth day, and "tiketi ya nne" reads as the cardinal 4. So "zaidi ya nne" (more than four) keeps its amount.
- "mwaka wa 1984" is the year 1984 and no ordinal. A number below 1000 after "mwaka wa" is an ordinal.
- A fraction with an ordinal reads as two numbers: "moja wa tatu" (a third) is 1 and the ordinal 3.
- "mara moja" is "once" and "at once", so its 1 has the confidence 0.4. "robo" before "ya" also has 0.4: "robo ya kwanza" is the first quarter of a year.
- `spell` writes no form that agrees with a noun class, and its ordinal holds the particle "wa", the form for a noun of the class of "mtu".
- "kwanza" with no particle before it is also the adverb "first". This mention has the confidence 0.4. "moja kwa moja" means "straight ahead" and holds no number.

[../known-defects.md](../known-defects.md) lists wrong Swahili readings and spellings, with their issues. The list is not complete.

---
[← Korean](ko.md) · [Home](../index.md) · [Vietnamese →](vi.md)
