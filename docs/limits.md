# What numtag does not read

<!-- agent-hint
covers: The texts that numtag does not read, or reads as plain numbers, with the real result of each, and the languages with no reader.
source: numtag/tagger.py:tag_numbers, numtag/tokenize.py, docs/img/plot_benchmark_floors.py:facts
generated: no
verify: DOCS_FILES=docs/limits.md python -m pytest -q -p no:cacheprovider tests/test_docs.py -k TestDocExamples
see: getting-started.md, other-views.md, vague-quantities.md
-->

numtag finds numbers, and nothing else. This page shows what you get for a date, a clock time, a unit, a percentage or a language that numtag does not read.

## What comes back

This script prints each text with the numbers that numtag finds in it.

```python
from numtag import tag_numbers

texts = [
    ("The meeting is on 3/5/2025.", "en"),
    ("We meet on 3/5.", "en"),
    ("Wir feiern am 25/12.", "de"),
    ("We meet on 03/05.", "en"),
    ("Es beginnt am 03.05.2025.", "de"),
    ("The train leaves at 12:30.", "en"),
    ("Der Zug fährt um 12.30 Uhr.", "de"),
    ("El reloj marca 12.30 en este momento.", "es"),
    ("Le train part à 14h30.", "fr"),
    ("Sales rose by 5% to $3.50.", "en"),
    ("Read pages 5-7.", "en"),
    ("The mass is 9.1e-31 kg.", "en"),
    ("The result is 2^10 or 10⁵.", "en"),
    ("Play the mp3 on the CX5.", "en"),
    ("Watch the 3D film about COVID-19.", "en"),
    ("Sales rose to $3bn.", "en"),
    ("Add 2½ cups of milk and ½ cup of oil.", "en"),
    ("It has several million users.", "en"),
    ("dois mil euros", "en"),
]
for text, lang in texts:
    print(text, "|", ", ".join(m.value for m in tag_numbers(text, lang)) or "nothing")
```

```text
The meeting is on 3/5/2025. | 3, 5, 2025
We meet on 3/5. | 0.6
Wir feiern am 25/12. | 25, 12
We meet on 03/05. | 3, 5
Es beginnt am 03.05.2025. | nothing
The train leaves at 12:30. | 12, 30
Der Zug fährt um 12.30 Uhr. | nothing
El reloj marca 12.30 en este momento. | 12.3
Le train part à 14h30. | 14
Sales rose by 5% to $3.50. | 5, 3.5
Read pages 5-7. | 5, 7
The mass is 9.1e-31 kg. | nothing
The result is 2^10 or 10⁵. | 2, 10, 10
Play the mp3 on the CX5. | nothing
Watch the 3D film about COVID-19. | 3, 19
Sales rose to $3bn. | 3000000000
Add 2½ cups of milk and ½ cup of oil. | 2.5, 0.5
It has several million users. | nothing
dois mil euros | nothing
```

