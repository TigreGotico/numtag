# The lexicon format

<!-- agent-hint
covers: The format of a lexicon JSON file: every key with its type, its default and what the engine does with it, and the version, schema and revision rules.
source: numtag/lexicon/__init__.py:load, numtag/lexicon/__init__.py:revision, numtag/lexicon.schema.json, tests/test_lexicon_format.py
generated: no
verify: for k in $(grep -oP '^ +"\K[a-z_]+(?=": \{"properties")' numtag/lexicon.schema.json); do grep -qF "$k" docs/lexicon-format.md || exit 1; done
see: adding-a-language.md, design.md
-->

A lexicon is one JSON file that holds the words and the settings of one language. This page defines the format for a person who writes a second interpreter of it, in another language or on another runtime. It gives every key with its type, its default and what the engine does with it. The file `numtag/lexicon.schema.json` holds the same keys as a JSON Schema. [adding-a-language.md](adding-a-language.md) tells how to write a lexicon and where its sources come from.

The engine has no code for a language. A language that needs new behaviour gets a new key or a new role here.

## The file

A file is a JSON object with these keys.

| Key | Content |
|---|---|
| `format_version` | The integer `65`. Required. |
| `extends` | The name of a base lexicon. Optional. |
| `settings` | An object. Each key is a setting, and each value is `{"value": ..., "source": ...}`. |
| `words` | An object. Each key is a word list, and each value is `{"value": [...], "source": ...}`. |
| `inflection` | An object. Each key is the name of a class of suffixes. Optional. |
| `entries` | A list of word entries. |
| `writer` | An object that tells how to write a number as words. Optional. Read [The writer block](#the-writer-block). |

A file with no `extends` that reads numbers holds `settings`, `words` and `entries`. It holds every setting and word list that this page marks as required. A file with `extends` holds only what differs from its base. It gets the `writer` block of its base, merged key by key with its own. Its `rulesets` merge by name: a rule set of the file replaces the rule set of the base with the same name, and the other rule sets of the base stay. The loader checks the merged block as one writer block. A `writer` of `null` drops the writer of the base, for a lexicon that its base writer does not speak.

### Version and refusal

The loader reads `format_version` first. It reads only version 65. It refuses a file with another version, or with none, and the error names the lexicon, the version of the file and the version that the loader reads. It also refuses a key that it does not read, and the error names the key and the place: the lexicon, a section, a setting, a word list, an inflection class or an entry. An entry holds only the keys that the loader reads for its role, so a key of another role is refused too.

A change to this format adds a key, a role or a value, or changes what a key does. Such a change raises `format_version` by one. The same commit changes the schema, the loader, this page and a test, and moves every lexicon to the new version. The loader reads one version only.

### Base lexicons

The loader reads the base first, then the file. A setting or a word list of the file replaces the one of the base. An inflection class of the file replaces the class with the same name. An entry replaces the entry of the base with the same `word`, `role` and `plural`, and an entry with no match goes at the end of the list. The base can have a base of its own. The loader checks the version and the keys of each file on its own.

### Writer-only lexicons

A file with no `extends` and no `words` is a writer-only lexicon. It holds `format_version`, `settings` and a `writer` block, and no other key. Its settings are `scale`, `decimal_mark` and `group_mark`. Each of the three is required, and no other setting is permitted. `spell` reads `scale`. The two marks tell how the language writes digits. The loader refuses each other key and each other setting by name, a missing setting, and a missing or `null` writer block.

A writer-only lexicon writes numbers and reads none. `tag_numbers`, `numbers_to_digits` and `tag_vague_quantities` raise `UnsupportedLanguageError` for it, and the message says that the lexicon holds a writer only. `languages()` does not list it, `writer_languages()` lists it, and `capabilities(lang)` gives `reader` False. No lexicon extends a writer-only lexicon. `python scripts/writer_rbnf.py` writes each writer-only lexicon from the CLDR RBNF file `scripts/cldr/<lang>.xml` ([The writer block](#the-writer-block)).

### Revision

`numtag.revision(lang)` returns the revision of the lexicon that a language tag reads: the sha256, as 64 lower-case hex digits, of the document that the loader reads. The document is the file, or, for a file with `extends`, the merged document with the keys `format_version`, `settings`, `words`, `inflection`, `entries` and, when a file of the chain has one, `writer`. It is written as canonical JSON: sorted keys, `,` and `:` with no spaces, non-ASCII characters as UTF-8. The revision changes when any word, setting or source changes, and when the base of the lexicon changes. A consumer that records which rules it ran with adds the revision to its own.

## Settings

A setting holds a `value` and a `source`. A setting with no default is required in a file with no `extends` and with `words`. A setting with a default may be left out, and the engine then uses the default.

| Setting | Type | Default | What the engine does | Example |
|---|---|---|---|---|
| `article_after_noun` | boolean | `false` | The article follows its noun ("etxe bat"), so it is weak after a word. | eu: `true` |
| `bare_hundred_after_scale` | boolean | `false` | A hundred word after a group of a hundred or more starts the next group ("tusind hundrede" is 1100). | de: `true` |
| `bare_noun_counts_one` | boolean | `false` | A singular collective or fraction noun alone counts one ("дюжина яиц"). | tr: `true` |
| `bidi_controls` | boolean | `false` | Directional marks and embedding controls read as spaces. | ar: `true` |
| `cardinal_count_top` | integer | `3` | The largest scale exponent whose cardinal counts a larger scale word. With `3`, "mil e quinhentos milhões" is 1500 × 10^6. With `5`, a cardinal up to the 10^5 scale word also counts a larger one: hi "एक लाख खरब" is 10^5 × 10^11. | hi: `5` |
| `clitic_min_rest` | integer | `1` | The fewest letters that a word keeps after a one-letter prefix of `clitic_prefix` comes off. A longer prefix, as the article, leaves any number word, but a word that keeps fewer letters than this reads only inside a longer number (ar "الست" alone is no six). | ar: `3` |
| `prefix_mark_before_digits` | string | `""` | The mark that `numbers_to_digits` writes between a word of `clitic_prefix` and the digits, so the prefix stays in the text ("בשש" is "ב-6"). With no mark, the prefix goes with the number word. | he: `"-"` |
| `clock_half` | boolean | `false` | A half right before a number names the half hour before that hour ("halb drei" is 2:30), so the half is no number of its own. | de: `true` |
| `comma_between_classes` | boolean | required | A comma after a scale word may link two classes of one number ("dois milhões, duzentos e trinta e seis mil"). | pt-PT: `true` |
| `compound_parts_by_role` | boolean | `false` | A compound splits only into words with a role inside a cardinal or an ordinal, and the joiners ("petin\|dvajset" is no split). | ru: `true` |
| `compound_shared_letter` | boolean | `false` | Two parts of a compound share a doubled letter ("ettusen" is "ett" and "tusen"). | sv: `true` |
| `compound_at_word_chars` | boolean | `false` | A word that holds a character of `word_chars`, and that is no number word, reads as its pieces when each piece is a number word and the pieces make one number: "یک‌میلیون" is "یک میلیون". | fa: `true` |
| `zero_counts_parts` | boolean | `false` | A part word after the word for zero is a fraction of value 0 when the words end there: "صفر سوم" is zero thirds. | el, fa, he: `true` |
| `alternative_decimal_mark` | string | `""` | A second mark that reads as a decimal mark before one or two digits, only when a scale word, a percent phrase, a percent sign or a currency sign stands with the number: "55,5 مليار". A bare "5,6" is not read. | ar: `","` |
| `compound_words` | boolean | `false` | Number words are written together as one word ("zweihundert", "kaksikymmentäviisi"). The tokenizer splits such a word into the chain of number words it is made of. | de: `true` |
| `default_case` | object | `{}` | The case that `spell` writes for each form when the call names no case: a key is a form (`cardinal`, `ordinal`, `year`), and a value is a case of that form in the writer block. A year or a digit string with no form of its own takes the case of the cardinal. A `case` argument replaces it. The reader does not read it. | arz: `{"cardinal": "genitive"}` |
| `decimal_fraction` | boolean | `false` | After a decimal marker, a numerator and a power-of-ten denominator give the decimals ("öt egész két tized" is 5.2). | hu: `true` |
| `decimal_fractions` | boolean | `false` | After a decimal marker, a fraction whose denominator is a power of ten gives the decimals ("две целых пять десятых"). | ru: `true` |
| `decimal_mark` | string | required | The mark before the decimals of a digit string. | pt-PT: `","` |
| `denominator_suffix_joiner` | string | `""` | The letters that stand for the joiner inside a cardinal that is one word with a suffix of `denominator_suffix`: in "treintaidosavos" the letter "i" is the joiner "y". | es: `"i"` |
| `digit_grouping` | string | `"thousands"` | `"thousands"`: after the first group, every group holds three digits ("100,000"). `"indian"`: a digit string may also hold one group of three digits at the end and groups of two before it ("1,00,000", "12,34,56,789"). A digit string with another grouping ("1,0,00") is no number. | hi: `"indian"` |
| `dot_ordinal` | boolean | `false` | A period right after a digit string makes it an ordinal when a lower-case word or a digit follows ("a 2. emelet"). | fi: `true` |
| `dotted_i` | boolean | `false` | The letters I and İ are two letters with the lower-case forms ı and i. | tr: `true` |
| `fold_marks` | `true` or `false` or `"unmarked"` | `false` | Combining marks belong to the word they follow and are ignored on lookup. `"unmarked"`: only a word written with no mark at all is read without marks (el "εκτός" stays apart from "έκτος"). | ar: `true` |
| `fraction_after_scale` | boolean | `false` | A fraction word after a scale word takes a part of it ("milioi erdi bat" is 500000, "hiru milioi laurden" 750000). | eu: `true` |
| `whole_count_before_part` | boolean | `false` | A count of zero, or of 1000 or more, in words counts the parts of the part word after it (fi "tuhat yksi kolmasosaa" is 1001/3). A part word that is also a `half` takes such a count only where the words end. | ar, bg, cs, da, de, et, eu, fi, hr, hu, lb, nb, nn, sk, sl, sv: `true` |
| `part_word_ends_phrase` | boolean | `false` | A part word after a count is the denominator only where the words end. Two kinds of part word have this. A bare singular one, after a count of 100 or more: "مئة ألف ثلث" is 100000/3, and "مئة ألف ثلث المبلغ" is 100000 and a third of the amount. A plural one that is no ordinal form is counted only by a count that ends in 3 to 10, in each place: "ألف وعشرة أخماس" is 1010/5, and "ألفين أثمان الكتب" is 2000 and the prices of the books. With `fraction_agreement` a part word that agrees with its count is counted in each place: "сто хилядни от секундата" is 0.1. A denominator of its own, as in "مئة جزء من ألف", keeps the count. A plural one that is also an ordinal form, with no joiner before it: "сто пети" is 100/5 at a low confidence, and "сто пети ред" is the 105th. After a ten the ordinal stays in each place ("двайсет пети"). | ar, bg: `true` |
| `small_count_apart_counts_parts` | boolean | `false` | With `whole_count_before_part`: a count below 100 that a space sets apart from the thousand before it, with no joiner, counts the parts alone (sv "två tusen tre hundradelar" is 2000 and 3/100). | cs, da, de, lb, nb, nn, sl, sv: `true` |
| `fraction_agreement` | boolean | `true` | A denominator after a numerator above one takes its plural form ("dois terços"). `false` where it keeps one form ("két harmad"). | hu: `false` |
| `fraction_one_ending_is_singular` | boolean | `false` | With `fraction_agreement`: a count that ends in one but not in eleven takes the singular part word ("двадцать одна вторая" is 21/2). | ru: `true` |
| `fraction_words_kept` | boolean | `false` | `numbers_to_digits` writes the counts of a fraction in digits and keeps its fraction words ("dois e meio" is "2 e meio"). With `false` it writes the value ("one third" is "0.3333333333333333"). | pt-PT: `true` |
| `ordinal_composes_by_place` | boolean | `false` | A plural ordinal that the count and the ordinal word compose is the ordinal, not a fraction: the count must end above the place of the ordinal word, and a ten word before a unit composes none ("двадцать третьих" is the 23rd, "десять третьих" is 10/3, "пять десятых" is 5/10). | ru: `true` |
| `spaced_count_names_parts` | boolean | `false` | Number words are written together, so a count below a thousand that a space sets apart from a part word is its numerator, `nul` included: the fraction wins over one ordinal of the same words ("trije hûndertste" is 3/100, "trijehûndertste" is 300th). A count of a thousand or more still composes ("tûzen fyfte" is 1005th, "alvehûndert fyfte" 1105th). A hundred, a joiner, a count and a part word are a mixed number ("hûndert en trije fjirde" is 100 3/4). A word that names no part keeps the ordinal ("tweintich earste" is 21st). After an `ordinal_article` word the ordinal also stays ("de tweintich tredde" is 23rd). | fy, nl: `true` |
| `fraction_of_scale` | boolean | `false` | A fraction before "de" and a scale noun takes that part of it ("um quarto de milhão" is 250000). | pt-PT: `true` |
| `glued_denominator_alone` | boolean | `false` | With `glued_denominators`: the glued part word with no number before it is one part of the product ("háromszázad" is 1/300). `false` where it names no number. | de: `true` |
| `glued_denominator_alone_ambiguous` | boolean | `false` | With `glued_denominator_alone`: the lone reading has a second meaning, the count of parts, and has the [confidence of a homograph](confidence-and-homographs.md), 0.4. | de: `true` |
| `glued_denominators` | boolean | `false` | A count glued to the part word of a hundred or more multiplies it, as it multiplies the scale word ("kétszázad" is 1/200, as "kétszáz" is 200). | de: `true` |
| `spaced_denominator_counts` | boolean | `false` | With `glued_denominators`: the count of ten, a hundred or a thousand that multiplies the part word stands apart from it ("dez milésimas" is 1/10000 after a numerator, "unha dez milésima"). The compound reading replaces a plain one that ends at the same singular part word: cs "tři sto tisící" is 3/100000, not 300/1000. After a plural part noun the plain reading stays: gl "trescentas dez milésimas" and cs "tři sta tisícin" are 310/1000 and 300/1000. | gl, cs: `true` |
| `group_mark_forms` | string | `""` | Other characters that group digits as `group_mark` does, and read as it ("1’234" is "1'234"). Whatever the mark, a form joins digits only before a group of exactly three. | fr-CH: `"’"` |
| `group_mark` | string | required | The mark that groups the digits of a digit string. A mark other than "." or "," also stands between digits. It joins digits only before a group of exactly three: "9'58" is 9 and 58. | pt-PT: `"."` |
| `and_a_half_digit_limit` | integer | `0` | The most digits of a whole number that takes the words of `and_a_half`. Longer digits and 0 take none: with `2`, sr "3 i po sata" is 3.5 and "451 и по збиркама" is 451. `0` sets no limit. | sr: `2` |
| `half_of_scale` | boolean | `false` | A half after any scale word is half of that scale ("אלף וחצי" is 1500). With `last_place_abbreviated`, a half after a hundred is half a hundred too, and one after a `collective` is half of it (vi "một trăm rưỡi" is 150, "một chục rưỡi" is 15). | ar: `true` |
| `hundred_counts_below_thousand` | boolean | `false` | A hundred multiplier takes no count of a thousand or more ("dvou tisíc sta" is 2100). | ru: `true` |
| `inflection_position` | `"every"` or `"last"` | `"every"` | Where a suffix of an `inflection` class closes the number. `every`: on any word of a number. `last`: only on the last word, so a form with a suffix ends the number. | hu: `"last"` |
| `inverted_tens` | `null` or `"required"` or `"optional"` or `"never"` | none | A unit, then the joiner as this policy says, then a round ten, all parts of one compound word ("petindvajset", "pětadvacet"). `null` reads no such compound. | cs: `"optional"` |
| `decimal_marker_glued` | boolean | `false` | A word of `decimal_marker` reads only inside one word with the number words beside it. | ko: `true`, so "삼점일사" is 3.14 and "십 점 이십 점" is two scores |
| `joiner_after_decimal_marker` | `"required"` or `"optional"` or `"never"` | `"never"` | Where the joiner may stand after a decimal marker ("две цяло и пет"). | ru: `"optional"` |
| `joiner_after_hundred` | `"required"` or `"optional"` or `"never"` | required | The same, after the hundreds ("cento e vinte", "one hundred and twenty"). | pt-PT: `"required"` |
| `joiner_after_hundred_one` | boolean | `false` | The joiner stands between a hundred word with no count and a one that starts no longer number, whatever `joiner_after_hundred` says: "cent et un" is 101, and "cent et deux" and "deux cent et un" are two numbers. A one that counts the word after it is no part of the hundreds: "cent et un million" is 100 and a million. | fr-FR: `true` |
| `half_unit_hyphen` | boolean | `false` | A word of `half_unit` right after a half word and a hyphen is the unit that the half measures: "une demi-heure" is 0.5. With `false`, the two words are one compound noun, and no number is read: "meio-dia". | fr-FR: `true` |
| `joiner_before_half` | `"required"` or `"optional"` or `"never"` | `"required"` | Where the joiner may stand before a half or a fraction after a whole ("dua setengah", "two and a half"). | id: `"never"` |
| `joiner_before_last_group` | `"required"` or `"optional"` or `"never"` | required | The same, before a last group below a hundred or a round hundred. Where it is `required`, "mil duzentos" is two numbers. | pt-PT: `"required"` |
| `joiner_before_round_hundred` | boolean | required | A round hundred may follow the joiner after a thousand, so "mil e quinhentos" counts a larger scale noun. | pt-PT: `true` |
| `joiner_between_groups` | `"required"` or `"optional"` or `"never"` | required | The same, between two classes of one number ("mil e duzentos"). | pt-PT: `"optional"` |
| `joiner_glued_one` | boolean | `false` | The joiner and a one, glued to a hundred word or a thousand word and closing the word, are part of the number whatever the `joiner_*` settings say: "hundertundeinen" is 101 and "tausendundeine" is 1001. A joiner with a space beside it follows the `joiner_*` settings, and "hundertundeinundzwanzig" or "hundertundzwei" read no such number. | de: `true` |
| `joiner_marks_gap` | boolean | `false` | The joiner stands where a place is empty, and only there: zh "一百零五" is 105, and "一百五" is no 105. Two terms in a row (a digit with its place word) whose places differ by more than one need a joiner between them. A place word above every place before it multiplies those terms ("十二万" is 12 × 10^4). | zh: `true` |
| `last_place_abbreviated` | boolean | `false` | A lone digit right after a place word of 100 or more, with no joiner, takes the next lower place: zh "一百五" is 150, "五万五" is 55000 and "一万一千五" is 11500. "一百零五" stays 105. With `word_spaces` `false`, a space before the digit starts a new number. | zh, vi: `true` |
| `joiner_tens_units` | `"required"` or `"optional"` or `"never"` | required | Where the joiner word stands between a ten and a unit ("vinte e um", "twenty-one"). `required`, `optional` or `never`. | pt-PT: `"required"` |
| `joiner_thousand_hundreds` | boolean | `false` | With `joiner_thousand_one_only`: the joiner also stands between the thousands and a group of hundreds ("mil y quinientos"), except after a range cue, where it joins the two limits. | es: `true` |
| `joiner_thousand_one_only` | boolean | `false` | The joiner between two groups stands only between a thousand and a one ("mil y una"). Before any other group the parts are two numbers. | es: `true` |
| `joiner_unit_ten` | `"required"` or `"optional"` or `"never"` | `"required"` | The joiner between a unit and the ten after it ("und" in "einundzwanzig"). | de: `"required"` |
| `kept_marks` | string | `""` | Marks that are part of a letter and stay when `fold_marks` removes the others (the hamza of ar "أ"). | ar: `"ٕٓٔ"` |
| `letter_folds` | object | `{}` | Letters that read as another letter on lookup. Each key is replaced by its value (fa "ي" as "ی"). | ar: `{"ى": "ي", "ة": "ه", "ـ": "", "ٱ": "ا"}` |
| `native_digits` | object or null | none | The digits and digit marks of the script. `digits` lists runs of ten digits, from zero up, each read as the ASCII digit. `decimal_mark` and `group_mark` are the native marks, read as the `decimal_mark` and `group_mark` settings. `null` reads ASCII digits only. | ar: `{"digits": ["٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹"], "decimal_mark": "٫", "group_mark": "٬"}` |
| `part_noun_skips_ordinals` | list of strings | `[]` | Ordinal values that stay ordinals before a `part_noun` word: in hi, "पहला भाग" is the first part and "दूसरा भाग" the second part, not 1/2. | hi: `["1", "2"]` |
| `one_before_ordinal_scale_is_fraction` | boolean | `true` | A count of one before an ordinal scale word makes a fraction ("um milésimo"). | de: `false` |
| `scale_ordinal_after_count` | boolean | `false` | An ordinal scale word stands right after a count with no joiner, although the joiner is required before a unit ordinal: "دو میلیونم" is 2000000th. A word that is also a denominator stays a fraction ("دو هزارم" is 2/1000). With `ordinal_style` `every_word`, a count and a scale ordinal, or a scale ordinal alone, may follow a scale ordinal that is larger: "οκτώ εκατομμυριοστός εξακόσια εβδομήντα δύο χιλιοστός" is 8672000th, and a count of more than one group before a scale ordinal is that count ("τρεις χιλιάδες εκατόν πενήντα εννέα τρισεκατομμυριοστός"). | fa, el: `true` |
| `ordinal_form_part_takes_no_digits` | boolean | `false` | A plural part word that is also a plural ordinal form takes no count in digits: "3 пятых класса" is three fifth-grade classes. A fraction in digits is written "3/5". | nl, ru: `true` |
| `ordinal_joiner_by_place` | boolean | `false` | The joiner before an ordinal word stands where it stands before the cardinal word in that place, and none stands before a scale ordinal: "tjue og tredje" is 20 and 3rd, "hundre og femte" is 105th. | de: `true` |
| `ordinal_style` | `"every_word"` or `"first_word"` or `"last_word"` or `"tail_words"` | required | Which words of a multi-word ordinal are ordinal. `every_word`: each ("vigésimo primeiro"). `last_word`: only the last ("twenty-first"). `first_word`: the first ordinal unit, then a teen word or the joiner and a cardinal ten (ar "الحادي عشر"). `tail_words`: every word after the cardinal part (cs "dva tisíce dvacátý třetí"). | pt-PT: `"every_word"` |
| `ordinal_suffix_marks` | list of strings | `["", "."]` | The marks that may stand between digits and an ordinal suffix ("." in "1.º"). The marks of `ordinal_suffix_mark` join this list. | nl, fr-FR: `[""]` |
| `part_after_joiner_needs_article` | boolean | `false` | A part word after the joiner takes an article: "six and a quarter", never "six and quarter". "forty and eighth" is 40 and 8th. | en: `true` |
| `part_glued_to_whole` | boolean | `false` | A fraction below one, with its own count, glued to the whole number before it adds to it ("zweieinviertel" is 2.25). | de: `true` |
| `percent_phrase_is_no_number` | boolean | `false` | A percent phrase names the percent sign with no number before it too: "tanto por ciento" holds no 100. | es: `true` |
| `period_ordinal_free_digits` | integer | `0` | With `period_ordinals`: a number of at most this many digits needs no [cue](#context-cues) ("3. Platz"). | de: `3` |
| `period_ordinal_lowercase` | boolean | `false` | With `period_ordinals`: a lower-case word after the period is a cue ("17. mai"). | da: `true` |
| `period_ordinals` | boolean | `false` | A period after digits makes an ordinal ("am 3. Mai") when a cue shows it: a word of `period_ordinal_before` before the digits, with `period_ordinal_lowercase` any lower-case word after the period, or a number of at most `period_ordinal_free_digits` digits. | de: `true` |
| `plural_scale_needs_count` | boolean | required | A plural scale word with no count names no number ("milhões de pessoas"). | pt-PT: `true` |
| `point_decimal` | boolean | `false` | An hour and minutes written with a point are a decimal unless a clock word stands beside them. Elsewhere only an hour of "0" is one. | es: `true` |
| `roman_ordinal_suffix` | boolean | `false` | An ordinal suffix of the language in lower case, glued to an upper-case Roman numeral, makes the word one ordinal ("XIXe", "Ier"). The suffix keeps its `after` and `cased` limits, a single letter is I, V or X. A single-letter numeral with a suffix is sure only with a cue: a series noun before or after it, a title-case name before it or a regnal title and a name. With no cue it has the confidence of a homograph ("Ire"). A word whose whole or whose numeral is in `roman_word` ("Xe", "XLe", "MMe") reads only with a series noun or a regnal cue ("le XLe chapitre"). | fr-FR: `true` |
| `roman_pronoun_letters` | boolean | `false` | "I" is a pronoun. A series noun before a single letter or a numeral that is also a word then counts only in title case ("Part I", not "the part I like"). | en: `true` |
| `roman_title_case_cue` | boolean | `true` | A title-case word before a Roman numeral below 100 is a cue ("Luís XIV"). A numeral of 100 or more after it is no ordinal ("Total MDCC"). `false` where every noun is in title case ("Größe XIV"). | de: `false` |
| `scale` | `"long"` or `"short"` | required | The scale of a scale word when the call names none: `short` makes a billion 10^9, `long` makes it 10^12. A call's `scale` argument overrides it. | pt-PT: `"long"` |
| `scale_before_count` | boolean | `false` | A scale word stands before its count, in words or in digits ("elfu mia moja" is 100000, "milioni 31" is 31000000). The longest count wins: "elfu kumi na moja" is 11000. With no count after it, a scale word takes the count before it ("kumi elfu"), and a `scale_numeral` alone counts one. The count may hold a smaller scale word ("milioni elfu moja" is 10^9). | sw: `true` |
| `scale_noun_agrees` | boolean | required | A singular scale noun takes only the count one ("um milhão", never "cem mil e um milhão"). | pt-PT: `true` |
| `small_multiplier_starts_group` | boolean | `false` | A hundred or ten multiplier after a group of thousands starts the next group and counts no group ("bin yüz" is 1100, not 100000). | fi: `true` |
| `space_groups` | boolean | required | A single space also groups the digits of a digit string ("1 234 567"). Where it is `false`, a space groups them only when the last group is "000" ("27 000"). | pt-PT: `true` |
| `ten_joins_unit_ordinal` | boolean | `true` | A unit ordinal after "ten" adds to it ("ten fifth" is 15th). Where the teen ordinals are words of their own, it does not ("zehn dritte"). | en: `false` |
| `tens_order` | `"ten_unit"` or `"unit_ten"` or `"both"` | `"ten_unit"` | The order of a ten and a unit: `ten_unit` ("twenty-one"), `unit_ten` ("einundzwanzig") or `both` (nb "tjueen" and "enogtjue"). | de: `"unit_ten"` |
| `unit_ten_one_word` | boolean | `false` | A unit before the ten is one written word with it: "zwei und vierzig" is two numbers. | de: `true` |
| `word_chars` | string | `""` | Characters that stand inside a word and are dropped on lookup (the zero-width non-joiner of fa). | fa: `"‌"` |
| `word_spaces` | boolean | `true` | `false` for a script that writes no space between words. The tokenizer cuts each run of letters into the longest number words and words of `unspaced_word`, from left to right, and every other letter is a word of its own ("三天后" is "三", "天" and "后"). The pieces of one run link to each other, and so do digits right after a letter ("第3"). | zh: `false` |

In a setting that takes `required`, `optional` or `never`, `required` means the joiner word must stand there, `optional` that it may, and `never` that it may not.

## Word lists

A word list holds a `value`, a list of strings, and a `source`. Every list may be empty, and an empty list still needs a source. A list with a default may be left out, and the default is the empty list. The engine folds each word as the `fold_marks`, `kept_marks`, `letter_folds` and `word_chars` settings say, and it looks words up in that folded form. A phrase of several words is one string with spaces.

| List | Required | What the engine does | Example |
|---|---|---|---|
| `abbreviation` | yes | Number words that a period makes an abbreviation ("3 dez. 2025"). | pt-PT: `["dez"]` |
| `age_noun` | no | Units of age. With `full_years`: the word of that list is no number before a number below 1000 and one of these units. | ko: `["세", "살"]` |
| `and_a_half` | no | Words that add a half to the number before them ("einhalb" in "zweieinhalb"). An item may hold several words with spaces between them (lv "divi ar pusi" is 2.5). | de: `["einhalb"]` |
| `and_a_quarter` | no | Words that add a quarter to a count before a scale word ("dva i četvrt miliona" is 2250000). With no scale word after them they are no part of the number: "dva i četvrt" is also a time of the day. An item may hold several words. | hr: `["i četvrt"]` |
| `article_needs_noun` | no | An article that alone at the end of a clause is no numeral ("Er lud mich ein."). | de: `["ein", "eines"]` |
| `article_one` | yes | Articles that also mean one ("um", "a"). | pt-PT: `["um", "uma"]` |
| `class_noun` | yes | A singular noun that names a class after a collective ("milhar"). | pt-PT: `["milhar"]` |
| `clitic_prefix` | no | A prefix glued to a number word that is no part of the number: an article or a preposition (ar "ال" in "الثالث"). | ar: `["ال", "بال", "لل"]` |
| `clock_abbreviation` | no | A clock word that is an abbreviation, so its period joins it to the digits after it ("kl. 14.30"). It is also a `clock_before` word. | fi: `["klo"]` |
| `clock_after` | no | A word after an hour and minutes written with a point, with the same effect ("14.30 Uhr"). | pt-PT: `["h"]` |
| `clock_before` | no | A word before an hour and minutes written with a point, which then read as a time and no number ("um 14.30"). | pt-PT: `["às", "à"]` |
| `clock_colon_after` | no | A word after an hour and minutes written with a point that `numbers_to_digits` rewrites with a colon ("13.30 Uhr" is "13:30 Uhr"). A word of letters needs a space before it and no letter after it. | de: `["Uhr", "pm", "a.m.", "p.m."]` |
| `count_ending` | no | Ends of a count in digits: a case ending behind a hyphen that an ordinal or a decade can have too, with the last digit where only some digits take it. Before a plural scale word that needs a count, or a short scale word, the ending changes no value and the scale word multiplies ("2-х миллионов" is 2000000). In every other place the ending reads as without this key. | ru: `["2-х", "3-х", "4-х", "-ю", "7-ми", "8-ми", "00-ми"]` |
| `count_of` | no | A word between a count and its scale word ("de" in "douăzeci de mii"). | ro: `["de"]` |
| `date_month` | no | Month names before which the period after digits ends the year of a date ("2008. február"). | hu: `["január", "február", "március"]` |
| `decimal_marker` | yes | The words that start the fraction part ("vírgula", "point"). | pt-PT: `["vírgula", "virgula"]` |
| `whole_marker` | no | The decimal markers after which a part word can name the place of the decimals: a marker that names the whole part ("цяло", "egész"), or a comma word with no source for a count of parts ("запетая"). After one, a decimal counts no parts: bg "две цяло и пет десети" is 2.5. | bg: `["цяло", "запетая"]` |
| `denominator_particle` | yes | A particle after a denominator (pt "avos"). | pt-PT: `["avos"]` |
| `digit_ending` | no | Case endings behind a hyphen after digits. An ending changes no value, also when it is a number word elsewhere ("30-stu" is 30, and "stu" alone is 100). A scale word after it still multiplies ("30-stu tysięcy"). | pl, an extract of the list: `["stu", "tu"]` |
| `digit_suffix_mark` | no | Marks that glue a case ending to a digit string ("5-öt", "5'te"). | fi: `[":"]` |
| `fraction_alone_before` | no | With `spaced_count_names_parts`: a word that names the whole of the fraction before it. Before this word, a count that no joiner ties to the fraction is another number ("acht twee derde van de leerlingen" is 8 and 2/3, and "honderd twee derde" is 100 2/3). | nl: `["van"]` |
| `whole_fraction_before` | no | Words that are no counted noun ("van", "is", "plus"). With this list, a count equal to an `invariant` part word that is also an ordinal makes a fraction only before one of the words, or where the words end: "drie derde is één" is 1 and 1, and "drie derde landen" is 3 and 3rd. | nl: `["van", "ervan", "deel", "is", "plus"]` |
| `fraction_of` | yes | The word between a fraction and a collective ("de", "of"). | pt-PT: `["de"]` |
| `fraction_over` | no | A word between a numerator and a denominator cardinal, as "a/b" is read aloud (eu "zati"). An item may hold several words with spaces between them (ar "أجزاء من"). | eu: `["zati"]` |
| `fraction_over_one` | no | A phrase before a denominator cardinal that stands for a numerator of 1, with no count before it (ar "جزء من" is 1/11 before "أحد عشر"). | ar: `["جزء من"]` |
| `fraction_over_two` | no | The same for a numerator of 2 (ar "جزءان من"). | ar: `["جزءان من", "جزءين من"]` |
| `fraction_parts_of` | no | A word after a denominator cardinal, before the numerator cardinal and a `fraction_part` word ("তিন ভাগের দুই ভাগ" is 2/3). An item may hold several words with spaces between them (hi "भागों में से"). | bn: `["ভাগের"]` |
| `fraction_part` | no | The word after the numerator of a `fraction_parts_of` or `fraction_per_hundred` fraction. The fraction needs it. | bn: `["ভাগ"]` |
| `fraction_per_hundred` | no | A word for a denominator of 100 before the numerator cardinal and a `fraction_part` word ("শতকরা দশ ভাগ" is 10/100). | bn: `["শতকরা"]` |
| `full_years` | no | A scale word that also means "full" before an age: "만 이십 세" is a full 20 years, not 10020. | ko: `["만"]` |
| `half_hour` | no | A word or a phrase that names the half hour after an hour. A fraction that ends in one keeps its fraction words in `numbers_to_digits` ("ás cinco e media" is "ás 5 e media"), so a date reader finds the half hour. | fr-FR: `["demie", "midi et demi", "minuit et demi"]` |
| `unit_before_half` | no | Units that stand between a count and a `half` entry with `bound`. The half is then a mention of its own, with the value 0.5, and `tag_mixed_measures` joins the two. | vi: `["đồng", "tháng", "năm", "ngày"]`: "hai tháng rưỡi" is 2 and 0.5, and the measure is 2.5 |
| `half_unit` | yes | Units of measure that a half before them halves ("meio quilo"). | pt-PT: `["quilo", "quilograma", "grama"]` |
| `joiner` | yes | The word that joins parts of a number ("e", "and"). | pt-PT: `["e"]` |
| `joiner_prefix` | no | A prefix glued to a number word that is the joiner (ar "و" in "وعشرون"). | ar: `["و"]` |
| `less_a_quarter` | no | Words that take a quarter from the number before them ("saa nne kasoro robo" is 3.75). After a scale word they take a quarter of its unit. An item may hold several words. | sw: `["kasoro robo", "kasorobo"]` |
| `lone_decimal_mark` | yes | Marks that make the digits after them decimals at the start of a number (".5"). | pt-PT: `[",", "."]` |
| `minus` | yes | The words that make a number negative. | pt-PT: `["menos"]` |
| `article_prefix` | no | A clitic prefix that is the definite article. A minus word before it still makes the number negative (ar "ناقص الألف"), and the group words and the ordinal word of one number agree in it ("المئة والثالثة"). | ar: `["ال"]` |
| `minus_alone` | no | Words of `minus` that are also a noun. Such a word is a sign only when it and its number are the whole text: "kasoro tatu" is -3, and "gari lina kasoro tatu" is a car with 3 defects. | sw: `["kasoro"]` |
| `minus_idioms` | yes | Phrases where a minus word is no sign ("pelo menos"). | pt-PT: `["pelo menos", "ao menos", "mais ou menos"]` |
| `negative_particle` | no | Particles after which the word for one means "not a single" and counts nothing (ru "ни одного"). | ru: `["ни"]` |
| `noun_after_count` | no | A number word that, right after a sure cardinal, is the noun that the cardinal counts (hu "öt hét"). | hu: `["hét"]` |
| `number_name` | no | Names that start with a number word and hold no number (fa Tuesday). | de: `["ein paar"]` |
| `name_after_number` | no | Names that start with a number word, and whose first word ends no number of several words: vi "mười triệu tư liệu" is 10000000 and "tư liệu" (documents), and "ba triệu phú" (three millionaires) is 3. | vi: `["tư liệu", "triệu phú"]` |
| `name_after_unit` | no | Names like those of `name_after_number` whose first word is a number after a ten word: vi "hai tư thế" (two postures) is 2, and "hai mươi tư bản" is 24 copies. | vi: `["tư thế", "tư bản"]` |
| `name_with_currency` | no | Names of two words that start with the name of a currency, and name no money. A short scale word that needs a currency beside it reads as a unit before one: "the 100m Euro title" is 100. The first word reads as the list writes it, and the second in any case. | en: `["Euro title", "euro area"]` |
| `noun_after_number` | no | Nouns that keep the word before them in the number, against `name_after_number` and `name_after_unit`: vi "hai tư nhân viên" is 24 employees, and holds no "tư nhân" (private). | vi: `["nhân viên", "thế kỷ"]` |
| `after_short_form` | no | The words after which a short form of `last_place_abbreviated` stays sure: vi "một triệu hai mỗi tháng" is 1200000. Before another word the short form has the confidence 0.4, because "một triệu hai vé" is also a million for two tickets. A ten right after a scale word is the same: "ba mươi nghìn mười quả" is 30000 for ten eggs. With an empty list both are always sure. | vi: `["đồng", "mỗi", "là"]` |
| `lone_ordinal` | no | A word as written that is the ordinal where it stands alone, and keeps its cardinal value inside a longer number: "השני" is second, "השני עשר" is 12. | he: `["השני"]` |
| `ordinal_before_stop` | no | A word that is the ordinal where no word follows it in the same clause, and a count in every other place: "פרק שני" is chapter two, and "שני ספרים" is two books. A clause ends at the end of the text or at one of the marks `. ! ? ; :`. Brackets, quotes, commas and three dots do not end it: "(שני) ילדים" and "שני, אולי שלושה, ילדים" are counts. The word keeps its count inside a longer number and after a minus word. | he: `["שני"]` |
| `number_noun` | no | Nouns that name a number, so the article word after them is the number ("o número um"). | pt-PT: `["número", "numero"]` |
| `of` | yes | The word after which a plural noun multiplies a scale noun ("de"). | pt-PT: `["de"]` |
| `one_after_noun` | no | A word after a noun that counts one of it (eu "bat" in "milioi bat"). | eu: `["bat"]` |
| `ordinal_article` | no | The word before an ordinal that needs an article (ro "a" in "a noua"). | en: `["the"]` |
| `ordinal_noun` | no | Nouns of things that stand in an order, for `ordinal_particle_after_noun`. | sw: `["siku", "nyumba"]` |
| `ordinal_particle` | no | A word that makes the cardinal after it an ordinal ("wis sin"). | kab: `["wis", "tis", "wiss"]` |
| `ordinal_particle_after_noun` | no | A word of the kind of `ordinal_particle` that also stands before an amount. It makes an ordinal only after a word of `ordinal_noun`, or with no word before it ("nyumba ya nne" is the fourth house, "zaidi ya nne" more than four). A number of 1000 or more is a price or a year, and no ordinal. | sw: `["ya"]` |
| `ordinal_suffix_mark` | no | Marks that may stand between digits and an ordinal suffix. They join the `ordinal_suffix_marks` setting. | ru: `["-"]` |
| `part_after_joiner` | no | Part words with the form of an ordinal that name a part right after the joiner, with no article: "las dos y cuarto" is 2.25. Any other word with the form of an ordinal is the ordinal there: "sexto en 350 y séptimo" is 350 and 7th. A part word that is no ordinal needs no entry ("dos y tercio"). After digits that look like a year, the listed word is an ordinal too. | es: `["cuarto"]` |
| `part_noun` | no | A noun that makes the ordinal before it a fraction ("a décima parte"). | pt-PT: `["parte", "partes"]` |
| `partitive` | no | A word after an article and a word that is both a denominator and an ordinal that keeps the fraction ("um quinto do bolo"). Any other word there makes the ordinal. An empty list always reads the fraction. | pt-PT: `["de", "do", "da"]` |
| `percent_before` | no | Percent words that stand before the number (tr "yüzde"). The number after one is the amount, with no homograph score. | tr: `["yüzde"]` |
| `percent_phrase` | no | Phrases whose last word is the percent sign after a number ("per cent"). | fr-FR: `["pour cent"]` |
| `period_ordinal_before` | no | A word before digits that makes their period an ordinal mark ("zum 1000. Mal"). | de: `["der", "die", "das"]` |
| `range_cue` | yes | The words that open a range ("entre", "between"). The joiner after one joins the two limits. | pt-PT: `["entre"]` |
| `roman_lower_word` | no | Roman numerals that are a word only in lower case, so the upper-case numeral reads as usual (pt "vi"). | pt-PT: `["vi"]` |
| `roman_series_noun` | no | Nouns that mark a place in a series, so a Roman numeral beside them is an ordinal ("século"). | pt-PT: `["século", "séculos", "capítulo"]` |
| `roman_title` | no | Regnal titles before a name that a numeral follows ("rei"). | pt-PT: `["rei", "rainha", "papa"]` |
| `roman_word` | no | Roman numerals that are also a word or a common abbreviation, which read only after a strong cue ("CD", "MIX"). | pt-PT: `["cd", "cv", "cc"]` |
| `cue_<name>` | no | A class of words that a `context` cue names as `@<name>`. | pt-PT: `"cue_determiner": ["o", "a", "os", "as"]` |
| `unspaced_word` | no | With `word_spaces` `false`: words that hold a number word and name no number. The tokenizer cuts each one whole, so no number reads inside it ("一共", "altogether"). | zh: `["一共", "一起"]` |
| `unspaced_cued_word` | no | Words like those of `unspaced_word` that a neighbour can turn back into a number. The item holds `value`, `source` and an optional `context`, a list of cues as in [Context cues](#context-cues), with a `then` of `"number"` or `"word"`. `prev` names the piece right before the word in the same run. A `prev` item of two letters or more matches the letters right before the word in the same written word: `分之` before 百. `next` names words that the letters right after it start with. The tokenizer uses the first cue that matches: with `"number"` it does not cut the word whole, so the number word inside it reads. With no match, it cuts the word whole. A cue names literal words or `cue_` classes, not the built-in `@` classes. A `next` item `@<name>+<word>` matches one or more words of the class and then the word: `@zh_numeral+次` matches "十五次", not "九点". An empty `next` item matches every neighbour, so a last cue with `"next": [""]` gives the verdict when no earlier cue matches. An optional `words` list limits a cue to those words of `value`: a cue with `"words": ["周三"]` applies only after 周三. | zh: 周三 is Wednesday in "下周三开会", but before 次 it is 周 and the count 3: "每周三次" |
| `decimal_unit_word` | no | Words that join a whole number to a decimal fraction and nothing else. The word never marks a decimal on its own: a fraction whose denominator is a power of ten must follow it, with the joiner in between or not. So fr "deux unités et quinze centièmes" is 2.15 and "deux unités et quatre boîtes" is two numbers. | fr-FR: `["unité", "unités"]`; gl: `["unidade", "unidades"]` |
| `whole_part_joiner` | no | Joiners between a decimal marker and a fraction. They join nothing else: "дві цілих і одна третя" is 7/3, "дві цілих і п'ять десятих" is 2.5, and "п'ять цілих і шість розбитих" is 5 and 6. With this list, a fraction right after the marker adds to the whole part too. The fraction has a count: "дві цілих і третя книга" is 2 and the 3rd. | uk: `["і"]` |
| `year_noun` | no | A noun for a year. After it and a word of `ordinal_particle`, a number of 1000 or more is the year and no ordinal ("mwaka wa 1984"). | sw: `["mwaka"]` |
| `whole_part_noun` | no | Nouns that end the whole part before a joiner and a fraction. The whole number and the fraction are then one number, and it is a decimal only when the denominator is a power of ten. So eu "hogeita lau unitate eta bost hamarren" is 24.5 and "hamar unitate eta bi heren" is 10 and 2/3, a fraction. | eu: `["unitate"]` |
| `vague_before_count` | no | Vague words that take a word of `vague_count` after them, alone or with one scale word, into the vague quantity. | tr: `["birkaç"]` |
| `vague_after_count` | no | Vague words that take a word of `vague_count`, right before them, into the vague quantity. | tr: `["binlerce", "milyonlarca"]` |
| `vague_count` | no | The number words that a vague word takes into the vague quantity. Every other number keeps its reading. | tr: `["on", "yüz"]` |
| `denominator_suffix` | no | Suffixes that make a denominator of a cardinal in one word: "cuarentavos" is 40 parts, "dosmilavos" 2000 parts. The suffix may share its first letter with the cardinal. A suffix that stands alone as a word is no denominator. | es: `["avo", "avos"]` |
| `denominator_first_particle` | no | Particles that stand between a denominator before them and a numerator after them: zh "三分之一" is 1/3, ja "三分の一" is 1/3. A particle may span more than one token. | zh: `["分之"]`; ja: `["分の"]` |
| `cued_number` | no | With `word_spaces` `false`: number words that read only after a cue. The item holds `value`, `source` and `context`, a list of cues as in `unspaced_cued_word`, with a `then` of `"number"` or `"word"`. The tokenizer uses the first cue that matches. With `"number"`, the word reads with its entries. With `"word"` or no match, the word reads as a word, also next to another number word. For a word with the role `scale_numeral` right after digits, `prev` sees the last digit, so the ten digits in `prev` accept each digit string: "10兆", "1.5兆". Each word also needs an entry that gives its value. | zh: 百 is 100 in "百余人" and "数百个", and a word in "百姓" |
| `homograph_number` | no | Numbers written as one word of two parts or more that are also a common word. The item holds `value`, `source` and `context`, a list of cues as in [Context cues](#context-cues). A cue may add `words`, the words of `value` that it decides, and a cue with no `prev` and no `next` always matches. The tagger uses the first cue that matches. With no match, the mention keeps `Reason.HOMOGRAPH`. | ko: "구조" is 9 × 10^12 before "원", and "rescue" in a sentence |
| `homograph_ending` | no | Ends of the last word of a number that are also another word or a particle. The last word has two parts or more. The item holds the keys of `homograph_number`, and its cues work in the same way. The tagger uses it where `homograph_number` does not list the whole number, and the first end that matches decides. | ko: "만이", so "오천만이" is 50000002 with a low confidence, because "이" is also a particle |
| `digit_scale_word` | no | Scale words of one letter that digits take with no space. A word glued to digits gives one number word for each scale word that it starts with, and the rest of the word is dropped. A number word below 10 may stand before a scale word. Digits after such a scale word continue the number, also after a space. The language also lists `""` in `digit_suffix_mark`. | ko: `["십", "백", "천", "만", "억", "조", "경"]`, so "12억 3456만 7898" is 1234567898 |
| `digit_scale_exception` | no | Words that start with a word of `digit_scale_word` and hold no scale word. A word of the list before another scale word is no exception: "3천사백" is 3400. | ko: `["조각"]`, so "5조각" is 5 and a noun |
| `vague_clitic` | no | A clitic that may stand between a vague quantifier and the scale word ("je" in "nekoliko je tisuća"). | hr: `["sam", "si", "je"]` |
| `vague_of` | no | A word that joins a plural scale word to the scale word that it counts, in `tag_vague_quantities` ("milhares de milhões"). | pt-PT: `["de"]` |
| `vague_hundred_counter` | no | A vague quantity word that counts the hundred after it, so the hundred and a scale word after it name no number ("nekoliko sto tisuća"). | hr: `["nekoliko"]` |
| `partitive_cue` | no | With `whole_count_before_part`: after this word in the same clause, a count of 1000 or more is a year or the whole of which a part is taken, so it takes no part word ("od pet tisuća trećina"). | hr: `["od", "u", "godine"]` |
| `word_apostrophe` | no | Marks that join letters into one word ("п'ять"). | uk: ``["'", "’", "ʼ", "`", "´"]`` |

## Inflection classes

A language that inflects its numbers lists classes of suffixes. A class is an object with these keys. An entry names classes in `stems`.

| Key | Type | Default | What the engine does | Example |
|---|---|---|---|---|
| `value` | list of strings | required | The suffixes of the class. `""` is the bare stem. | fi: `["n", "ksi", "ssa"]` |
| `source` | string | required | The quote and the page that give the suffixes. No reading depends on it. | fi |
| `ordinal` | boolean | `false` | The forms that the class makes are ordinal. | tr: class `tr.ü.ord.c` |
| `fraction_case` | boolean | `false` | The forms name the parts of a fraction when a count follows (tr "üçte bir" is one third). | tr: class `tr.ü.loc.kc` |

Each stem of an entry joins each suffix of each class that it names, and each joined form is one more form of the entry. With `inflection_position` set to `last`, a form made with a non-empty suffix closes the number.

## Entries

An entry is an object with `word`, `role` and `source`. The role decides which other keys the loader reads.

| Roles | Value key | Meaning |
|---|---|---|
| `unit`, `ten`, `hundred` | value | A whole number below a thousand: "dois" is "2", "vinte" is "20", "cem" is "100". |
| `teen` | value | Adds ten to the unit before it (fi "yksi" "toista"). |
| `teen_suffix` | value | Adds its value to the unit before it (id "dua belas" is 12). |
| `collective` | value | A group: "dúzia" is "12". |
| `article_collective` | value | A collective that only the article counts (en "a couple", never "one couple"). |
| `denominator` | value or scale_of | A part word: "terço" is "3". A plural one with `ambiguous` whose word also has the role `half` is an adjective before a noun, so it takes a count only where the words end: de "fünf Halbe" is 5/2, and "drei halbe Brote" is no fraction. |
| `ablative_denominator` | value | A denominator with the count after it: eu "hamarretik zazpi" is 7/10, sw "robo tatu" 3/4. A number right before the word belongs to the denominator, but not where the word also has the role `fraction`: sw "mbili na robo tatu" is 2 3/4. |
| `ordinal` | value | The position: "primeiro" is "1". |
| `fraction` | value | A fraction as a string ("3/2"). |
| `decimal_zero` | value | A word that is a digit only after a decimal marker: en "oh" is "0". With `ambiguous`, the word is also a noun, so a number with two decimals or more that ends in it keeps `Reason.HOMOGRAPH`: vi "năm" is "5" and "year". |
| `value_word` | value or scale_of | A whole number on its own, also one that is not whole (fi "puolitoista" is 3/2). |
| `unit_and_half` | value | The value and a half (el "δυόμισι"). |
| `prefix_addend` | value | A signed fraction that the word adds to the number below a hundred after it: hi "साढ़े" is `"1/2"` and "पौने" is `"-1/4"`, so "साढ़े तीन" is 7/2 and "पौने दो" is 7/4. Before a hundred word or a scale word the sum is the count: "साढ़े तीन हज़ार" is 3500. |
| `rational` | value | A number that is no whole number (ru "полтора" is 3/2). |
| `hundred_multiplier`, `scale_numeral`, `scale_noun`, `ten_multiplier` | value or rank | A power of ten: "mil" is 3. A `ten_multiplier` counts tens (fi "kaksi" "kymmentä"). |
| `ordinal_scale` | value | An ordinal scale word. `value` is the cardinal scale word that it names ("milésimo" names "mil"). |
| `half` | none | The word for a half ("meio"). |
| `scale_abbreviation` | value | A short scale word ("Mio."). `value` is the scale word that it names ("millionen"). It reads only right behind digits, glued or after one space, so it is no number alone. An entry with a final period also takes the period of the text. It reads as `word` writes it, and in any case beside a currency sign: "$3BN" is 3 billion and "2 BN" is 2, a battalion. The one exception is a single letter in lower case where `word` is a capital: es "5 M€" is 5 million and "5 m€" is 5. The ISO 4217 code of a common currency, in capitals, counts as a sign ("USD 3m", "3 M EUR"). In a range the sign stands before the first number: "€3-5m" is 3 and 5 million. A dash with spaces or a smaller second number ends the price: "€30 - 5m" and "€30-5m" are 30 and 5. Digits with a smaller scale word after the period of a short word belong to the same number: "3 Mio. 500 Tsd." is 3500000. It reads only `word`, `role`, `source`, `value`, `beside_currency` and `before_lower_case`. |
| `ordinal_ending`, `ordinal_prefix`, `denominator_prefix` | none | A piece that makes the cardinal before it an ordinal, the cardinal after it an ordinal, or the cardinal after it a denominator. |
| `ordinal_suffix` | none | A suffix after digits ("º", "st"). It reads only `word`, `role`, `source`, `gender`, `after` and `cased`. |
| `vague_quantifier` | none | A word that states an amount with no exact number ("several"). It reads only `word`, `role`, `source`, `ambiguous`, `not_after` and `silent`. |

The loader reads an entry that holds `scale_of` after all other entries, because it takes its power of ten from that scale word. It reads `ordinal_scale` and `scale_abbreviation` entries after all other entries for the same reason.

A scale role holds `value`, the exponent of ten, or `rank`. When both are present, `value` wins.

Every role that makes forms (all but `ordinal_suffix`, `scale_abbreviation` and `vague_quantifier`) reads `stems`, `excluded_forms`, `ambiguous_forms`, `weak_forms`, `ordinal`, `final`, `gender`, `plural`, `ambiguous` and `part`. The roles that give a value read more keys. The table below names each key, its type, its default and its effect.

| Key | Type | Default | What the engine does | Example |
|---|---|---|---|---|
| `word` | string | required | The surface form. One entry can hold more forms through `stems`. | pt-PT: `{"word": "zero", "role": "unit"}` |
| `role` | string | required | What the word does. The role decides which other keys the loader reads. | pt-PT: `{"word": "zero", "role": "unit"}` |
| `source` | string | required | The quote and the page that give the word. No reading depends on it. | none |
| `value` | string or integer | required for a value role | A digit string for a value role, and a power of ten for a scale role. For `ordinal_scale`, the cardinal scale word that it names. | pt-PT: `{"word": "zero", "role": "unit", "value": "0"}` |
| `rank` | integer | none | On a `scale_noun` of the -illion series: the place in the series. The power of ten is 3 × rank + 3 in the short scale and 6 × rank in the long scale. | pt-PT: `{"word": "milhão", "role": "scale_noun", "rank": 1}` |
| `scale_of` | string | none | On a `denominator`: the scale word whose power of ten is the denominator ("billionth" has `scale_of` "billion"). On a `value_word`: the word alone is one such part (et "triljondik" has `scale_of` "triljon"). The entry reads no `value`. It reads the keys that make forms and the facts: `gender`, `plural`, `ambiguous` and `part`. | en: `{"word": "billionth", "role": "denominator", "scale_of": "billion"}` |
| `stems` | object | none | Each key is a stem. Each value lists inflection classes. The stem joins each suffix of its classes into one more form of the entry. | fi: `{"word": "nolla", "role": "unit", "stems": {"nolla": ["fi.weak.a", "fi.essive.a", "fi.illative.a", "fi.partitive.a"]}}` |
| `excluded_forms` | list of strings | none | Forms that `stems` makes and that are no form of the entry. | tr: `{"word": "yüz", "role": "hundred", "excluded_forms": ["yüzde"]}` |
| `ambiguous_forms` | list of strings | none | Forms of the entry that have a common meaning that is no number. They read as `ambiguous`. | fi: `{"word": "nolla", "role": "unit", "ambiguous_forms": ["nollaa"]}` |
| `weak_forms` | list of strings | none | The forms that the keys `weak_at_end`, `joined_count`, `weak_after` and `weak_before` apply to. Without it they apply to every form. | hu: `{"word": "hat", "role": "unit", "weak_forms": ["hat"]}` |
| `gender` | `masculine`, `feminine` or `neuter` | none | The gender that the form shows. | pt-PT: `{"word": "um", "role": "unit", "gender": "masculine"}` |
| `plural` | boolean | `false` | The form is plural ("dúzias", "milhões"). | pt-PT: `{"word": "milhares", "role": "scale_noun", "plural": true}` |
| `ambiguous` | boolean | `false` | The word has a common meaning that is no number. A number that rests on it gets the confidence 0.4. An ordinal scale word is weak only with no count before it: sl "tisoče" is also a plural noun, and "dvatisoče" is the ordinal 2000. | pt-PT: `{"word": "meio", "role": "half", "ambiguous": true}` |
| `part` | boolean | `false` | The word is read only as a piece of a longer word that the tokenizer splits ("vent" in "ventuno"). | it: `{"word": "tré", "role": "unit", "part": true}` |
| `ordinal` | boolean | `false` | The form names a place in a sequence ("viides"). A number whose last word is ordinal is an ordinal. | fi: `{"word": "nollas", "role": "unit", "ordinal": true}` |
| `final` | boolean | `false` | A case ending or a suffix closes the number ("beşte"): no word of the number follows the form. | hu: `{"word": "első", "role": "unit", "final": true}` |
| `initial` | boolean | `false` | The form opens a number: a number word or a joiner before it does not join it (kab "mya u lxemsa" is 100 and 5). | kab: `{"word": "lxemsa", "role": "unit", "final": true, "initial": true}` |
| `addend` | boolean | `false` | A cardinal may follow the collective after the joiner ("four score and seven"). | en: `{"word": "score", "role": "collective", "addend": true}` |
| `bound` | boolean | `false` | The form stands only before the rest of the number ("cento e um"). On a last-word ordinal, the form gives no reading alone: en "fifths" reads only in "twenty-fifths". | pt-PT: `{"word": "cento", "role": "hundred", "bound": true}` |
| `before_decimals` | boolean | `false` | On a `bound` `unit`: the form also stands before a decimal marker, and it never follows a ten. | vi: `{"word": "không", "role": "unit", "value": "0", "bound": true, "before_decimals": true}`, so "không phẩy hai" is 0.2 and "không" alone is "not". "năm" is 5 there and after a joiner inside a number ("hai trăm lẻ năm" is 205), and "hai mươi năm" is 20 years |
| `cued` | boolean | `false` | On a `bound` `unit`: the form is also a number after a word of `ordinal_particle`, and alone where a cue of `context` says `number` or `homograph`. A joiner inside a number makes it clear too: "năm trăm linh tư" is 504. | vi: `{"word": "năm", "role": "unit", "value": "5", "bound": true, "cued": true}` with a cue for "số": "thứ năm" is the fifth, "số năm" is 5 with the confidence 0.4, and "năm nay" is this year |
| `next_place` | boolean | `false` | On a `bound` `unit`: the form stands only right after another number word and takes the place below it. After a digit it is the unit of that ten, and after a hundred or a scale word the next lower place. It needs `last_place_abbreviated`. | vi: `{"word": "tư", "role": "unit", "value": "4", "bound": true, "next_place": true}`: "bốn tư" is 44, "một trăm tư" is 140 and "ba triệu tư" is 3400000 |
| `needs_joiner` | boolean | `false` | On a `unit`: right after a hundred or a scale word, with no joiner between them, the form starts a new number. It still counts a scale word after it. | vi: `{"word": "một", "role": "unit", "value": "1", "needs_joiner": true}`: "mười triệu một tháng" (ten million a month) is 10000000 and 1, "một trăm lẻ một" is 101, and "hai trăm một nghìn" is 201000 |
| `takes_unit` | boolean | `false` | A ten that takes a unit after it although it is not a round ten from twenty up ("on beş"). | tr: `{"word": "on", "role": "ten", "takes_unit": true}` |
| `takes_units` | list of strings | `[]` | A ten that takes only these units after it, past the joiner: "diez y seis" is 16, and "diez y uno" is no number. An `ordinal` ten or hundred joins one of these ordinals in a denominator after a count: el «ένα δέκατο τρίτο» is 1/13, and «ένα δέκατο πρώτο» is 1/10 and an ordinal. | es: `{"word": "diez", "role": "ten", "takes_units": ["6", "7", "8", "9"]}` |
| `case` | list of strings | `[]` | The grammatical cases that the form stands in. A ten with no nominative form takes only a unit that shares a case with it: ru "двадцати девяти" is 29, and "без двадцати девять" is 20 and 9. A ten with a nominative form takes any unit. A unit ordinal with a case ends no denominator after an `ordinal` ten with `takes_units`: el «ένα εικοστό πρώτων». | ru: `{"word": "один", "role": "unit", "case": ["accusative", "nominative"]}` |
| `ordinal_unit` | boolean | `false` | A teen that also follows the ordinal form of its unit (fi "yhdes" "toista" is 11th). | fi: `{"word": "toista", "role": "teen", "ordinal_unit": true}` |
| `numerator` | string | `""` | A denominator that stands alone as this numerator over it (ar "ربع" is 1/4). | ar: `{"word": "ثلث", "role": "denominator", "numerator": "1"}` |
| `weak_alone` | boolean | `false` | A denominator that also names one part alone, with no count and no article, at the confidence of a homograph (eu "laurden"). A number, a decimal marker or a joiner before the word cancels it. On a scale entry, the scale word reads only when another number word follows it in the same number. Alone, it gives no mention (ru "тысячи двухсот" is 1200, "тысячи людей" holds no number). | eu: `{"word": "heren", "role": "denominator", "weak_alone": true}` |
| `invariant` | boolean | `false` | A denominator with one form for every numerator (fa "سوم" in "دو سوم"). | fr-FR: `{"word": "tiers", "role": "denominator", "invariant": true}` |
| `ends_phrase` | boolean | `false` | On a plural `denominator` that is also another word (uk "других", other): after a count in words it names parts only where the words end, and never after a count equal to its value. Before a word, the count and the word are two numbers. | uk: `{"word": "других", "role": "denominator", "value": "2", "plural": true, "ends_phrase": true}`: "десять других" is 10/2, and "десять других місць" is 10 and 2 |
| `counted_by` | list of strings | none | On a `denominator` that is also an ordinal: the last words of the counts that it agrees with. After any other count in words it names no part. Without it, every count takes the word. | be: `{"word": "трэці", "role": "denominator", "value": "3", "plural": true, "counted_by": ["дзве", "тры", "чатыры"]}`: "дзве трэці" is 2/3, and "чатырнаццаць трэці" is 14 and the third |
| `cardinal` | string | `""` | On a `denominator`: the cardinal word that it ends in when its last word takes a suffix (eu "hamarren" has "hamar"). So "hogeita hamarren bat" is one part of 30, with the confidence 0.4, because "-(r)en bat" also means "about". | eu: `{"word": "bosten", "role": "denominator", "cardinal": "bost"}` |
| `teens` | boolean | `false` | A ten that takes a number from ten to nineteen after it, as well as a unit ("soixante-dix" is 70). | fr-FR: `{"word": "soixante", "role": "ten", "teens": true}` |
| `after_article` | boolean | `false` | An ordinal read only after an ordinal article ("a noua", not "noua clădire"). | mt: `{"word": "ħames", "role": "ordinal", "after_article": true}` |
| `weak_at_end` | boolean | `false` | A word with a common meaning that ends a phrase, as an adjective after its noun (fr "neuf"). It is weak when no word follows it, or when a joiner follows it: fr "un manteau neuf", "le livre neuf et deux chapeaux". | hu: `{"word": "hat", "role": "unit", "weak_at_end": true}` |
| `joined_count` | boolean | `false` | With `weak_at_end`: a joiner that a number follows does not end the clause (hu "hat és hét"). An article, an ordinal or a form with another meaning after the joiner is no number here. | hu: `{"word": "hat", "role": "unit", "joined_count": true}` |
| `weak_after` | list of strings | `[]` | Words before which the word is weak (hu "nem hat"). | hu: `{"word": "hat", "role": "unit", "weak_after": ["nem"]}` |
| `weak_before` | list of strings | `[]` | Words after which the word is weak (hu "hat rám"). | hu: `{"word": "hat", "role": "unit", "weak_before": ["rám", "rád", "rá", "ránk", "rátok", "rájuk"]}` |
| `standalone` | boolean | `false` | An ordinal that is never the last word of a longer ordinal: fr "premier". Only a hyphen joins it to a number before it. | fr-FR: `{"word": "premier", "role": "ordinal", "standalone": true}` |
| `number_after` | list of strings | `[]` | Words after which the word has only its number reading (ca "les nou" is nine o'clock). | hu: `{"word": "hat", "role": "unit", "number_after": ["kérek", "kérem", "kérünk", "kérjük", "kérj", "legyen", "állíts", "állítsd", "állítsa", "tegyél", "tedd", "tegye"]}` |
| `context` | list of cues | `[]` | The words around a lone word that decide it. See [Context cues](#context-cues). | pt-PT: `{"word": "segundos", "role": "ordinal", "context": [{"prev": ["@number"], "then": "word", "source": "…"}]}` |
| `count` | string | `""` | On a scale word: the count that the form holds. The dual ar "ألفان" is 2 × 10^3. | ar: `{"word": "ألفان", "role": "scale_numeral", "count": "2"}` |
| `after` | list of digit strings | none | On an `ordinal_suffix`: the only numbers that the suffix follows. fr "er" lists "1", so "1er" is the 1st and "3er" is 3 and a word. Without it, the suffix follows any number. | fr-FR: `{"word": "er", "role": "ordinal_suffix", "after": ["1"]}` |
| `cased` | boolean | `false` | On an `ordinal_suffix`: the suffix reads only in the case that `word` writes. fr "d" reads in "2d" and not in "2D", two dimensions. Without it, the suffix reads in any case ("1ST"). | fr-FR: `{"word": "d", "role": "ordinal_suffix", "after": ["2"], "cased": true}` |
| `beside_currency` | boolean | `false` | On a `scale_abbreviation`: the word is also a unit, so it reads only beside a currency sign, an ISO 4217 code or the name of a currency. A single letter after a sign must touch the digits, but for the capital "M" of "$5 M". "£3m" is 3 million, and "3m" and "£3 m" are 3. | en: `{"word": "m", "role": "scale_abbreviation", "value": "million", "beside_currency": true}` |
| `before_lower_case` | boolean | `false` | On a `scale_abbreviation` with `beside_currency` and a final period: the word also reads before a word in lower case, because its period then ends no sentence. "5 mil. lidí" is 5000000, and "5 mil." at the end is 5, five miles. | cs: `{"word": "mil.", "role": "scale_abbreviation", "value": "milionů", "beside_currency": true, "before_lower_case": true}` |
| `not_after` | list of strings | none | On a `vague_quantifier`: a word that, right before the phrase, makes it no vague quantity. en "many" after "how" asks for a number. | en: `{"word": "many", "role": "vague_quantifier", "not_after": ["how"]}` |
| `silent` | boolean | `false` | On a `vague_quantifier`: the word takes the place of a count before a scale word, but `tag_vague_quantities` does not report it, because it states an exact amount. eo "duona" is a half. | eo: `{"word": "duona", "role": "vague_quantifier", "silent": true}` |
| `counted` | boolean | `false` | A plural multiplier that a count takes, in words or in digits below a thousand (he "מאות"). | ru: `{"word": "сотни", "role": "hundred_multiplier", "counted": true}` |
| `after_year` | boolean | `false` | On a plural scale word: the form stands with no article or count, so it can follow a year. Four digits from 1000 to 2099 with no group mark are then no count of it ("in 2020 millions of people" is 2020, and "2,020 millions" is 2020000000), unless a currency sign or code stands before them ("$2020 millions" is 2020000000). | en: `{"word": "millions", "role": "scale_noun", "rank": 1, "plural": true, "after_year": true}` |
| `spaced` | boolean | `false` | On an `ordinal_ending`: the ending also follows the cardinal after a space. | ko: `{"word": "번째", "role": "ordinal_ending", "spaced": true}`, so "백두 번째" is the 102nd |

A role that gives a value (`unit`, `ten`, `hundred`, `collective`, `article_collective`, `denominator`, `ordinal`, `fraction`, `decimal_zero`, `value_word`, `unit_and_half`, `rational`, `teen`, `teen_suffix`, `prefix_addend`, `ablative_denominator`) reads `value`, `addend`, `initial`, `bound`, `before_decimals`, `cued`, `next_place`, `needs_joiner`, `takes_unit`, `takes_units`, `case`, `ordinal_unit`, `numerator`, `weak_alone`, `invariant`, `cardinal`, `teens`, `after_article`, `weak_at_end`, `joined_count`, `weak_after`, `weak_before`, `standalone`, `number_after` and `context`. The loader also takes `ends_phrase` and `counted_by` with each of these roles, but only a `denominator` uses them. A scale role reads `value`, `rank`, `count`, `counted`, `after_year`, `context` and `weak_alone`. `half` reads `bound`, and `ordinal_ending` reads `spaced`. `ordinal_scale` reads `value` and `after_article`. A mark role reads no key besides those that make forms.

### Context cues

The key `context` holds an ordered list of cues. A cue looks at the word right before a lone word and the word right after it, in the same run of words. Punctuation ends the run. The tagger uses the first cue that matches. A cue has no effect on a word inside a longer number: "vigésimo segundo" stays 22. A cue with `starts` is the exception: it decides only a word that starts a longer number. A scale word takes cues too: mwr "अरब" is 10^9, and before "देस" it is the name Arabia.

| Key | Value | Meaning |
|---|---|---|
| `prev` | list of strings | The words that may stand right before the word. |
| `next` | list of strings | The words that may stand right after the word. |
| `then` | `number`, `word` or `homograph` | The reading when the cue matches. |
| `source` | string | Required. The source of the cue. |
| `words` | list of strings | Optional. The forms of the entry that the cue decides: az "üçün" is "for" after a noun, and "üçə" is only the number. With no `words`, the cue decides every form. The loader refuses a word that is no form of the entry. |
| `starts` | `true` | Optional, with a `then` of `word` only. The cue decides the word only when it starts a longer number, and `next` names the second word of that number. The word is then no number, and the number starts at the next word: ar "يوم التلات مية ريال" is Tuesday and 100. |

A cue holds `prev`, `next` or both. With both, both must match. A string is a word, or the name of a class with `@` before it. The class `@x` is the word list `cue_x`. Five classes need no list:

| Class | Matches |
|---|---|
| `@number` | Digits, or a cardinal word that is not an article and has no second meaning. |
| `@article` | A word of `article_one`. |
| `@ordinal` | An ordinal word. |
| `@word` | A word that is no number word, no article and no digits. |
| `@end` | No word: the word starts or ends the run. |

The verdicts:

| `then` | Result |
|---|---|
| `number` | The mention is sure, with the confidence 1.0. It replaces `Reason.ARTICLE` and `Reason.HOMOGRAPH`. |
| `word` | The word is no number, and the tagger gives no mention. |
| `homograph` | The mention keeps `Reason.HOMOGRAPH`. |

When no cue matches, the usual rules decide. Keep each `word` cue narrow and cite it: a wrong `word` cue removes a true number.

The older keys read as cues, after the cues of `context`: `number_after: [w]` is `{"prev": [w], "then": "number"}`, `weak_after: [w]` is `{"prev": [w], "then": "homograph"}`, and `weak_before: [w]` is `{"next": [w], "then": "homograph"}`. The keys `weak_at_end` and `joined_count` stay as they are.

### Vague quantifiers

The `vague_quantifier` entries list the words that state an amount with no exact number, such as "nekoliko" or "several". The `word` may hold several words ("a lot"). They have two effects: `tag_vague_quantities` reports them ([vague-quantities.md](vague-quantities.md)), and they stop a scale word after them from being a number.

A scale word, a collective or a hundred word worth one hundred right after such a word reads no number: "nekoliko milijuna ljudi" and "birkaç yüz kişi" hold no number. These cases decide the rest:

| Case | Example |
|---|---|
| A hundred word that takes no count reads when it goes on as a number, in a bound form or before a scale word. | "alguns cento e vinte" is 120, "algumas cem mil" is 100000 |
| A plural scale word of the list counts only the scale word after its `of` word. | "centenas de milhar" holds no number, "dezenas mil" reads "mil" |
| The effect goes through a chain of scale words, and past a word of `vague_clitic`. Punctuation ends it. | "nekoliko stotina tisuća", "nekoliko je tisuća" |
| A number word before the vague word cancels it. | "milijun više milijun" is two numbers, because "više" means "plus" there |
| A digit string before the vague word cancels it only when the vague word is itself a plural scale word. | "3 milhões mil" is two numbers |
| A group that a joiner adds after the scale words keeps the number. | "alguns mil e duzentos" is 1200 |

An entry whose word is a plural scale word or collective of the lexicon ("millions", "dezenas") gives a magnitude with the scale of that word. Every other entry gives an amount when it stands alone, and a magnitude when a scale word follows it ("several million").

## The writer block

A `writer` block makes the lexicon write numbers as words. `numtag.spell` runs it. The block holds rule sets that follow the text syntax of rule-based number formatting in ICU, the form of the CLDR files `common/rbnf/<lang>.xml`, and it says which rule set speaks each form. The rules of a lexicon come from CLDR where CLDR has them and carry a `source`. The CLDR data is under the Unicode License v3 (`LICENSE-CLDR`).

A script writes the writer block of a language, and a test checks that the file holds what the script writes. Do not edit a written block by hand. Change the script and run it: `python scripts/writer_pt.py pt-PT` writes the block into `numtag/lexicon/pt-PT.json`. `python scripts/allow_list.py pt-PT` writes the allow-list entries of the language in `tests/golden/onp-writers-allow/pt-PT.json`. `--check` compares and changes nothing.

`python scripts/writer_rbnf.py` writes the writer block of each language of its table from the CLDR RBNF file `scripts/cldr/<lang>.xml`. It keeps the number rules and the `-x` rule of the rule sets that the forms reach, reads the decimal rule `x.x` into the `decimal` key, and drops the other special rules, each rule that writes digits (`=#,##0=`, `=0=`) and each rule whose text is `ERROR`, which CLDR puts where no call reaches. The table names the rule set of each form, the rule sets of each gender and each choice that the XML does not give. Its key `rulesets` adds a rule set that the XML lacks, or replaces the rules of an XML rule set from a base value on, each with its source: in cy, the hundreds and the vigesimal numbers, and in ga, the numbers from 1000. The script follows the rules of ICU for four parts of the syntax. A rule text that starts with an apostrophe keeps the text after it. The private rule set `%%name` is the rule set `name`. A radix reads without its commas, so `11000000/1,000` has the radix 1000. A rule with a quotient and a remainder whose base value is not an even multiple of its divisor rolls back: ICU reads an even multiple of the divisor with the rule before it, so the script puts the text of that rule in `round`. The table can also give a `round` text for one rule, with its source: in sr, «двестоти» for the ordinal 200, where the rule writes «двестати». A `replace` text corrects a word or a call of the XML, with its source: in mt, the unit before a ten is the counting form, «tmienja u erbgħin». `decimal_text` gives the `x.x` rule of another CLDR release, with its source, when the XML reads the decimals in a way that the writer block cannot: lt reads «trys kablelis penki» with the rule of CLDR 44. The `maximum` of a form is one less than the base value of the first digit fallback (`=#,##0=`) that its rule sets reach, unless the table gives a lower one with its reason. CLDR RBNF has no fraction rules, so `fraction` is `null`. The script also writes `sr-Latn.json`, which extends `sr`: the writer block of sr with each Cyrillic letter as its Serbian Latin letter (`SCRIPTS` in the script holds the letters and their source).

| Key | Content |
|---|---|
| `source` | The quote and the file that give the rule sets. Required. |
| `rulesets` | An object. Each key is the name of a rule set, and each value is `{"source": ..., "rules": [...]}`. Required. |
| `forms` | An object. Each key is a form: `cardinal`, `ordinal` or `year`. Required, and it holds `cardinal`. |
| `decimal` | `{"word": ..., "places": ..., "read": ..., "source": ...}`. Required. The word between the whole part and the decimals, and the count of decimals that a reading keeps when the caller names none. `joined` of `true` writes the whole part, the word and the decimals with no space: ko "삼점일사". `ruleset` names the rule set that reads every number with decimals, also for a variant: the native variant of ko reads 3.14 as "삼점일사". `whole_ruleset` names the rule set of the whole part of a number with decimals, in place of the rule set of the call. `read` is `digits` (the default: one word for each decimal), `number` (the decimals as one number, after a zero word for each leading zero) or `fraction` (the whole part, a whole word and the decimals as a fraction of a power of ten, ru "две целых двадцать пять сотых"). `place_words` is a list of the words of 10, 100, 1000 and so on, for a language that says the power of ten before the count of the decimals: kk reads 3.14 "үш бүтін жүзден он төрт", with `["оннан", "жүзден", …]`. It needs the `read` `number`, no `variant_read` and a word for each of `places`. `spell` then raises `UnsupportedFormError` for more decimals than the list has words, and for `decimals="digits"` or the form `digits` of a number with decimals. A `fraction` read needs `by_case`, an object from a case name, and `nominative` for a call with no case, to `{"numerator": ..., "one": ..., "other": ..., "whole": {"one": ..., "other": ...}}`. `numerator` is the rule set of the whole part and of the count of the decimals. `one` and `other` are the rule sets of the power of ten after a count of the plural category `one` and after any other. `whole` holds the whole word after a whole part of each category. So ru reads 2.5 in the instrumental "двумя целыми пятью десятыми". `whole` and the case can hold more keys: the plural categories that the writer `plural` list names, and in `whole` the key `zero`. A key of `whole` is the whole word after a whole part of that category, and `zero` is the whole word after the whole part 0, which has no category. A `zero` of `""` omits the whole part, the whole word and the numerator of a whole part of 0: gl reads 0.725 "setecentas vinte e cinco milésimas". A key of the case other than `numerator`, `whole`, `one` and `other` is a rule set of the power of ten after a count of that category. A whole part or a count takes the key of its category when the object has it, and `other` when it does not, so an object with only `one` and `other` reads as before. The loader refuses a key that is neither `zero` nor a category of `plural`, with the lexicon, the place and the key in the message. cs reads 2.3 "dvě celé tři desetiny" with the categories `one`, `few` and `other`. `variant_read` is a list of more reads, each a `variant_spelling` after the spellings of `read`. A `decimals` argument of `spell` replaces them. `variant_word` is a list of more spellings of the decimal word: each gives every reading again with that word, as a `variant_spelling` after the readings with `word` (mwr: `"word": "दसमलव", "variant_word": ["दशमलव"]`). `fraction_limit` limits the `fraction` reading: `places` is the most decimal places, and each `unless` row has a `whole` pattern, a `numerator` pattern and a `numerator_below` value; the reading is left out when the whole part and the numerator match their patterns and the numerator is below the value. A key that a row does not name always matches. A call with `decimals="fraction"` for such a number raises `UnsupportedFormError`. |
| `scientific` | `{"times": ..., "source": ...}`. Optional. The words between the mantissa and the exponent: "kali sepuluh pangkat". A lexicon with no `scientific` has no exponent reading. More keys: `mantissa` (`"digits"` or `"number"`: how the decimals of the mantissa read, in place of the call's reading), `exponent` (a rule set that reads the exponent, in place of the rule set of the call: hr `"ordinal-f-acc"`), `after` (a word after the exponent: hr "potenciju"), and `variants`, a list of objects with `names`, `source` and the keys `exponent` and `after`, which replace those of the block. Each variant is one more `variant_spelling` of the cardinal form after the other spellings, and a call with `variant` set to one of its `names` selects it. |
| `fraction` | Optional. How a fraction "n/m" reads. See below. |
| `plural` | Optional. A list of `{"category": ..., "mod10": [...], "not_mod100": [...], "source": ...}` or `{"category": ..., "equals": [...], "source": ...}`: the CLDR plural categories of whole numbers. A number is in the first category whose `mod10` holds its last digit and whose `not_mod100` misses its last two digits, or whose `equals` holds the number itself. Every other number is `other`. ru: one is `mod10` [1], `not_mod100` [11]. gl: one is `equals` [1], so 21 and 101 are `other`. |

### Rules

A rule is an object with `value`, `text`, and optionally `radix`, `round` and `source`. `round` is a second rule text that the rule reads when the remainder is 0: pl `{"value": "2000", "text": "←%count← tysiące[ →→];", "round": "←%prefix←tysięczny;"}` reads "dwutysięczny" and "dwa tysiące pierwszy". The `value` is a base value as a whole number with no leading zero, or `-x` for the rule that reads a negative number. The `text` is the rule text. The loader refuses at once any other key and any other `value`, such as `x.x`, `Inf` or `010`.

The interpreter reads a whole number in a rule set like this. It picks the rule with the largest base value that is not above the number. The divisor is the radix (10 when the rule has none) raised to the largest exponent that keeps the divisor not above the base value. The quotient and the remainder of the number by the divisor fill the slots of the rule text. A rule set holds no rule for a number below its smallest base value, so it has a rule for 0, or the form sets a `minimum` that keeps the number out.

| Text | Meaning |
|---|---|
| `←←` | The quotient, read by the same rule set |
| `←%name←` | The quotient, read by the rule set `name` |
| `→→` | The remainder, read by the same rule set. In a `-x` rule it is the number with no sign |
| `→%name→` | The remainder, read by the rule set `name` |
| `=%name=` | The whole number, read by the rule set `name` |
| `[...]` | Text that stays out when the remainder is 0 |
| `[a\|b]` | `a` when the remainder is not 0, else `b`: "[тысяча →%o→\|тысячный]". This is no part of the ICU syntax |
| `$(cardinal,one{...}few{...}other{...})$` | The word of the plural category of the quotient, or the `other` word when the category has none: "тысяча", "тысячи", "тысяч" |
| any other character | Itself |

The soft hyphen U+00AD is dropped from the words, runs of spaces become one space, and the ends are trimmed. The writer of a lexicon is built on the first `spell` call for it, and it refuses then a rule text that holds any of the characters `$ # < >` outside a `$(cardinal,...)$`, which belong to other parts of the ICU syntax that the writer does not read, a quotient or remainder slot that names no `%` rule set, and a call to a rule set that the block lacks. The error names the rule set and the rule. A leading apostrophe is no part of this version and reads as text.

### Forms

A form has `variants`, a list of `{"ruleset": ..., "reason": ..., "source": ...}`. The list is in rank order: the first is the default reading. A `reason` is one of `standard`, `no_conjunction`, `variant_spelling` or `strong`. A variant can hold `names`, a non-empty list of lower-case ASCII words that say what the variant is. The `Spelling` of the variant carries them in its `names`: ar names the one-word hundreds `joined`, the spelling مائة with an alif `alif` and the spelling تريليون with ي `yaa`. A variant with no `names` gives a spelling with no names. A variant after the first can hold `whole_only`, which is `true`: a number with decimals and the form `digits` do not read it. mt and apc have it on the form before a noun (`attributive`): mt 2.5 is "tnejn punt ħamsa", not "żewġ punt ħames". Two variants with the same words count once. The spelling keeps the names of the first. When the first has a name and the later variant has exactly one, the spelling takes that name too: acw «تلطعش» (13) is `emphatic` and `colloquial`. A first spelling with no name stays without one. A difference of region or standard is no variant: it is another lexicon.

A form can also hold `gender`, an object from `masculine`, `feminine`, `neuter` or `plural` to a list of variants (`plural` is the plural of a form that has no gender in the plural, such as the Russian ordinal), and `case`, an object from a case name to a list of variants or to a `gender` object. A case with a `gender` object needs a gender: a call with no gender, or with a gender that the case does not list, raises `ValueError`, unless the object holds `variants`: a call with no gender or with an unlisted gender reads that list. ar uses it, so `spell("2", "ar", case="genitive")` reads the masculine oblique. A call that names a gender that the form does not list reads the `variants`. A call that names a case that the form does not list raises `ValueError`, and the message names the cases that the form has. A case takes the place of the gender. A form can hold `scale`, an object from `short` or `long` to a form with the same keys apart from `scale`. A call reads the form of the scale it names, or of the lexicon's `scale` setting when it names none. A form with no entry for that scale reads as itself. The `ordinal` form can hold `minimum`, a digit string: a call for a number below it, for a negative number or for a number with decimals raises `ValueError`. A form or a form of a scale can hold `maximum`, a digit string, for a lexicon with no scale word past that number. A whole number above it raises `ValueError`, and the message names the language and the maximum: a reading never drops digits. A caller that passes `scientific=True` gets the `scientific` form instead. The `year` form is optional: a lexicon with no `year` reads the cardinal. The form `digits` of `numtag.spell` uses the cardinal rule set for each digit.

### Decimals, negatives and size

A negative number reads with the `-x` rule of the rule set. A negative ordinal reads the same way when the ordinal rule set has a `-x` rule, and raises `ValueError` when it has none. A `decimal` word of `null` means the language has no decimal word, and a number with decimals raises `ValueError`. Otherwise a number with decimals reads as the whole part, the `decimal` word and one cardinal for each of the first `places` digits of the rounded decimals. The rounding goes half away from zero to `places` decimals. With `places` of 0 or less, a value under one half reads as 0. A value that would round to 0 at `places` decimals reads up to its first digit that is not 0, and the rounding goes to that digit.

With `scientific` set, a number with a mantissa and an exponent other than 0 reads as the mantissa, the `times` words and the exponent, each with the minus word where it is negative. The mantissa keeps `places` decimals, rounded half away from zero.

### Fractions

The `fraction` object holds these keys, one option in each item:

- `limit` (required): a fraction "n/m" with a denominator from 2 to `limit` reads as a mixed number.
- `named` (required): maps a denominator to its word ("azgen").
- `denominator` (required): the text of a denominator that `named` does not hold, where `{cardinal}` stands for the cardinal of the denominator.
- `single` (required): the text for a numerator of 1 with no whole part, where `{denominator}` stands for the denominator text.
- `source` (required): the source of the object.
- `over_one` (optional): `false` writes no fraction with the denominator 1, and the call raises `UnsupportedFormError`: id and ms have no part word for one.
- `mixed` (optional): `false` reads no whole part. See the `"mixed": false` reading below.
- `mixed_named` (optional): maps a denominator to the words that follow a whole part (kab "yiwen d wezgen"), where `named` holds the word with no whole part ("azgen").
- `plural` (optional): a suffix ("s") or a map from a word ending to its plural ending. In it, `{"o": "i", "a": "e"}` reads 2/3 as "due terzi".
- `by_count` (optional): a list of `{"count": ..., "ruleset": ...}`. With `mixed` set to `false`, a denominator that `named` does not hold reads with the rule set of the first item whose `count`, a regular expression, matches the whole numerator digit string. The rule set gives the case and number of the part: pl "dwie trzecie", "pięć trzecich". No plural ending is added. An item with `"bare": true` is the whole reading of the part: the rule set is written with no count before it (ar `{"count": "2", "ruleset": "fraction-dual", "bare": true}` reads 2/3 as "ثلثان").
- `ruleset` (optional, `"mixed": false` only): names a rule set that spells each denominator that `named` does not hold, with the `plural` ending after a numerator other than 1: in es, 3/56 reads "tres cincuentaiseisavos". With a `ruleset`, a `single` text that starts with `{denominator}` reads a numerator of 1 after the word of the part: in eu, `"{denominator} bat"` reads 1/3 as "heren bat". With a `ruleset`, a `denominator` text that holds `{numerator}` reads a fraction whose part is more than one word and whose numerator is not 1: in eu, `"{numerator} zati {cardinal}"` reads 13/47 as "hamahiru zati berrogeita zazpi".
- `variant_named` (optional): an object from a variant name (lower-case letters) to an object from a fraction "n/m" to a list of spellings. Each spelling is a `variant_spelling` of that exact positive fraction with the variant name in `names`, after the other spellings, and `variant="<name>"` selects it. In ar, `{"fuel": {"1/5": ["خمس"]}}` gives the bare part word, which the reader does not read back as 1/5 (unvocalised it is the cardinal).
- `variant_words` (optional): an object from a fraction to a list of more spellings. Each spelling is a `variant_spelling` after the spellings of the fraction, in the order of the list, and a spelling that is already in the result is not added again. A key `n/m` holds the forms of that exact fraction: in es, `"1/2": ["medio"]`. A key `/m` holds the forms of each fraction over `m` with a numerator from 1 to `m` - 1. In these forms, `{num}` is the numerator in the rule set of `numerator`: in nl, `"/4": ["{num} kwart"]` gives "drie kwart" for 3/4. A key `n/m` comes before a key `/m`. A negative fraction gets no variant. Each form reads back to its fraction.
- `variant_by_count` (optional, `"mixed": false` only): a list of more `by_count` lists. Each list gives one more `variant_spelling` of a positive fraction, after the `variant_words`, when its rule sets have a rule for the denominator: in bg, the long doublet "една единадесета" comes after "една единайсета".
- `mixed_for_ordinals` (optional, `"mixed": false` only): an object with `whole` (the words for a whole part after one and after any other count), `joiner` and `half`. A fraction n/m whose numerator ends in as many zeros as m has digits, and whose count and ordinal would read as one compound ordinal, reads as a mixed number: ru 20/3 is "шесть целых и две трети", 30/4 is "семь с половиной" and 20/2 is "десять". A ten before a unit makes no ordinal, so 10/2 stays "десять вторых".
- `scale_words` (optional): an object with the lists `words` and `mixed_words`. Each list holds keys of the block of the same name. A whole number that is a fraction times a place word gets one more `variant_spelling`: the fraction word, a space and the place word that the writer spells after one. The quotient takes the `words` key of its value, or else the `mixed_words` key of its part, and the form is given only when that key is in the list. A mixed form that `variant_words` lists for the quotient is given too. The count of a place word stays below the next place word. The optional list `places` holds the exponents of the place words that take such a form; with no `places`, every place word takes it. In mwr, `"places": [2]` gives the forms only before सौ. In hi, `{"words": ["5/4", "5/2"], "mixed_words": ["1/2", "3/4"]}` gives "सवा सौ" for 125 and "पौने पाँच लाख" for 475000. With no `scale_words`, no such form is given.
- `numerator` (optional, `"mixed": false` only): names the rule set of the numerator, in place of the cardinal: in es, `cardinal-m` reads 21/50 as "veintiún cincuentavos".
- `ordinal` (optional, `"mixed": false` only): `false` reads every denominator that `named` does not hold with the `denominator` text, also when its ordinal is one word: in bn, `"{cardinal} ভাগের {numerator} ভাগ"` reads 6/10 as "দশ ভাগের ছয় ভাগ".
- `joiner` (optional, `"mixed": false` only): the text between the numerator and the word of the denominator, a space by default: in bn, `"-"` reads 2/3 as "দুই-তৃতীয়াংশ".
- `words` (optional, `"mixed": false` only): maps a fraction "n/m" to the one text that reads it: in bn, `{"1/2": "আধা"}`.
- `mixed_words` (optional, `"mixed": false` only): maps the rest "n/m" of a fraction above one to a text with `{whole}`, the cardinal of the whole part, or `{next}`, the cardinal of the whole part plus one: in hi, `{"1/4": "सवा {whole}", "3/4": "पौने {next}"}` reads 9/4 as "सवा दो" and 7/4 as "पौने दो". The text is used only when the number it spells is below `mixed_words_below`, 100 by default, because before a hundred word the prefix counts the hundred ("सवा सौ" is 125). A fraction in `words` reads with `words`.
- `mixed_words_not_after` (optional): with `"mixed": false`, an object from a `mixed_words` key, or a numerator and a `named` denominator, to a regular expression. The writer does not use that mixed text when the regular expression matches the whole part from start to end, and the fraction then reads with the denominator words, or the call raises `UnsupportedFormError` where the lexicon has none. In he, `{"2/3": ".*0"}`: after a whole part that ends in 0, the word of the rest reads as a count that joins the whole («עשרים ושני שלישים» is 22/3, not 20 and 2/3). In fy, `{"1/2": ".*000000"}`: «ien miljoen en in heal» reads 1500000.  In id and ms, `{"1/2": ".*000"}`: «seribu setengah» reads 1500, so 2001/2 is «seribu satu perdua».
- `numerator_by_denominator` (optional, `"mixed": false` only): an object from a denominator to the rule set that spells the numerator of a fraction over it, in place of `numerator`: in he, `{"3": "cardinal-m", "4": "cardinal-m"}`, because «שלישים» and «רבעים» are masculine and the other part words are feminine.
- `mixed_words_below` (optional, `"mixed": false` only): a digit string, the exclusive upper bound of the number that `mixed_words` spells. In hu, `"1000000000000000000"` reads 1001/2 as "ötszáz és fél" and 201/2 as "száz és fél"; with the default 100, both read with the denominator words.
- `scale` (optional): an object from `long` or `short` to an object with `named`, `ruleset`, `numerator` or `by_count`. Each one replaces the key of the `fraction` object when the call or the lexicon has that scale: in en, `{"long": {"named": {"1000000000000": "billionth"}, "ruleset": "ordinal-gb-long"}}` reads 1/10^12 as "one billionth" in the long scale. A denominator that reads as an ordinal takes the ordinal form of the scale, with no key here.
- `capitalise` (optional, `"mixed": false` only): `true` starts the word of the denominator with a capital letter: in de, 2/3 reads "zwei Drittel".

A fraction "n/m" with a denominator from 2 to `limit` reads as a mixed number: the whole part, if it is not 0, then the rest. A fraction with a rest of 0 reads as in the last case below. When the object has `mixed_named` and the whole part is not 0, a denominator that `mixed_named` does not hold reads as in the last case below. When `named` holds the denominator, its word follows the whole part for a numerator of 1. For another numerator the word follows the cardinal of the numerator and takes the `plural` ending (kab "sin ifekṛad"). When `plural` is a map with no ending of that word, the fraction reads as in the last case below. For another denominator the rest is the cardinal of the numerator and the `denominator` text. A numerator of 1 with no whole part reads the `single` text. Every other fraction reads as the cardinal of the numerator and the ordinal of the denominator. A negative fraction starts with the minus word. A denominator of 0 raises `ValueError`.

A `fraction` of `null` means the language has no fraction words, and a fraction raises `UnsupportedFormError`.

With `"mixed": false` a fraction reads no whole part. It reads as the cardinal of the numerator and the word of the denominator. That word is the `named` word of the denominator, or the ordinal of the denominator when the ordinal is one word (20, 300, 1000), and it takes the `plural` ending after a numerator other than 1. Every other denominator reads as the `denominator` text. When that text holds `{numerator}`, the text is the whole reading, with the cardinal of the numerator in that place: in ro, `"{numerator} pe {cardinal}"` reads 3/25 as "trei pe douăzeci și cinci". A denominator of 1 raises `ValueError`, because the form has no word for it. So 2/3 reads "dois terços", 3/20 "três vigésimos", 5/11 "cinco onze avos" and 1/10000 "um dez mil avos". The keys `ruleset`, `numerator` and `capitalise` change this reading.

```json
{"fraction": {"limit": 20, "named": {"2": "setengah"}, "denominator": "per{cardinal}", "single": "se{denominator}", "source": "..."}}
```

With this object, 1/4 reads "seperempat", 2/3 reads "dua pertiga" and 3/2 reads "satu setengah".

---
[← Adding a language](adding-a-language.md) · [Home](index.md) · [Design →](design.md)

