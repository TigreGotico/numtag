# French
<!-- agent-hint
covers: What numtag reads in French, its gold scores and its reading rules: "et" after "cent", decimals in units, ordinal suffixes, Roman numerals, the Swiss group apostrophe and the regional tens.
source: numtag/lexicon/fr-FR.json, numtag/lexicon/fr-BE.json, numtag/lexicon/fr-CH.json, tests/gold/fr-FR.jsonl
generated: no
verify: sed '/^\x60\x60\x60/d' docs/languages/fr.md | python -m doctest -o NORMALIZE_WHITESPACE /dev/stdin && PYTHONPATH=tests python -c $'import re,sys\nfrom pathlib import Path\nfrom test_gold import score_file\nrows=re.findall(r"lexicon/([\\w-]+)\\.json\\x60 \\| \\w+ \\| (\\d+) \\| (\\d+) \\|",Path(sys.argv[1]).read_text())\ngot=[(r[0],str(s.rows),str(s.correct)) for r in rows for s in [score_file(Path("tests/gold/"+r[0]+".jsonl"))]]\nbad=[r for r,g in zip(rows,got) if r!=g]\nn=len(re.findall(r"^\\|.*lexicon/",Path(sys.argv[1]).read_text(),re.M))\nprint(len(rows),"rows",n,"table rows",len(bad),"wrong",bad)\nsys.exit(1 if bad or not rows or n!=len(rows) else 0)' docs/languages/fr.md
see: it-ro-eu-id.md, ../reading-rules.md
-->

This page gives what numtag reads in French and the rules that decide how it reads French number phrases, each with examples and its source.

