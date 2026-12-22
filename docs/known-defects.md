# Known defects

<!-- agent-hint
covers: Wrong readings and spellings, one row for each strict xfail, with the issue, input, expected and actual value.
source: the strict xfails of tests/, scripts/known_defects.py
generated: yes, the whole page, by scripts/known_defects.py
verify: python scripts/known_defects.py --check
see: round-trip.md, rulings.md
-->

This page lists wrong readings and spellings of numtag. Each row gives an input, the correct result ("Expected") and the wrong result ("Actual"). The list is not complete: the [open issues](https://github.com/TigreGotico/numtag/issues) hold more defects.

## How to read a row

Each lexicon has its own table, and the table "other" holds the rest. "Language" is the second argument of the call. An input that is a plain text is the first argument of `tag_numbers`: for the language `eu` and the input `bi`, the call is `tag_numbers("bi", "eu")`. For `spell` and the other functions, the input names the function. When a test makes more than one call, the row shows the last call before the check fails and the number of different calls.

"Expected" and "Actual" are the two sides of the comparison that fails. A test can compare a part of the output, such as the values, the variants or the number words that numtag reads. When that part leaves out a text of the output, "from" and the output of the call follow it. A mention shows as its text and value, with the kind and the confidence when the test compares them. Two numbers in brackets, such as `[18, 28]` or `(0, 70)`, are the start and the end of a mention.

| Notation | Meaning |
|---|---|
| `holds X`, `does not hold X` | The output must contain X, or must not contain X. The items in "Actual" can be correct, and the defect is only that X is missing |
| `True`, `False` | The test checks a condition on the output |
| `no error` | The call must give a result, and it raises the error in "Actual" |
| `no call`, with the language `-` | The test calls no public function |
| `several` | The test calls more than one language, and "Actual" names the languages that fail |
| `variant` | The language is a lexicon that the test makes |
| `\xa0`, `\u200c` | A no-break space and a zero width non-joiner, written as Python escapes |
| ` …` | The cell is cut |

## Run a row or add a defect

Each row is a strict xfail of `tests/`: a test that must fail while the defect is open. After a fix the test passes, and the test run reports an error until the xfail marker is removed. Then `python scripts/known_defects.py` removes the row from this page.

`python -m pytest --runxfail <test>`, with the name in the "Test" column, shows the comparison that fails. A test with more than one row runs all its rows. `python -m pytest --collect-only -q <test>` lists the name of each case.

To add a defect, write a test that fails in the `tests/` file of the language and mark it with `pytest.mark.xfail(strict=True, raises=AssertionError, reason="#<issue>: <what is wrong>")`. When the call raises an error, name that error in `raises`. The reason names the open issue. Then run `python scripts/known_defects.py`. `tests/test_docs.py` checks that each xfail is strict, that it names an issue, and that this page lists it. No check asks GitHub if the issue is open.

## Defects

411 strict xfails name 179 open issues.

### ar

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `ألفان ومليون` | `[('ألفان ومليون', '1002000', 'cardinal')]` | `[('ألفان', '2000', 'cardinal'), ('مليون', '1000000', 'cardinal')]` | `tests/test_grammar_ar.py::test_ar_a_larger_scale_joined_with_and_adds` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `خمسة آلاف ومليون` | `[('خمسة آلاف ومليون', '1005000', 'cardinal')]` | `[('خمسة آلاف', '5000', 'cardinal'), ('مليون', '1000000', 'cardinal')]` | `tests/test_grammar_ar.py::test_ar_a_larger_scale_joined_with_and_adds` |
| [#238](https://github.com/TigreGotico/numtag/issues/238) | ar | `55,5 مليار` | `[('55,5 مليار', '55500000000', 'cardinal')]` | `[('مليار', '1000000000', 'cardinal')]` | `tests/test_grammar_ar.py::TestOpenIssues::test_decimal_comma_before_a_scale_word` |
| [#261](https://github.com/TigreGotico/numtag/issues/261) | ar | `ناس ميتين` | `[]` | `[('ميتين', '200', 'cardinal')]` | `tests/test_grammar_ar.py::test_ar_the_homograph_mitein_after_a_noun_is_a_word` |
| [#263](https://github.com/TigreGotico/numtag/issues/263) | ar | `الألف` | `[('1000', 'ordinal')]` | `[('1000', 'cardinal')] from [('الألف', '1000')]` | `tests/test_open_issues_ar.py::test_a_definite_round_number_is_an_ordinal` |
| [#263](https://github.com/TigreGotico/numtag/issues/263) | ar | `الثلاثون` | `[('30', 'ordinal')]` | `[('30', 'cardinal')] from [('الثلاثون', '30')]` | `tests/test_open_issues_ar.py::test_a_definite_round_number_is_an_ordinal` |
| [#263](https://github.com/TigreGotico/numtag/issues/263) | ar | `العشرون` | `[('20', 'ordinal')]` | `[('20', 'cardinal')] from [('العشرون', '20')]` | `tests/test_open_issues_ar.py::test_a_definite_round_number_is_an_ordinal` |
| [#263](https://github.com/TigreGotico/numtag/issues/263) | ar | `المئة` | `[('100', 'ordinal')]` | `[('100', 'cardinal')] from [('المئة', '100')]` | `tests/test_open_issues_ar.py::test_a_definite_round_number_is_an_ordinal` |
| [#267](https://github.com/TigreGotico/numtag/issues/267) | ar | `بخمسمية الف` | `[('خمسمية الف', '500000', 'cardinal')]` | `[('بخمسمية الف', '500000', 'cardinal')]` | `tests/test_grammar_ar.py::TestOpenIssues::test_proclitic_ba_stays_outside_the_span` |
| [#890](https://github.com/TigreGotico/numtag/issues/890) | ar | `خُمْس` | `[('خُمْس', '0.2', 'fraction')]` | `[('خُمْس', '5', 'cardinal')]` | `tests/test_grammar_ar.py::TestArabic::test_a_vowelled_part_word_is_a_fraction` |
| [#890](https://github.com/TigreGotico/numtag/issues/890) | ar | `عشر (the last of 10 calls)` | `[[('0.2', 'fraction')], [('1/7', 'fraction')], [('0.125', 'fraction')], [('1/9', 'fraction')], [('0.1', 'fraction')]]` | `[[('5', 'cardinal')], [('7', 'cardinal')], [], [('9', 'cardinal')], [('10', 'cardinal')]] from [('عشر', '10')]` | `tests/test_writer.py::TestArabic::test_the_fuel_spelling_reads_back` |

### az

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | az | `on iki kvintilyon üç yüz qırx beş` | `[('on iki kvintilyon üç yüz qırx beş', '12000000000000000345', 'cardinal')]` | `[('on iki', '12', 'cardinal'), ('üç yüz qırx beş', '345', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::test_az_kvintilyon_scales_the_count` |

### bg

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#99](https://github.com/TigreGotico/numtag/issues/99) | bg | `пет стотици хиляди` | `[('пет стотици хиляди', '500000', 'cardinal')]` | `[('пет', '5', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_bulgarian_counted_hundreds_before_thousand` |
| [#744](https://github.com/TigreGotico/numtag/issues/744) | bg | `десет трети` | `['10/3']` | `['13'] from [('десет трети', '13')]` | `tests/test_writer.py::TestBulgarian::test_ten_thirds_reads_back` |
| [#745](https://github.com/TigreGotico/numtag/issues/745) | bg | `spell('2.25', form='cardinal')` | `'две цяло и двайсет и пет'` | `'два цяло и двайсет и пет' from ('два цяло и двайсет и пет', 'два цяло и двадесет и пет')` | `tests/test_writer.py::TestBulgarian::test_the_whole_part_of_a_decimal_agrees_with_tsyalo` |
| [#746](https://github.com/TigreGotico/numtag/issues/746) | bg | `София е милионен град с милионна армия` | `[]` | `[('милионен', '1000000'), ('милионна', '1000000')]` | `tests/test_writer.py::TestBulgarian::test_a_bare_scale_ordinal_is_an_adjective` |
| [#756](https://github.com/TigreGotico/numtag/issues/756) | bg | `нула двайсети` | `['0']` | `['0', '20'] from [('нула', '0'), ('двайсети', '20')]` | `tests/test_writer.py::TestBulgarian::test_a_count_of_zero_or_1001_reads_back` |

### bn

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#453](https://github.com/TigreGotico/numtag/issues/453) | bn | `spell('200')` | `holds 'দু শ'` | `['দুশো', 'দুইশো']` | `tests/test_open_issues_bn.py::test_two_hundred_has_the_bengali_variants` |
| [#455](https://github.com/TigreGotico/numtag/issues/455) | bn | `তাপমাত্রা ঋণ পাঁচ ডিগ্রি` | `[('ঋণ পাঁচ', '-5', 'cardinal')]` | `[('পাঁচ', '5', 'cardinal')]` | `tests/test_grammar_bn.py::TestOrdinalsAndHalf::test_a_negative_takes_rin` |
| [#534](https://github.com/TigreGotico/numtag/issues/534) | bn | `চার লাখ এক-চতুর্থাংশ (the last of 2 calls)` | `['100000.25']` | `['400000', '0.25'] from [('চার লাখ', '400000'), ('এক-চতুর্থাংশ', '0.25')]` | `tests/test_open_issues_bn.py::test_fraction_above_one_reads_back_as_one_value` |
| [#534](https://github.com/TigreGotico/numtag/issues/534) | bn | `ঋণ সওয়া তিন (the last of 2 calls)` | `['-3.25']` | `['3.25'] from [('সওয়া তিন', '3.25')]` | `tests/test_open_issues_bn.py::test_negative_fraction_keeps_its_sign_on_read_back` |
| [#534](https://github.com/TigreGotico/numtag/issues/534) | bn | `ঋণ এক` | `['-1']` | `['1'] from [('এক', '1')]` | `tests/test_open_issues_bn.py::test_rin_ek_is_minus_one` |
| [#550](https://github.com/TigreGotico/numtag/issues/550) | bn | `চোদ্দ` | `['14']` | `[]` | `tests/test_open_issues_bn.py::test_attested_spelling_reads_its_value` |
| [#673](https://github.com/TigreGotico/numtag/issues/673) | bn | `সাড়ে আঠারোশো` | `['1850']` | `['1800'] from [('আঠারোশো', '1800')]` | `tests/test_open_issues_bn.py::test_a_half_word_before_a_one_word_hundred_adds_a_half_of_the_hundred` |
| [#673](https://github.com/TigreGotico/numtag/issues/673) | bn | `সাড়ে তিনশো` | `['350']` | `['300'] from [('তিনশো', '300')]` | `tests/test_open_issues_bn.py::test_a_half_word_before_a_one_word_hundred_adds_a_half_of_the_hundred` |
| [#673](https://github.com/TigreGotico/numtag/issues/673) | bn | `সাড়ে দুইশো` | `['250']` | `['200'] from [('দুইশো', '200')]` | `tests/test_open_issues_bn.py::test_a_half_word_before_a_one_word_hundred_adds_a_half_of_the_hundred` |
| [#925](https://github.com/TigreGotico/numtag/issues/925) | bn | `একটা বই` | `[True]` | `[False] from [('একটা', '1')]` | `tests/test_open_issues_bn.py::test_ekta_before_a_noun_is_weak` |
| [#925](https://github.com/TigreGotico/numtag/issues/925) | bn | `একটি বই` | `[True]` | `[False] from [('একটি', '1')]` | `tests/test_open_issues_bn.py::test_ekta_before_a_noun_is_weak` |
| [#926](https://github.com/TigreGotico/numtag/issues/926) | bn | `তিন ভাগের এক ভাগই` | `['1/3']` | `['3', '1'] from [('তিন', '3'), ('এক', '1')]` | `tests/test_open_issues_bn.py::test_a_suffix_on_the_last_bhag_keeps_the_fraction` |

### ca

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#295](https://github.com/TigreGotico/numtag/issues/295) | ca | `un onzè` | `[('un onzè', '1/11')]` | `[('un', '1'), ('onzè', '11')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#342](https://github.com/TigreGotico/numtag/issues/342) | ca | `un dissetè` | `[('un dissetè', '1/17', 'fraction')]` | `[('un', '1', 'cardinal'), ('dissetè', '17', 'ordinal')]` | `tests/test_grammar_ibero.py::test_an_article_before_a_denominator_above_ten_is_one_fraction` |

### ca-ES-valencia

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#342](https://github.com/TigreGotico/numtag/issues/342) | ca-ES-valencia | `un desseté` | `[('un desseté', '1/17', 'fraction')]` | `[('un', '1', 'cardinal'), ('desseté', '17', 'ordinal')]` | `tests/test_grammar_ibero.py::test_an_article_before_a_denominator_above_ten_is_one_fraction` |

### cs

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | cs | `dvanáct trilionů tři sta čtyřicet pět` | `[('dvanáct trilionů tři sta čtyřicet pět', '12000000000000000345', 'cardinal')]` | `[('dvanáct', '12', 'cardinal'), ('tři sta čtyřicet pět', '345', 'cardinal')]` | `tests/test_grammar_slavic.py::test_cs_a_scale_word_above_million_scales_the_count` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | cs | `jeden trilion jedna` | `[('jeden trilion jedna', '1000000000000000001', 'cardinal')]` | `[('jeden', '1', 'cardinal'), ('jedna', '1', 'cardinal')]` | `tests/test_grammar_slavic.py::test_cs_a_scale_word_above_million_scales_the_count` |
| [#368](https://github.com/TigreGotico/numtag/issues/368) | cs | `jedna stá padesátá` | `1` | `2 from [('jedna', '1'), ('stá padesátá', '150')]` | `tests/test_grammar_slavic.py::test_cs_a_fraction_part_above_99_is_one_mention` |
| [#918](https://github.com/TigreGotico/numtag/issues/918) | cs | `Bylo jich kolem tisíce.` | `['tisíce']` | `[]` | `tests/test_vanished_words.py::test_a_known_vanished_word` |

### da

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#163](https://github.com/TigreGotico/numtag/issues/163) | da | `minus fem og tyve` | `[('minus fem og tyve', '-25', 'cardinal')]` | `[('minus fem', '-5', 'cardinal'), ('tyve', '20', 'cardinal')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_minus_before_units_and_tens` |
| [#253](https://github.com/TigreGotico/numtag/issues/253) | da | `klokken to en halv time senere` | `[('to', '2', 'cardinal'), ('en halv', '0.5', 'fraction')]` | `[('to en halv', '2.5', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_clock_two_then_half_an_hour` |
| [#253](https://github.com/TigreGotico/numtag/issues/253) | da | `side to en halv side lang` | `[('to', '2', 'cardinal'), ('en halv', '0.5', 'fraction')]` | `[('to en halv', '2.5', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_page_two_then_half_a_page` |
| [#253](https://github.com/TigreGotico/numtag/issues/253) | da | `fire og tyve` | `[('fire og tyve', '24', 'cardinal')]` | `[('fire', '4', 'cardinal'), ('tyve', '20', 'cardinal')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_split_four_and_twenty` |
| [#479](https://github.com/TigreGotico/numtag/issues/479) | da | `to halve priser` | `[('to', '2', 'cardinal')]` | `[('to halve', '1', 'cardinal')]` | `tests/test_grammar_germanic.py::TestNordicFractions::test_halve_before_a_noun_is_an_adjective` |

### de

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#148](https://github.com/TigreGotico/numtag/issues/148) | de | `der fuenfte Tag` | `[('fuenfte', '5', 'ordinal')]` | `[]` | `tests/test_grammar_germanic.py::test_de_the_ascii_spellings_of_the_umlaut_number_words` |
| [#148](https://github.com/TigreGotico/numtag/issues/148) | de | `der zwoelfte Tag` | `[('zwoelfte', '12', 'ordinal')]` | `[]` | `tests/test_grammar_germanic.py::test_de_the_ascii_spellings_of_the_umlaut_number_words` |
| [#148](https://github.com/TigreGotico/numtag/issues/148) | de | `in fuenf Tagen` | `[('fuenf', '5', 'cardinal')]` | `[]` | `tests/test_grammar_germanic.py::test_de_the_ascii_spellings_of_the_umlaut_number_words` |
| [#148](https://github.com/TigreGotico/numtag/issues/148) | de | `in fuenfzehn Tagen` | `[('fuenfzehn', '15', 'cardinal')]` | `[]` | `tests/test_grammar_germanic.py::test_de_the_ascii_spellings_of_the_umlaut_number_words` |
| [#148](https://github.com/TigreGotico/numtag/issues/148) | de | `in fuenfzig Tagen` | `[('fuenfzig', '50', 'cardinal')]` | `[]` | `tests/test_grammar_germanic.py::test_de_the_ascii_spellings_of_the_umlaut_number_words` |
| [#148](https://github.com/TigreGotico/numtag/issues/148) | de | `in zwoelf Tagen` | `[('zwoelf', '12', 'cardinal')]` | `[]` | `tests/test_grammar_germanic.py::test_de_the_ascii_spellings_of_the_umlaut_number_words` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Der Elf Legolas` | `[]` | `[('Elf', '11', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Er hat es außer Acht gelassen` | `[]` | `[('Acht', '8', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Nimm dich in Acht` | `[]` | `[('Acht', '8', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Tausend Dank` | `[]` | `[('Tausend', '1000', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#216](https://github.com/TigreGotico/numtag/issues/216) | de | `hundertdreiviertel` | `[('hundertdreiviertel', '100.75', 'fraction')]` | `[('hundertdreiviertel', '25.75', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_hundred_and_three_quarters_compound` |
| [#216](https://github.com/TigreGotico/numtag/issues/216) | de | `einhundertdreiviertel` | `[('einhundertdreiviertel', '100.75', 'fraction')]` | `[('einhundertdreiviertel', '25.75', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_one_hundred_and_three_quarters_compound` |
| [#216](https://github.com/TigreGotico/numtag/issues/216) | de | `zweihunderteinviertel` | `[('zweihunderteinviertel', '200.25', 'fraction')]` | `[('zweihunderteinviertel', '50.25', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_two_hundred_and_a_quarter_compound` |
| [#249](https://github.com/TigreGotico/numtag/issues/249) | de | `Ein Paar Schuhe.` | `[('Ein', '1')]` | `[]` | `tests/test_vague.py::TestCoupleAndPaar::test_ein_paar_with_a_capital_is_one_pair` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `Im Urlaub las sie hundertundeinen Krimi, einen nach dem anderen.` | `[([18, 33], 'cardinal', '101')]` | `[([18, 33], 'cardinal', '101'), ([41, 46], 'cardinal', '1')] from [('hundertundeinen', '101'), ('einen', '1')]` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('100', case='nominative', form='ordinal', gender='masculine')` | `holds 'hundertste'` | `['einhundertste', 'einhundertster']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('1001', case='accusative', form='cardinal', gender='feminine') (the last of 2 calls)` | `holds 'tausendundeine'` | `['eintausendeine']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('1001', case='dative', form='cardinal', gender='feminine') (the last of 2 calls)` | `holds 'tausendundeiner'` | `['eintausendeiner']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('101', form='cardinal')` | `holds 'hunderteins'` | `['einhunderteins']` | `tests/test_bench_gold_de.py::test_undein` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `Auf dem Tisch lag ein halber Laib Brot, der noch ganz frisch war.` | `[([22, 28], 'fraction', '1/2')]` | `[([18, 28], 'fraction', '1/2')] from [('ein halber', '0.5')]` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `Das Kind wollte noch eine halbe Portion Eis bestellen, bevor wir gingen.` | `[([26, 31], 'fraction', '1/2')]` | `[([21, 31], 'fraction', '1/2')] from [('eine halbe', '0.5')]` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `Die Sängerin sang das Lied einen halben Ton höher als sonst.` | `[([33, 39], 'fraction', '1/2')]` | `[([27, 39], 'fraction', '1/2')] from [('einen halben', '0.5')]` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `Zum Essen bestellte er eine halbe Flasche Wein und ein Glas Wasser.` | `[([28, 33], 'fraction', '1/2')]` | `[([23, 33], 'fraction', '1/2'), ([51, 54], 'cardinal', '1')] from [('eine halbe', '0.5'), ('ein', '1')]` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `spell('1/2', case='accusative', form='cardinal', gender='masculine')` | `holds 'halben'` | `['ein halb']` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `spell('1/2', case='nominative', form='cardinal', gender='feminine')` | `holds 'halbe'` | `['ein halb']` | `tests/test_bench_gold_de.py::test_halb` |
| [#605](https://github.com/TigreGotico/numtag/issues/605) | de | `spell('3/4', form='cardinal')` | `holds 'dreiviertel'` | `['drei viertel'] from ('drei Viertel', 'drei viertel')` | `tests/test_bench_gold_de.py::test_dreiviertel` |
| [#605](https://github.com/TigreGotico/numtag/issues/605) | de | `spell('3/4', form='cardinal')` | `holds 'dreiviertel'` | `['drei viertel'] from ('drei Viertel', 'drei viertel')` | `tests/test_bench_gold_de.py::test_dreiviertel` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `mit drei Vierteln` | `[('drei Vierteln', '0.75', 'fraction')]` | `[('drei', '3', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `sieben Achteln` | `[('sieben Achteln', '0.875', 'fraction')]` | `[('sieben', '7', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `vier Hundertsteln` | `[('vier Hundertsteln', '0.04', 'fraction')]` | `[('vier', '4', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `zu zwei Dritteln aufgebraucht` | `[('zwei Dritteln', '2/3', 'fraction')]` | `[('zwei', '2', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#915](https://github.com/TigreGotico/numtag/issues/915) | de | `drei Halbe` | `[('drei Halbe', '1.5')]` | `[('drei', '3'), ('Halbe', '0.5')]` | `tests/test_open_issues_misc.py::test_drei_halbe_is_three_halves` |

### de-CH

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#291](https://github.com/TigreGotico/numtag/issues/291) | gsw | `zwänzg` | `[('zwänzg', '20')]` | `[]` | `tests/test_lexicon_format.py::TestLanguageTags::test_swiss_german_reads_its_twenty` |
| [#915](https://github.com/TigreGotico/numtag/issues/915) | de-CH | `drei Halbe` | `[('drei Halbe', '1.5')]` | `[('drei', '3'), ('Halbe', '0.5')]` | `tests/test_open_issues_misc.py::test_drei_halbe_is_three_halves` |

### de-LI

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#915](https://github.com/TigreGotico/numtag/issues/915) | de-LI | `drei Halbe` | `[('drei Halbe', '1.5')]` | `[('drei', '3'), ('Halbe', '0.5')]` | `tests/test_open_issues_misc.py::test_drei_halbe_is_three_halves` |

### el

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#860](https://github.com/TigreGotico/numtag/issues/860) | el | `δύο δέκατα τρίτα` | `[('δύο δέκατα τρίτα', '2/13')]` | `[('δύο δέκατα', '1/5'), ('τρίτα', '3')]` | `tests/test_writer.py::TestGreek::test_a_count_before_a_compound_part_word_reads_back` |
| [#860](https://github.com/TigreGotico/numtag/issues/860) | el | `μηδέν πέμπτα (the last of 2 calls)` | `['μηδέν πέμπτα']` | `['μηδέν', 'πέμπτα']` | `tests/test_writer.py::TestGreek::test_a_fraction_with_the_count_zero_reads_back` |

### en

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#115](https://github.com/TigreGotico/numtag/issues/115) | en | `tag_vague_quantities('many scores') (the last of 2 calls)` | `(0.4, ['homograph'])` | `(1.0, []) from [('many scores', 'magnitude')]` | `tests/test_vague.py::test_a_scale_word_with_a_homograph_sense_gives_the_homograph_confidence` |
| [#115](https://github.com/TigreGotico/numtag/issues/115) | en | `tag_vague_quantities('several scores were averaged') (the last of 2 calls)` | `(0.4, ['homograph'])` | `(1.0, []) from [('several scores', 'magnitude')]` | `tests/test_vague.py::test_a_scale_word_with_a_homograph_sense_gives_the_homograph_confidence` |
| [#116](https://github.com/TigreGotico/numtag/issues/116) | en | `tag_vague_quantities('thousands of millions') (the last of 2 calls)` | `[('thousands of millions', 'magnitude')]` | `[('thousands', 'magnitude'), ('millions', 'magnitude')]` | `tests/test_vague.py::test_a_scale_word_of_a_scale_word_is_one_magnitude` |
| [#118](https://github.com/TigreGotico/numtag/issues/118) | en | `tag_vague_quantities('How many people came?') (the last of 2 calls)` | `[]` | `[('many', 'amount')]` | `tests/test_vague.py::test_many_in_a_question_or_after_as_is_no_vague_quantity` |
| [#118](https://github.com/TigreGotico/numtag/issues/118) | en | `tag_vague_quantities('as many as 6,000 people') (the last of 2 calls)` | `[]` | `[('many', 'amount')]` | `tests/test_vague.py::test_many_in_a_question_or_after_as_is_no_vague_quantity` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | en | `a million billion` | `[('a million billion', '1000000000000000')]` | `[('a million', '1000000')]` | `tests/test_open_issues_en.py::test_a_million_billion_is_ten_to_the_fifteenth` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | en | `a million billion` | `['million', 'billion']` | `['million'] from [('a million', '1000000')]` | `tests/test_vanished_words.py::test_a_scale_word_after_a_scale_word_does_not_vanish` |
| [#166](https://github.com/TigreGotico/numtag/issues/166) | en | `one point five million two thousand` | `[('one point five million two thousand', '1502000', 'cardinal')]` | `[('one point five million', '1500000', 'cardinal'), ('two thousand', '2000', 'cardinal')]` | `tests/test_grammar_en.py::test_en_a_group_after_a_decimal_scale_adds` |
| [#166](https://github.com/TigreGotico/numtag/issues/166) | en | `two point five million three hundred` | `[('two point five million three hundred', '2500300', 'cardinal')]` | `[('two point five million', '2500000', 'cardinal'), ('three hundred', '300', 'cardinal')]` | `tests/test_grammar_en.py::test_en_a_group_after_a_decimal_scale_adds` |
| [#228](https://github.com/TigreGotico/numtag/issues/228) | en | `5 thousand 2 hundred` | `[('5 thousand 2 hundred', '5200', 'cardinal')]` | `[('5 thousand', '5000', 'cardinal')]` | `tests/test_grammar_en.py::TestOpenIssues::test_en_digit_groups_of_thousand_and_hundred` |
| [#273](https://github.com/TigreGotico/numtag/issues/273) | en | `2 hundred` | `[('2 hundred', '200', 'cardinal')]` | `[]` | `tests/test_grammar_en.py::TestOpenIssues::test_en_digit_before_hundred` |
| [#276](https://github.com/TigreGotico/numtag/issues/276) | en | `nine six three` | `['963']` | `['9', '6', '3'] from [('nine', '9'), ('six', '6'), ('three', '3')]` | `tests/test_open_issues_misc.py::test_spoken_digit_sequence_reads_as_one_number` |
| [#276](https://github.com/TigreGotico/numtag/issues/276) | en | `nineteen oh five` | `['1905']` | `['19', '5'] from [('nineteen', '19'), ('five', '5')]` | `tests/test_open_issues_misc.py::test_spoken_digit_sequence_reads_as_one_number` |
| [#276](https://github.com/TigreGotico/numtag/issues/276) | en | `nought point five` | `['0.5']` | `['5'] from [('five', '5')]` | `tests/test_open_issues_misc.py::test_spoken_digit_sequence_reads_as_one_number` |
| [#343](https://github.com/TigreGotico/numtag/issues/343) | en | `one million, one hundredth` | `[('1000100', 'ordinal')]` | `[('1000000', 'cardinal'), ('0.01', 'fraction')] from [('one million', '1000000'), ('one hundredth', '0.01')]` | `tests/test_open_issues_en.py::test_an_ordinal_with_a_comma_before_one_hundredth` |
| [#393](https://github.com/TigreGotico/numtag/issues/393) | en | `spell('100', form='ordinal')` | `['one hundredth', 'hundredth']` | `['hundredth']` | `tests/test_open_issues_en.py::test_bare_ordinal_is_a_variant` |
| [#393](https://github.com/TigreGotico/numtag/issues/393) | en | `spell('1000', form='ordinal')` | `['one thousandth', 'thousandth']` | `['thousandth']` | `tests/test_open_issues_en.py::test_bare_ordinal_is_a_variant` |
| [#393](https://github.com/TigreGotico/numtag/issues/393) | en | `spell('1000000', form='ordinal')` | `['one millionth', 'millionth']` | `['millionth']` | `tests/test_open_issues_en.py::test_bare_ordinal_is_a_variant` |
| [#676](https://github.com/TigreGotico/numtag/issues/676) | en | `one one-hundredth` | `['0.01']` | `['1', '0.01'] from [('one', '1'), ('one-hundredth', '0.01')]` | `tests/test_open_issues_en.py::test_one_hundredth_with_a_hyphen` |
| [#676](https://github.com/TigreGotico/numtag/issues/676) | en | `thirty-three and seventy-five one-hundredths shares` | `['33.75']` | `['33', '75', '1'] from [('thirty-three', '33'), ('seventy-five', '75'), ('one', '1')]` | `tests/test_open_issues_en.py::test_one_hundredth_with_a_hyphen` |
| [#676](https://github.com/TigreGotico/numtag/issues/676) | en | `two one-hundredths` | `['0.02']` | `['2', '1'] from [('two', '2'), ('one', '1')]` | `tests/test_open_issues_en.py::test_one_hundredth_with_a_hyphen` |
| [#678](https://github.com/TigreGotico/numtag/issues/678) | en | `one twenty-fifth of the cake` | `['0.04']` | `['1', '25'] from [('one', '1'), ('twenty-fifth', '25')]` | `tests/test_open_issues_en.py::test_one_compound_part_before_of` |
| [#873](https://github.com/TigreGotico/numtag/issues/873) | en | `one billion nine hundred and ninety-nine thousand nine hundred and ninety-nine million nine hundred and ninety-nine thousand nine hundred and ninety-ninth (the last of 2 calls)` | `no error` | `IndexError: list index out of range` | `tests/test_writer.py::TestEnglish::test_a_long_scale_ordinal_at_the_end_reads` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | en | `The error was one hundredth of a second.` | `[('one hundredth', '0.01')]` | `[('one hundredth', '0.01'), ('second', '2')]` | `tests/test_open_issues_en.py::test_second_as_a_unit_of_time_is_no_number` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | en | `Wait a second.` | `[]` | `[('second', '2')]` | `tests/test_open_issues_en.py::test_second_as_a_unit_of_time_is_no_number` |
| [#922](https://github.com/TigreGotico/numtag/issues/922) | en | `Pope Pius X (Italian: Pio X; born Giuseppe Melchiorre Sarto; 2 June 1835 – 20 August 1914) was head of the Catholic Church from 4 August 1903 until his death in August 1914.` | `[('X', '10'), ('X', '10')]` | `[('X', '10'), ('2', '2')] from [('X', '10'), ('2', '2'), ('1835', '1835'), ('20', '20'), ('1914', '1914'), ('4', '4'), ('1903', '1903'), ('1914', '1914')]` | `tests/test_open_issues_en.py::test_the_regnal_number_after_pio` |

### eo

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#898](https://github.com/TigreGotico/numtag/issues/898) | eo | `miliono` | `[('miliono', '1000000')]` | `[]` | `tests/test_open_issues_misc.py::test_eo_miliono_is_a_million` |
| [#898](https://github.com/TigreGotico/numtag/issues/898) | eo | `miliono kvincent sepdek ok mil sesdek sep (the last of 2 calls)` | `True` | `False from [('kvincent sepdek ok mil sesdek sep', '578067')]` | `tests/test_writer_rbnf.py::TestReadBack::test_eo_a_bare_scale_noun_reads_back` |
| [#901](https://github.com/TigreGotico/numtag/issues/901) | eo | `du milionoja (the last of 2 calls)` | `True` | `False from [('du', '2')]` | `tests/test_writer_rbnf.py::TestReadBack::test_eo_the_ordinal_of_a_round_scale_noun_reads_back` |

### es

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#108](https://github.com/TigreGotico/numtag/issues/108) | es | `cien por cien y cinco por ciento` | `[('cien', '100', 'cardinal'), ('cinco', '5', 'cardinal')]` | `[('cien', '100', 'cardinal'), ('cien y cinco', '105', 'cardinal')]` | `tests/test_grammar_ibero.py::test_es_a_number_after_a_percent_phrase_starts_a_new_number` |
| [#111](https://github.com/TigreGotico/numtag/issues/111) | es | `Llegó a casa a las mil y quinientas.` | `[]` | `[('mil y quinientas', '1500', 'cardinal')]` | `tests/test_grammar_ibero.py::test_es_las_mil_y_quinientas_is_an_idiom_with_no_number` |
| [#111](https://github.com/TigreGotico/numtag/issues/111) | es | `entre los mil y quinientos euros` | `[('mil', '1000', 'cardinal'), ('quinientos', '500', 'cardinal')]` | `[('mil y quinientos', '1500', 'cardinal')]` | `tests/test_grammar_ibero.py::test_es_the_range_guard_skips_an_article_after_entre` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el decimonona mes` | `[('decimonona', '19', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el decimonono mes` | `[('decimonono', '19', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoctava mes` | `[('trigesimoctava', '38', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoctavo mes` | `[('trigesimoctavo', '38', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimocuarta mes` | `[('trigesimocuarta', '34', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimocuarto mes` | `[('trigesimocuarto', '34', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimonovena mes` | `[('trigesimonovena', '39', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimonoveno mes` | `[('trigesimonoveno', '39', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoprimer mes` | `[('trigesimoprimer', '31', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoprimera mes` | `[('trigesimoprimera', '31', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoprimero mes` | `[('trigesimoprimero', '31', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoquinta mes` | `[('trigesimoquinta', '35', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoquinto mes` | `[('trigesimoquinto', '35', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimosegunda mes` | `[('trigesimosegunda', '32', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimosegundo mes` | `[('trigesimosegundo', '32', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimosexta mes` | `[('trigesimosexta', '36', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimosexto mes` | `[('trigesimosexto', '36', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoséptima mes` | `[('trigesimoséptima', '37', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimoséptimo mes` | `[('trigesimoséptimo', '37', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimotercer mes` | `[('trigesimotercer', '33', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimotercera mes` | `[('trigesimotercera', '33', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el trigesimotercero mes` | `[('trigesimotercero', '33', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#139](https://github.com/TigreGotico/numtag/issues/139) | es | `el vigesimotercer mes` | `[('vigesimotercer', '23', 'ordinal')]` | `[]` | `tests/test_grammar_ibero.py::test_es_the_fused_ordinals_of_19_23_and_31_to_39` |
| [#312](https://github.com/TigreGotico/numtag/issues/312) | es | `Solo queda un día.` | `[('un', '1', 1.0)]` | `[('un', '1', 0.3)]` | `tests/test_context_cues.py::test_a_restrictive_adverb_before_the_article_counts` |
| [#914](https://github.com/TigreGotico/numtag/issues/914) | es | `tres medios` | `[('tres medios', '1.5')]` | `[('tres', '3')]` | `tests/test_open_issues_misc.py::test_es_tres_medios_is_three_halves` |

### et

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#131](https://github.com/TigreGotico/numtag/issues/131) | et | `10 000. külastaja` | `[('10 000', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | et | `10\xa0000. külastaja` | `[('10\xa0000', '10000', 'ordinal')]` | `[]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#774](https://github.com/TigreGotico/numtag/issues/774) | et | `null kolmandikku (the last of 2 calls)` | `[('null kolmandikku', '0')]` | `[('null', '0')]` | `tests/test_writer.py::TestEstonian::test_a_fraction_with_the_count_zero_reads_back` |
| [#815](https://github.com/TigreGotico/numtag/issues/815) | et | `Seitseteist kahekümne kolmandikku` | `[('Seitseteist kahekümne kolmandikku', '17/23')]` | `[('Seitseteist', '17'), ('kahekümne kolmandikku', '20/3')]` | `tests/test_writer.py::TestEstonian::test_a_part_word_of_several_words_reads_back` |

### eu

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#94](https://github.com/TigreGotico/numtag/issues/94) | eu | `hamarretik zazpi` | `[('hamarretik zazpi', '0.7', 'fraction')]` | `[('zazpi', '7', 'cardinal')]` | `tests/test_grammar_eu.py::TestAraua203Gaps::test_the_denominator_in_the_ablative_before_the_count` |
| [#94](https://github.com/TigreGotico/numtag/issues/94) | eu | `bostetik bi` | `[('bostetik bi', '0.4', 'fraction')]` | `[('bi', '2', 'cardinal')]` | `tests/test_grammar_eu.py::TestAraua203Gaps::test_the_denominator_in_the_plain_ablative` |
| [#94](https://github.com/TigreGotico/numtag/issues/94) | eu | `bosteko bi` | `[('bosteko bi', '0.4', 'fraction')]` | `[('bi', '2', 'cardinal')]` | `tests/test_grammar_eu.py::TestAraua203Gaps::test_the_denominator_with_ko_before_the_count` |
| [#95](https://github.com/TigreGotico/numtag/issues/95) | eu | `zero unitate eta hogeita zazpi ehunen` | `[('zero unitate eta hogeita zazpi ehunen', '0.27', 'decimal')]` | `[('zero', '0', 'cardinal'), ('hogeita zazpi ehunen', '0.27', 'fraction')]` | `tests/test_grammar_eu.py::TestAraua203Gaps::test_unitate_eta_after_zero` |
| [#95](https://github.com/TigreGotico/numtag/issues/95) | eu | `hogeita lau unitate eta bost hamarren` | `[('hogeita lau unitate eta bost hamarren', '24.5', 'decimal')]` | `[('hogeita lau', '24', 'cardinal'), ('bost hamarren', '0.5', 'fraction')]` | `tests/test_grammar_eu.py::TestAraua203Gaps::test_unitate_eta_joins_the_whole_part_and_the_fraction` |
| [#231](https://github.com/TigreGotico/numtag/issues/231) | eu | `bi herenak` | `[('bi herenak', '2/3', 'fraction')]` | `[('bi', '2', 'cardinal')]` | `tests/test_grammar_eu.py::TestOpenIssues::test_plural_article_on_the_denominator_herenak` |
| [#231](https://github.com/TigreGotico/numtag/issues/231) | eu | `hiru laurdenek` | `[('hiru laurdenek', '0.75', 'fraction')]` | `[('hiru', '3', 'cardinal')]` | `tests/test_grammar_eu.py::TestOpenIssues::test_plural_article_on_the_denominator_laurdenek` |
| [#232](https://github.com/TigreGotico/numtag/issues/232) | eu | `hiruretan` | `[('hiruretan', '3', 'cardinal')]` | `[]` | `tests/test_grammar_eu.py::TestOpenIssues::test_clock_hour_in_the_inessive` |
| [#232](https://github.com/TigreGotico/numtag/issues/232) | eu | `bostak` | `[('bostak', '5', 'cardinal')]` | `[]` | `tests/test_grammar_eu.py::TestOpenIssues::test_clock_hour_in_the_plural_absolutive` |
| [#232](https://github.com/TigreGotico/numtag/issues/232) | eu | `hirurak` | `[('hirurak', '3', 'cardinal')]` | `[]` | `tests/test_grammar_eu.py::TestOpenIssues::test_clock_hour_in_the_plural_absolutive_hirurak` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | eu | `hogeita baten bat` | `[('hogeita baten bat', '1/21')]` | `[('bat', '1')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#360](https://github.com/TigreGotico/numtag/issues/360) | eu | `hogeita baten bat` | `['1/21']` | `['1'] from [('bat', '1')]` | `tests/test_writer.py::TestRoundTrip::test_the_eu_reader_reads_a_part_of_more_than_one_word` |
| [#418](https://github.com/TigreGotico/numtag/issues/418) | eu | `spell('1', form='ordinal')` | `holds 'lehenengo'` | `[] from ('lehen',)` | `tests/test_open_issues_eu.py::test_ordinal_one_has_the_variant_lehenengo` |
| [#623](https://github.com/TigreGotico/numtag/issues/623) | eu | `spell('31', case='locative-genitive-plural') (the last of 738 calls)` | `[]` | `[('absolutive', 1), ('absolutive', 2), ('absolutive', 3), ('absolutive', 4), ('absolutive', 5), ('absolutive', 6), ('absolutive', 7), ('absolutive', 8), ('absol …` | `tests/test_grammar_eu.py::TestDeclinedNumeralsRead::test_every_declined_form_reads_as_one_number` |

### fa

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#264](https://github.com/TigreGotico/numtag/issues/264) | fa | `پنجاه\u200cام` | `[('پنجاه\u200cام', '50', 'ordinal')]` | `[]` | `tests/test_grammar_fa.py::TestOpenIssues::test_persian_fiftieth_with_the_am_suffix` |
| [#777](https://github.com/TigreGotico/numtag/issues/777) | fa | `هزار هزار میلیارد` | `[('هزار هزار میلیارد', '1000000000000000')]` | `[('هزار', '1000'), ('هزار میلیارد', '1000000000000')]` | `tests/test_writer.py::TestPersian::test_a_count_of_thousands_before_the_scale_word_reads_back` |
| [#778](https://github.com/TigreGotico/numtag/issues/778) | fa | `صفر سوم (the last of 2 calls)` | `[('صفر سوم', '0')]` | `[('صفر', '0'), ('سوم', '3')]` | `tests/test_writer.py::TestPersian::test_a_fraction_with_the_count_zero_reads_back` |
| [#779](https://github.com/TigreGotico/numtag/issues/779) | fa | `اولین` | `[('اولین', '1')]` | `[]` | `tests/test_writer.py::TestPersian::test_the_ordinal_avvalin_reads_back` |
| [#780](https://github.com/TigreGotico/numtag/issues/780) | fa | `یک\u200cمیلیون` | `[('یک\u200cمیلیون', '1000000')]` | `[]` | `tests/test_writer.py::TestPersian::test_the_half_space_spelling_reads_back` |

### fi

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#131](https://github.com/TigreGotico/numtag/issues/131) | fi | `Hän oli museon 10 000. kävijä.` | `[('10 000', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | fi | `Hän oli museon 10\xa0000. kävijä.` | `[('10\xa0000', '10000', 'ordinal')]` | `[]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#227](https://github.com/TigreGotico/numtag/issues/227) | fi | `43 279.168 29` | `[('43 279.168 29', '43279.16829', 'decimal')]` | `[('43 279.168', '43279.168', 'decimal'), ('29', '29', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_digit_group_after_the_decimal_point_fi` |
| [#771](https://github.com/TigreGotico/numtag/issues/771) | fi | `nolla viidesosaa (the last of 2 calls)` | `[('nolla viidesosaa', '0')]` | `[('nolla', '0')]` | `tests/test_writer.py::TestFinnish::test_a_fraction_with_the_count_zero_reads_back` |
| [#820](https://github.com/TigreGotico/numtag/issues/820) | fi | `tuhat yksi kolmasosaa (the last of 2 calls)` | `[('tuhat yksi kolmasosaa', '1001/3')]` | `[('tuhat yksi', '1001')]` | `tests/test_writer.py::TestFinnish::test_a_fraction_with_a_count_of_a_thousand_reads_back` |

### fr-BE

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#679](https://github.com/TigreGotico/numtag/issues/679) | fr-BE | `trois demis` | `[('trois demis', '1.5')]` | `[('trois', '3')]` | `tests/test_open_issues_fr.py::test_trois_demis_is_three_halves` |

### fr-CH

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#646](https://github.com/TigreGotico/numtag/issues/646) | fr-CH | `spell('80/3')` | `['quatre-vingts tiers']` | `[] from ('huitante tiers',)` | `tests/test_writer.py::TestFrench::test_issue_646_a_swiss_fraction_with_80_names_the_quatre_vingts_spelling` |
| [#679](https://github.com/TigreGotico/numtag/issues/679) | fr-CH | `trois demis` | `[('trois demis', '1.5')]` | `[('trois', '3')]` | `tests/test_open_issues_fr.py::test_trois_demis_is_three_halves` |

### fr-FR

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#131](https://github.com/TigreGotico/numtag/issues/131) | fr-FR | `le 10 000e visiteur` | `[('10 000e', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000e', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | fr-FR | `le 10\xa0000e visiteur` | `[('10\xa0000e', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000e', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#273](https://github.com/TigreGotico/numtag/issues/273) | fr-FR | `2 cents` | `[('2 cents', '200', 'cardinal')]` | `[]` | `tests/test_grammar_fr.py::TestOpenIssues::test_fr_digit_before_cents` |
| [#275](https://github.com/TigreGotico/numtag/issues/275) | fr-FR | `1e5km` | `[]` | `[('1e', '1', 'ordinal'), ('5', '5', 'cardinal')]` | `tests/test_grammar_fr.py::TestOpenIssues::test_fr_e_notation_glued_to_a_unit` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('1900', form='cardinal')` | `holds 'mille neuf cent'` | `['mille neuf cents', 'mille-neuf-cents']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('200', form='cardinal')` | `holds 'deux cent'` | `['deux cents', 'deux-cents']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('380', form='cardinal')` | `holds 'trois cent quatre-vingt'` | `['trois cent quatre-vingts', 'trois-cent-quatre-vingts']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('80', form='cardinal')` | `holds 'quatre-vingt'` | `['quatre-vingts']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('80', form='cardinal')` | `holds 'quatre-vingt'` | `['quatre-vingts']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#592](https://github.com/TigreGotico/numtag/issues/592) | fr | `Il ne reste qu'un trois-centième de la somme.` | `[([15, 32], 'fraction', '1/300')]` | `[([15, 17], 'cardinal', '1'), ([18, 32], 'ordinal', '300')] from [('un', '1'), ('trois-centième', '300')]` | `tests/test_bench_gold_fr.py::test_fraction` |
| [#592](https://github.com/TigreGotico/numtag/issues/592) | fr | `spell('1/2', form='cardinal')` | `holds 'cinq cents millièmes'` | `['un demi']` | `tests/test_bench_gold_fr.py::test_fraction` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1100', form='cardinal')` | `holds 'onze cents'` | `['mille cent', 'mille-cent']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1555000000', form='cardinal')` | `holds 'mille cinq cent cinquante-cinq millions'` | `['un milliard cinq cent cinquante-cinq millions', 'un-milliard-cinq-cent-cinquante-cinq-millions']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1600', form='cardinal')` | `holds 'seize cents'` | `['mille six cents', 'mille-six-cents']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1635', form='cardinal')` | `holds 'seize cent trente-cinq'` | `['mille six cent trente-cinq', 'mille-six-cent-trente-cinq']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#597](https://github.com/TigreGotico/numtag/issues/597) | fr | `Le budget atteint un milliard virgule neuf d'euros.` | `[([18, 42], 'decimal', '1900000000')]` | `[([18, 42], 'decimal', '10000000009/10')] from [('un milliard virgule neuf', '1000000000.9')]` | `tests/test_bench_gold_fr.py::test_decimalscale` |
| [#597](https://github.com/TigreGotico/numtag/issues/597) | fr | `spell('3500000', form='cardinal')` | `holds 'trois virgule cinq millions'` | `['trois millions cinq cent mille', 'trois-millions-cinq-cent-mille']` | `tests/test_bench_gold_fr.py::test_decimalscale` |
| [#679](https://github.com/TigreGotico/numtag/issues/679) | fr | `trois demis` | `[('trois demis', '1.5')]` | `[('trois', '3')]` | `tests/test_open_issues_fr.py::test_trois_demis_is_three_halves` |
| [#679](https://github.com/TigreGotico/numtag/issues/679) | fr-FR | `trois demis` | `[('trois demis', '1.5')]` | `[('trois', '3')]` | `tests/test_open_issues_fr.py::test_trois_demis_is_three_halves` |
| [#687](https://github.com/TigreGotico/numtag/issues/687) | fr-FR | `un onzième de la somme` | `[('un onzième', '1/11')]` | `[('un', '1'), ('onzième', '11')]` | `tests/test_open_issues_fr.py::test_un_onzieme_de_la_somme_is_one_eleventh` |
| [#880](https://github.com/TigreGotico/numtag/issues/880) | fr-FR | `trente et un virgule huit cent vingt-deux` | `[('31.822', (0, 41))]` | `[('3180', (0, 30)), ('22', (31, 41))] from [('trente et un virgule huit cent', '3180'), ('vingt-deux', '22')]` | `tests/test_writer.py::TestFrench::test_issue_880_decimals_as_one_number_with_hundreds_read_back` |

### fy

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#168](https://github.com/TigreGotico/numtag/issues/168) | fy | `sechtjin` | `[('sechtjin', '16', 'cardinal')]` | `[]` | `tests/test_grammar_germanic.py::test_fy_sechtjin_is_16` |
| [#790](https://github.com/TigreGotico/numtag/issues/790) | fy | `sechtich` | `[('sechtich', '60', 'CARDINAL')]` | `[]` | `tests/test_writer.py::TestFrisian::test_the_printed_sixty_without_s_reads_back` |
| [#791](https://github.com/TigreGotico/numtag/issues/791) | fy | `fiifde` | `[('fiifde', '5', 'ORDINAL')]` | `[]` | `tests/test_writer.py::TestFrisian::test_the_printed_fifth_reads_back` |
| [#794](https://github.com/TigreGotico/numtag/issues/794) | fy | `hûndert en earste` | `[('hûndert en earste', '101', 'ORDINAL')]` | `[('hûndert', '100', 'CARDINAL'), ('earste', '1', 'ORDINAL')]` | `tests/test_writer.py::TestFrisian::test_the_conjunction_after_a_hundred_reads_back` |
| [#795](https://github.com/TigreGotico/numtag/issues/795) | fy | `ien komma twahûndertien` | `[('ien komma twahûndertien', '1.201', 'DECIMAL')]` | `[('ien', '1', 'CARDINAL'), ('twahûndertien', '201', 'CARDINAL')]` | `tests/test_writer.py::TestFrisian::test_decimals_read_as_one_number_of_200_or_more_read_back` |
| [#796](https://github.com/TigreGotico/numtag/issues/796) | fy | `tweintich tredde` | `[('tweintich tredde', '20/3', 'FRACTION')]` | `[('tweintich tredde', '23', 'ORDINAL')]` | `tests/test_writer.py::TestFrisian::test_a_round_numerator_before_a_part_word_reads_back` |
| [#797](https://github.com/TigreGotico/numtag/issues/797) | fy | `nul fyfte` | `[('nul fyfte', '0', 'FRACTION')]` | `[('nul fyfte', '5', 'ORDINAL')]` | `tests/test_writer.py::TestFrisian::test_a_part_word_after_nul_reads_back` |

### gl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#852](https://github.com/TigreGotico/numtag/issues/852) | gl | `spell('0.00000001', decimals='fraction', places=8)` | `does not hold 'unha millonésima'` | `['unha millonésima']` | `tests/test_open_issues_gl.py::test_a_decimal_below_ten_to_the_minus_six_is_not_a_millionth` |
| [#852](https://github.com/TigreGotico/numtag/issues/852) | gl | `spell('0.0000001', decimals='fraction', places=7)` | `does not hold 'unha millonésima'` | `['unha millonésima']` | `tests/test_open_issues_gl.py::test_a_decimal_below_ten_to_the_minus_six_is_not_a_millionth` |
| [#854](https://github.com/TigreGotico/numtag/issues/854) | gl | `tres cen milésimas` | `['0.00003']` | `['3', '0.1'] from [('tres', '3'), ('cen milésimas', '0.1')]` | `tests/test_open_issues_gl.py::test_a_count_before_cen_milesimas_reads_as_one_fraction` |
| [#868](https://github.com/TigreGotico/numtag/issues/868) | gl | `tres medios` | `[('tres medios', '1.5')]` | `[('tres', '3')]` | `tests/test_open_issues_gl.py::test_tres_medios_is_three_halves` |

### he

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#263](https://github.com/TigreGotico/numtag/issues/263) | he | `השני` | `[('השני', '2', 'ordinal')]` | `[('השני', '2', 'cardinal')]` | `tests/test_grammar_he.py::TestOpenIssues::test_definite_article_ordinal_is_an_ordinal` |
| [#782](https://github.com/TigreGotico/numtag/issues/782) | he | `spell('2', form='ordinal', gender='masculine')` | `no error` | `UnsupportedFormError: rule set 'no-rule' has no rule for 2` | `tests/test_capabilities.py::test_the_refused_cells_spell` |
| [#782](https://github.com/TigreGotico/numtag/issues/782) | he | `שני` | `[('שני', '2', 'ordinal')]` | `[('שני', '2', 'cardinal')]` | `tests/test_writer.py::TestHebrew::test_the_masculine_ordinal_second_reads_back` |
| [#784](https://github.com/TigreGotico/numtag/issues/784) | he | `שלוש אלפיות` | `[('שלוש אלפיות', '3/1000')]` | `[('שלוש', '3')]` | `tests/test_writer.py::TestHebrew::test_the_plural_of_a_thousandth_reads_back` |
| [#786](https://github.com/TigreGotico/numtag/issues/786) | he | `חמישית` | `[('חמישית', 'fraction')]` | `[('חמישית', 'ordinal')]` | `tests/test_writer.py::TestHebrew::test_the_bare_part_word_reads_as_a_fraction` |
| [#787](https://github.com/TigreGotico/numtag/issues/787) | he | `אפס חמישיות` | `[('אפס חמישיות', '0')]` | `[('אפס', '0')]` | `tests/test_writer.py::TestHebrew::test_a_fraction_with_the_count_zero_reads_back` |
| [#788](https://github.com/TigreGotico/numtag/issues/788) | he | `שלוש נקודה חמש מאות שישים ושמונה` | `[('שלוש נקודה חמש מאות שישים ושמונה', '3.568')]` | `[('שלוש נקודה חמש מאות', '350'), ('שישים ושמונה', '68')]` | `tests/test_writer.py::TestHebrew::test_decimals_read_as_a_number_with_hundreds_read_back` |
| [#919](https://github.com/TigreGotico/numtag/issues/919) | he | `קניתי תריסר ביצים.` | `['תריסר']` | `[]` | `tests/test_vanished_words.py::test_a_known_vanished_word` |

### hi

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#302](https://github.com/TigreGotico/numtag/issues/302) | hi | `बारह अरब जनजातियां` | `[('बारह', '12', 'cardinal')]` | `[('बारह अरब', '12000000000', 'cardinal')]` | `tests/test_grammar_hi.py::TestArabSenseOfArab::test_a_number_before_arab_tribes` |
| [#302](https://github.com/TigreGotico/numtag/issues/302) | hi | `1970 अरब लीग शिखर सम्मेलन` | `[('1970', '1970', 'cardinal')]` | `[('1970 अरब', '1970000000000', 'cardinal')]` | `tests/test_grammar_hi.py::TestArabSenseOfArab::test_a_year_before_the_arab_league` |
| [#302](https://github.com/TigreGotico/numtag/issues/302) | hi | `पश्चिमी एशिया में एक अरब संप्रभु राज्य है` | `[('एक', '1', 'cardinal')]` | `[('एक अरब', '1000000000', 'cardinal')]` | `tests/test_grammar_hi.py::TestArabSenseOfArab::test_ek_arab_is_an_arab_before_a_noun` |
| [#457](https://github.com/TigreGotico/numtag/issues/457) | hi | `सौ दो` | `[('सौ', '100', 'cardinal'), ('दो', '2', 'cardinal')]` | `[('सौ दो', '102', 'cardinal')]` | `tests/test_grammar_hi.py::TestCardinals::test_bare_sau_then_a_unit_is_two_numbers` |
| [#457](https://github.com/TigreGotico/numtag/issues/457) | hi | `हज़ार सौ` | `[('हज़ार', '1000', 'cardinal'), ('सौ', '100', 'cardinal')]` | `[('हज़ार सौ', '1100', 'cardinal')]` | `tests/test_grammar_hi.py::TestCardinals::test_thousand_then_bare_sau_is_two_numbers` |
| [#531](https://github.com/TigreGotico/numtag/issues/531) | hi | `spell('3500')` | `holds 'साढ़े तीन हजार'` | `['तीन हज़ार पाँच सौ', 'तीन हजार पाँच सौ', 'साढ़े तीन हज़ार']` | `tests/test_writer.py::TestHindi::test_hajar_after_a_scale_fraction` |

### hr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#100](https://github.com/TigreGotico/numtag/issues/100) | hr | `stotine tisuća ljudi` | `[]` | `[('tisuća', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_plural_hundreds_noun_without_count_before_thousand` |
| [#123](https://github.com/TigreGotico/numtag/issues/123) | hr | `nekoliko sto milijuna eura` | `[]` | `[('sto milijuna', '100000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_nekoliko_sto_milijuna` |
| [#123](https://github.com/TigreGotico/numtag/issues/123) | hr | `nekoliko sto tisuća ljudi` | `[]` | `[('sto tisuća', '100000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_nekoliko_sto_tisuca` |
| [#123](https://github.com/TigreGotico/numtag/issues/123) | hr | `Nekoliko je sto tisuća ljudi` | `[]` | `[('sto tisuća', '100000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_nekoliko_sto_tisuca_after_a_verb` |
| [#236](https://github.com/TigreGotico/numtag/issues/236) | hr | `desetak milijuna` | `[]` | `[('milijuna', '1000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_desetak_before_a_scale_word` |
| [#236](https://github.com/TigreGotico/numtag/issues/236) | hr | `par milijuna` | `[]` | `[('milijuna', '1000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_par_before_a_scale_word` |
| [#291](https://github.com/TigreGotico/numtag/issues/291) | bs | `dvije hiljade i petsto` | `[('dvije hiljade i petsto', '2500')]` | `[('dvije', '2'), ('petsto', '500')]` | `tests/test_lexicon_format.py::TestLanguageTags::test_bosnian_reads_a_thousand_of_hiljada` |
| [#747](https://github.com/TigreGotico/numtag/issues/747) | hr | `dva cijela i pedeset` | `[2.5]` | `[2.0, 50.0] from [('dva', '2'), ('pedeset', '50')]` | `tests/test_writer.py::TestCroatian::test_a_decimal_with_the_whole_word_reads_back` |
| [#748](https://github.com/TigreGotico/numtag/issues/748) | hr | `nula petina (the last of 2 calls)` | `[('nula petina', '0')]` | `[('nula', '0'), ('petina', '0.2')]` | `tests/test_writer.py::TestCroatian::test_a_fraction_with_the_count_zero_reads_back` |
| [#885](https://github.com/TigreGotico/numtag/issues/885) | hr | `pet tisuća devetina (the last of 2 calls)` | `[('pet tisuća devetina', 'fraction', '5000/9')]` | `[('pet tisuća', 'cardinal', '5000'), ('devetina', 'fraction', '1/9')]` | `tests/test_writer.py::TestCroatian::test_issue_885_a_numerator_of_1000_or_more_reads_back` |
| [#888](https://github.com/TigreGotico/numtag/issues/888) | hr | `šesto` | `[('600', 'cardinal')]` | `[('6', 'ordinal')] from [('šesto', '6')]` | `tests/test_writer.py::TestCroatian::test_issue_888_the_bare_variant_sesto_reads_as_600` |
| [#918](https://github.com/TigreGotico/numtag/issues/918) | hr | `Bilo ih je oko tisuće.` | `['tisuće']` | `[]` | `tests/test_vanished_words.py::test_a_known_vanished_word` |

### hu

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#131](https://github.com/TigreGotico/numtag/issues/131) | hu | `a 10 000. látogató` | `[('10 000', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | hu | `a 10\xa0000. látogató` | `[('10\xa0000', '10000', 'ordinal')]` | `[]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#230](https://github.com/TigreGotico/numtag/issues/230) | hu | `tizenötödike április` | `[('tizenötödike', '15', 'ordinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_possessive_day_before_a_month` |
| [#230](https://github.com/TigreGotico/numtag/issues/230) | hu | `május tizenötödikén` | `[('tizenötödikén', '15', 'ordinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_possessive_day_with_superessive` |
| [#230](https://github.com/TigreGotico/numtag/issues/230) | hu | `elseje` | `[('elseje', '1', 'ordinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_possessive_first_day` |
| [#230](https://github.com/TigreGotico/numtag/issues/230) | hu | `elsején` | `[('elsején', '1', 'ordinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_possessive_first_day_superessive` |
| [#230](https://github.com/TigreGotico/numtag/issues/230) | hu | `harmincadika` | `[('harmincadika', '30', 'ordinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_possessive_thirtieth_day` |
| [#230](https://github.com/TigreGotico/numtag/issues/230) | hu | `huszonegyedikén` | `[('huszonegyedikén', '21', 'ordinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_possessive_twenty_first_day` |
| [#237](https://github.com/TigreGotico/numtag/issues/237) | hu | `kétezer-ötszázad` | `[('kétezer-ötszázad', '0.0004', 'fraction')]` | `[('kétezer', '2000', 'cardinal'), ('ötszázad', '0.05', 'fraction')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_hyphen_inside_a_part_word` |
| [#237](https://github.com/TigreGotico/numtag/issues/237) | hu | `egy négyezer-hatszázötöd` | `[('egy négyezer-hatszázötöd', '1/4605')]` | `[('egy', '1'), ('négyezer', '4000'), ('hatszázötöd', '120')]` | `tests/test_writer.py::TestHungarian::test_a_part_word_with_a_hyphen_reads_back` |
| [#761](https://github.com/TigreGotico/numtag/issues/761) | hu | `nulla ötöd (the last of 2 calls)` | `[('nulla ötöd', '0')]` | `[('nulla', '0')]` | `tests/test_writer.py::TestHungarian::test_a_fraction_with_the_count_zero_reads_back` |
| [#763](https://github.com/TigreGotico/numtag/issues/763) | hu | `ezerkétszázharmincnégy egész ötszázhatvannyolc (the last of 2 calls)` | `[('ezerkétszázharmincnégy egész ötszázhatvannyolc', '1234.568')]` | `[('ezerkétszázharmincnégy', '1234'), ('ötszázhatvannyolc', '568')]` | `tests/test_writer.py::TestHungarian::test_the_decimals_as_one_number_read_back` |
| [#808](https://github.com/TigreGotico/numtag/issues/808) | hu | `ezeregy harmad (the last of 2 calls)` | `[('ezeregy harmad', '1001/3')]` | `[]` | `tests/test_writer.py::TestHungarian::test_a_count_of_1000_or_more_before_a_part_word_reads_back` |
| [#920](https://github.com/TigreGotico/numtag/issues/920) | hu | `Egy hét múlva jövök.` | `['Egy', 'hét']` | `['Egy']` | `tests/test_vanished_words.py::test_a_known_vanished_word` |

### id

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | id | `dua belas juta triliun tiga ratus empat puluh lima` | `[('dua belas juta triliun tiga ratus empat puluh lima', '12000000000000000345', 'cardinal')]` | `[('dua belas juta', '12000000', 'cardinal'), ('tiga ratus empat puluh lima', '345', 'cardinal')]` | `tests/test_grammar_id.py::test_id_a_scale_word_after_a_scale_word_multiplies` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | id | `satu juta triliun` | `[('satu juta triliun', '1000000000000000000', 'cardinal')]` | `[('satu juta', '1000000', 'cardinal')]` | `tests/test_grammar_id.py::test_id_a_scale_word_after_a_scale_word_multiplies` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | id | `satu kedua puluh satu` | `[('satu kedua puluh satu', '1/21')]` | `[('satu', '1'), ('kedua puluh satu', '21')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |

### it

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | it | `novecentonovantanove sistiliardi` | `[('novecentonovantanove sistiliardi', '999000000000000000000000000000000000000000', 'cardinal')]` | `[('novecentonovantanove', '999', 'cardinal')]` | `tests/test_grammar_it.py::test_it_sistiliardi_is_10_to_the_39` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | it | `un undicesimo` | `[('un undicesimo', '1/11')]` | `[('un', '1'), ('undicesimo', '11')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('101', form='ordinal', gender='masculine')` | `holds 'centesimoprimo'` | `['centunesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('21', form='ordinal', gender='masculine')` | `holds 'ventesimoprimo'` | `['ventunesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('32', form='ordinal', gender='masculine')` | `holds 'trentesimosecondo'` | `['trentaduesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('43', form='ordinal', gender='masculine')` | `holds 'quarantesimoterzo'` | `['quarantatreesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `Nel Salone de' Dugento a Firenze c'erano dugento poltrone.` | `[([41, 48], 'cardinal', '200')]` | `[([15, 22], 'cardinal', '200'), ([41, 48], 'cardinal', '200')] from [('Dugento', '200'), ('dugento', '200')]` | `tests/test_bench_gold_it.py::test_dugento_hall_name` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('12', form='ordinal', gender='masculine')` | `holds 'decimosecondo'` | `['dodicesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('19', form='ordinal', gender='masculine')` | `holds 'decimonono'` | `['diciannovesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('20', form='ordinal', gender='masculine')` | `holds 'vigesimo'` | `['ventesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('200', form='cardinal')` | `holds 'dugento'` | `['duecento']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('21', form='ordinal', gender='masculine')` | `holds 'vigesimoprimo'` | `['ventunesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('30', form='ordinal', gender='masculine')` | `holds 'trigesimo'` | `['trentesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('40', form='ordinal', gender='masculine')` | `holds 'quadragesimo'` | `['quarantesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#602](https://github.com/TigreGotico/numtag/issues/602) | it | `spell('1/2', form='cardinal', gender='feminine')` | `holds 'mezza'` | `['un mezzo']` | `tests/test_bench_gold_it.py::test_mezzo` |
| [#602](https://github.com/TigreGotico/numtag/issues/602) | it | `spell('1/2', form='cardinal', gender='masculine')` | `holds 'mezzo'` | `['un mezzo']` | `tests/test_bench_gold_it.py::test_mezzo` |
| [#911](https://github.com/TigreGotico/numtag/issues/911) | it | `Chiamami prima di cena.` | `[]` | `[('prima', '1')]` | `tests/test_open_issues_misc.py::test_prima_di_is_no_number` |

### ja

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#543](https://github.com/TigreGotico/numtag/issues/543) | ja | `一・五` | `[('一・五', '1.5', 'decimal')]` | `[('一', '1', 'cardinal'), ('五', '5', 'cardinal')]` | `tests/test_fractions_han.py::TestDecimals::test_read_decimals_as_one_mention` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | ja | `spell('1.5')` | `no error` | `UnsupportedFormError: ja: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#916](https://github.com/TigreGotico/numtag/issues/916) | ja | `マイナス一` | `[('マイナス一', '-1')]` | `[('一', '1')]` | `tests/test_open_issues_misc.py::test_ja_mainasu_ichi_is_minus_one` |
| [#927](https://github.com/TigreGotico/numtag/issues/927) | ja | `一兆円` | `[('一兆', '1000000000000')]` | `[('一', '1')]` | `tests/test_open_issues_zh.py::test_cho_and_kei_are_scale_words` |
| [#927](https://github.com/TigreGotico/numtag/issues/927) | ja | `五京` | `[('五京', '50000000000000000')]` | `[('五', '5')]` | `tests/test_open_issues_zh.py::test_cho_and_kei_are_scale_words` |
| [#928](https://github.com/TigreGotico/numtag/issues/928) | ja | `壱万円` | `[('壱万', '10000')]` | `[('万', '10000')]` | `tests/test_open_issues_zh.py::test_a_financial_numeral_reads_its_value` |

### kab

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef leḥdac n tmeddit` | `[('leḥdac', '11', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef lweḥda n tmeddit` | `[('lweḥda', '1', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef lxemsa n tmeddit` | `[('lxemsa', '5', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef lɛecṛa n tmeddit` | `[('lɛecṛa', '10', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ssaɛtin n tmeddit` | `[('ssaɛtin', '2', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ssebɛa n tmeddit` | `[('ssebɛa', '7', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ssetta n tmeddit` | `[('ssetta', '6', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ttesɛa n tmeddit` | `[('ttesɛa', '9', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ttmanya n tmeddit` | `[('ttmanya', '8', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ttnac n tmeddit` | `[('ttnac', '12', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#149](https://github.com/TigreGotico/numtag/issues/149) | kab | `ɣef ṛṛebɛa n tmeddit` | `[('ṛṛebɛa', '4', 'cardinal')]` | `[]` | `tests/test_grammar_kab.py::test_kab_the_clock_hours_with_the_arabic_article` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | kab | `yiwen wis xemsa` | `[('yiwen wis xemsa', '0.2')]` | `[('yiwen', '1'), ('wis xemsa', '5')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Ass-a, rebɛa ɣef tnac seg yinelmaden ur d-usin ara ɣer uɣerbaz acku yella ugeffur d aṭas.` | `[('rebɛa ɣef tnac', '4/12', 'fraction')]` | `[('rebɛa', '4', 'cardinal'), ('tnac', '12', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Ass-a, sdis ɣef tmanya seg yinelmaden ur d-usin ara ɣer uɣerbaz acku yewwi-d ugeffur.` | `[('sdis ɣef tmanya', '6/8', 'fraction')]` | `[('sdis', '6', 'cardinal'), ('tmanya', '8', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Ass-a, sebɛa deg mraw n yinelmaden ur d-usin ara ɣer uɣerbaz acku yella ugeffur meqqer.` | `[('sebɛa deg mraw', '7/10', 'fraction')]` | `[('sebɛa', '7', 'cardinal'), ('mraw', '10', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Ass-a, sin ɣef mraw kan seg yinelmaden i d-yusan ɣer uɣerbaz acku yella ugeffur d ameqqran.` | `[('sin ɣef mraw', '2/10', 'fraction')]` | `[('sin', '2', 'cardinal'), ('mraw', '10', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Deg taddart-nneɣ, semmus seg mraw n yixxamen ur sɛin ara aman deg unebdu.` | `[('semmus seg mraw', '5/10', 'fraction')]` | `[('semmus', '5', 'cardinal'), ('mraw', '10', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Deg taddart-nneɣ, sin yeḥricen ɣef kraḍ n yilmeẓyen ruḥen ad xedmen di tmdinin timeqranin.` | `[('sin yeḥricen ɣef kraḍ', '2/3', 'fraction')]` | `[('sin', '2', 'cardinal'), ('kraḍ', '3', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |
| [#421](https://github.com/TigreGotico/numtag/issues/421) | kab | `Deg useggas-a, sebɛa u rebɛin deg temiya n yinelmaden kan i yeɛddan akayad n tagara.` | `[('sebɛa u rebɛin deg temiya', '47/100', 'fraction')]` | `[('sebɛa u rebɛin', '47', 'cardinal')]` | `tests/test_grammar_kab.py::test_kab_a_count_over_a_count_is_a_fraction` |

### lt

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#252](https://github.com/TigreGotico/numtag/issues/252) | lt | `dveji metai` | `[('dveji', '2', 'cardinal')]` | `[]` | `tests/test_grammar_lt.py::TestOpenIssues::test_collective_dveji` |
| [#252](https://github.com/TigreGotico/numtag/issues/252) | lt | `prieš dvejus metus` | `[('dvejus', '2', 'cardinal')]` | `[]` | `tests/test_grammar_lt.py::TestOpenIssues::test_collective_dvejus` |
| [#252](https://github.com/TigreGotico/numtag/issues/252) | lt | `treji metai` | `[('treji', '3', 'cardinal')]` | `[]` | `tests/test_grammar_lt.py::TestOpenIssues::test_collective_treji` |

### ms

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#265](https://github.com/TigreGotico/numtag/issues/265) | ms | `dua koma lima` | `[('dua koma lima', '2.5', 'decimal')]` | `[('dua', '2', 'cardinal'), ('lima', '5', 'cardinal')]` | `tests/test_grammar_ms.py::test_ms_koma_is_the_decimal_mark` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | ms | `satu kedua puluh satu` | `[('satu kedua puluh satu', '1/21')]` | `[('satu', '1'), ('kedua puluh satu', '21')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#518](https://github.com/TigreGotico/numtag/issues/518) | ms | `dua koma lima` | `['2.5']` | `['2', '5'] from [('dua', '2'), ('lima', '5')]` | `tests/test_open_issues_ms.py::test_koma_is_a_decimal_mark` |

### mt

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#240](https://github.com/TigreGotico/numtag/issues/240) | mt | `Dan huwa l-ħames kapitlu.` | `[('l-ħames', '5', 'ordinal')]` | `[('l-ħames', '5', 'cardinal')]` | `tests/test_grammar_mt.py::TestArticle::test_an_ordinal_from_five_to_ten_after_the_article` |
| [#240](https://github.com/TigreGotico/numtag/issues/240) | mt | `Malta saret indipendenti fl-1964.` | `[('1964', '1964', 'cardinal')]` | `[]` | `tests/test_grammar_mt.py::TestArticle::test_digits_after_the_article` |
| [#241](https://github.com/TigreGotico/numtag/issues/241) | mt | `erbaʼ miljuni` | `[('erbaʼ miljuni', '4000000', 'cardinal')]` | `[('erba', '4', 'cardinal')]` | `tests/test_grammar_mt.py::TestScale::test_a_short_form_with_an_apostrophe_before_a_scale_word` |
| [#248](https://github.com/TigreGotico/numtag/issues/248) | mt | `Nhar it-Tlieta immur l-iskola.` | `[]` | `['it-Tlieta']` | `tests/test_grammar_mt.py::TestOpenIssues::test_weekday_it_tlieta_is_no_sure_number` |
| [#248](https://github.com/TigreGotico/numtag/issues/248) | mt | `Nhar it-Tnejn immur l-iskola.` | `[]` | `['it-Tnejn']` | `tests/test_grammar_mt.py::TestOpenIssues::test_weekday_it_tnejn_is_no_sure_number` |
| [#248](https://github.com/TigreGotico/numtag/issues/248) | mt | `Nhar l-Erbgħa immur l-iskola.` | `[]` | `['l-Erbgħa']` | `tests/test_grammar_mt.py::TestOpenIssues::test_weekday_l_erbgha_is_no_sure_number` |
| [#899](https://github.com/TigreGotico/numtag/issues/899) | mt | `erbaʼ` | `[('erbaʼ', '4')]` | `[('erba', '4')]` | `tests/test_open_issues_misc.py::test_mt_the_apostrophe_is_part_of_the_unit` |
| [#899](https://github.com/TigreGotico/numtag/issues/899) | mt | `erbaʼ mija u erbaʼ elf (the last of 2 calls)` | `True` | `False from [('erbaʼ mija u erba', '404'), ('elf', '1000')]` | `tests/test_writer_rbnf.py::TestReadBack::test_mt_a_unit_with_an_apostrophe_reads_back_inside_a_number` |
| [#906](https://github.com/TigreGotico/numtag/issues/906) | mt | `spell('7.5', variant='attributive') (the last of 2 calls)` | `['tnejn punt ħamsa', 'sebgħa punt ħamsa']` | `['żewġ punt ħames', 'sebaʼ punt ħames']` | `tests/test_writer_rbnf.py::TestReaderLanguages::test_mt_a_decimal_before_a_noun_keeps_the_counting_form` |
| [#906](https://github.com/TigreGotico/numtag/issues/906) | mt | `spell('-5', variant='attributive')` | `'minus ħamsa'` | `'minus ħames'` | `tests/test_writer_rbnf.py::TestReaderLanguages::test_mt_a_negative_number_before_a_noun_keeps_the_counting_form` |

### mwr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#531](https://github.com/TigreGotico/numtag/issues/531) | mwr | `spell('75')` | `holds 'पूण सौ'` | `['पिचत्तर', 'पचहत्तर']` | `tests/test_writer.py::TestMarwari::test_the_three_quarter_hundred_of_bahal` |
| [#542](https://github.com/TigreGotico/numtag/issues/542) | mwr | `डोड` | `['1.5']` | `[]` | `tests/test_open_issues_mwr.py::test_doad_reads_one_and_a_half` |
| [#542](https://github.com/TigreGotico/numtag/issues/542) | mwr | `spell('9/2')` | `holds 'साढा च्यार'` | `[] from ('ढचौ',)` | `tests/test_open_issues_mwr.py::test_three_halves_offers_the_mixed_variants` |
| [#542](https://github.com/TigreGotico/numtag/issues/542) | mwr | `spell('9/2')` | `holds 'साढौ च्यार'` | `[] from ('ढचौ',)` | `tests/test_open_issues_mwr.py::test_three_halves_offers_the_mixed_variants` |

### nb

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#246](https://github.com/TigreGotico/numtag/issues/246) | nb | `annet kvartal` | `[('annet', '2', 'ordinal')]` | `[]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_norwegian_annet_is_second` |
| [#865](https://github.com/TigreGotico/numtag/issues/865) | nb | `spell('1/1')` | `no error` | `UnsupportedFormError: nb: a fraction over 1 has no counted reading: 1/1` | `tests/test_writer.py::TestNorwegianBokmal::test_a_fraction_over_one_has_a_spelling` |

### nl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#295](https://github.com/TigreGotico/numtag/issues/295) | nl | `een elfde` | `[('een elfde', '1/11')]` | `[('een', '1'), ('elfde', '11')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#670](https://github.com/TigreGotico/numtag/issues/670) | nl | `acht twaalfde van de taart` | `[('acht twaalfde', '2/3', 'fraction')]` | `[('acht', '8', 'cardinal'), ('twaalfde', '12', 'ordinal')]` | `tests/test_grammar_germanic.py::test_nl_a_count_before_an_ordinal_word_with_a_space_is_a_fraction` |
| [#670](https://github.com/TigreGotico/numtag/issues/670) | nl | `drie honderdste` | `[('drie honderdste', '0.03', 'fraction')]` | `[('drie honderdste', '300', 'ordinal')]` | `tests/test_grammar_germanic.py::test_nl_a_count_before_an_ordinal_word_with_a_space_is_a_fraction` |
| [#670](https://github.com/TigreGotico/numtag/issues/670) | nl | `vijftien honderdste van de stalen` | `[('vijftien honderdste', '0.15', 'fraction')]` | `[('vijftien honderdste', '1500', 'ordinal')]` | `tests/test_grammar_germanic.py::test_nl_a_count_before_an_ordinal_word_with_a_space_is_a_fraction` |
| [#670](https://github.com/TigreGotico/numtag/issues/670) | nl | `zesendertig honderdste` | `[('zesendertig honderdste', '0.36', 'fraction')]` | `[('zesendertig honderdste', '3600', 'ordinal')]` | `tests/test_grammar_germanic.py::test_nl_a_count_before_an_ordinal_word_with_a_space_is_a_fraction` |

### nn

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#865](https://github.com/TigreGotico/numtag/issues/865) | nn | `spell('1/1')` | `no error` | `UnsupportedFormError: nn: a fraction over 1 has no counted reading: 1/1` | `tests/test_writer.py::TestNorwegianNynorsk::test_a_fraction_over_one_has_a_spelling` |
| [#875](https://github.com/TigreGotico/numtag/issues/875) | nn | `tusen og hundrede (the last of 2 calls)` | `[('1100', 'ordinal')]` | `[('1000', 'cardinal'), ('100', 'ordinal')] from [('tusen', '1000'), ('hundrede', '100')]` | `tests/test_writer.py::TestNorwegianNynorsk::test_the_ordinal_of_1100_reads_back` |

### oc

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#295](https://github.com/TigreGotico/numtag/issues/295) | oc | `un vint-e-unen` | `[('un vint-e-unen', '1/21')]` | `[('un', '1'), ('vint-e-unen', '21')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#647](https://github.com/TigreGotico/numtag/issues/647) | oc | `tres mièges (the last of 2 calls)` | `[('fraction', '3/2')]` | `[('cardinal', '3')] from [('tres', '3')]` | `tests/test_writer.py::TestOccitan::test_issue_647_the_plural_half_reads_back` |

### pl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#235](https://github.com/TigreGotico/numtag/issues/235) | pl | `ćwierć miliona` | `[('ćwierć miliona', '250000', 'cardinal')]` | `[('ćwierć', '0.25', 'fraction'), ('miliona', '1000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_polish_a_quarter_before_a_scale_word` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | pl | `jedna dwudziesta pierwsza` | `[('jedna dwudziesta pierwsza', '1/21')]` | `[('jedna dwudziesta', '0.05'), ('pierwsza', '1')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#369](https://github.com/TigreGotico/numtag/issues/369) | pl | `jedna dwudziesta pierwsza` | `[('jedna dwudziesta pierwsza', '1/21', 'fraction')]` | `[('jedna dwudziesta', '0.05', 'fraction'), ('pierwsza', '1', 'ordinal')]` | `tests/test_grammar_slavic.py::test_pl_a_two_word_denominator_is_one_fraction` |
| [#519](https://github.com/TigreGotico/numtag/issues/519) | pl | `dwie tysięczne` | `[('dwie tysięczne', '0.002', 'fraction')]` | `[('dwie tysięczne', '2000', 'ordinal')]` | `tests/test_grammar_slavic.py::test_pl_dwie_tysieczne_is_two_thousandths` |

### pt-BR

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#276](https://github.com/TigreGotico/numtag/issues/276) | pt-BR | `três meia dois` | `['362']` | `['3', '0.5', '2'] from [('três', '3'), ('meia', '0.5'), ('dois', '2')]` | `tests/test_open_issues_misc.py::test_spoken_digit_sequence_reads_as_one_number` |
| [#312](https://github.com/TigreGotico/numtag/issues/312) | pt-BR | `Só falta um dia.` | `[('um', '1', 1.0)]` | `[('um', '1', 0.3)]` | `tests/test_context_cues.py::test_a_restrictive_adverb_before_the_article_counts` |
| [#738](https://github.com/TigreGotico/numtag/issues/738) | pt-BR | `chegou a menos dez graus` | `[('menos dez', '-10')]` | `[('dez', '10')]` | `tests/test_writer.py::TestPortugueseScales::test_a_menos_dez_is_minus_ten` |
| [#837](https://github.com/TigreGotico/numtag/issues/837) | pt-BR | `três meios` | `[('três meios', '1.5')]` | `[('três', '3')]` | `tests/test_open_issues_pt.py::test_tres_meios_is_three_halves` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | pt-BR | `O erro foi de um centésimo de segundo.` | `[('um centésimo', '0.01')]` | `[('um centésimo', '0.01'), ('segundo', '2')]` | `tests/test_open_issues_pt.py::test_segundo_as_a_unit_of_time_is_no_number` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-BR | `Dormiu no quarto dos fundos.` | `[]` | `[('quarto', '4')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-BR | `Está no meio da sala.` | `[]` | `[('meio', '0.5')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#910](https://github.com/TigreGotico/numtag/issues/910) | pt-BR | `O apartamento tem três quartos e uma sala.` | `[('três', '3'), ('uma', '1')]` | `[('três quartos', '0.75'), ('uma', '1')]` | `tests/test_open_issues_pt.py::test_three_rooms_is_the_count_three` |
| [#912](https://github.com/TigreGotico/numtag/issues/912) | pt-BR | `um googol` | `[('um googol', '10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000')]` | `[('um', '1')]` | `tests/test_open_issues_pt.py::test_a_googol_is_ten_to_the_hundredth` |
| [#921](https://github.com/TigreGotico/numtag/issues/921) | pt-BR | `Ele tem menos dois anos do que eu.` | `[('dois', '2')]` | `[('menos dois', '-2')]` | `tests/test_open_issues_pt.py::test_menos_that_compares_keeps_the_count` |

### pt-PT

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#116](https://github.com/TigreGotico/numtag/issues/116) | pt-PT | `tag_vague_quantities('milhares de milhões') (the last of 2 calls)` | `[('milhares de milhões', 'magnitude')]` | `[('milhares', 'magnitude'), ('milhões', 'magnitude')]` | `tests/test_vague.py::test_a_scale_word_of_a_scale_word_is_one_magnitude` |
| [#137](https://github.com/TigreGotico/numtag/issues/137) | pt-PT | `2 vírgula 5 centésimas` | `['0.025']` | `['2', '5', '100'] from [('2', '2'), ('5', '5'), ('centésimas', '100')]` | `tests/test_open_issues_pt.py::test_plural_part_word_after_a_decimal_is_not_an_ordinal` |
| [#163](https://github.com/TigreGotico/numtag/issues/163) | pt | `desceu a menos três graus` | `[('menos três', '-3', 'cardinal')]` | `[('três', '3', 'cardinal')]` | `tests/test_grammar_pt.py::TestOpenIssues::test_minus_word_before_a_number_after_a_verb` |
| [#163](https://github.com/TigreGotico/numtag/issues/163) | pt-PT | `o termómetro desceu já a menos 15 graus` | `[('menos 15', '-15')]` | `[('15', '15')]` | `tests/test_open_issues_pt.py::test_a_menos_before_digits_and_a_temperature_is_the_sign` |
| [#227](https://github.com/TigreGotico/numtag/issues/227) | pt-PT | `43 279.168 29` | `[('43 279.168 29', '43279.16829', 'decimal')]` | `[('43 279.168', '43279.168', 'decimal'), ('29', '29', 'cardinal')]` | `tests/test_grammar_pt.py::TestOpenIssues::test_digit_group_after_the_decimal_point_pt_pt` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | pt-PT | `um quadragésimo` | `[('um quadragésimo', '0.025')]` | `[('um', '1'), ('quadragésimo', '40')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#305](https://github.com/TigreGotico/numtag/issues/305) | pt-PT | `trezentos e quarenta e sete milionésimo setecentos e treze milésimo septingentésimo octogésimo terceiro (the last of 2 calls)` | `['347713783']` | `['347000000', '713783'] from [('trezentos e quarenta e sete milionésimo', '347000000'), ('setecentos e treze milésimo septingentésimo octogésimo terceiro', '713 …` | `tests/test_writer.py::TestRoundTrip::test_the_pt_PT_reader_reads_an_ordinal_with_two_scale_groups` |
| [#305](https://github.com/TigreGotico/numtag/issues/305) | pt-PT | `trilionésimo (the last of 2 calls)` | `['1000000000000000000']` | `[]` | `tests/test_writer.py::TestRoundTrip::test_the_pt_PT_reader_reads_the_ordinal_scale_word_of_ten_to_the_eighteenth` |
| [#312](https://github.com/TigreGotico/numtag/issues/312) | pt-PT | `Apareceu apenas um aluno.` | `[('um', '1', 1.0)]` | `[('um', '1', 0.3)]` | `tests/test_context_cues.py::test_a_restrictive_adverb_before_the_article_counts` |
| [#401](https://github.com/TigreGotico/numtag/issues/401) | pt-PT | `o segundo milésimo` | `[('segundo milésimo', '2000', 'ordinal')]` | `[('segundo', '2', 'ordinal'), ('milésimo', '1000', 'ordinal')]` | `tests/test_grammar_pt.py::test_pt_pt_segundo_milesimo_is_the_ordinal_2000` |
| [#460](https://github.com/TigreGotico/numtag/issues/460) | pt-PT | `a segunda parte do filme` | `[('2', 'ORDINAL')]` | `[('0.5', 'FRACTION')] from [('segunda parte', '0.5')]` | `tests/test_open_issues_pt.py::test_ordinal_before_a_part_noun_stays_an_ordinal` |
| [#837](https://github.com/TigreGotico/numtag/issues/837) | pt-PT | `três meios` | `[('três meios', '1.5')]` | `[('três', '3')]` | `tests/test_open_issues_pt.py::test_tres_meios_is_three_halves` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | pt-PT | `O erro foi de um centésimo de segundo.` | `[('um centésimo', '0.01')]` | `[('um centésimo', '0.01'), ('segundo', '2')]` | `tests/test_open_issues_pt.py::test_segundo_as_a_unit_of_time_is_no_number` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-PT | `Dormiu no quarto dos fundos.` | `[]` | `[('quarto', '4')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-PT | `Está no meio da sala.` | `[]` | `[('meio', '0.5')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-PT | `O apartamento tem 3 quartos e uma sala.` | `[('3', '3'), ('uma', '1')]` | `[('3', '3'), ('quartos', '4'), ('uma', '1')]` | `tests/test_open_issues_pt.py::test_rooms_after_digits_are_no_number` |
| [#910](https://github.com/TigreGotico/numtag/issues/910) | pt-PT | `O apartamento tem três quartos e uma sala.` | `[('três', '3'), ('uma', '1')]` | `[('três quartos', '0.75'), ('uma', '1')]` | `tests/test_open_issues_pt.py::test_three_rooms_is_the_count_three` |
| [#912](https://github.com/TigreGotico/numtag/issues/912) | pt-PT | `um googol` | `[('um googol', '10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000')]` | `[('um', '1')]` | `tests/test_open_issues_pt.py::test_a_googol_is_ten_to_the_hundredth` |
| [#913](https://github.com/TigreGotico/numtag/issues/913) | pt-PT | `Em 3.5.2025, às 15h30 a turma saiu.` | `['3', '5', '2025', '15', '30']` | `['15']` | `tests/test_open_issues_pt.py::test_each_digit_run_of_a_date_and_a_clock_time_is_one_integer` |
| [#921](https://github.com/TigreGotico/numtag/issues/921) | pt-PT | `Ele tem menos dois anos do que eu.` | `[('dois', '2')]` | `[('menos dois', '-2')]` | `tests/test_open_issues_pt.py::test_menos_that_compares_keeps_the_count` |

### ro

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#220](https://github.com/TigreGotico/numtag/issues/220) | ro | `patrusprezece` | `[('patrusprezece', '14', 'cardinal')]` | `[]` | `tests/test_grammar_ro.py::TestOpenIssues::test_patrusprezece_is_fourteen` |
| [#263](https://github.com/TigreGotico/numtag/issues/263) | ro | `al doilea` | `[('al doilea', '2', 'ordinal')]` | `[('doilea', '2', 'ordinal')]` | `tests/test_open_issues_ro.py::test_al_doilea_is_one_ordinal_mention` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouă mii nouă sute nouăzeci și nouă sute nouăzeci și nouă de milionimi (the last of 2 calls)` | `[((0, 70), '999999/1000000', 'fraction')]` | `[((0, 27), '9990', 'cardinal'), ((31, 57), '999', 'cardinal')] from [('nouă mii nouă sute nouăzeci', '9990'), ('nouă sute nouăzeci și nouă', '999')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouă sute nouăzeci și nouă de miimi (the last of 2 calls)` | `[((0, 35), '999/1000', 'fraction')]` | `[((0, 26), '999', 'cardinal')] from [('nouă sute nouăzeci și nouă', '999')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouăzeci și nouă de sutimi (the last of 2 calls)` | `[((0, 26), '99/100', 'fraction')]` | `[((0, 16), '99', 'cardinal')] from [('nouăzeci și nouă', '99')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `o jumătate (the last of 2 calls)` | `[((0, 10), '1/2', 'fraction')]` | `[((0, 1), '1', 'cardinal'), ((2, 10), '1/2', 'fraction')] from [('o', '1'), ('jumătate', '0.5')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `trei jumătăți (the last of 2 calls)` | `[((0, 13), '3/2', 'fraction')]` | `[((0, 4), '3', 'cardinal')] from [('trei', '3')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouăzeci și nouă de sutimi` | `['0.99']` | `['99'] from [('nouăzeci și nouă', '99')]` | `tests/test_open_issues_ro.py::test_fraction_reads_as_one_mention` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `o jumătate` | `['0.5']` | `['1', '0.5'] from [('o', '1'), ('jumătate', '0.5')]` | `tests/test_open_issues_ro.py::test_fraction_reads_as_one_mention` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `trei jumătăți` | `['1.5']` | `['3'] from [('trei', '3')]` | `tests/test_open_issues_ro.py::test_fraction_reads_as_one_mention` |
| [#715](https://github.com/TigreGotico/numtag/issues/715) | ro | `douăzeci de sferturi` | `['5']` | `['20'] from [('douăzeci', '20')]` | `tests/test_open_issues_ro.py::test_fraction_noun_after_de_joins_the_count` |
| [#716](https://github.com/TigreGotico/numtag/issues/716) | ro | `al o sutălea` | `[('100', 'ordinal')]` | `[('0.01', 'fraction')] from [('o sutălea', '0.01')]` | `tests/test_open_issues_ro.py::test_al_o_sutalea_is_the_ordinal_100` |

### ru

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#97](https://github.com/TigreGotico/numtag/issues/97) | ru | `две целых одна треть` | `[('две целых одна треть', '7/3', 'fraction')]` | `[('две целых одна', '2.1', 'decimal'), ('треть', '1/3', 'fraction')]` | `tests/test_grammar_slavic.py::test_ru_a_count_before_a_part_word_after_tselykh_adds_the_whole_part` |
| [#97](https://github.com/TigreGotico/numtag/issues/97) | ru | `две целых три пятых` | `[('две целых три пятых', '2.6', 'fraction')]` | `[('две целых три', '2.3', 'decimal'), ('пятых', '5', 'ordinal')]` | `tests/test_grammar_slavic.py::test_ru_a_count_before_a_part_word_after_tselykh_adds_the_whole_part` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | ru | `10 000-й посетитель` | `[('10 000-й', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000-й', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | ru | `10\xa0000-й посетитель` | `[('10\xa0000-й', '10000', 'ordinal')]` | `[]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#516](https://github.com/TigreGotico/numtag/issues/516) | ru | `тысячи тысяч` | `[]` | `[('тысячи', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::test_ru_thousands_of_thousands_reads_no_number` |
| [#520](https://github.com/TigreGotico/numtag/issues/520) | ru | `одна целая три четверти` | `[('одна целая три четверти', '1.75', 'fraction')]` | `[('одна целая три', '1.3', 'decimal')]` | `tests/test_grammar_slavic.py::test_ru_a_whole_one_with_three_quarters_is_one_point_seven_five` |
| [#848](https://github.com/TigreGotico/numtag/issues/848) | ru | `три целых восемь тысяч шестьсот восемьдесят пять десятитысячных (the last of 2 calls)` | `['7737/2000']` | `['3800', '137/2000'] from [('три целых восемь тысяч', '3800'), ('шестьсот восемьдесят пять десятитысячных', '0.0685')]` | `tests/test_writer.py::TestRussian::test_a_decimal_with_a_thousands_word_in_the_numerator_reads_back` |
| [#849](https://github.com/TigreGotico/numtag/issues/849) | ru | `нолю целым одной десятой (the last of 2 calls)` | `['1/10']` | `['0', '1/10'] from [('нолю', '0'), ('одной десятой', '0.1')]` | `tests/test_writer.py::TestRussian::test_a_decimal_in_the_dative_and_the_instrumental_reads_back` |

### sk

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#99](https://github.com/TigreGotico/numtag/issues/99) | sk | `päť stoviek tisíc` | `[('päť stoviek tisíc', '500000', 'cardinal')]` | `[('päť', '5', 'cardinal'), ('tisíc', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovak_counted_hundreds_before_thousand` |
| [#753](https://github.com/TigreGotico/numtag/issues/753) | sk | `nula pätín (the last of 2 calls)` | `[('nula pätín', '0')]` | `[('nula', '0')]` | `tests/test_writer.py::TestSlovak::test_a_fraction_with_the_count_zero_reads_back` |
| [#757](https://github.com/TigreGotico/numtag/issues/757) | sk | `tisíca` | `[('tisíca', '1000', 'ordinal')]` | `[('tisíca', '1000', 'cardinal')]` | `tests/test_writer.py::TestSlovak::test_the_feminine_ordinal_of_1000_reads_back` |

### sl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#99](https://github.com/TigreGotico/numtag/issues/99) | sl | `pet stotin tisoč` | `[('pet stotin tisoč', '500000', 'cardinal')]` | `[('pet stotin', '0.05', 'fraction'), ('tisoč', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovene_counted_hundreds_before_thousand` |
| [#270](https://github.com/TigreGotico/numtag/issues/270) | sl | `eni ljudje so prišli` | `[]` | `[('eni', '1', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovene_eni_is_some` |
| [#270](https://github.com/TigreGotico/numtag/issues/270) | sl | `pri enih ljudeh` | `[]` | `[('enih', '1', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovene_enih_is_some` |
| [#742](https://github.com/TigreGotico/numtag/issues/742) | sl | `spell('3.5', decimals='digits')` | `'tri cele pet'` | `'tri cela pet'` | `tests/test_writer.py::TestSlovenian::test_the_whole_word_of_a_digit_reading_takes_the_plural_category` |

### sr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `Došla su dvojica ljudi.` | `[('dvojica', '2', 'cardinal')]` | `[]` | `tests/test_grammar_sr.py::TestOpenIssues::test_collective_dvojica` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `troje dece` | `[('troje', '3', 'cardinal')]` | `[]` | `tests/test_grammar_sr.py::TestOpenIssues::test_collective_troje` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `tri i četvrt` | `[('tri i četvrt', '3.25', 'fraction')]` | `[('tri', '3', 'cardinal')]` | `tests/test_grammar_sr.py::TestOpenIssues::test_quarter_noun_after_a_whole` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `četvrt sata` | `[('četvrt', '0.25', 'fraction')]` | `[]` | `tests/test_grammar_sr.py::TestOpenIssues::test_quarter_noun_before_a_unit` |

### sv

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#131](https://github.com/TigreGotico/numtag/issues/131) | sv | `Han var den 10 000:e besökaren.` | `[('10 000:e', '10000', 'ordinal')]` | `[('10', '10', 'cardinal'), ('000:e', '0', 'ordinal')]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |
| [#131](https://github.com/TigreGotico/numtag/issues/131) | sv | `Han var den 10\xa0000:e besökaren.` | `[('10\xa0000:e', '10000', 'ordinal')]` | `[]` | `tests/test_group_marks.py::test_a_grouped_digit_ordinal_is_one_ordinal` |

### tr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#101](https://github.com/TigreGotico/numtag/issues/101) | tr | `birkaç on bin kişi` | `[]` | `[('on bin', '10000', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::test_tr_a_number_word_before_a_vague_plural_is_no_number` |
| [#101](https://github.com/TigreGotico/numtag/issues/101) | tr | `on binlerce kişi` | `[]` | `[('on', '10', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::test_tr_a_number_word_before_a_vague_plural_is_no_number` |
| [#101](https://github.com/TigreGotico/numtag/issues/101) | tr | `yüz binlerce kişi` | `[]` | `[('yüz', '100', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::test_tr_a_number_word_before_a_vague_plural_is_no_number` |
| [#233](https://github.com/TigreGotico/numtag/issues/233) | tr | `yüzde kırkını` | `[('kırkını', '40', 'cardinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_case_form_of_forty` |
| [#234](https://github.com/TigreGotico/numtag/issues/234) | tr | `2020'nin ilk yarısı` | `holds ('ilk', '1', 'ordinal')` | `[('2020', '2020', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_ilk_is_the_first` |
| [#235](https://github.com/TigreGotico/numtag/issues/235) | tr | `çeyrek milyon` | `[('çeyrek milyon', '250000', 'cardinal')]` | `[('çeyrek', '0.25', 'fraction'), ('milyon', '1000000', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_turkish_a_quarter_before_a_scale_word` |
| [#709](https://github.com/TigreGotico/numtag/issues/709) | tr | `yüzde beş (the last of 2 calls)` | `[('1/20', 'fraction')]` | `[('5', 'cardinal')] from [('beş', '5')]` | `tests/test_fractions_tr.py::TestTurkishFractions::test_five_hundredths` |

### uk

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#741](https://github.com/TigreGotico/numtag/issues/741) | uk | `два більйони` | `['2000000000']` | `['2000000000000'] from [('два більйони', '2000000000000')]` | `tests/test_writer.py::TestUkrainian::test_bilion_is_a_milliard` |
| [#853](https://github.com/TigreGotico/numtag/issues/853) | uk | `триста тисячних` | `['0.3']` | `['300000'] from [('триста тисячних', '300000')]` | `tests/test_open_issues_misc.py::test_uk_three_hundred_thousandths_is_a_fraction` |

### zh

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#483](https://github.com/TigreGotico/numtag/issues/483) | zh | `一百 五` | `['100', '5']` | `['150'] from [('一百 五', '150')]` | `tests/test_open_issues_zh.py::test_space_separates_two_numbers_in_zh` |
| [#506](https://github.com/TigreGotico/numtag/issues/506) | zh | `一 百` | `[('一 百', '100', 'cardinal')]` | `[('一', '1', 'cardinal')]` | `tests/test_grammar_zh.py::test_zh_a_spaced_yi_before_bai_is_one_hundred` |
| [#509](https://github.com/TigreGotico/numtag/issues/509) | zh | `该车在10年间销售了3百多万辆。` | `[('10', '10'), ('3百多万', '3000000')]` | `[('10', '10'), ('3百', '300'), ('万', '10000')]` | `tests/test_grammar_zh.py::test_digit_bai_duo_wan_is_approximate_3000000` |
| [#509](https://github.com/TigreGotico/numtag/issues/509) | zh | `4百5十` | `[('4百5十', '450', 'cardinal')]` | `[('4百', '400', 'cardinal'), ('十', '10', 'cardinal')]` | `tests/test_grammar_zh.py::test_zh_digits_mixed_with_bai_and_shi_are_one_number` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `三点一四` | `[('三点一四', '3.14', 'decimal')]` | `[('三', '3', 'cardinal'), ('一', '1', 'cardinal'), ('四', '4', 'cardinal')]` | `tests/test_fractions_han.py::TestDecimals::test_read_decimals_as_one_mention` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `九十五点零六` | `[('九十五点零六', '95.06', 'decimal')]` | `[('九十五', '95', 'cardinal'), ('零', '0', 'cardinal'), ('六', '6', 'cardinal')]` | `tests/test_fractions_han.py::TestDecimals::test_read_decimals_as_one_mention` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `spell('0.5')` | `no error` | `UnsupportedFormError: zh: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `spell('3.14')` | `no error` | `UnsupportedFormError: zh: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `spell('95.06')` | `no error` | `UnsupportedFormError: zh: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `千分之一点五` | `[('千分之一点五', 'fraction')]` | `[('千分之一', 'fraction'), ('五', 'cardinal')]` | `tests/test_fractions_han.py::TestReadFractions::test_decimal_count` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `百分之三点五` | `[('百分之三点五', 'fraction')]` | `[('百分之三', 'fraction'), ('五', 'cardinal')]` | `tests/test_fractions_han.py::TestReadFractions::test_decimal_count` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `百分之零点五` | `[('百分之零点五', 'fraction')]` | `[('零', 'cardinal'), ('五', 'cardinal')]` | `tests/test_fractions_han.py::TestReadFractions::test_decimal_count` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `三点五` | `[('三点五', '3.5')]` | `[('三', '3'), ('五', '5')]` | `tests/test_open_issues_zh.py::test_san_dian_wu_is_three_point_five` |
| [#927](https://github.com/TigreGotico/numtag/issues/927) | zh | `一兆円` | `[('一兆', '1000000000000')]` | `[('一', '1')]` | `tests/test_open_issues_zh.py::test_cho_and_kei_are_scale_words` |
| [#927](https://github.com/TigreGotico/numtag/issues/927) | zh | `五京` | `[('五京', '50000000000000000')]` | `[('五', '5')]` | `tests/test_open_issues_zh.py::test_cho_and_kei_are_scale_words` |
| [#928](https://github.com/TigreGotico/numtag/issues/928) | zh | `壹佰` | `[('壹佰', '100')]` | `[]` | `tests/test_open_issues_zh.py::test_a_financial_numeral_reads_its_value` |

### other

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#281](https://github.com/TigreGotico/numtag/issues/281) | - | `no call` | `(157, [])` | `(157, ["ar.jsonl:120: span 'سبع' starts inside a word", "ar.jsonl:121: span 'عشرين' starts inside a word", "ar.jsonl:122: span 'أربعون' starts inside a word", " …` | `tests/test_gold_format.py::TestPrefixedSpans::test_ar_and_he_gold_files_pass` |
| [#293](https://github.com/TigreGotico/numtag/issues/293) | - | `no call` | `['nol']` | `["'", 'nol']` | `tests/test_writer.py::TestInterpreter::test_an_apostrophe_that_opens_a_rule_text_is_no_part_of_the_words` |
| [#294](https://github.com/TigreGotico/numtag/issues/294) | variant | `spell('7/4') (the last of 3 calls)` | `['seperempat', 'tiga perempat', 'satu tiga perempat']` | `['seperempat', 'tiga keempat', 'tujuh keempat']` | `tests/test_writer.py::TestNamedDenominator::test_a_named_denominator_keeps_a_numerator_other_than_one` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | several | `206 calls in 52 languages` | `[]` | `[('az', '31/3', 'üçdə otuz bir', ['3', '31']), ('az', '32/3', 'üçdə otuz iki', ['3', '32']), ('id', '31/3', 'sepuluh satu pertiga', ['11/3']), ('id', '32/3', 's …` | `tests/test_writer.py::TestRoundTrip::test_a_mixed_fraction_reads_as_its_parts_or_as_its_whole_value` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | several | `299 calls in 52 languages` | `[]` | `[('ca', 1, 21, 'un vint-i-unè', [('un', '1'), ('vint-i-unè', '21')]), ('ca', 1, 100, 'un centè', [('un', '1'), ('centè', '100')]), ('ca-ES-valencia', 1, 21, 'un …` | `tests/test_writer.py::TestRoundTrip::test_the_reader_reads_a_fraction_with_a_denominator_over_20_back_as_one_mention` |

---
[← Round trip](round-trip.md) · [Home](index.md)
