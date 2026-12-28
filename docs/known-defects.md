# Known defects

<!-- agent-hint
covers: Wrong readings and spellings, one row for each strict xfail, with the issue, input, expected and actual value.
source: the strict xfails of tests/, scripts/known_defects.py
generated: yes, the whole page, by scripts/known_defects.py
verify: python scripts/known_defects.py --check
see: round-trip.md, rulings.md
-->

This page lists wrong readings and spellings of numtag. Each row gives an input, the result that the test expects ("Expected") and the result that numtag gives ("Actual"). The issue of the row describes the defect. The list is not complete: the [open issues](https://github.com/TigreGotico/numtag/issues) hold more defects.

## How to read a row

Each lexicon with a row has its own table, and the table "other" holds the rest. A lexicon with no table has no strict xfail, and it can still have open issues. A regional lexicon extends another lexicon, and most rows of that lexicon also hold for it: `fr-CH` extends `fr-BE`, and `fr-BE` extends `fr-FR`. The key `extends` of `numtag/lexicon/fr-CH.json` names the other lexicon.

"Language" is the second argument of the call. An input that is a plain text is the first argument of `tag_numbers`: for the language `eu` and the input `bi`, the call is `tag_numbers("bi", "eu")`. For `spell` and the other functions, the input shows the call without the language: add the language as the second argument. When a test makes more than one call, the row shows the last call before the check fails and the number of different calls.

"Expected" and "Actual" are the two sides of the comparison that fails. A test can compare a part of the output, such as the values, the variants or the number words that numtag reads. When that part leaves out a text of the output, "from" and the output of the call follow it. A mention shows as its text and value, with the kind and the confidence when the test compares them. In a mention with no text, a pair such as `[18, 42]` before the kind or the value is the start and the end of the mention.

| Notation | Meaning |
|---|---|
| `holds X`, `does not hold X` | The output must contain X, or must not contain X. The items in "Actual" can be correct, and the defect is only that X is missing |
| `True`, `False` | The test checks a condition on the output |
| `no error` | The call must give a result, and it raises the error in "Actual" |
| `no call`, with the language `-` | The test calls no public function |
| `several` | The test calls more than one language. "Actual" is the list of the failures, each with its language, and the cell can be cut before the last one. The command below shows the full list |
| `variant` | The language is a lexicon that the test makes |
| `\xa0`, `\u200c` | A no-break space and a zero width non-joiner, written as Python escapes |
| ` …` | The cell is cut |

## Run a row or add a defect

First install the tests as [AGENTS.md](../AGENTS.md) shows.

Each row is a strict xfail of `tests/`: a test that must fail while the defect is open. After a fix the test passes, and the test run reports an error until the xfail marker is removed. Then `python scripts/known_defects.py` removes the row from this page.

`python -m pytest -vv --runxfail "<test>"`, with the name in the "Test" column, shows the comparison that fails. A test with more than one row runs all its rows. `python -m pytest --collect-only -q "<test>"` lists the name of each case. When a fix covers only some of the cases, keep the marker on the cases that still fail.

To add a defect, write a test that fails in the `tests/` file of the language or of its group (`tests/test_grammar_germanic.py` holds `nb`) and mark it with `pytest.mark.xfail(strict=True, raises=AssertionError, reason="#<issue>: <what is wrong>")`. When the call raises an error, name that error in `raises`. The reason names the open issue.

Expect only a result that the issue states as correct and that agrees with the gold rows (`tests/gold/`), the [rulings](rulings.md), the [reading rules](reading-rules.md) and the other tests. When the correct result is not sure, write no xfail and leave the issue open.

Then run `python scripts/known_defects.py`. `tests/test_docs.py` checks that each xfail is strict, that it names an issue, and that this page lists it. No check asks GitHub if the issue is open.

## Defects

The rows of each table are in the order of their input.

### acw

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | acw | `تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين تريليون وتسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف', '999999999000'), ('تسعمية وتسعة وتسع …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### aeb

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | aeb | `تسعة مية وتسعة وتسعين مليار وتسعة مية وتسعة وتسعين مليون وتسعة مية وتسعة وتسعين ألف وتسعة مية وتسعة وتسعين تريليون وتسعة مية وتسعة وتسعين مليار وتسعة مية وتسعة وتسعين مليون وتسعة مية وتسعة وتسعين ألف وتسعة مية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسعة مية وتسعة وتسعين مليار وتسعة مية وتسعة وتسعين مليون وتسعة مية وتسعة وتسعين ألف', '999999999000'), ('تسعة مية وت …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### afb

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | afb | `تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين تريليون وتسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف', '999999999000'), ('تسعمية وتسعة وتسع …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### apc

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#993](https://github.com/TigreGotico/numtag/issues/993) | apc | `spell('3/4', first=True)` | `'تلت أرباع'` | `'تلاتة أرباع'` | `tests/test_ar_lects.py::test_a_levantine_count_of_parts_reads_in_the_construct_form_by_default` |
| [#993](https://github.com/TigreGotico/numtag/issues/993) | apc | `spell('4/5', first=True)` | `'أربع أخماس'` | `'أربعة أخماس'` | `tests/test_ar_lects.py::test_a_levantine_count_of_parts_reads_in_the_construct_form_by_default` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | apc | `تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين تريليون وتسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف', '999999999000'), ('تسعمية وتسعة وتسع …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### ar

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#994](https://github.com/TigreGotico/numtag/issues/994) | ar | `spell('103000', first=True)` | `'مئة وثلاثة آلاف'` | `'مئة وثلاثة ألف'` | `tests/test_writer_ar_options.py::test_the_last_numeral_of_a_count_governs_the_scale_noun` |
| [#994](https://github.com/TigreGotico/numtag/issues/994) | ar | `spell('110000', first=True)` | `'مئة وعشرة آلاف'` | `'مئة وعشرة ألف'` | `tests/test_writer_ar_options.py::test_the_last_numeral_of_a_count_governs_the_scale_noun` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `ألفان ومليون` | `[('ألفان ومليون', '1002000', 'cardinal')]` | `[('ألفان', '2000', 'cardinal'), ('مليون', '1000000', 'cardinal')]` | `tests/test_grammar_ar.py::test_ar_a_larger_scale_joined_with_and_adds` |
| [#267](https://github.com/TigreGotico/numtag/issues/267) | ar | `بخمسمية الف` | `[('خمسمية الف', '500000', 'cardinal')]` | `[('بخمسمية الف', '500000', 'cardinal')]` | `tests/test_grammar_ar.py::TestOpenIssues::test_proclitic_ba_stays_outside_the_span` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `تسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف وتسع مئة وتسعة وتسعون تريليون وتسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف وتسع مئة وتسعة وتسعون` | `[('تسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف وتسع مئة وتسعة وتسعون تريليون وتسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتس …` | `[('تسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف', '999999999000'), ('تسع مئة وتسعة وتسعون تريليون وتسع مئة وتسعة وتسعون مليا …` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `تسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف وتسع مئة وتسعة وتسعون تريليون وتسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف وتسع مئة وتسعة وتسعون (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسع مئة وتسعة وتسعون مليار وتسع مئة وتسعة وتسعون مليون وتسع مئة وتسعة وتسعون ألف', '999999999000'), ('تسع مئة وتسعة  …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `خمسة آلاف ومليون` | `[('خمسة آلاف ومليون', '1005000', 'cardinal')]` | `[('خمسة آلاف', '5000', 'cardinal'), ('مليون', '1000000', 'cardinal')]` | `tests/test_grammar_ar.py::test_ar_a_larger_scale_joined_with_and_adds` |
| [#890](https://github.com/TigreGotico/numtag/issues/890) | ar | `خُمْس` | `[('خُمْس', '0.2', 'fraction')]` | `[('خُمْس', '5', 'cardinal')]` | `tests/test_grammar_ar.py::TestArabic::test_a_vowelled_part_word_is_a_fraction` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليار تريليون` | `[('مليار تريليون', '1000000000000000000000')]` | `[('مليار', '1000000000'), ('تريليون', '1000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليارا تريليون` | `[('مليارا تريليون', '2000000000000000000000')]` | `[('مليارا', '1000000000'), ('تريليون', '1000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليون تريليون` | `[('مليون تريليون', '1000000000000000000')]` | `[('مليون', '1000000'), ('تريليون', '1000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليون تريليون وخمسة` | `[('مليون تريليون وخمسة', '1000000000000000005')]` | `[('مليون', '1000000'), ('تريليون وخمسة', '1000000000005')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليون وألف تريليون` | `[('مليون وألف تريليون', '1001000000000000000')]` | `[('مليون', '1000000'), ('ألف تريليون', '1000000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليون وألفا تريليون` | `[('مليون وألفا تريليون', '1002000000000000000')]` | `[('مليون', '1000000'), ('ألفا تريليون', '1000000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليون وخمس مئة ألف تريليون` | `[('مليون وخمس مئة ألف تريليون', '1500000000000000000')]` | `[('مليون', '1000000'), ('خمس مئة ألف تريليون', '500000000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليون ومئتا تريليون` | `[('مليون ومئتا تريليون', '1000200000000000000')]` | `[('مليون', '1000000'), ('مئتا تريليون', '200000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليونا تريليون` | `[('مليونا تريليون', '2000000000000000000')]` | `[('مليونا', '1000000'), ('تريليون', '1000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ar | `مليونان وخمسة تريليون` | `[('مليونان وخمسة تريليون', '2000005000000000000')]` | `[('مليونان', '2000000'), ('خمسة تريليون', '5000000000000')]` | `tests/test_writer_ar_options.py::test_the_reader_reads_the_number_back` |

### arq

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | arq | `تسع مئة وتسعة وتسعين مليار وتسع مئة وتسعة وتسعين مليون وتسع مئة وتسعة وتسعين ألف وتسع مئة وتسعة وتسعين تريليون وتسع مئة وتسعة وتسعين مليار وتسع مئة وتسعة وتسعين مليون وتسع مئة وتسعة وتسعين ألف وتسع مئة وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسع مئة وتسعة وتسعين مليار وتسع مئة وتسعة وتسعين مليون وتسع مئة وتسعة وتسعين ألف', '999999999000'), ('تسع مئة وتسعة  …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### ars

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ars | `تسع مية وتسعة وتسعين مليار وتسع مية وتسعة وتسعين مليون وتسع مية وتسعة وتسعين ألف وتسع مية وتسعة وتسعين تريليون وتسع مية وتسعة وتسعين مليار وتسع مية وتسعة وتسعين مليون وتسع مية وتسعة وتسعين ألف وتسع مية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسع مية وتسعة وتسعين مليار وتسع مية وتسعة وتسعين مليون وتسع مية وتسعة وتسعين ألف', '999999999000'), ('تسع مية وتسعة  …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### ary

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | ary | `تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين تريليون وتسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف', '999999999000'), ('تسعمية وتسعة وتسع …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### arz

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#161](https://github.com/TigreGotico/numtag/issues/161) | arz | `تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين تريليون وتسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف وتسعمية وتسعة وتسعين (the last of 2 calls)` | `['999999999999999999999999']` | `['999999999000', '999999999999999'] from [('تسعمية وتسعة وتسعين مليار وتسعمية وتسعة وتسعين مليون وتسعمية وتسعة وتسعين ألف', '999999999000'), ('تسعمية وتسعة وتسع …` | `tests/test_errors.py::test_the_writer_maximum_reads_back_as_one_mention` |

### az

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | az | `iki milyon yarım` | `['2500000']` | `['2000000', '0.5'] from [('iki milyon', '2000000'), ('yarım', '0.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | az | `iki yarım milyon` | `['2500000']` | `['2', '500000'] from [('iki', '2'), ('yarım milyon', '500000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | az | `on iki kvintilyon üç yüz qırx beş` | `[('on iki kvintilyon üç yüz qırx beş', '12000000000000000345', 'cardinal')]` | `[('on iki', '12', 'cardinal'), ('üç yüz qırx beş', '345', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::test_az_kvintilyon_scales_the_count` |

### bg

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#745](https://github.com/TigreGotico/numtag/issues/745) | bg | `spell('2.25', form='cardinal', gender='masculine')` | `'две цяло и двайсет и пет'` | `'два цяло и двайсет и пет' from ('два цяло и двайсет и пет', 'два цяло и двадесет и пет')` | `tests/test_writer.py::TestBulgarian::test_the_whole_part_of_a_masculine_decimal_agrees_with_tsyalo` |
| [#746](https://github.com/TigreGotico/numtag/issues/746) | bg | `София е милионен град с милионна армия` | `[]` | `[('милионен', '1000000'), ('милионна', '1000000')]` | `tests/test_writer.py::TestBulgarian::test_a_bare_scale_ordinal_is_an_adjective` |
| [#99](https://github.com/TigreGotico/numtag/issues/99) | bg | `пет стотици хиляди` | `[('пет стотици хиляди', '500000', 'cardinal')]` | `[('пет', '5', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_bulgarian_counted_hundreds_before_thousand` |
| [#1063](https://github.com/TigreGotico/numtag/issues/1063) | bg | `през 2020 трети човек` | `[('2020', '2020', 'cardinal'), ('трети', '3', 'ordinal')]` | `[('2020 трети', '2020/3', 'fraction')]` | `tests/test_digits_before_an_ordinal.py::test_a_bulgarian_part_word_after_a_page_or_a_year` |
| [#1063](https://github.com/TigreGotico/numtag/issues/1063) | bg | `страница 20 трети ред` | `[('20', '20', 'cardinal'), ('трети', '3', 'ordinal')]` | `[('20 трети', '20/3', 'fraction')]` | `tests/test_digits_before_an_ordinal.py::test_a_bulgarian_part_word_after_a_page_or_a_year` |
| [#756](https://github.com/TigreGotico/numtag/issues/756) | bg | `хиляда и една трийсети` | `['1001/30']` | `['1001', '30'] from [('хиляда и една', '1001'), ('трийсети', '30')]` | `tests/test_writer.py::TestBulgarian::test_a_count_of_1001_reads_back` |

### bn

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#534](https://github.com/TigreGotico/numtag/issues/534) | bn | `spell('400001/4')` | `does not hold 'চার লাখ এক-চতুর্থাংশ'` | `['চার লাখ এক-চতুর্থাংশ', 'চার লক্ষ এক-চতুর্থাংশ']` | `tests/test_open_issues_bn.py::test_fraction_above_one_is_spelled_as_one_value` |
| [#534](https://github.com/TigreGotico/numtag/issues/534) | bn | `ঋণ এক` | `['-1']` | `['1'] from [('এক', '1')]` | `tests/test_open_issues_bn.py::test_rin_ek_is_minus_one` |
| [#534](https://github.com/TigreGotico/numtag/issues/534) | bn | `ঋণ সওয়া তিন (the last of 2 calls)` | `['-3.25']` | `['3.25'] from [('সওয়া তিন', '3.25')]` | `tests/test_open_issues_bn.py::test_negative_fraction_keeps_its_sign_on_read_back` |
| [#455](https://github.com/TigreGotico/numtag/issues/455) | bn | `তাপমাত্রা ঋণ পাঁচ ডিগ্রি` | `[('ঋণ পাঁচ', '-5', 'cardinal')]` | `[('পাঁচ', '5', 'cardinal')]` | `tests/test_grammar_bn.py::TestOrdinalsAndHalf::test_a_negative_takes_rin` |

### ca

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#342](https://github.com/TigreGotico/numtag/issues/342) | ca | `un dissetè` | `[('un dissetè', '1/17', 'fraction')]` | `[('un', '1', 'cardinal'), ('dissetè', '17', 'ordinal')]` | `tests/test_grammar_ibero.py::test_an_article_before_a_denominator_above_ten_is_one_fraction` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | ca | `un onzè` | `[('un onzè', '1/11')]` | `[('un', '1'), ('onzè', '11')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |

### ca-ES-valencia

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#342](https://github.com/TigreGotico/numtag/issues/342) | ca-ES-valencia | `un desseté` | `[('un desseté', '1/17', 'fraction')]` | `[('un', '1', 'cardinal'), ('desseté', '17', 'ordinal')]` | `tests/test_grammar_ibero.py::test_an_article_before_a_denominator_above_ten_is_one_fraction` |

### cs

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#918](https://github.com/TigreGotico/numtag/issues/918) | cs | `Bylo jich kolem tisíce.` | `['tisíce']` | `[]` | `tests/test_vanished_words.py::test_a_known_vanished_word` |
| [#368](https://github.com/TigreGotico/numtag/issues/368) | cs | `jedna stá padesátá` | `1` | `2 from [('jedna', '1'), ('stá padesátá', '150')]` | `tests/test_grammar_slavic.py::test_cs_a_fraction_part_above_99_is_one_mention` |

### cy

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#981](https://github.com/TigreGotico/numtag/issues/981) | cy | `dim (the last of 2 calls)` | `no error` | `UnsupportedLanguageError: no reader for language 'cy': its lexicon holds a writer only` | `tests/test_writer_rbnf.py::TestWelsh::test_0_to_100_reads_back` |
| [#981](https://github.com/TigreGotico/numtag/issues/981) | cy | `spell('1000')` | `no error` | `OutOfRangeError: cy: the lexicon writes no number above 999` | `tests/test_writer_rbnf.py::TestWelsh::test_1000_to_3000` |

### da

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#958](https://github.com/TigreGotico/numtag/issues/958) | da | `klokken to en halv time senere` | `[('to', '2', 'cardinal'), ('en halv', '0.5', 'fraction')]` | `[('to en halv', '2.5', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_clock_two_then_half_an_hour` |
| [#163](https://github.com/TigreGotico/numtag/issues/163) | da | `minus fem og tyve` | `[('minus fem og tyve', '-25', 'cardinal')]` | `[('minus fem', '-5', 'cardinal'), ('tyve', '20', 'cardinal')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_minus_before_units_and_tens` |
| [#958](https://github.com/TigreGotico/numtag/issues/958) | da | `side to en halv side lang` | `[('to', '2', 'cardinal'), ('en halv', '0.5', 'fraction')]` | `[('to en halv', '2.5', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_danish_page_two_then_half_a_page` |
| [#479](https://github.com/TigreGotico/numtag/issues/479) | da | `to halve priser` | `[('to', '2', 'cardinal')]` | `[('to halve', '1', 'cardinal')]` | `tests/test_grammar_germanic.py::TestNordicFractions::test_halve_before_a_noun_is_an_adjective` |

### de

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | de | `-€2,5 Mio.` | `'-2500000'` | `'2500000' from [('2,5 Mio.', '2500000')]` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#1063](https://github.com/TigreGotico/numtag/issues/1063) | de | `5 tausendste Sekunde` | `a true assertion` | `assert not True from [('5 tausendste', '5000')]` | `tests/test_digits_before_an_ordinal.py::test_digits_and_a_scale_ordinal_below_its_scale` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Der Elf Legolas` | `[]` | `[('Elf', '11', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#249](https://github.com/TigreGotico/numtag/issues/249) | de | `Ein Paar Schuhe.` | `[('Ein', '1')]` | `[]` | `tests/test_vague.py::TestCoupleAndPaar::test_ein_paar_with_a_capital_is_one_pair` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Er hat es außer Acht gelassen` | `[]` | `[('Acht', '8', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#168](https://github.com/TigreGotico/numtag/issues/168) | de | `Nimm dich in Acht` | `[]` | `[('Acht', '8', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_capitalised_number_word_in_an_idiom_or_a_name_is_no_number` |
| [#216](https://github.com/TigreGotico/numtag/issues/216) | de | `einhundertdreiviertel` | `[('einhundertdreiviertel', '100.75', 'fraction')]` | `[('einhundertdreiviertel', '25.75', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_one_hundred_and_three_quarters_compound` |
| [#216](https://github.com/TigreGotico/numtag/issues/216) | de | `hundertdreiviertel` | `[('hundertdreiviertel', '100.75', 'fraction')]` | `[('hundertdreiviertel', '25.75', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_hundred_and_three_quarters_compound` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `mit drei Vierteln` | `[('drei Vierteln', '0.75', 'fraction')]` | `[('drei', '3', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `sieben Achteln` | `[('sieben Achteln', '0.875', 'fraction')]` | `[('sieben', '7', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `spell('1/2', case='accusative', form='cardinal', gender='feminine')` | `holds 'halbe'` | `['ein halb']` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `spell('1/2', case='accusative', form='cardinal', gender='masculine')` | `holds 'halben'` | `['ein halb']` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `spell('1/2', case='nominative', form='cardinal', gender='feminine')` | `holds 'halbe'` | `['ein halb']` | `tests/test_bench_gold_de.py::test_halb` |
| [#604](https://github.com/TigreGotico/numtag/issues/604) | de | `spell('1/2', case='nominative', form='cardinal', gender='masculine')` | `holds 'halber'` | `['ein halb']` | `tests/test_bench_gold_de.py::test_halb` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('100', case='nominative', form='ordinal', gender='masculine')` | `holds 'hundertste'` | `['einhundertste', 'einhundertster']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('1001', case='accusative', form='cardinal', gender='feminine') (the last of 2 calls)` | `holds 'tausendundeine'` | `['eintausendeine']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('1001', case='dative', form='cardinal', gender='feminine') (the last of 2 calls)` | `holds 'tausendundeiner'` | `['eintausendeiner']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('101', case='accusative', form='cardinal', gender='masculine')` | `holds 'hundertundeinen'` | `['einhunderteinen']` | `tests/test_bench_gold_de.py::test_undein` |
| [#598](https://github.com/TigreGotico/numtag/issues/598) | de | `spell('101', form='cardinal')` | `holds 'hunderteins'` | `['einhunderteins']` | `tests/test_bench_gold_de.py::test_undein` |
| [#605](https://github.com/TigreGotico/numtag/issues/605) | de | `spell('3/4', form='cardinal')` | `holds 'dreiviertel'` | `['drei viertel'] from ('drei Viertel', 'drei viertel')` | `tests/test_bench_gold_de.py::test_dreiviertel` |
| [#605](https://github.com/TigreGotico/numtag/issues/605) | de | `spell('3/4', form='cardinal')` | `holds 'dreiviertel'` | `['drei viertel'] from ('drei Viertel', 'drei viertel')` | `tests/test_bench_gold_de.py::test_dreiviertel` |
| [#1142](https://github.com/TigreGotico/numtag/issues/1142) | de | `um 1.25-1.50 %` | `['1.25', '1.5']` | `['1.5'] from [('1.50', '1.5')]` | `tests/test_point_decimal_beside_a_sign.py::test_both_limits_of_a_range` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `vier Hundertsteln` | `[('vier Hundertsteln', '0.04', 'fraction')]` | `[('vier', '4', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#1142](https://github.com/TigreGotico/numtag/issues/1142) | de | `von 1.25 bis 1.50 %` | `['1.25', '1.5']` | `['1.5'] from [('1.50', '1.5')]` | `tests/test_point_decimal_beside_a_sign.py::test_both_limits_of_a_range` |
| [#669](https://github.com/TigreGotico/numtag/issues/669) | de | `zu zwei Dritteln aufgebraucht` | `[('zwei Dritteln', '2/3', 'fraction')]` | `[('zwei', '2', 'cardinal')]` | `tests/test_grammar_germanic.py::test_de_a_part_word_in_the_dative_plural_is_a_denominator` |
| [#216](https://github.com/TigreGotico/numtag/issues/216) | de | `zweihunderteinviertel` | `[('zweihunderteinviertel', '200.25', 'fraction')]` | `[('zweihunderteinviertel', '50.25', 'fraction')]` | `tests/test_grammar_germanic.py::TestOpenIssues::test_two_hundred_and_a_quarter_compound` |
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | de | `€-2,5 Mio.` | `'-2500000'` | `'2500000' from [('2,5 Mio.', '2500000')]` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |

### de-CH

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#291](https://github.com/TigreGotico/numtag/issues/291) | gsw | `zwänzg` | `[('zwänzg', '20')]` | `[]` | `tests/test_lexicon_format.py::TestLanguageTags::test_swiss_german_reads_its_twenty` |

### el

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1011](https://github.com/TigreGotico/numtag/issues/1011) | el | `ένα χιλιοστό πρώτο` | `[('ένα χιλιοστό πρώτο', '1/1001', 'fraction')]` | `[('ένα χιλιοστό', '0.001', 'fraction'), ('πρώτο', '1', 'ordinal')]` | `tests/test_fraction_words_id_ms_el.py::test_el_one_part_of_a_thousand_and_one` |

### en

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | en | `$-5` | `'-5'` | `'5'` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#1045](https://github.com/TigreGotico/numtag/issues/1045) | en | `$3m to 5m` | `['3000000', '5000000']` | `['3000000', '5'] from [('3m', '3000000'), ('5', '5')]` | `tests/test_open_issues_misc.py::test_a_short_scale_word_in_a_money_text` |
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | en | `-$2 million` | `'-2000000'` | `'2000000' from [('2 million', '2000000')]` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | en | `-$5` | `'-5'` | `'5'` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#273](https://github.com/TigreGotico/numtag/issues/273) | en | `2 hundred` | `[('2 hundred', '200', 'cardinal')]` | `[]` | `tests/test_grammar_en.py::TestOpenIssues::test_en_digit_before_hundred` |
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | en | `2½million` | `['2500000']` | `['2.5'] from [('2½', '2.5')]` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#1063](https://github.com/TigreGotico/numtag/issues/1063) | en | `30 hundredth of a second` | `a true assertion` | `assert not True from [('30 hundredth', '3000'), ('second', '2')]` | `tests/test_digits_before_an_ordinal.py::test_digits_and_a_scale_ordinal_below_its_scale` |
| [#228](https://github.com/TigreGotico/numtag/issues/228) | en | `5 thousand 2 hundred` | `[('5 thousand 2 hundred', '5200', 'cardinal')]` | `[('5 thousand', '5000', 'cardinal')]` | `tests/test_grammar_en.py::TestOpenIssues::test_en_digit_groups_of_thousand_and_hundred` |
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | en | `5million5hundred` | `['5000500']` | `['5']` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#922](https://github.com/TigreGotico/numtag/issues/922) | en | `Pope Pius X (Italian: Pio X; born Giuseppe Melchiorre Sarto; 2 June 1835 – 20 August 1914) was head of the Catholic Church from 4 August 1903 until his death in August 1914.` | `[('X', '10'), ('X', '10')]` | `[('X', '10'), ('2', '2')] from [('X', '10'), ('2', '2'), ('1835', '1835'), ('20', '20'), ('1914', '1914'), ('4', '4'), ('1903', '1903'), ('1914', '1914')]` | `tests/test_open_issues_en.py::test_the_regnal_number_after_pio` |
| [#1040](https://github.com/TigreGotico/numtag/issues/1040) | en | `Some cruise ships emit as much particulate matter as 1m cars.` | `['1000000']` | `['1']` | `tests/test_open_issues_misc.py::test_a_bare_m_before_people_or_things_is_a_million` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | en | `The error was one hundredth of a second.` | `[('one hundredth', '0.01')]` | `[('one hundredth', '0.01'), ('second', '2')]` | `tests/test_open_issues_en.py::test_second_as_a_unit_of_time_is_no_number` |
| [#1040](https://github.com/TigreGotico/numtag/issues/1040) | en | `Unicef has warned 1.4m children could starve to death this year.` | `['1400000']` | `['1.4']` | `tests/test_open_issues_misc.py::test_a_bare_m_before_people_or_things_is_a_million` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | en | `Wait a second.` | `[]` | `[('second', '2')]` | `tests/test_open_issues_en.py::test_second_as_a_unit_of_time_is_no_number` |
| [#1122](https://github.com/TigreGotico/numtag/issues/1122) | en | `a 5 m CAD drawing` | `['5']` | `['5000000'] from [('5 m', '5000000')]` | `tests/test_scale_abbreviations.py::test_a_length_before_an_abbreviation_that_is_a_currency_code` |
| [#1122](https://github.com/TigreGotico/numtag/issues/1122) | en | `a 5 m SAR boat` | `['5']` | `['5000000'] from [('5 m', '5000000')]` | `tests/test_scale_abbreviations.py::test_a_length_before_an_abbreviation_that_is_a_currency_code` |
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | en | `a loss of $-2 million` | `'-2000000'` | `'2000000' from [('2 million', '2000000')]` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | en | `a million billion` | `['million', 'billion']` | `['million'] from [('a million', '1000000')]` | `tests/test_vanished_words.py::test_a_scale_word_after_a_scale_word_does_not_vanish` |
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | en | `minus $5` | `'-5'` | `'5'` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#343](https://github.com/TigreGotico/numtag/issues/343) | en | `one million, one hundredth` | `[('1000100', 'ordinal')]` | `[('1000000', 'cardinal'), ('0.01', 'fraction')] from [('one million', '1000000'), ('one hundredth', '0.01')]` | `tests/test_open_issues_en.py::test_an_ordinal_with_a_comma_before_one_hundredth` |
| [#676](https://github.com/TigreGotico/numtag/issues/676) | en | `one one-hundredth` | `['0.01']` | `['1', '0.01'] from [('one', '1'), ('one-hundredth', '0.01')]` | `tests/test_open_issues_en.py::test_one_hundredth_with_a_hyphen` |
| [#166](https://github.com/TigreGotico/numtag/issues/166) | en | `one point five million two thousand` | `[('one point five million two thousand', '1502000', 'cardinal')]` | `[('one point five million', '1500000', 'cardinal'), ('two thousand', '2000', 'cardinal')]` | `tests/test_grammar_en.py::test_en_a_group_after_a_decimal_scale_adds` |
| [#678](https://github.com/TigreGotico/numtag/issues/678) | en | `one twenty-fifth of the cake` | `['0.04']` | `['1', '25'] from [('one', '1'), ('twenty-fifth', '25')]` | `tests/test_open_issues_en.py::test_one_compound_part_before_of` |
| [#676](https://github.com/TigreGotico/numtag/issues/676) | en | `thirty-three and seventy-five one-hundredths shares` | `['33.75']` | `['33', '75', '1'] from [('thirty-three', '33'), ('seventy-five', '75'), ('one', '1')]` | `tests/test_open_issues_en.py::test_one_hundredth_with_a_hyphen` |
| [#676](https://github.com/TigreGotico/numtag/issues/676) | en | `two one-hundredths` | `['0.02']` | `['2', '1'] from [('two', '2'), ('one', '1')]` | `tests/test_open_issues_en.py::test_one_hundredth_with_a_hyphen` |
| [#166](https://github.com/TigreGotico/numtag/issues/166) | en | `two point five million three hundred` | `[('two point five million three hundred', '2500300', 'cardinal')]` | `[('two point five million', '2500000', 'cardinal'), ('three hundred', '300', 'cardinal')]` | `tests/test_grammar_en.py::test_en_a_group_after_a_decimal_scale_adds` |
| [#1045](https://github.com/TigreGotico/numtag/issues/1045) | en | `£3 to 5m` | `['3', '5000000']` | `['3', '5']` | `tests/test_open_issues_misc.py::test_a_short_scale_word_in_a_money_text` |
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | en | `½million` | `['500000']` | `['0.5'] from [('½', '0.5')]` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | en | `−£3m` | `'-3000000'` | `'3000000' from [('3m', '3000000')]` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |

### eo

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#901](https://github.com/TigreGotico/numtag/issues/901) | eo | `spell('2000000', form='ordinal')` | `does not hold 'du milionoja'` | `['du milionoja']` | `tests/test_writer_rbnf.py::TestReadBack::test_eo_the_ordinal_of_a_round_scale_noun_has_no_noun_ending` |
| [#955](https://github.com/TigreGotico/numtag/issues/955) | eo | `unu kaj duona miliono` | `[('unu kaj duona miliono', '1500000', 'cardinal')]` | `[('unu', '1', 'cardinal')]` | `tests/test_grammar_eo.py::TestScaleNounAloneAndItsOrdinal::test_one_and_a_half_million` |

### es

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#111](https://github.com/TigreGotico/numtag/issues/111) | es | `Llegó a casa a las mil y quinientas.` | `[]` | `[('mil y quinientas', '1500', 'cardinal')]` | `tests/test_grammar_ibero.py::test_es_las_mil_y_quinientas_is_an_idiom_with_no_number` |
| [#312](https://github.com/TigreGotico/numtag/issues/312) | es | `Solo queda un día.` | `[('un', '1', 1.0)]` | `[('un', '1', 0.3)]` | `tests/test_context_cues.py::test_a_restrictive_adverb_before_the_article_counts` |
| [#108](https://github.com/TigreGotico/numtag/issues/108) | es | `cayó casi tres por cien` | `[('tres', '3', 'cardinal')]` | `[('tres', '3', 'cardinal'), ('cien', '100', 'cardinal')]` | `tests/test_grammar_ibero.py::TestSpanish::test_por_cien_is_the_percent_sign_after_any_number` |
| [#111](https://github.com/TigreGotico/numtag/issues/111) | es | `entre los mil y quinientos euros` | `[('mil', '1000', 'cardinal'), ('quinientos', '500', 'cardinal')]` | `[('mil y quinientos', '1500', 'cardinal')]` | `tests/test_grammar_ibero.py::test_es_the_range_guard_skips_an_article_after_entre` |
| [#914](https://github.com/TigreGotico/numtag/issues/914) | es | `tres medios` | `[('tres medios', '1.5')]` | `[('tres', '3')]` | `tests/test_open_issues_misc.py::test_es_tres_medios_is_three_halves` |

### et

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#815](https://github.com/TigreGotico/numtag/issues/815) | et | `Seitseteist kahekümne kolmandikku` | `[('Seitseteist kahekümne kolmandikku', '17/23')]` | `[('Seitseteist', '17'), ('kahekümne kolmandikku', '20/3')]` | `tests/test_writer.py::TestEstonian::test_a_part_word_of_several_words_reads_back` |

### eu

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#231](https://github.com/TigreGotico/numtag/issues/231) | eu | `bi herenak` | `[('bi herenak', '2/3', 'fraction')]` | `[('bi', '2', 'cardinal')]` | `tests/test_grammar_eu.py::TestOpenIssues::test_plural_article_on_the_denominator_herenak` |
| [#1070](https://github.com/TigreGotico/numtag/issues/1070) | eu | `bi mila eta bosten artean` | `does not hold '2000.2'` | `['2000.2'] from [('bi mila eta bosten', '2000.2')]` | `tests/test_thousands_before_a_part.py::test_a_basque_genitive_after_a_thousand_is_no_part` |
| [#1070](https://github.com/TigreGotico/numtag/issues/1070) | eu | `bi mila eta hamabosten amaieran` | `does not hold '30001/15'` | `['30001/15'] from [('bi mila eta hamabosten', '30001/15')]` | `tests/test_thousands_before_a_part.py::test_a_basque_genitive_after_a_thousand_is_no_part` |
| [#232](https://github.com/TigreGotico/numtag/issues/232) | eu | `bostak` | `[('bostak', '5', 'cardinal')]` | `[]` | `tests/test_grammar_eu.py::TestOpenIssues::test_clock_hour_in_the_plural_absolutive` |
| [#94](https://github.com/TigreGotico/numtag/issues/94) | eu | `bosteko bi` | `[('bosteko bi', '0.4', 'fraction')]` | `[('bi', '2', 'cardinal')]` | `tests/test_grammar_eu.py::TestAraua203Gaps::test_the_denominator_with_ko_before_the_count` |
| [#231](https://github.com/TigreGotico/numtag/issues/231) | eu | `hiru laurdenek` | `[('hiru laurdenek', '0.75', 'fraction')]` | `[('hiru', '3', 'cardinal')]` | `tests/test_grammar_eu.py::TestOpenIssues::test_plural_article_on_the_denominator_laurdenek` |
| [#232](https://github.com/TigreGotico/numtag/issues/232) | eu | `hirurak` | `[('hirurak', '3', 'cardinal')]` | `[]` | `tests/test_grammar_eu.py::TestOpenIssues::test_clock_hour_in_the_plural_absolutive_hirurak` |
| [#232](https://github.com/TigreGotico/numtag/issues/232) | eu | `hiruretan` | `[('hiruretan', '3', 'cardinal')]` | `[]` | `tests/test_grammar_eu.py::TestOpenIssues::test_clock_hour_in_the_inessive` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | eu | `hogeita baten bat` | `[('hogeita baten bat', '1/21')]` | `[('bat', '1')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#360](https://github.com/TigreGotico/numtag/issues/360) | eu | `hogeita baten bat` | `['1/21']` | `['1'] from [('bat', '1')]` | `tests/test_writer.py::TestRoundTrip::test_the_eu_reader_reads_a_part_of_more_than_one_word` |
| [#418](https://github.com/TigreGotico/numtag/issues/418) | eu | `spell('1', form='ordinal')` | `holds 'lehenengo'` | `[] from ('lehen',)` | `tests/test_open_issues_eu.py::test_ordinal_one_has_the_variant_lehenengo` |
| [#623](https://github.com/TigreGotico/numtag/issues/623) | eu | `spell('31', case='locative-genitive-plural') (the last of 738 calls)` | `[]` | `[('absolutive', 1), ('absolutive', 2), ('absolutive', 3), ('absolutive', 4), ('absolutive', 5), ('absolutive', 6), ('absolutive', 7), ('absolutive', 8), ('absol …` | `tests/test_grammar_eu.py::TestDeclinedNumeralsRead::test_every_declined_form_reads_as_one_number` |

### fa

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#845](https://github.com/TigreGotico/numtag/issues/845) | fa | `صد دوم (the last of 2 calls)` | `['50']` | `['102'] from [('صد دوم', '102')]` | `tests/test_grammar_fa.py::TestHalfSpaceAndParts::test_the_writer_spelling_of_a_round_hundred_of_parts_reads_back` |
| [#777](https://github.com/TigreGotico/numtag/issues/777) | fa | `هزار هزار میلیارد` | `[('هزار هزار میلیارد', '1000000000000000')]` | `[('هزار', '1000'), ('هزار میلیارد', '1000000000000')]` | `tests/test_writer.py::TestPersian::test_a_count_of_thousands_before_the_scale_word_reads_back` |
| [#264](https://github.com/TigreGotico/numtag/issues/264) | fa | `پنجاه\u200cام` | `[('پنجاه\u200cام', '50', 'ordinal')]` | `[]` | `tests/test_grammar_fa.py::TestOpenIssues::test_persian_fiftieth_with_the_am_suffix` |

### fi

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#227](https://github.com/TigreGotico/numtag/issues/227) | fi | `43 279.168 29` | `[('43 279.168 29', '43279.16829', 'decimal')]` | `[('43 279.168', '43279.168', 'decimal'), ('29', '29', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_digit_group_after_the_decimal_point_fi` |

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
| [#275](https://github.com/TigreGotico/numtag/issues/275) | fr-FR | `1e5km` | `[]` | `[('1e', '1', 'ordinal'), ('5', '5', 'cardinal')]` | `tests/test_grammar_fr.py::TestOpenIssues::test_fr_e_notation_glued_to_a_unit` |
| [#592](https://github.com/TigreGotico/numtag/issues/592) | fr | `Il ne reste qu'un trois-centième de la somme.` | `[([15, 32], 'fraction', '1/300')]` | `[([15, 17], 'cardinal', '1'), ([18, 32], 'ordinal', '300')] from [('un', '1'), ('trois-centième', '300')]` | `tests/test_bench_gold_fr.py::test_fraction` |
| [#597](https://github.com/TigreGotico/numtag/issues/597) | fr | `Le budget atteint un milliard virgule neuf d'euros.` | `[([18, 42], 'cardinal', '1900000000')]` | `[([18, 42], 'decimal', '10000000009/10')] from [('un milliard virgule neuf', '1000000000.9')]` | `tests/test_bench_gold_fr.py::test_decimalscale` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1100', form='cardinal')` | `holds 'onze cents'` | `['mille cent', 'mille-cent']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1555000000', form='cardinal')` | `holds 'mille cinq cent cinquante-cinq millions'` | `['un milliard cinq cent cinquante-cinq millions', 'un-milliard-cinq-cent-cinquante-cinq-millions']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1600', form='cardinal')` | `holds 'seize cents'` | `['mille six cents', 'mille-six-cents']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#596](https://github.com/TigreGotico/numtag/issues/596) | fr | `spell('1635', form='cardinal')` | `holds 'seize cent trente-cinq'` | `['mille six cent trente-cinq', 'mille-six-cent-trente-cinq']` | `tests/test_bench_gold_fr.py::test_cents` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('1900', form='cardinal')` | `holds 'mille neuf cent'` | `['mille neuf cents', 'mille-neuf-cents']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('200', form='cardinal')` | `holds 'deux cent'` | `['deux cents', 'deux-cents']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#597](https://github.com/TigreGotico/numtag/issues/597) | fr | `spell('3500000', form='cardinal')` | `holds 'trois virgule cinq millions'` | `['trois millions cinq cent mille', 'trois-millions-cinq-cent-mille']` | `tests/test_bench_gold_fr.py::test_decimalscale` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('380', form='cardinal')` | `holds 'trois cent quatre-vingt'` | `['trois cent quatre-vingts', 'trois-cent-quatre-vingts']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('80', form='cardinal')` | `holds 'quatre-vingt'` | `['quatre-vingts']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#591](https://github.com/TigreGotico/numtag/issues/591) | fr | `spell('80', form='cardinal')` | `holds 'quatre-vingt'` | `['quatre-vingts']` | `tests/test_bench_gold_fr.py::test_invariable` |
| [#880](https://github.com/TigreGotico/numtag/issues/880) | fr-FR | `trente et un virgule huit cent vingt-deux` | `[('31.822', (0, 41))]` | `[('3180', (0, 30)), ('22', (31, 41))] from [('trente et un virgule huit cent', '3180'), ('vingt-deux', '22')]` | `tests/test_writer.py::TestFrench::test_issue_880_decimals_as_one_number_with_hundreds_read_back` |
| [#679](https://github.com/TigreGotico/numtag/issues/679) | fr | `trois demis` | `[('trois demis', '1.5')]` | `[('trois', '3')]` | `tests/test_open_issues_fr.py::test_trois_demis_is_three_halves` |
| [#679](https://github.com/TigreGotico/numtag/issues/679) | fr-FR | `trois demis` | `[('trois demis', '1.5')]` | `[('trois', '3')]` | `tests/test_open_issues_fr.py::test_trois_demis_is_three_halves` |
| [#687](https://github.com/TigreGotico/numtag/issues/687) | fr-FR | `un onzième de la somme` | `[('un onzième', '1/11')]` | `[('un', '1'), ('onzième', '11')]` | `tests/test_open_issues_fr.py::test_un_onzieme_de_la_somme_is_one_eleventh` |

### ga

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#980](https://github.com/TigreGotico/numtag/issues/980) | ga | `náid (the last of 2 calls)` | `no error` | `UnsupportedLanguageError: no reader for language 'ga': its lexicon holds a writer only` | `tests/test_writer_rbnf.py::TestIrish::test_0_to_100_reads_back` |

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
| [#782](https://github.com/TigreGotico/numtag/issues/782) | he | `spell('2', form='ordinal', gender='masculine')` | `no error` | `UnsupportedFormError: rule set 'no-rule' has no rule for 2` | `tests/test_capabilities.py::test_the_refused_cells_spell` |
| [#1139](https://github.com/TigreGotico/numtag/issues/1139) | he | `במאה ה-19` | `['19']` | `['100', '19'] from [('במאה', '100'), ('19', '19')]` | `tests/test_grammar_he.py::test_the_word_for_a_century_is_no_number` |
| [#1139](https://github.com/TigreGotico/numtag/issues/1139) | he | `המאה ה-15` | `['15']` | `['100', '15'] from [('המאה', '100'), ('15', '15')]` | `tests/test_grammar_he.py::test_the_word_for_a_century_is_no_number` |
| [#1139](https://github.com/TigreGotico/numtag/issues/1139) | he | `המאה התשיעית` | `['9']` | `['100', '9'] from [('המאה', '100'), ('התשיעית', '9')]` | `tests/test_grammar_he.py::test_the_word_for_a_century_is_no_number` |
| [#788](https://github.com/TigreGotico/numtag/issues/788) | he | `שלוש נקודה חמש מאות שישים ושמונה` | `[('שלוש נקודה חמש מאות שישים ושמונה', '3.568')]` | `[('שלוש נקודה חמש מאות', '350'), ('שישים ושמונה', '68')]` | `tests/test_writer.py::TestHebrew::test_decimals_read_as_a_number_with_hundreds_read_back` |

### hi

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#302](https://github.com/TigreGotico/numtag/issues/302) | hi | `1970 अरब लीग शिखर सम्मेलन` | `[('1970', '1970', 'cardinal')]` | `[('1970 अरब', '1970000000000', 'cardinal')]` | `tests/test_grammar_hi.py::TestArabSenseOfArab::test_a_year_before_the_arab_league` |
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | hi | `5अरब देशों` | `['5']` | `['5000000000'] from [('5अरब', '5000000000')]` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#531](https://github.com/TigreGotico/numtag/issues/531) | hi | `spell('3500')` | `holds 'साढ़े तीन हजार'` | `['तीन हज़ार पाँच सौ', 'तीन हजार पाँच सौ', 'साढ़े तीन हज़ार']` | `tests/test_writer.py::TestHindi::test_hajar_after_a_scale_fraction` |
| [#302](https://github.com/TigreGotico/numtag/issues/302) | hi | `पश्चिमी एशिया में एक अरब संप्रभु राज्य है` | `[('एक', '1', 'cardinal')]` | `[('एक अरब', '1000000000', 'cardinal')]` | `tests/test_grammar_hi.py::TestArabSenseOfArab::test_ek_arab_is_an_arab_before_a_noun` |
| [#302](https://github.com/TigreGotico/numtag/issues/302) | hi | `बारह अरब जनजातियां` | `[('बारह', '12', 'cardinal')]` | `[('बारह अरब', '12000000000', 'cardinal')]` | `tests/test_grammar_hi.py::TestArabSenseOfArab::test_a_number_before_arab_tribes` |

### hr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1045](https://github.com/TigreGotico/numtag/issues/1045) | hr | `2 mil. pr. Kr.` | `['2']` | `['2000000'] from [('2 mil.', '2000000')]` | `tests/test_open_issues_misc.py::test_a_short_scale_word_in_a_money_text` |
| [#918](https://github.com/TigreGotico/numtag/issues/918) | hr | `Bilo ih je oko tisuće.` | `['tisuće']` | `[]` | `tests/test_vanished_words.py::test_a_known_vanished_word` |
| [#747](https://github.com/TigreGotico/numtag/issues/747) | hr | `dva cijela i pedeset` | `[2.5]` | `[2.0, 50.0] from [('dva', '2'), ('pedeset', '50')]` | `tests/test_writer.py::TestCroatian::test_a_decimal_with_the_whole_word_reads_back` |
| [#291](https://github.com/TigreGotico/numtag/issues/291) | bs | `dvije hiljade i petsto` | `[('dvije hiljade i petsto', '2500')]` | `[('dvije', '2'), ('petsto', '500')]` | `tests/test_lexicon_format.py::TestLanguageTags::test_bosnian_reads_a_thousand_of_hiljada` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | hr | `milijardu i pol` | `['1500000000']` | `['0.5'] from [('pol', '0.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#236](https://github.com/TigreGotico/numtag/issues/236) | hr | `par milijuna` | `[]` | `[('milijuna', '1000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_par_before_a_scale_word` |
| [#100](https://github.com/TigreGotico/numtag/issues/100) | hr | `stotine tisuća ljudi` | `[]` | `[('tisuća', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_croatian_plural_hundreds_noun_without_count_before_thousand` |
| [#885](https://github.com/TigreGotico/numtag/issues/885) | hr | `tisuću jedna desetina` | `[('tisuću jedna desetina', '100.1', 'fraction')]` | `[('tisuću jedna', '1001', 'cardinal'), ('desetina', '0.1', 'fraction')]` | `tests/test_grammar_slavic.py::TestScales::test_croatian_tenths_after_a_thousand` |

### hu

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#920](https://github.com/TigreGotico/numtag/issues/920) | hu | `Egy hét múlva jövök.` | `['Egy', 'hét']` | `['Egy']` | `tests/test_vanished_words.py::test_a_known_vanished_word` |
| [#237](https://github.com/TigreGotico/numtag/issues/237) | hu | `egy négyezer-hatszázötöd` | `[('egy négyezer-hatszázötöd', '1/4605')]` | `[('egy', '1'), ('négyezer', '4000'), ('hatszázötöd', '120')]` | `tests/test_writer.py::TestHungarian::test_a_part_word_with_a_hyphen_reads_back` |
| [#808](https://github.com/TigreGotico/numtag/issues/808) | hu | `ezeregy negyed` | `[('ezeregy negyed', '250.25')]` | `[('ezeregy', '1001')]` | `tests/test_open_issues_misc.py::test_hu_a_count_of_a_thousand_or_more_counts_quarters` |
| [#808](https://github.com/TigreGotico/numtag/issues/808) | hu | `ezerhárom negyed` | `[('ezerhárom negyed', '250.75')]` | `[('ezerhárom', '1003')]` | `tests/test_open_issues_misc.py::test_hu_a_count_of_a_thousand_or_more_counts_quarters` |
| [#237](https://github.com/TigreGotico/numtag/issues/237) | hu | `kétezer-ötszázad` | `[('kétezer-ötszázad', '0.0004', 'fraction')]` | `[('kétezer', '2000', 'cardinal'), ('ötszázad', '0.05', 'fraction')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_hyphen_inside_a_part_word` |

### id

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | id | `2 setengah juta` | `['2500000']` | `['2', '500000'] from [('2', '2'), ('setengah juta', '500000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | id | `dua belas juta triliun tiga ratus empat puluh lima` | `[('dua belas juta triliun tiga ratus empat puluh lima', '12000000000000000345', 'cardinal')]` | `[('dua belas juta', '12000000', 'cardinal'), ('tiga ratus empat puluh lima', '345', 'cardinal')]` | `tests/test_grammar_id.py::test_id_a_scale_word_after_a_scale_word_multiplies` |
| [#161](https://github.com/TigreGotico/numtag/issues/161) | id | `satu juta triliun` | `[('satu juta triliun', '1000000000000000000', 'cardinal')]` | `[('satu juta', '1000000', 'cardinal')]` | `tests/test_grammar_id.py::test_id_a_scale_word_after_a_scale_word_multiplies` |

### it

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | it | `5mila500` | `['5500']` | `['5']` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `Nel Salone de' Dugento a Firenze c'erano dugento poltrone.` | `[([41, 48], 'cardinal', '200')]` | `[([15, 22], 'cardinal', '200'), ([41, 48], 'cardinal', '200')] from [('Dugento', '200'), ('dugento', '200')]` | `tests/test_bench_gold_it.py::test_dugento_hall_name` |
| [#976](https://github.com/TigreGotico/numtag/issues/976) | it | `la grande prima di stasera` | `[('prima', '1', 'ordinal')]` | `[]` | `tests/test_grammar_it.py::TestHomographs::test_prima_after_an_adjective_is_an_ordinal` |
| [#976](https://github.com/TigreGotico/numtag/issues/976) | it | `la loro prima di campionato` | `[('prima', '1', 'ordinal')]` | `[]` | `tests/test_grammar_it.py::TestHomographs::test_prima_after_loro_is_an_ordinal` |
| [#602](https://github.com/TigreGotico/numtag/issues/602) | it | `spell('1/2', form='cardinal', gender='feminine')` | `holds 'mezza'` | `['un mezzo']` | `tests/test_bench_gold_it.py::test_mezzo` |
| [#602](https://github.com/TigreGotico/numtag/issues/602) | it | `spell('1/2', form='cardinal', gender='masculine')` | `holds 'mezzo'` | `['un mezzo']` | `tests/test_bench_gold_it.py::test_mezzo` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('101', form='ordinal', gender='masculine')` | `holds 'centesimoprimo'` | `['centunesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('12', form='ordinal', gender='masculine')` | `holds 'decimosecondo'` | `['dodicesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('19', form='ordinal', gender='masculine')` | `holds 'decimonono'` | `['diciannovesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('20', form='ordinal', gender='masculine')` | `holds 'vigesimo'` | `['ventesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('200', form='cardinal')` | `holds 'dugento'` | `['duecento']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('21', form='ordinal', gender='masculine')` | `holds 'ventesimoprimo'` | `['ventunesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('21', form='ordinal', gender='masculine')` | `holds 'vigesimoprimo'` | `['ventunesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('30', form='ordinal', gender='masculine')` | `holds 'trigesimo'` | `['trentesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('32', form='ordinal', gender='masculine')` | `holds 'trentesimosecondo'` | `['trentaduesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#601](https://github.com/TigreGotico/numtag/issues/601) | it | `spell('40', form='ordinal', gender='masculine')` | `holds 'quadragesimo'` | `['quarantesimo']` | `tests/test_bench_gold_it.py::test_latinate_speak` |
| [#589](https://github.com/TigreGotico/numtag/issues/589) | it | `spell('43', form='ordinal', gender='masculine')` | `holds 'quarantesimoterzo'` | `['quarantatreesimo']` | `tests/test_bench_gold_it.py::test_joinedord_speak` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | it | `un undicesimo` | `[('un undicesimo', '1/11')]` | `[('un', '1'), ('undicesimo', '11')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#976](https://github.com/TigreGotico/numtag/issues/976) | it | `È prima della classe.` | `[('prima', '1', 'ordinal')]` | `[]` | `tests/test_grammar_it.py::TestHomographs::test_prima_after_a_verb_is_an_ordinal` |

### ja

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1078](https://github.com/TigreGotico/numtag/issues/1078) | ja | `-¥500` | `'-500'` | `'500'` | `tests/test_mark_after_a_currency_sign.py::test_a_minus_beside_a_currency_sign` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | ja | `spell('1.5')` | `no error` | `UnsupportedFormError: ja: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | ja | `一・五` | `[('一・五', '1.5', 'decimal')]` | `[('一', '1', 'cardinal'), ('五', '5', 'cardinal')]` | `tests/test_fractions_han.py::TestDecimals::test_read_decimals_as_one_mention` |

### kab

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | kab | `sin n yimelyunen d uzgen` | `['2500000']` | `['2000000'] from [('sin n yimelyunen', '2000000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |

### ko

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `10만여 명` | `[]` | `['100000'] from [('10만', '100000')]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `2조로 나누다` | `['2']` | `['2000000000000'] from [('2조', '2000000000000')]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `30여만 명` | `[]` | `['30']` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `3~5만 원` | `['30000', '50000']` | `['3', '50000'] from [('3', '3'), ('5만', '50000')]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `3조 2항` | `['3', '2']` | `['3000000000000', '2'] from [('3조', '3000000000000'), ('2', '2')]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `3천사람` | `['3000']` | `['3']` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `마이너스 만 이` | `['-10002']` | `['-10000'] from [('마이너스 만', '-10000')]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `만 30원` | `['10030']` | `['30']` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `만 일` | `['10001']` | `[]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `삼 층` | `['3']` | `[]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `삼십층` | `['30']` | `[]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `오십이 넘은` | `['50']` | `['52'] from [('오십이', '52')]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `이만 삼` | `['20003']` | `['20000'] from [('이만', '20000')]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `일흔이 넘은` | `['70']` | `[]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `자동차 네 대` | `['4']` | `[]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `집 세 채` | `['3']` | `[]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `천한 살` | `['1001']` | `[]` | `tests/test_grammar_ko.py::test_a_text_that_the_reader_reads_wrong` |
| [#982](https://github.com/TigreGotico/numtag/issues/982) | ko | `한 개` | `['1']` | `[]` | `tests/test_grammar_ko.py::test_a_number_that_the_reader_misses` |

### lt

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | lt | `2 su puse milijono` | `['2500000']` | `['2', '500000'] from [('2', '2'), ('puse milijono', '500000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | lt | `du su puse milijono` | `['2500000']` | `['2', '500000'] from [('du', '2'), ('puse milijono', '500000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#252](https://github.com/TigreGotico/numtag/issues/252) | lt | `dveji metai` | `[('dveji', '2', 'cardinal')]` | `[]` | `tests/test_grammar_lt.py::TestOpenIssues::test_collective_dveji` |
| [#252](https://github.com/TigreGotico/numtag/issues/252) | lt | `prieš dvejus metus` | `[('dvejus', '2', 'cardinal')]` | `[]` | `tests/test_grammar_lt.py::TestOpenIssues::test_collective_dvejus` |
| [#252](https://github.com/TigreGotico/numtag/issues/252) | lt | `treji metai` | `[('treji', '3', 'cardinal')]` | `[]` | `tests/test_grammar_lt.py::TestOpenIssues::test_collective_treji` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | lt | `trys su puse tūkstančio` | `['3500']` | `['3', '500'] from [('trys', '3'), ('puse tūkstančio', '500')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |

### lv

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `5 simts eiro` | `[('5 simts', '500', 'cardinal')]` | `[('simts', '100', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_digits_before_simts` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `divtūkstošais` | `[('divtūkstošais', '2000', 'ordinal')]` | `[]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_the_ordinal_of_a_compound_thousand` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `miljonu divsimt piecdesmit tūkstošu` | `[('miljonu divsimt piecdesmit tūkstošu', '1250000', 'cardinal')]` | `[('divsimt piecdesmit tūkstošu', '250000', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_miljonu_before_a_longer_count_of_a_scale_word` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `miljonu piecsimt tūkstošu` | `[('miljonu piecsimt tūkstošu', '1500000', 'cardinal')]` | `[]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_miljonu_before_a_smaller_scale_word` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `miljonu un piecsimt tūkstošu` | `[('miljonu un piecsimt tūkstošu', '1500000', 'cardinal')]` | `[('piecsimt tūkstošu', '500000', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_miljonu_un_and_a_smaller_scale_word` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `nopelnīja miljonu piecos gados` | `[('miljonu', '1000000', 'cardinal'), ('piecos', '5', 'cardinal')]` | `[('piecos', '5', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_miljonu_before_a_time_phrase` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `samaksāja simtu desmit dienās` | `[('simtu', '100', 'cardinal'), ('desmit', '10', 'cardinal')]` | `[('simtu desmit', '110', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_simtu_before_ten_days` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `samaksāja simtu trīs dienās` | `[('simtu', '100', 'cardinal'), ('trīs', '3', 'cardinal')]` | `[('simtu trīs', '103', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_simtu_before_a_count_of_days_with_no_ending` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `simtu divu gadu laikā` | `[('simtu', '100', 'cardinal'), ('divu', '2', 'cardinal')]` | `[('divu', '2', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_simtu_before_a_unit_in_another_case` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `spell('1', first=True, form='ordinal')` | `no error` | `UnsupportedFormError: lv: no ordinal form` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_spell_writes_an_ordinal` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `viens vesels un trīs ceturtdaļas` | `[('viens vesels un trīs ceturtdaļas', '1.75', 'fraction')]` | `[('viens', '1', 'cardinal'), ('trīs ceturtdaļas', '0.75', 'fraction')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_a_mixed_number_with_vesels` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `vienu miljonu piecos gados` | `[('vienu miljonu', '1000000', 'cardinal'), ('piecos', '5', 'cardinal')]` | `[('vienu miljonu piecos', '1000005', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_vienu_miljonu_before_a_time_phrase` |
| [#979](https://github.com/TigreGotico/numtag/issues/979) | lv | `četri, komats, pieci` | `[('četri, komats, pieci', '4.5', 'decimal')]` | `[('četri', '4', 'cardinal'), ('pieci', '5', 'cardinal')]` | `tests/test_grammar_lv.py::TestFormsThatDoNotReadOrWrite::test_a_decimal_with_commas_around_komats` |

### ms

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | ms | `2 setengah juta` | `['2500000']` | `['2', '500000'] from [('2', '2'), ('setengah juta', '500000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |

### mt

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | mt | `2 miljuni u nofs` | `['2500000']` | `['2000000.5'] from [('2 miljuni u nofs', '2000000.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#240](https://github.com/TigreGotico/numtag/issues/240) | mt | `Dan huwa l-ħames kapitlu.` | `[('l-ħames', '5', 'ordinal')]` | `[('l-ħames', '5', 'cardinal')]` | `tests/test_grammar_mt.py::TestArticle::test_an_ordinal_from_five_to_ten_after_the_article` |
| [#248](https://github.com/TigreGotico/numtag/issues/248) | mt | `Nhar it-Tlieta immur l-iskola.` | `[]` | `['it-Tlieta']` | `tests/test_grammar_mt.py::TestOpenIssues::test_weekday_it_tlieta_is_no_sure_number` |
| [#248](https://github.com/TigreGotico/numtag/issues/248) | mt | `Nhar it-Tnejn immur l-iskola.` | `[]` | `['it-Tnejn']` | `tests/test_grammar_mt.py::TestOpenIssues::test_weekday_it_tnejn_is_no_sure_number` |
| [#248](https://github.com/TigreGotico/numtag/issues/248) | mt | `Nhar l-Erbgħa immur l-iskola.` | `[]` | `['l-Erbgħa']` | `tests/test_grammar_mt.py::TestOpenIssues::test_weekday_l_erbgha_is_no_sure_number` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | mt | `biljun u nofs` | `['1500000000']` | `['1000000000.5'] from [('biljun u nofs', '1000000000.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | mt | `żewġ miljuni u nofs` | `['2500000']` | `['2000000.5'] from [('żewġ miljuni u nofs', '2000000.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |

### mwr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#531](https://github.com/TigreGotico/numtag/issues/531) | mwr | `spell('75')` | `holds 'पूण सौ'` | `['पिचत्तर', 'पचहत्तर']` | `tests/test_writer.py::TestMarwari::test_the_three_quarter_hundred_of_bahal` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | mwr | `साढ़े तीन हजार` | `['3500']` | `['3000'] from [('तीन हजार', '3000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |

### nb

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#879](https://github.com/TigreGotico/numtag/issues/879) | nb | `spell('1000001')` | `'en million og en'` | `'en million en' from ('en million en', 'én million en')` | `tests/test_grammar_germanic.py::TestNordicScaleWords::test_bokmal_writes_og_before_the_last_element_after_a_million` |

### ne

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#544](https://github.com/TigreGotico/numtag/issues/544) | ne | `तीन` | `['3']` | `[]` | `tests/test_open_issues_indic.py::test_ne_three_with_long_vowel` |
| [#544](https://github.com/TigreGotico/numtag/issues/544) | ne | `साढे तीन` | `['3.5']` | `[]` | `tests/test_open_issues_indic.py::test_ne_three_with_long_vowel` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | ne | `साढे तीन हजार` | `['3500']` | `['1000'] from [('हजार', '1000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |

### nl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | nl | `5 Mrd` | `['5000000000']` | `['5']` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#1054](https://github.com/TigreGotico/numtag/issues/1054) | nl | `als 100 duizendste bezoeker` | `['100000']` | `['0.1'] from [('100 duizendste', '0.1')]` | `tests/test_fractions_nl.py::test_a_count_before_an_ordinal` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | nl | `een elfde` | `[('een elfde', '1/11')]` | `[('een', '1'), ('elfde', '11')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#1054](https://github.com/TigreGotico/numtag/issues/1054) | nl | `het scheelde haar vijftien honderdste` | `['0.15']` | `['1500'] from [('vijftien honderdste', '1500')]` | `tests/test_fractions_nl.py::test_a_count_before_an_ordinal` |
| [#1054](https://github.com/TigreGotico/numtag/issues/1054) | nl | `hoofdstuk 3 vierde alinea` | `['3', '4']` | `['0.75'] from [('3 vierde', '0.75')]` | `tests/test_fractions_nl.py::test_a_count_before_an_ordinal` |
| [#1054](https://github.com/TigreGotico/numtag/issues/1054) | nl | `negen duizend zeventiende` | `['9/1017']` | `['9017'] from [('negen duizend zeventiende', '9017')]` | `tests/test_fractions_nl.py::test_a_count_before_an_ordinal` |
| [#1054](https://github.com/TigreGotico/numtag/issues/1054) | nl | `zo'n vijftien honderdste` | `['0.15']` | `['1500'] from [('vijftien honderdste', '1500')]` | `tests/test_fractions_nl.py::test_a_count_before_an_ordinal` |
| [#1142](https://github.com/TigreGotico/numtag/issues/1142) | nl | `€ 1.25-1.50` | `['1.25', '1.5']` | `['1.25']` | `tests/test_point_decimal_beside_a_sign.py::test_both_limits_of_a_range` |

### oc

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#647](https://github.com/TigreGotico/numtag/issues/647) | oc | `tres mièges (the last of 2 calls)` | `[('fraction', '3/2')]` | `[('cardinal', '3')] from [('tres', '3')]` | `tests/test_writer.py::TestOccitan::test_issue_647_the_plural_half_reads_back` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | oc | `un vint-e-unen` | `[('un vint-e-unen', '1/21')]` | `[('un', '1'), ('vint-e-unen', '21')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |

### pl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#519](https://github.com/TigreGotico/numtag/issues/519) | pl | `dwie tysięczne` | `[('dwie tysięczne', '0.002', 'fraction')]` | `[('dwie tysięczne', '2000', 'ordinal')]` | `tests/test_grammar_slavic.py::test_pl_dwie_tysieczne_is_two_thousandths` |
| [#369](https://github.com/TigreGotico/numtag/issues/369) | pl | `jedna dwudziesta pierwsza` | `[('jedna dwudziesta pierwsza', '1/21', 'fraction')]` | `[('jedna dwudziesta', '0.05', 'fraction'), ('pierwsza', '1', 'ordinal')]` | `tests/test_grammar_slavic.py::test_pl_a_two_word_denominator_is_one_fraction` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | pl | `jedna dwudziesta pierwsza` | `[('jedna dwudziesta pierwsza', '1/21')]` | `[('jedna dwudziesta', '0.05'), ('pierwsza', '1')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |
| [#235](https://github.com/TigreGotico/numtag/issues/235) | pl | `ćwierć miliona` | `[('ćwierć miliona', '250000', 'cardinal')]` | `[('ćwierć', '0.25', 'fraction'), ('miliona', '1000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_polish_a_quarter_before_a_scale_word` |

### pt-BR

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-BR | `Dormiu no quarto dos fundos.` | `[]` | `[('quarto', '4')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#921](https://github.com/TigreGotico/numtag/issues/921) | pt-BR | `Ele tem menos dois anos do que eu.` | `[('dois', '2')]` | `[('menos dois', '-2')]` | `tests/test_open_issues_pt.py::test_menos_that_compares_keeps_the_count` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-BR | `Está no meio da sala.` | `[]` | `[('meio', '0.5')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#910](https://github.com/TigreGotico/numtag/issues/910) | pt-BR | `O apartamento tem três quartos e uma sala.` | `[('três', '3'), ('uma', '1')]` | `[('três quartos', '0.75'), ('uma', '1')]` | `tests/test_open_issues_pt.py::test_three_rooms_is_the_count_three` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | pt-BR | `O erro foi de um centésimo de segundo.` | `[('um centésimo', '0.01')]` | `[('um centésimo', '0.01'), ('segundo', '2')]` | `tests/test_open_issues_pt.py::test_segundo_as_a_unit_of_time_is_no_number` |
| [#1045](https://github.com/TigreGotico/numtag/issues/1045) | pt-BR | `R$ 999 Mi 9` | `['999', '9']` | `['999000000', '9'] from [('999 Mi', '999000000'), ('9', '9')]` | `tests/test_open_issues_misc.py::test_a_short_scale_word_in_a_money_text` |
| [#312](https://github.com/TigreGotico/numtag/issues/312) | pt-BR | `Só falta um dia.` | `[('um', '1', 1.0)]` | `[('um', '1', 0.3)]` | `tests/test_context_cues.py::test_a_restrictive_adverb_before_the_article_counts` |
| [#738](https://github.com/TigreGotico/numtag/issues/738) | pt-BR | `chegou a menos dez graus` | `[('menos dez', '-10')]` | `[('dez', '10')]` | `tests/test_writer.py::TestPortugueseScales::test_a_menos_dez_is_minus_ten` |
| [#1074](https://github.com/TigreGotico/numtag/issues/1074) | pt-BR | `mil e duzentos bilionésimos` | `[('mil e duzentos bilionésimos', '0.0000012')]` | `[('mil e duzentos bilionésimos', '1000.0000002')]` | `tests/test_grammar_pt.py::test_mil_e_duzentos_counts_the_parts` |
| [#1074](https://github.com/TigreGotico/numtag/issues/1074) | pt-BR | `mil e duzentos milionésimos` | `[('mil e duzentos milionésimos', '0.0012')]` | `[('mil e duzentos milionésimos', '1000.0002')]` | `tests/test_grammar_pt.py::test_mil_e_duzentos_counts_the_parts` |
| [#837](https://github.com/TigreGotico/numtag/issues/837) | pt-BR | `três meios` | `[('três meios', '1.5')]` | `[('três', '3')]` | `tests/test_open_issues_pt.py::test_tres_meios_is_three_halves` |

### pt-PT

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#227](https://github.com/TigreGotico/numtag/issues/227) | pt-PT | `43 279.168 29` | `[('43 279.168 29', '43279.16829', 'decimal')]` | `[('43 279.168', '43279.168', 'decimal'), ('29', '29', 'cardinal')]` | `tests/test_grammar_pt.py::TestOpenIssues::test_digit_group_after_the_decimal_point_pt_pt` |
| [#312](https://github.com/TigreGotico/numtag/issues/312) | pt-PT | `Apareceu apenas um aluno.` | `[('um', '1', 1.0)]` | `[('um', '1', 0.3)]` | `tests/test_context_cues.py::test_a_restrictive_adverb_before_the_article_counts` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-PT | `Dormiu no quarto dos fundos.` | `[]` | `[('quarto', '4')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#921](https://github.com/TigreGotico/numtag/issues/921) | pt-PT | `Ele tem menos dois anos do que eu.` | `[('dois', '2')]` | `[('menos dois', '-2')]` | `tests/test_open_issues_pt.py::test_menos_that_compares_keeps_the_count` |
| [#913](https://github.com/TigreGotico/numtag/issues/913) | pt-PT | `Em 3.5.2025, às 15h30 a turma saiu.` | `['3', '5', '2025', '15', '30']` | `['15']` | `tests/test_open_issues_pt.py::test_each_digit_run_of_a_date_and_a_clock_time_is_one_integer` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-PT | `Está no meio da sala.` | `[]` | `[('meio', '0.5')]` | `tests/test_open_issues_pt.py::test_a_place_or_a_room_is_no_number` |
| [#909](https://github.com/TigreGotico/numtag/issues/909) | pt-PT | `O apartamento tem 3 quartos e uma sala.` | `[('3', '3'), ('uma', '1')]` | `[('3', '3'), ('quartos', '4'), ('uma', '1')]` | `tests/test_open_issues_pt.py::test_rooms_after_digits_are_no_number` |
| [#910](https://github.com/TigreGotico/numtag/issues/910) | pt-PT | `O apartamento tem três quartos e uma sala.` | `[('três', '3'), ('uma', '1')]` | `[('três quartos', '0.75'), ('uma', '1')]` | `tests/test_open_issues_pt.py::test_three_rooms_is_the_count_three` |
| [#908](https://github.com/TigreGotico/numtag/issues/908) | pt-PT | `O erro foi de um centésimo de segundo.` | `[('um centésimo', '0.01')]` | `[('um centésimo', '0.01'), ('segundo', '2')]` | `tests/test_open_issues_pt.py::test_segundo_as_a_unit_of_time_is_no_number` |
| [#460](https://github.com/TigreGotico/numtag/issues/460) | pt-PT | `a segunda parte do filme` | `[('2', 'ORDINAL')]` | `[('0.5', 'FRACTION')] from [('segunda parte', '0.5')]` | `tests/test_open_issues_pt.py::test_ordinal_before_a_part_noun_stays_an_ordinal` |
| [#163](https://github.com/TigreGotico/numtag/issues/163) | pt | `desceu a menos três graus` | `[('menos três', '-3', 'cardinal')]` | `[('três', '3', 'cardinal')]` | `tests/test_grammar_pt.py::TestOpenIssues::test_minus_word_before_a_number_after_a_verb` |
| [#977](https://github.com/TigreGotico/numtag/issues/977) | pt-PT | `dois googols` | `[('dois googols', '20000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000')]` | `[('dois', '2')]` | `tests/test_open_issues_pt.py::test_two_googols_is_one_number` |
| [#1074](https://github.com/TigreGotico/numtag/issues/1074) | pt-PT | `mil e duzentos bilionésimos` | `[('mil e duzentos bilionésimos', '0.0000000012')]` | `[('mil e duzentos bilionésimos', '1000.0000000002')]` | `tests/test_grammar_pt.py::test_mil_e_duzentos_counts_the_parts` |
| [#1074](https://github.com/TigreGotico/numtag/issues/1074) | pt-PT | `mil e duzentos milionésimos` | `[('mil e duzentos milionésimos', '0.0012')]` | `[('mil e duzentos milionésimos', '1000.0002')]` | `tests/test_grammar_pt.py::test_mil_e_duzentos_counts_the_parts` |
| [#401](https://github.com/TigreGotico/numtag/issues/401) | pt-PT | `o segundo milésimo` | `[('segundo milésimo', '2000', 'ordinal')]` | `[('segundo', '2', 'ordinal'), ('milésimo', '1000', 'ordinal')]` | `tests/test_grammar_pt.py::test_pt_pt_segundo_milesimo_is_the_ordinal_2000` |
| [#163](https://github.com/TigreGotico/numtag/issues/163) | pt-PT | `o termómetro desceu já a menos 15 graus` | `[('menos 15', '-15')]` | `[('15', '15')]` | `tests/test_open_issues_pt.py::test_a_menos_before_digits_and_a_temperature_is_the_sign` |
| [#305](https://github.com/TigreGotico/numtag/issues/305) | pt-PT | `trezentos e quarenta e sete milionésimo setecentos e treze milésimo septingentésimo octogésimo terceiro (the last of 2 calls)` | `['347713783']` | `['347000000', '713783'] from [('trezentos e quarenta e sete milionésimo', '347000000'), ('setecentos e treze milésimo septingentésimo octogésimo terceiro', '713 …` | `tests/test_writer.py::TestRoundTrip::test_the_pt_PT_reader_reads_an_ordinal_with_two_scale_groups` |
| [#305](https://github.com/TigreGotico/numtag/issues/305) | pt-PT | `trilionésimo (the last of 2 calls)` | `['1000000000000000000']` | `[]` | `tests/test_writer.py::TestRoundTrip::test_the_pt_PT_reader_reads_the_ordinal_scale_word_of_ten_to_the_eighteenth` |
| [#837](https://github.com/TigreGotico/numtag/issues/837) | pt-PT | `três meios` | `[('três meios', '1.5')]` | `[('três', '3')]` | `tests/test_open_issues_pt.py::test_tres_meios_is_three_halves` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | pt-PT | `um quadragésimo` | `[('um quadragésimo', '0.025')]` | `[('um', '1'), ('quadragésimo', '40')]` | `tests/test_open_issues_misc.py::test_the_fraction_spelling_reads_back_as_one_fraction` |

### ro

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1045](https://github.com/TigreGotico/numtag/issues/1045) | ro | `2 mil. î.Hr.` | `['2']` | `['2000000'] from [('2 mil.', '2000000')]` | `tests/test_open_issues_misc.py::test_a_short_scale_word_in_a_money_text` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | ro | `2 milioane jumătate` | `['2500000']` | `['2000000', '0.5'] from [('2 milioane', '2000000'), ('jumătate', '0.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#716](https://github.com/TigreGotico/numtag/issues/716) | ro | `al o sutălea` | `[('100', 'ordinal')]` | `[('0.01', 'fraction')] from [('o sutălea', '0.01')]` | `tests/test_open_issues_ro.py::test_al_o_sutalea_is_the_ordinal_100` |
| [#715](https://github.com/TigreGotico/numtag/issues/715) | ro | `douăzeci de sferturi` | `['5']` | `['20'] from [('douăzeci', '20')]` | `tests/test_open_issues_ro.py::test_fraction_noun_after_de_joins_the_count` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouă sute nouăzeci și nouă de miimi (the last of 2 calls)` | `[((0, 35), '999/1000', 'fraction')]` | `[((0, 26), '999', 'cardinal')] from [('nouă sute nouăzeci și nouă', '999')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouăzeci și nouă de sutimi` | `['0.99']` | `['99'] from [('nouăzeci și nouă', '99')]` | `tests/test_open_issues_ro.py::test_fraction_reads_as_one_mention` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `nouăzeci și nouă de sutimi (the last of 2 calls)` | `[((0, 26), '99/100', 'fraction')]` | `[((0, 16), '99', 'cardinal')] from [('nouăzeci și nouă', '99')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `o jumătate` | `['0.5']` | `['1', '0.5'] from [('o', '1'), ('jumătate', '0.5')]` | `tests/test_open_issues_ro.py::test_fraction_reads_as_one_mention` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `o jumătate (the last of 2 calls)` | `[((0, 10), '1/2', 'fraction')]` | `[((0, 1), '1', 'cardinal'), ((2, 10), '1/2', 'fraction')] from [('o', '1'), ('jumătate', '0.5')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |
| [#220](https://github.com/TigreGotico/numtag/issues/220) | ro | `patrusprezece` | `[('patrusprezece', '14', 'cardinal')]` | `[]` | `tests/test_grammar_ro.py::TestOpenIssues::test_patrusprezece_is_fourteen` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `spell('999999/1000000')` | `'nouă sute nouăzeci și nouă de mii nouă sute nouăzeci și nouă de milionimi'` | `'nouă mii nouă sute nouăzeci și nouă sute nouăzeci și nouă de milionimi'` | `tests/test_fractions_ro.py::test_the_writer_spells_a_numerator_of_six_digits_as_the_cardinal` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `trei jumătăți` | `['1.5']` | `['3'] from [('trei', '3')]` | `tests/test_open_issues_ro.py::test_fraction_reads_as_one_mention` |
| [#548](https://github.com/TigreGotico/numtag/issues/548) | ro | `trei jumătăți (the last of 2 calls)` | `[((0, 13), '3/2', 'fraction')]` | `[((0, 4), '3', 'cardinal')] from [('trei', '3')]` | `tests/test_fractions_ro.py::test_the_reader_reads_the_fraction_that_the_writer_writes` |

### ru

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1087](https://github.com/TigreGotico/numtag/issues/1087) | ru | `2-х тысячный отряд` | `['2000']` | `['2', '1000'] from [('2-х', '2'), ('тысячный', '1000')]` | `tests/test_open_issues_misc.py::test_a_scale_word_behind_digits` |
| [#849](https://github.com/TigreGotico/numtag/issues/849) | ru | `нолю целым одной десятой (the last of 2 calls)` | `['1/10']` | `['0', '1/10'] from [('нолю', '0'), ('одной десятой', '0.1')]` | `tests/test_writer.py::TestRussian::test_a_decimal_in_the_dative_and_the_instrumental_reads_back` |
| [#848](https://github.com/TigreGotico/numtag/issues/848) | ru | `три целых восемь тысяч шестьсот восемьдесят пять десятитысячных (the last of 2 calls)` | `['7737/2000']` | `['3800', '137/2000'] from [('три целых восемь тысяч', '3800'), ('шестьсот восемьдесят пять десятитысячных', '0.0685')]` | `tests/test_writer.py::TestRussian::test_a_decimal_with_a_thousands_word_in_the_numerator_reads_back` |
| [#516](https://github.com/TigreGotico/numtag/issues/516) | ru | `тысячи тысяч` | `[]` | `[('тысячи', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::test_ru_thousands_of_thousands_reads_no_number` |

### sk

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#97](https://github.com/TigreGotico/numtag/issues/97) | sk | `dve celé tri pätiny` | `[('dve celé tri pätiny', '2.6', 'fraction')]` | `[('dve celé tri', '2.3', 'decimal'), ('pätiny', '0.2', 'fraction')]` | `tests/test_grammar_slavic.py::test_sk_a_count_before_a_part_word_after_cele_adds_the_whole_part` |
| [#99](https://github.com/TigreGotico/numtag/issues/99) | sk | `päť stoviek tisíc` | `[('päť stoviek tisíc', '500000', 'cardinal')]` | `[('päť', '5', 'cardinal'), ('tisíc', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovak_counted_hundreds_before_thousand` |
| [#757](https://github.com/TigreGotico/numtag/issues/757) | sk | `tisíca čiastka` | `[('tisíca', '1000', 'ordinal')]` | `[('tisíca', '1000', 'cardinal')]` | `tests/test_writer.py::TestSlovak::test_the_feminine_ordinal_of_1000_before_a_noun` |

### sl

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sl | `2 milijona in pol` | `['2500000']` | `['2000000.5'] from [('2 milijona in pol', '2000000.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sl | `dva milijona in pol` | `['2500000']` | `['2000000.5'] from [('dva milijona in pol', '2000000.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#270](https://github.com/TigreGotico/numtag/issues/270) | sl | `eni ljudje so prišli` | `[]` | `[('eni', '1', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovene_eni_is_some` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sl | `milijarda in pol` | `['1500000000']` | `['1000000000.5'] from [('milijarda in pol', '1000000000.5')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#99](https://github.com/TigreGotico/numtag/issues/99) | sl | `pet stotin tisoč` | `[('pet stotin tisoč', '500000', 'cardinal')]` | `[('pet stotin', '0.05', 'fraction'), ('tisoč', '1000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovene_counted_hundreds_before_thousand` |
| [#270](https://github.com/TigreGotico/numtag/issues/270) | sl | `pri enih ljudeh` | `[]` | `[('enih', '1', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_slovene_enih_is_some` |
| [#742](https://github.com/TigreGotico/numtag/issues/742) | sl | `spell('3.5', decimals='digits')` | `'tri cele pet'` | `'tri cela pet'` | `tests/test_writer.py::TestSlovenian::test_the_whole_word_of_a_digit_reading_takes_the_plural_category` |

### sr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sr | `2 i po miliona` | `['2500000']` | `['2', '1000000'] from [('2', '2'), ('miliona', '1000000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `Došla su dvojica ljudi.` | `[('dvojica', '2', 'cardinal')]` | `[]` | `tests/test_grammar_sr.py::TestOpenIssues::test_collective_dvojica` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sr | `dva i po miliona` | `['2500000']` | `['2', '1000000'] from [('dva', '2'), ('miliona', '1000000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sr | `jedna i po milijarda` | `['1500000000']` | `['1', '1000000000'] from [('jedna', '1'), ('milijarda', '1000000000')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#1134](https://github.com/TigreGotico/numtag/issues/1134) | sr | `tri i po hiljade` | `['3500']` | `['3'] from [('tri', '3')]` | `tests/test_open_issues_misc.py::test_a_count_and_a_half_before_a_scale_word` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `tri i četvrt` | `[('tri i četvrt', '3.25', 'fraction')]` | `[('tri', '3', 'cardinal')]` | `tests/test_grammar_sr.py::TestOpenIssues::test_quarter_noun_after_a_whole` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `troje dece` | `[('troje', '3', 'cardinal')]` | `[]` | `tests/test_grammar_sr.py::TestOpenIssues::test_collective_troje` |
| [#251](https://github.com/TigreGotico/numtag/issues/251) | sr | `četvrt sata` | `[('četvrt', '0.25', 'fraction')]` | `[]` | `tests/test_grammar_sr.py::TestOpenIssues::test_quarter_noun_before_a_unit` |

### sw

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#985](https://github.com/TigreGotico/numtag/issues/985) | sw | `mia 5` | `[('mia 5', '500', 'cardinal')]` | `[('mia', '100', 'cardinal'), ('5', '5', 'cardinal')]` | `tests/test_grammar_sw.py::TestFormsThatDoNotRead::test_the_hundred_word_takes_a_count_in_digits` |
| [#985](https://github.com/TigreGotico/numtag/issues/985) | sw | `milioni tisa, tisa (the last of 3 calls)` | `[[('elfu kumi, moja', '10001', 'cardinal')], [('elfu ishirini, tano', '20005', 'cardinal')], [('milioni tisa, tisa', '9000009', 'cardinal')]]` | `[[('elfu kumi', '10000', 'cardinal'), ('moja', '1', 'cardinal')], [('elfu ishirini', '20000', 'cardinal'), ('tano', '5', 'cardinal')], [('milioni tisa', '900000 …` | `tests/test_grammar_sw.py::TestLargerNumbers::test_a_comma_before_a_last_part_below_100_reads_back` |
| [#985](https://github.com/TigreGotico/numtag/issues/985) | sw | `moja wa tatu` | `[('moja wa tatu', '1/3', 'fraction')]` | `[('moja', '1', 'cardinal'), ('wa tatu', '3', 'ordinal')]` | `tests/test_grammar_sw.py::TestFormsThatDoNotRead::test_a_third_is_a_fraction` |
| [#985](https://github.com/TigreGotico/numtag/issues/985) | sw | `wastani wa tano` | `[('tano', '5', 'cardinal')]` | `[('wa tano', '5', 'ordinal')]` | `tests/test_grammar_sw.py::TestOrdinalAfterYa::test_an_average_is_an_amount` |

### tr

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#234](https://github.com/TigreGotico/numtag/issues/234) | tr | `2020'nin ilk yarısı` | `holds ('ilk', '1', 'ordinal')` | `[('2020', '2020', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_ilk_is_the_first` |
| [#1045](https://github.com/TigreGotico/numtag/issues/1045) | tr | `55 Mn` | `['55']` | `['55000000'] from [('55 Mn', '55000000')]` | `tests/test_open_issues_misc.py::test_a_short_scale_word_in_a_money_text` |
| [#233](https://github.com/TigreGotico/numtag/issues/233) | tr | `yüzde kırkını` | `[('kırkını', '40', 'cardinal')]` | `[]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_case_form_of_forty` |
| [#235](https://github.com/TigreGotico/numtag/issues/235) | tr | `çeyrek milyon` | `[('çeyrek milyon', '250000', 'cardinal')]` | `[('çeyrek', '0.25', 'fraction'), ('milyon', '1000000', 'cardinal')]` | `tests/test_grammar_uralic_turkic.py::TestOpenIssues::test_turkish_a_quarter_before_a_scale_word` |

### uk

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#975](https://github.com/TigreGotico/numtag/issues/975) | uk | `Він грає в більярд.` | `[]` | `[('більярд', '1000000000000000', 'cardinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_ukrainian_bilyard_is_a_game` |
| [#975](https://github.com/TigreGotico/numtag/issues/975) | uk | `більярдний стіл` | `[]` | `[('більярдний', '1000000000000000', 'ordinal')]` | `tests/test_grammar_slavic.py::TestOpenIssues::test_ukrainian_bilyard_table_is_no_ordinal` |
| [#853](https://github.com/TigreGotico/numtag/issues/853) | uk | `триста тисячних` | `['0.3']` | `['300000'] from [('триста тисячних', '300000')]` | `tests/test_open_issues_misc.py::test_uk_three_hundred_thousandths_is_a_fraction` |

### vi

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `3 triệu 5` | `['3500000']` | `['3000000', '5'] from [('3 triệu', '3000000'), ('5', '5')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `ba mươi tám độ rưỡi` | `['38.5']` | `['38'] from [('ba mươi tám', '38')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `ba tư tuổi` | `['34']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `ba và con` | `[]` | `[('ba', '3', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `bà ấy năm tư tuổi` | `['54']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `băm sáu` | `['36']` | `['6'] from [('sáu', '6')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `hai chục mấy` | `[]` | `[('hai chục', '20', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `hai tháng rưỡi` | `['2.5']` | `['2'] from [('hai', '2')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `hai trăm nghìn một trăm gam` | `['200000', '100']` | `['200100'] from [('hai trăm nghìn một trăm', '200100')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `hôm qua ba nói` | `[]` | `[('ba', '3', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `không` | `['0']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `một trăm mấy` | `[]` | `[('một trăm', '100', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `nhà có năm người` | `['5']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `năm ba bữa` | `[]` | `[('ba', '3', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `năm giờ mới dậy` | `['5']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `năm giờ đã dậy rồi` | `['5']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `năm một chín bảy lăm` | `['1975']` | `['1', '9', '75'] from [('một', '1'), ('chín', '9'), ('bảy lăm', '75')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `năm triệu chứng` | `['5']` | `[]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `phòng hai trăm một` | `['201']` | `['200', '1'] from [('hai trăm', '200'), ('một', '1')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `phải suy nghĩ cho thật chín rồi hãy làm` | `[]` | `[('chín', '9', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `xe buýt số một trăm bốn` | `['104']` | `['140'] from [('một trăm bốn', '140')]` | `tests/test_grammar_vi.py::test_a_number_that_the_reader_misses` |
| [#983](https://github.com/TigreGotico/numtag/issues/983) | vi | `ông ba` | `[]` | `[('ba', '3', 'cardinal')]` | `tests/test_grammar_vi.py::test_a_common_word_that_the_reader_takes_for_a_number` |

### zh

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#509](https://github.com/TigreGotico/numtag/issues/509) | zh | `4百5十` | `[('4百5十', '450', 'cardinal')]` | `[('4百', '400', 'cardinal'), ('十', '10', 'cardinal')]` | `tests/test_grammar_zh.py::test_zh_digits_mixed_with_bai_and_shi_are_one_number` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `spell('0.5')` | `no error` | `UnsupportedFormError: zh: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `spell('3.14')` | `no error` | `UnsupportedFormError: zh: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `spell('95.06')` | `no error` | `UnsupportedFormError: zh: no decimal word; a number with decimals has no reading` | `tests/test_fractions_han.py::TestDecimals::test_write_decimals_without_spaces` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `三点一四` | `[('三点一四', '3.14', 'decimal')]` | `[('三', '3', 'cardinal'), ('一', '1', 'cardinal'), ('四', '4', 'cardinal')]` | `tests/test_fractions_han.py::TestDecimals::test_read_decimals_as_one_mention` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `三点五` | `[('三点五', '3.5')]` | `[('三', '3'), ('五', '5')]` | `tests/test_open_issues_zh.py::test_san_dian_wu_is_three_point_five` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `九十五点零六` | `[('九十五点零六', '95.06', 'decimal')]` | `[('九十五', '95', 'cardinal'), ('零', '0', 'cardinal'), ('六', '6', 'cardinal')]` | `tests/test_fractions_han.py::TestDecimals::test_read_decimals_as_one_mention` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `千分之一点五` | `[('千分之一点五', 'fraction')]` | `[('千分之一', 'fraction'), ('五', 'cardinal')]` | `tests/test_fractions_han.py::TestReadFractions::test_decimal_count` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `百分之三点五` | `[('百分之三点五', 'fraction')]` | `[('百分之三', 'fraction'), ('五', 'cardinal')]` | `tests/test_fractions_han.py::TestReadFractions::test_decimal_count` |
| [#543](https://github.com/TigreGotico/numtag/issues/543) | zh | `百分之零点五` | `[('百分之零点五', 'fraction')]` | `[('零', 'cardinal'), ('五', 'cardinal')]` | `tests/test_fractions_han.py::TestReadFractions::test_decimal_count` |
| [#509](https://github.com/TigreGotico/numtag/issues/509) | zh | `该车在10年间销售了3百多万辆。` | `[('10', '10'), ('3百多万', '3000000')]` | `[('10', '10'), ('3百', '300'), ('万', '10000')]` | `tests/test_grammar_zh.py::test_digit_bai_duo_wan_is_approximate_3000000` |

### other

| Issue | Language | Input | Expected | Actual | Test |
|---|---|---|---|---|---|
| [#295](https://github.com/TigreGotico/numtag/issues/295) | several | `210 calls in 53 languages` | `[]` | `[('az', '31/3', 'üçdə otuz bir', ['3', '31']), ('az', '32/3', 'üçdə otuz iki', ['3', '32']), ('kab', '31/3', 'waḥed u tlatin wis tlata', ['31', '3']), ('kab', ' …` | `tests/test_writer.py::TestRoundTrip::test_a_mixed_fraction_reads_as_its_parts_or_as_its_whole_value` |
| [#295](https://github.com/TigreGotico/numtag/issues/295) | several | `305 calls in 53 languages` | `[]` | `[('ca', 1, 21, 'un vint-i-unè', [('un', '1'), ('vint-i-unè', '21')]), ('ca', 1, 100, 'un centè', [('un', '1'), ('centè', '100')]), ('ca-ES-valencia', 1, 21, 'un …` | `tests/test_writer.py::TestRoundTrip::test_the_reader_reads_a_fraction_with_a_denominator_over_20_back_as_one_mention` |
| [#1140](https://github.com/TigreGotico/numtag/issues/1140) | - | `no call` | `a true assertion` | `assert False` | `tests/test_consumer_api.py::test_a_preposition_stays_before_the_digits` |
| [#1140](https://github.com/TigreGotico/numtag/issues/1140) | - | `no call` | `a true assertion` | `assert False` | `tests/test_consumer_api.py::test_a_preposition_stays_before_the_digits` |
| [#1140](https://github.com/TigreGotico/numtag/issues/1140) | - | `no call` | `a true assertion` | `assert False` | `tests/test_consumer_api.py::test_a_preposition_stays_before_the_digits` |
| [#293](https://github.com/TigreGotico/numtag/issues/293) | - | `no call` | `['nol']` | `["'", 'nol']` | `tests/test_writer.py::TestInterpreter::test_an_apostrophe_that_opens_a_rule_text_is_no_part_of_the_words` |
| [#294](https://github.com/TigreGotico/numtag/issues/294) | variant | `spell('7/4') (the last of 3 calls)` | `['seperempat', 'tiga perempat', 'satu tiga perempat']` | `['seperempat', 'tiga keempat', 'tujuh keempat']` | `tests/test_writer.py::TestNamedDenominator::test_a_named_denominator_keeps_a_numerator_other_than_one` |

---
[← Round trip](round-trip.md) · [Home](index.md) · [Supported languages →](languages/index.md)