| You have | What you get | What to do |
|---|---|---|
| A date in digits | With slashes or hyphens and a year, one mention for each number. With points ("03.05.2025"), nothing. Two years or a month and a year are two numbers: "2011/2012", "3/2011". A day and a month alone read as a fraction when the first number is smaller and no number starts with 0: "3/5" is 0.6. Else they are two numbers: "25/12" is 25 and 12, and "03/05" is 3 and 5 | Parse the date first, or use a date library such as chronologia |
| A clock time | The hour and the minute as two numbers. With a point between them, nothing in a language that writes decimals with a comma, and the decimal 12.3 for "12.30" in the others. Spanish writes decimals with a comma and also reads a point, so there "12.30" is 12.3 too, unless a clock word such as "a las" stands before it ([the rule](reading-rules.md#a-point-between-digits)). "14h30" gives only 14 | Parse the time first |
| A time before a word for a thousand, where the lexicon does not list the word before it as a clock word: pl "o 10.30 tysiąc osób", ru "в 10.30 тысяча человек", it "dalle 11.30 mille persone", pt "das 11.30 mil pessoas", tr "saat 11.30 bin kişi" | One amount, 10300 or 11300. These words also stand before amounts, or name hours ("24 saat") | Write the time with a colon |
| A decimal with a point before a percent word that the lexicon does not list: nb "1.25 prosent", fi "1.25 prosenttia", de "1.25 Prozentpunkte" | Nothing, as for a time of day | Write a decimal comma or the percent sign |
| A range with a point and one sign, in a language that writes decimals with a comma: de "1.25-1.50 %", nl "€ 1.25-1.50" ([#1142](https://github.com/TigreGotico/numtag/issues/1142)) | Only the limit beside the sign, because "20.00 - 5 €" is a time and a price | Write a decimal comma or a sign at each number |
| A time with no clock word before a currency sign with spaces: de "Beginn 20.00 € 8" | 20 and 8, because "3.50 € 2 Stück" has the same form | Write "€8" or "8 €" |
| A unit, a currency or a percent sign | The number alone. The sign or the unit is outside the span | Read the text next to the span |
| Digits in groups with a space, in a language that groups them with another mark: it "4 949 abitanti" | Two numbers, 4 and 949. Only a last group of "000" makes one: "27 000" is 27000. Three digits before another group than "000" stay apart with plain spaces, because a telephone number looks the same: "136 200 000 dollari" is 136, 200 and 0 | Write "4.949" or "4949" |
| A Serbian number word, or digits up to 99, before the preposition "po": "Бабилон 5 и по улози" ([#1143](https://github.com/TigreGotico/numtag/issues/1143)) | 5.5, because "5 и по" is most often five and a half | Put a comma before "и": "Бабилон 5, и по улози" is 5 |
| A range | One mention for each limit | Join the two mentions |
| E notation | Nothing, so that "9.1e-31" never reads as 9.1 | Convert it with `float` or `Decimal` |
| A power or a formula | One mention for each number in normal digits, with no operator. A superscript is not read: "10⁵" is 10. The sign in "10^-3" is lost | Parse the formula |
| Digits right after a letter, such as "mp3" or "CX5" | Nothing. Digits before a letter or after a hyphen read: "3D" is 3 and "COVID-19" is 19 | Find the names first, and skip the mentions inside them |
| A score that ends in 0 before a scale word: es "3–0 mil personas", "ganó 1 a 0 mil aficionados", de "2:0 Millionen" | The last number is 0, because "0 mil" and "0 Millionen" are counts of zero | Write a hyphen with no spaces in the score, "3-0 mil personas", or a comma after it |
| Four digits from 1000 to 2099, with no group mark, right before a plural scale word that can stand with no count: en "2020 millions", sq "2020 milionët", pt "1500 milhares" (also ast, ca and es, for thousands), pl "2004 tysiące" (also cs, hr, lt, ru, sk, sr and uk, for the nominative plural of every scale word, and lt and sr for the accusative too) | The digits alone: 2020, 1500 and 2004. They look like a year, as in "in 2020 millions of people". A currency behind the word changes nothing: ru "1022 тысячи рублей" is 1022, because "В 2015 тысячи рублей были украдены" has the year 2015. A currency sign or code before them keeps the count: "$2000 millions" is 2000000000. The last number of a range follows the rule too: "between 1500 and 2000 millions" is 1500 and 2000 | Write the counted form ("2020 million") or the group mark ("1.500 milhares" is 1500000, "1 022 тысячи" is 1022000) |
| A year right before a scale word in a language that uses one plural for both: es "en 2020 millones de personas", de "vor 2020 Millionen neuer Arbeitsplätze", bg "през 2015 хиляди хора", and a decade: "през 90-те хиляди хора" | 2020000000, 2015000 and 90000, because "2000 millones" and "1123 хиляди фунта" are common counts, and so is "70-те хиляди французи" | Write a comma after the year |
| A number, "and", and the fourth of a series: es "grupo 5 y cuarto grupo" (also ast, ca, el, gl, oc and pt) | 5.25, because "las 5 y cuarto" is a quarter past five | Write the ordinal in digits: "5 y 4.º grupo" |
| A part with no count that has the form of an ordinal: ru "20 и пятая часть", "три с третью", mwl "cinco i quarto" | Two numbers: 20 and 5th, 3 and 3rd, 5 and 4th. "20 и пятая группа" has the same form, and Mirandese texts write "dieç i un quarto" | Write the count: "20 и одна пятая" is 20.2, "три с одной третью" is 10/3 and "cinco i un quarto" is 5.25 |
| A year in words right before such a noun: ca "l'any dos mil deu milers de persones" | Two numbers, 2000 and 10000: "deu milers" is ten thousand ([#1048](https://github.com/TigreGotico/numtag/issues/1048)) | Write the year in digits |
| A plural Arabic part word after a count that does not end in 3 to 10: "100 أرباع" | The count alone, 100. The counted form after 100 is the singular "ربع", and some of the plurals are other words too, as "أثمان" (eighths, prices) | Use the singular of a part word with one meaning: "100 ثلث" is 100/3 |
| An amount with no exact number | Nothing | Call [`tag_vague_quantities`](vague-quantities.md), if the language has [vague words](vague-quantities.md#find-the-amounts) |
| A text in another language than `lang` | Often nothing. numtag does not detect the language | Give the language of the text |

These texts give a wrong number with the full confidence. A row with an issue is an open defect. In the other rows, the text has two readings, and numtag takes one:

| You have | What you get | What to do |
|---|---|---|
| A single letter for a scale word, with no currency sign: "3m", "5k", "3 M" | The number before it: 3, 5 and 3, because the letter is also a unit ([the rule](reading-rules.md#a-short-scale-word-after-digits)) | Read the text next to the span |
| A price range with a word between its numbers and one sign: "$3m to 5m", "£3 to 5m" | The last number is 5, because "a $3m car and 5m cable" has the same letters | Write the sign at each number: "$3m to $5m" |
| A range before the name of a currency: "3m to 5m euros", "3m-5m euros" | 3 and 5000000, because the name stands beside the last number only | Write the sign at each number: "€3m to €5m" |
| A capital "M" after a price that is no million: "T-shirt $25 M, $30 L", "He owes $50 M. Smith $60" | 25000000 and 50000000, because "$25 M, ..." and "$13.5 M." are also prices in millions | Write the size or the name apart from the price: "size M, $25" |
| "m" before "Euro" and a noun of a contest, a vehicle or a pallet: "a 100M Euro final payment" | 100, because "the 100m Euro final" is a race. "the 100m euro champion" in lower case, and "the 100m Euro relay" and "the 100m Euro heats", with a noun that is not in the list, give 100000000 | Write the sign for a price, "a €100M final payment", and "100-metre" for a race |
| An amount before "euro area" or "euro zone": "a 100m euro area programme", "3m euro zone residents" | 100 and 3, because "2b euro area" is a row label in the tables of the European Central Bank | Write the scale word, "100 million", or the sign, "€100m" |
| A list label before a currency: "categories 4a and 4b Euro banknotes" | 4000000000, because "4b euro banknotes" is also a count of banknotes | Write the label in brackets: "4(b) Euro banknotes" |
| "m" before a currency code that is also an abbreviation: "a 5 m SAR boat", "a 5 m CAD drawing" ([#1122](https://github.com/TigreGotico/numtag/issues/1122)) | 5000000, because "5 m EUR" is a price | Write "5-metre" |
| A length after a price with a dash and no spaces: "£2-5m cable" | 2 and 5000000, because the text looks the same as a price range | Write spaces round the dash: "£2 - 5m cable" is 2 and 5 |
| A minus beside a currency sign: "-$5", "minus $5", "$-5" ([#1078](https://github.com/TigreGotico/numtag/issues/1078)) | 5, with no sign. The dash of "5 €-6 €" and "7.50 €-10 €" is the dash of a range, and those texts must stay positive | Look for a minus beside the currency sign, or write "$ -5" |
| No space between a sentence that ends in a currency sign and a number: "It costs 5 €.50 people paid it." | 5 and 0.5, because the text looks the same as "$.50" | Put the space back before you call `tag_numbers` |
| A sentence that ends in a short scale word before a number with a smaller one: de "bei 3 Mio. 500 Tsd. Kunden kauften" | One number, 3500000, because the text looks the same as "3 Mio. 500 Tsd. Euro" | Write the second number in words |
| A fraction character that a program changed: "2½" is "21⁄2" after NFKC, with the fraction slash U+2044 | Two numbers, 21 and 2, because the text does not show where the whole number ends | Call `tag_numbers` before you normalise the text |
| "And" and a fraction character after a thousand or a million: ar "مليون و½", "ألفين و½" | Two numbers, 1000000 and 0.5, because the text can mean 1500000 | Write the half in words: "مليون ونصف" is 1500000 |
| A file number with four digits behind the slash that are no year: de "Drucksache 17/2279" | A fraction, 17/2279 | Take the file numbers out of the text first |
| An exposure time or another small fraction with a denominator from 1001 to 2099: "1/2000 s", "1/1836 u" | Two numbers, 1 and 2000, because the text looks the same as "nr 1/2000" | Write the fraction slash (U+2044) when the numerator has one digit: "1⁄2000 s" is 0.0005. Or call `Fraction` on the fraction |
| A date before a thousand: es "el 3/4 mil personas" | One number, 750, because the text looks the same as "1/2 mil euros" | Write a comma after the date |
| Two numbers in Arabic with a comma between them, no space, and three digits behind it: "ص 121،119" (pages), or the comma of a sentence | One number, 121119, because the text looks the same as "13،000" | Write a space after the comma |
| A half of a mile in French: "à ½ mille de la côte" | 500, because the text looks the same as "½ mille" of a thousand | Write "un demi-mille" |
| Things that cost a million each: "10 million-dollar homes" | One number, 10000000, because the text looks the same as "a 10 million-dollar project" | Write "10 homes of a million dollars" |
| A count from 1001 to 2099 with no group mark before a million and a hyphen: de "das 1500 Millionen-Euro-Paket" | 1500, because the digits look like a year | Write the group mark: "1.500 Millionen-Euro-Paket" is 1500000000 |
| A word for a thousand before a hyphen: "a 700 thousand-dollar house" | 700, because words such as fr "2 mille-feuilles" look the same | Write "a 700,000-dollar house" |
| A Czech million in short form at the end of a sentence, before a capital or before a mark: "Celkem 5 mil.", "1,5 mil., což" | 5 and 1.5, because "5 mil" is also five miles. Before a word in lower case it is 5000000: "5 mil. lidí" | Write "5 milionů" |
| A list of Dutch number words with no comma before a part word: "vier vijf zesde klas", "Artikel vijf twee derde meerderheid" | One mixed number, 4 5/6 and 5 2/3, because "zeven drie kwart" is 7 3/4 | Write a comma between the numbers, or digits for the first one: "Artikel 5" |
| Digits before a Dutch or Persian ordinal that is also a part word: "hoofdstuk 3 vierde alinea", "7 vierde maat", "15 tiende van een seconde", fa "۴ سوم" | The fraction 0.75 for the first one, because "3 vierde van de leden" is one. The others are two numbers, 7 and 4th, 15 and 10th, 4 and 3rd, because digits above one whole count no parts below a hundredth, as in "7 derde plaatsen" | Write a comma, "hoofdstuk 3, vierde alinea", and the count in words, "zeven vierde maat" |
| A number before "½ price": "10 ½ price tickets" | One number, 10.5, because the text looks the same as "10 ½ hours" | Write "10 half-price tickets" |
| An article right after a noun that labels things by number: it "in questo livello un solo errore è fatale", sv "i elva kapitel en förklaring" | The article as a sure 1, because "livello uno" and "kapitel ett" name a number ([the nouns](confidence-and-homographs.md#after-a-noun-that-names-a-number), [#1111](https://github.com/TigreGotico/numtag/issues/1111)) | Write a comma after the noun: "in questo livello, un solo errore" gives the article its low score |

A word that has a second meaning, such as "second" or "um", gives a mention with a low confidence. [confidence-and-homographs.md](confidence-and-homographs.md) tells how to filter it.

## Languages with no reader

16 lexicons have no reader: af, am, be, cy, fil, ga, hy, is, ka, kk, km, lo, mk, my, ta, th. They are [writer-only lexicons](lexicon-format.md#writer-only-lexicons): `spell` writes these languages, and `tag_numbers` raises `UnsupportedLanguageError` for them. The same error comes for a language with no lexicon. The two messages differ:

```python
>>> for lang in ("th", "mn"):
...     try:
...         tag_numbers("3", lang)
...     except ValueError as error:
...         print(error)
no reader for language 'th': its lexicon holds a writer only
no lexicon for language 'mn'
```

`capabilities(lang)["reader"]` tells before the call whether numtag reads a language ([errors.md](errors.md#ask-first-capabilities)). The [support table](languages/index.md) shows what numtag reads and writes in each language.

## Known defects

[known-defects.md](known-defects.md) lists wrong readings and spellings of each language, with their issues.

---
[← Getting started](getting-started.md) · [Home](index.md) · [Digits, digit runs and measures →](other-views.md)
