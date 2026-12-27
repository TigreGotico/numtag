# Rulings
<!-- agent-hint
covers: Where each reading rule lives: one row for each rule, with the page and the section that give its examples and its source.
source: docs/reading-rules.md, docs/number-scale.md, docs/languages/*.md
generated: no
verify: python3 -c $'import re,sys,pathlib\nd=pathlib.Path("docs")\nbad=[(p,a) for p,a in re.findall(r"\\]\\(([\\w/.-]+\\.md)#([\\w-]+)\\)",(d/"rulings.md").read_text()) if not any(re.sub(r"[^\\w\\- ]","",h.lower()).replace(" ","-")==a for h in re.findall(r"^## (.*)$",(d/p).read_text(),re.M))]\nprint(len(bad),"broken",bad)\nsys.exit(1 if bad else 0)'
see: reading-rules.md, number-scale.md, languages/index.md
-->

A ruling is a decided reading of a number phrase. Each ruling has its rule, example sentences that run as tests, and its source, on the page of its language or of its topic. This page lists where each ruling is.

| Ruling | Page |
|---|---|
| The joiner before the last group | [languages/pt.md](languages/pt.md#the-joiner-before-the-last-group) |
| A comma between classes | [languages/pt.md](languages/pt.md#a-comma-between-classes) |
| A half after a cardinal or before a noun | [languages/pt.md](languages/pt.md#a-half-after-a-cardinal-or-before-a-noun) |
| Ordinals | [languages/pt.md](languages/pt.md#ordinals) |
| Fractions | [languages/pt.md](languages/pt.md#fractions) |
| Words that are no number | [languages/pt.md](languages/pt.md#words-that-are-no-number) |
| The joiner "and" | [languages/en.md](languages/en.md#the-joiner-and) |
| A comma between classes | [languages/en.md](languages/en.md#a-comma-between-classes) |
| "one hundredth": a fraction or an ordinal | [languages/en.md](languages/en.md#one-hundredth-a-fraction-or-an-ordinal) |
| Two or a few: "a couple" | [languages/en.md](languages/en.md#two-or-a-few-a-couple) |
| "et" after "cent" and "mille" | [languages/fr.md](languages/fr.md#et-after-cent-and-mille) |
| Decimals in units and tenths | [languages/fr.md](languages/fr.md#decimals-in-units-and-tenths) |
| Ordinal suffixes | [languages/fr.md](languages/fr.md#ordinal-suffixes) |
| Roman numerals with a suffix | [languages/fr.md](languages/fr.md#roman-numerals-with-a-suffix) |
| A name before a large Roman numeral | [languages/fr.md](languages/fr.md#a-name-before-a-large-roman-numeral) |
| A count over an ordinal denominator | [languages/fr.md](languages/fr.md#a-count-over-an-ordinal-denominator) |
| Grouped digit ordinals | [languages/fr.md](languages/fr.md#grouped-digit-ordinals) |
| The group apostrophe in Swiss French | [languages/fr.md](languages/fr.md#the-group-apostrophe-in-swiss-french) |
| Regional words: "septante", "huitante", "octante", "nonante" | [languages/fr.md](languages/fr.md#regional-words-septante-huitante-octante-nonante) |
| Galician "mil e" | [languages/ibero.md](languages/ibero.md#galician-mil-e) |
| Spanish "punto" | [languages/ibero.md](languages/ibero.md#spanish-punto) |
| Spanish ordinals in one word | [languages/ibero.md](languages/ibero.md#spanish-ordinals-in-one-word) |
| A decimal count of parts | [languages/ibero.md](languages/ibero.md#a-decimal-count-of-parts) |
| Kabyle: "n" between a count and a scale noun, and the decimal marker | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#kabyle-n-between-a-count-and-a-scale-noun-and-the-decimal-marker) |
| Kabyle clock hours | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#kabyle-clock-hours) |
| A joiner prefix before a number | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#a-joiner-prefix-before-a-number) |
| Arabic: a minus word before the article | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#arabic-a-minus-word-before-the-article) |
| Arabic: the article before a two-letter number word | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#arabic-the-article-before-a-two-letter-number-word) |
| Arabic: group words and an ordinal | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#arabic-group-words-and-an-ordinal) |
| Arabic: weekday names | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#arabic-weekday-names) |
| Greek: a count before a part word of two words | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#greek-a-count-before-a-part-word-of-two-words) |
| Hebrew scale words, ordinals above ten and fractions over ten | [languages/el-ar-he-fa-kab.md](languages/el-ar-he-fa-kab.md#hebrew-scale-words-ordinals-above-ten-and-fractions-over-ten) |
| Croatian "jedna stotina" | [languages/slavic.md](languages/slavic.md#croatian-jedna-stotina) |
| Decimal digits before a part word | [languages/slavic.md](languages/slavic.md#decimal-digits-before-a-part-word) |
| Plural part words that are also ordinals | [languages/slavic.md](languages/slavic.md#plural-part-words-that-are-also-ordinals) |
| Croatian vague quantities before a scale word | [languages/slavic.md](languages/slavic.md#croatian-vague-quantities-before-a-scale-word) |
| Dutch fractions and ordinals | [languages/germanic.md](languages/germanic.md#dutch-fractions-and-ordinals) |
| West Frisian fractions and ordinals | [languages/germanic.md](languages/germanic.md#west-frisian-fractions-and-ordinals) |
| German part words with a glued count | [languages/germanic.md](languages/germanic.md#german-part-words-with-a-glued-count) |
| Norwegian part words after a cardinal | [languages/germanic.md](languages/germanic.md#norwegian-part-words-after-a-cardinal) |
| German "Halbe" after a count | [languages/germanic.md](languages/germanic.md#german-halbe-after-a-count) |
| A small count apart from the thousand | [languages/germanic.md](languages/germanic.md#a-small-count-apart-from-the-thousand) |
| A joiner before a part word | [languages/germanic.md](languages/germanic.md#a-joiner-before-a-part-word) |
| Danish «og» after a scale word | [languages/germanic.md](languages/germanic.md#danish-og-after-a-scale-word) |
| Umlauts written as ae, oe and ue | [languages/germanic.md](languages/germanic.md#umlauts-written-as-ae-oe-and-ue) |
| German grouped digit ordinals | [languages/germanic.md](languages/germanic.md#german-grouped-digit-ordinals) |
| "een paar" and "ein paar" | [languages/germanic.md](languages/germanic.md#een-paar-and-ein-paar) |
| Hungarian part words of a hundred or more | [languages/uralic-turkic.md](languages/uralic-turkic.md#hungarian-part-words-of-a-hundred-or-more) |
| A count of zero or of a thousand before a part word | [languages/uralic-turkic.md](languages/uralic-turkic.md#a-count-of-zero-or-of-a-thousand-before-a-part-word) |
| Hungarian day of the month | [languages/uralic-turkic.md](languages/uralic-turkic.md#hungarian-day-of-the-month) |
| Hungarian decimals with a hundred | [languages/uralic-turkic.md](languages/uralic-turkic.md#hungarian-decimals-with-a-hundred) |
| Turkish and Azerbaijani fractions | [languages/uralic-turkic.md](languages/uralic-turkic.md#turkish-and-azerbaijani-fractions) |
| Turkish vague quantities | [languages/uralic-turkic.md](languages/uralic-turkic.md#turkish-vague-quantities) |
| Indonesian "titik" | [languages/it-ro-eu-id.md](languages/it-ro-eu-id.md#indonesian-titik) |
| Indonesian and Malay mixed fractions | [languages/it-ro-eu-id.md](languages/it-ro-eu-id.md#indonesian-and-malay-mixed-fractions) |
| Basque part words | [languages/it-ro-eu-id.md](languages/it-ro-eu-id.md#basque-part-words) |
| A count before a larger scale noun | [number-scale.md](number-scale.md#a-count-before-a-larger-scale-noun) |
| A scale noun agrees with its count | [number-scale.md](number-scale.md#a-scale-noun-agrees-with-its-count) |
| Collectives | [number-scale.md](number-scale.md#collectives) |
| Halves of a scale noun | [number-scale.md](number-scale.md#halves-of-a-scale-noun) |
| A fraction of a scale word | [number-scale.md](number-scale.md#a-fraction-of-a-scale-word) |
| A scale noun with no count | [number-scale.md](number-scale.md#a-scale-noun-with-no-count) |
| Ranges after "entre" and "between" | [reading-rules.md](reading-rules.md#ranges-after-entre-and-between) |
| The tie-break between splits | [reading-rules.md](reading-rules.md#the-tie-break-between-splits) |
| The leftmost longest number | [reading-rules.md](reading-rules.md#the-leftmost-longest-number) |
| Decimal markers | [reading-rules.md](reading-rules.md#decimal-markers) |
| A point between digits | [reading-rules.md](reading-rules.md#a-point-between-digits) |
| The fraction part | [reading-rules.md](reading-rules.md#the-fraction-part) |
| Digits before an ordinal word | [reading-rules.md](reading-rules.md#digits-before-an-ordinal-word) |
| Ordinal scale words | [reading-rules.md](reading-rules.md#ordinal-scale-words) |
| The group mark follows CLDR, with four exceptions | [reading-rules.md](reading-rules.md#the-group-mark-follows-cldr-with-four-exceptions) |
| Percent phrases | [reading-rules.md](reading-rules.md#percent-phrases) |
| Number words that are also nouns | [reading-rules.md](reading-rules.md#number-words-that-are-also-nouns) |

---
[← Where a number starts and ends](reading-rules.md) · [Home](index.md) · [Benchmarks →](benchmarks.md)