French has three lexicons. They read the same words: every French tag reads "septante", "huitante", "octante" and "nonante" ([Regional words](#regional-words-septante-huitante-octante-nonante)). They differ in how they write numbers, and Switzerland groups digits with an apostrophe. Belgium and Switzerland write "septante" and "nonante", and Switzerland also writes "huitante".

| Language | Tags | Lexicon | Default scale | Gold rows | Rows that pass |
|---|---|---|---|---|---|
| French (France) | `fr`, `fr-FR` and every other `fr` tag | `numtag/lexicon/fr-FR.json` | long | 206 | 204 |
| French (Belgium) | `fr-BE` | `numtag/lexicon/fr-BE.json` | long | 22 | 22 |
| French (Switzerland) | `fr-CH` | `numtag/lexicon/fr-CH.json` | long | 20 | 20 |

The gold rows are in `tests/gold/<lexicon>.jsonl`. Each row holds a sentence, the numbers in it, and the source of its reading. No native speaker has checked these lexicons or their gold rows.

```python
>>> from numtag import tag_numbers, tag_vague_quantities, spell
>>> def read(text, lang):
...     return [(m.text, m.value) for m in tag_numbers(text, lang)]
```

## Tens and units

```python
>>> read('quatre-vingt-dix-sept', 'fr')
[('quatre-vingt-dix-sept', '97')]
>>> read('nonante-sept', 'fr-BE')
[('nonante-sept', '97')]
>>> read('huitante', 'fr-CH')
[('huitante', '80')]
>>> read('septante-cinq', 'fr-CA')
[('septante-cinq', '75')]
```

## Examples from the gold rows

```python
>>> read('Elle a lu mille vingt pages.', 'fr-FR')
[('mille vingt', '1020')]
>>> read('Rendez-vous le 1er mai.', 'fr-FR')
[('1er', '1')]
>>> read('Il y a septante mille personnes dans la salle.', 'fr-BE')
[('septante mille', '70000')]
>>> read("C'est le nonantième anniversaire.", 'fr-BE')
[('nonantième', '90')]
>>> read("Le stade compte 12'500 places.", 'fr-CH')
[("12'500", '12500')]
>>> read("C'est le nonantième anniversaire.", 'fr-CH')
[('nonantième', '90')]
```

## Minus words that are no sign

French "moins" after an hour counts the minutes before that hour. TLFi, "moins", gives this use: "Dans le décompte de l'heure, précédant le nom de nombre correspondant au nombre des minutes manquant". The hour is "heure", the symbol "h", "midi" or "minuit". French "à tout le moins" means "at least", so the minus word in it is no sign either.

```python
>>> read('Il est midi moins dix.', 'fr')
[('dix', '10')]
>>> read('Il est 9h moins 10.', 'fr')
[('9', '9'), ('10', '10')]
>>> read('Il faut à tout le moins trois jours.', 'fr')
[('trois', '3')]
>>> read('Il fait moins trois degrés.', 'fr')
[('moins trois', '-3')]
```

A point right before the first digit marks decimals, so "-.5" is -0.5 in French.

```python
>>> read('-.5', 'fr')
[('-.5', '-0.5')]
```

## "et" after "cent" and "mille"

In French, "et" joins "un" to "mille" ("mille et un"), and the older "cent et un" joins it to "cent". The writer gives "cent un". The reader takes "et" after the bare word "cent" only before a one (the setting `joiner_after_hundred_one`), so "cent et un" and "cent et une" are one number, 101. "cent et deux" is two numbers, and so is "deux cent et un", which the source does not give. A one that counts the word after it is no part of the hundreds: "cent et un million" is 100 and a million, and "cent et un tiers" is one mixed number, 100 and a third (301/3), not 101 thirds.

```python
>>> read("Les Mille et Une Nuits", "fr")
[('Mille et Une', '1001')]
>>> read("Ma brochure vaut pour la pensée cent et une fois plus que celle de M. de Chateaubriand", "fr")
[('cent et une', '101')]
>>> read("mille cent et un", "fr")
[('mille cent et un', '1101')]
>>> read("cent et un millions", "fr")
[('cent et un millions', '101000000')]
>>> read("cent et deux", "fr")
[('cent', '100'), ('deux', '2')]
>>> read("deux cent et un", "fr")
[('deux cent', '200'), ('un', '1')]
>>> read("cent et un million", "fr")
[('cent', '100'), ('un million', '1000000')]
>>> read("cent et un tiers", "fr")
[('cent et un tiers', '301/3')]
```

> TLFi, CENT: "Vieilli. Cent et un. Ma brochure (...) vaut pour la pensée cent et une fois plus que celle de M. de Chateaubriand" (Lamartine, 1831); "Remarque : À part cet emploi, un n'est pas relié à cent par et."

## Decimals in units and tenths

French and Galician school maths read a decimal as a whole number in units and a fraction of a power of ten. The lexicon word list `decimal_unit_word` ("unité(s)", "unidade(s)") names the unit word. It joins a whole number to what follows only when a fraction of a power of ten follows ("dixièmes", "centièmes", "milésimas"), with the conjunction between them or not. So "deux unités et quinze centièmes" is 2.15 and "dezaseis unidades e setecentas vinte e cinco milésimas" is 16.725. "zéro unité et cinq dixièmes" is 0.5 by the same pattern (no quote for 0,x). The word is no decimal marker: "deux unités et quatre boîtes" is 2 and 4, a bare number or a fraction that is no power of ten ("deux cinquièmes") after it gives no decimal, and "deux unités" alone reads 2.

> Eduscol, fiche d'intervention CM2 (Papers: Languages/Romance/French/eduscol_cm2_2026_fiche_nombres_dictes_decimaux.pdf), p. 4: "il ne dit pas « deux virgule quinze », mais « deux unités et quinze centièmes »"

> Xunta de Galicia, «Números racionais», unidade 8, sec. 1.1 (Papers: Languages/Iberian/Galician/xunta_edu_matematicas_unidade8_numeros_racionais_decimais.pdf): "Exemplo: 16,725 → dezaseis unidades e setecentas vinte e cinco milésimas."

```python
>>> read("Mesure : deux unités et quinze centièmes.", "fr-FR")
[('deux unités et quinze centièmes', '2.15')]
>>> read("Dezaseis unidades e setecentas vinte e cinco milésimas.", "gl")
[('Dezaseis unidades e setecentas vinte e cinco milésimas', '16.725')]
```

## Ordinal suffixes

A number in E notation ("1e5", "2,5e-3") is no number of the reader. Its "e" is no ordinal suffix, so "1e5" is not the 1st, and its digits are no count.

```python
>>> read("1e5", "fr")
[]
>>> read("le 2e jour", "fr")
[('2e', '2')]
```

A suffix that abbreviates one ordinal follows only its number. French "er" and "re" abbreviate "premier" and "première", and "d", "de", "nd" and "nde" abbreviate "second" and "seconde". So "3er" is 3 and a word. The suffixes "d", "de", "ds" and "des" read only in lower case (`cased`), so "2D", two dimensions, is no ordinal. A plural takes an "s" ("1ers", "2es"), and the raised letters may be modifier letters ("2ᵉ", "1ᵉʳ").

```python
>>> read("les 1ers et 2es Jeux, la 2de et la 2nde partie", "fr")
[('1ers', '1'), ('2es', '2'), ('2de', '2'), ('2nde', '2')]
>>> read("le 1ᵉʳ mai et le 2ᵉ jour", "fr")
[('1ᵉʳ', '1'), ('2ᵉ', '2')]
>>> read("un 3er essai en 2D", "fr")
[('un', '1'), ('3', '3'), ('2', '2')]
```

> Académie française, Dire, ne pas dire, "Abréviations des adjectifs numéraux": "Rappelons donc que premier et première s’abrègent en 1er et 1re, que second et seconde s’abrègent en 2d et 2de, et que toutes les autres formes s’abrègent en e : 3e, 5e, 100e, etc."

> Office québécois de la langue française, Banque de dépannage linguistique, "Abréviation de l’adjectif ordinal": "Lorsque l’énoncé est écrit entièrement en capitales (par exemple dans un sous-titre) : la ou les lettres supérieures restent en minuscules.": the suffix of second is lower case, so "2D" (two dimensions) is no ordinal.

## Grouped digit ordinals

A digit ordinal takes its suffix on the last group, and the suffix marks the whole number. "10 000e" is the ten-thousandth, with a space, a no-break space or the group mark of the locale between the groups. A group of other than three digits starts another number. The rule is the same in every language with an ordinal suffix, such as Russian "-й".

```python
>>> read("le 10 000e visiteur", "fr-FR")
[('10 000e', '10000')]
>>> read("10 000-й посетитель", "ru")
[('10 000-й', '10000')]
>>> read("page 10 2e ligne", "fr-FR")
[('10', '10'), ('2e', '2')]
```

> Vikidia, "Vikidia:10 000e article": "c'est donc bien Fusée qui est le 10 000ème article".

## Roman numerals with a suffix

French writes the same suffixes after a Roman numeral (setting `roman_ordinal_suffix`). The numeral is in upper case and the suffix in lower case, and the word is one ordinal with the gender of its suffix. The suffix keeps its limits, so "Vers" and "Ver" (V and "er") are no ordinal. A single letter is I, V or X, so "Le", "De" and "Me" are no ordinal either.

A single-letter numeral with a suffix is sure only with a cue: a series noun before or after it ("au Xe siècle", "la Ve République"), a title-case name before it ("François Ier") or a regnal title and a name. With no cue it is an ordinal with a low score, as "Ire" is also "ire", anger. A word on the `roman_word` list, or one whose numeral is on it, reads only with a series noun or a regnal cue, as "Xe" is the symbol of xenon and "Cie" the abbreviation of "compagnie". So "le XLe chapitre" reads 40, and "MMe" alone reads nothing. No mark stands between digits and a French suffix, so "2.d", part d of figure 2, is no ordinal.

```python
>>> read("au XXe siècle, sous la Ve République", "fr")
[('XXe', '20'), ('Ve', '5')]
>>> [(m.text, m.value, m.kind.value, m.gender) for m in tag_numbers("François Ier et la IIde République", "fr")]
[('Ier', '1', 'ordinal', 'masculine'), ('IIde', '2', 'ordinal', 'feminine')]
>>> read("Vers midi, Me Durand est parti.", "fr")
[]
>>> [(m.text, m.confidence) for m in tag_numbers("Ire et colère le saisirent.", "fr")]
[('Ire', 0.4)]
>>> read("Le xénon (Xe) est un gaz rare. Le Xe arrondissement.", "fr")
[('un', '1'), ('Xe', '10')]
>>> read("Voir la figure 2.d", "fr")
[('2', '2')]
```

> Office québécois de la langue française, Banque de dépannage linguistique, "Abréviation de l’adjectif ordinal": "Pour abréger les adjectifs ordinaux, on fait suivre un chiffre arabe ou romain d’une, de deux ou de trois lettres minuscules surélevées qui correspondent aux lettres finales des adjectifs."

## A name before a large Roman numeral

A title-case word before an upper-case Roman numeral makes it an ordinal only below 100. Regnal numbers stay below 100: the House of Reuss, which numbered every man Heinrich, reached Heinrich LXXIII. A numeral of 100 or more after a name is a year, a code or an abbreviation, so it is a cardinal with a low score. A regnal title before the name and a series noun still make it an ordinal. French "DC" is the postal symbol of the District of Columbia, so it reads only after a strong cue, as in English.

```python
>>> read("Louis XIV et Jean XXIII", "fr")
[('XIV', '14'), ('XXIII', '23')]
>>> [(m.text, m.kind.value, m.confidence) for m in tag_numbers("Ce DIV", "fr")]
[('DIV', 'cardinal', 0.4)]
>>> read("Il habite à Washington DC.", "fr")
[]
```

A hyphenated given name is one title-case word before the numeral, so "Jean-Paul II" reads like "Élisabeth II".

```python
>>> read("Jean-Paul II et Élisabeth II", "fr")
[('II', '2'), ('II', '2')]
>>> [(m.text, m.kind.value) for m in tag_numbers("le pape Jean-Paul I", "fr")]
[('I', 'ordinal')]
```

Source: structural, no external source decides the bound. Wikipedia, "Imperial County of Reuss", lists "Henry LXXII" and "Henry LXXIII" among the princes, so 100 keeps the regnal numbers in that list a cue. The "DC" entry of `roman_word` in `fr-FR.json` cites Wiktionnaire.

## The group apostrophe in Swiss French

Swiss French writes the group apostrophe both as "'" (U+0027) and as "’" (U+2019). CLDR gives only "'" for fr-CH, so the second form is the setting `group_mark_forms`. A group mark other than ".", "," and a space joins digits only before a group of exactly three. So "9’58", a time or a score, is two numbers.

```python
>>> read("1’234.50 et 1'234.50", "fr-CH")
[('1’234.50', '1234.5'), ("1'234.50", '1234.5')]
>>> read("en 9’58 et 3'45", "fr-CH")
[('9', '9'), ('58', '58'), ('3', '3'), ('45', '45')]
```

> "Subdivision par une apostrophe en groupes de trois pour les nombres ayant plus de quatre chiffres avant la virgule", with the examples "1'234’567" and "Un montant de 10’000 francs a été alloué." (U+2019), and "10'000.00" (U+0027) in a table: Swiss French text writes the group apostrophe both as U+0027 and as U+2019.

Source: educa.ch, "Guide linguistique", November 2023, quoted in the `group_mark_forms` setting of `fr-CH.json`.

## Regional words: "septante", "huitante", "octante", "nonante"

French says 70, 80 and 90 in two ways: "soixante-dix", "quatre-vingts" and "quatre-vingt-dix" in France and Quebec, and "septante", "huitante" or "octante", and "nonante" in Belgium, Switzerland and other places. The regional words name no other thing, so every French tag reads them, and at the full score. The score tells how sure numtag is that the words are a number. It does not tell where people say them. The ordinals "septantième", "huitantième", "octantième" and "nonantième" read the same way.

```python
>>> read("Il a septante ans et elle nonante.", "fr-FR")
[('septante', '70'), ('nonante', '90')]
>>> read("nonante et un", "fr-CA")
[('nonante et un', '91')]
>>> read("Condorcet fait revivre les mots de septante, octante, nonante.", "fr")
[('septante', '70'), ('octante', '80'), ('nonante', '90')]
>>> read("Il y a huitante-deux personnes.", "fr-BE")
[('huitante-deux', '82')]
>>> [(m.text, m.confidence) for m in tag_numbers("Elle a eu son bac en nonante.", "fr-FR")]
[('nonante', 1.0)]
```

> Académie française, Questions de langue, "Septante, octante, nonante" (https://www.dictionnaire-academie.fr/article/QDL078): "ils restent connus dans l’usage parlé de nombreuses régions de l’Est et du Midi de la France, ainsi qu’en Acadie."; "Rien n’interdit de les employer, mais par rapport à l’usage courant en France, ils sont perçus comme régionaux ou vieillis."

The writer of each region keeps its own words: `spell("70", "fr-FR")` writes "soixante-dix", and `spell("70", "fr-BE")` writes "septante".

```python
>>> from numtag import spell
>>> [spell("70", lang)[0].text for lang in ("fr-FR", "fr-CA", "fr-BE", "fr-CH")]
['soixante-dix', 'soixante-dix', 'septante', 'septante']
>>> [spell("80", lang)[0].text for lang in ("fr-FR", "fr-BE", "fr-CH")]
['quatre-vingts', 'quatre-vingts', 'huitante']
```

## An ordinal after "un"

After an article, a word that is both a part word and an ordinal takes its meaning from the word after it. Before its noun it is the ordinal: "un sixième album" is a sixth album. Before "de" or a comparison it is the fraction: "un cinquième des dons". The fraction also stays at the end of the clause. The setting `partitive` has the words that keep the fraction. An ordinal read this way has the score 0.4, so a verb that the list does not have, as in "un cinquième refuse", gives the ordinal at that score.

```python
>>> read('enregistrer un sixième album', 'fr'), read('un cinquième des dons', 'fr')
([('un', '1'), ('sixième', '6')], [('un cinquième', '0.2')])
```

> TLFi, «cinquième»: "Adj. numéral ordinal. Qui occupe le rang marqué par le nombre cinq"

## A count over an ordinal denominator

A French denominator above ten is the ordinal. After a count above one, the plural ordinal gives the parts, so "trois vingt-cinquièmes" is 3/25. After "un", "une" or "1", the singular ordinal gives one part only when the words end there or punctuation follows, and this reading has the confidence 0.4. The words "le", "la" and "l" before an ordinal (the setting `ordinal_article`) and a noun after it keep the rank. The named denominators ("demi", "tiers", "quart", "dixième", "vingtième", "centième") keep their sure readings. Before "de", "un onzième" still reads as 1 and the 11th, which is a known gap (numtag#687).

```python
>>> read("trois vingt-cinquièmes", "fr")
[('trois vingt-cinquièmes', '0.12')]
>>> read("un vingt et unième", "fr")
[('un vingt et unième', '1/21')]
>>> read("le vingt et unième siècle", "fr")
[('vingt et unième', '21')]
```

> OQLF, Banque de dépannage linguistique 25138, «Écriture des fractions» (Papers/Languages/Romance/French/oqlf_bdl_25138_ecriture_fractions.html): "un trois-centième (1/300)"; "le trois centième candidat (300e)"

## The scale

The three French lexicons use the long scale. Pass `scale="short"` to read the large scale words in the other scale. Read [../number-scale.md](../number-scale.md).

> [...] TLFi, BILLION: "B. — Un million de millions (10^12)." [...]

[../known-defects.md](../known-defects.md) lists wrong French readings and spellings, with their issues. The list is not complete.

---
[← Iberian languages and Occitan](ibero.md) · [Home](../index.md) · [Italian, Romanian, Basque, Indonesian and Malay →](it-ro-eu-id.md)
