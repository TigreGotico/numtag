import json
import unittest
from pathlib import Path

import pytest

import numtag
from numtag import UnsupportedLanguageError, writer, tag_numbers
from numtag.lexicon import is_reader, load

LEXICONS = Path(numtag.__file__).parent / "lexicon"
# The lexicons that read numbers, without the writer-only lexicons.
READERS = sorted(path.stem for path in LEXICONS.glob("*.json") if is_reader(path.stem))
# Chinese 〇 and 零 are also the digit 0, so after a number each reads as its own 0.
CHINESE_ZERO_WORDS = {"〇", "零"}


def test_a_language_with_no_lexicon_raises_unsupported_language_error():
    with pytest.raises(UnsupportedLanguageError, match="no lexicon for language 'ko'"):
        tag_numbers("나는 책 두 권이 있다", "ko")


def test_unsupported_language_error_is_a_value_error():
    with pytest.raises(ValueError):
        tag_numbers("two", "ko")


def test_a_bad_scale_is_no_unsupported_language():
    with pytest.raises(ValueError) as raised:
        tag_numbers("one", "en", scale="medium")
    assert not isinstance(raised.value, UnsupportedLanguageError)


def test_the_package_exports_the_error():
    assert "UnsupportedLanguageError" in numtag.__all__


def _three(lexicon):
    """The plainest word for 3, or the digit where no word stands alone."""
    words = [word for word, entries in lexicon.readings.items()
             if any(e.role == "unit" and e.value == "3" and not (e.ambiguous or e.bound or e.part or e.final)
                    for e in entries)]
    return min(words, key=len) if words else "3"


@pytest.mark.parametrize("lang", READERS)
def test_a_joiner_or_a_marker_word_at_the_edge_of_the_text(lang):
    # nothing follows the joiner or the marker: the number before it stays
    # a number of its own ("Ich habe drei und")
    lexicon = load(lang)
    three = _three(lexicon)
    for word in sorted(lexicon.joiners | lexicon.decimal_markers):
        values = [m.value for m in tag_numbers(f"{three} {word}", lang)]
        assert values == (["3", "0"] if word in CHINESE_ZERO_WORDS else ["3"]), word
    for marker in sorted(lexicon.decimal_markers):
        assert tag_numbers(marker, lang) == []
        assert [(m.text, m.value) for m in tag_numbers(f"{marker} {three}", lang)] == [(three, "3")]


# (language, digits of the largest value its scale words name): hand-typed from the first value past it.
WRITER_MAXIMA = [("eu", 24), ("en", 33), ("cs", 18), ("ru", 42), ("it", 30), ("id", 18), ("ms", 18), ("mwr", 14)]


@pytest.mark.parametrize(("lang", "figures"), WRITER_MAXIMA)
def test_a_whole_number_above_the_scale_words_raises_and_names_the_maximum(lang, figures):
    for above in ("1" + "0" * figures, "1" + "0" * (figures - 1) + "1", "1" * (figures + 36)):
        with pytest.raises(ValueError, match=f"{lang}: the lexicon writes no number above {'9' * figures}$"):
            numtag.spell(above, lang)


def test_a_maximum_of_the_scale_words_still_spells_in_full():
    assert numtag.spell("9" * 24, "eu")[0].text.startswith("bederatziehun eta laurogeita hemeretzi mila bederatziehun")
    assert numtag.spell("1" + "0" * 21, "eu")[0].text == "mila trilioi"


def test_scientific_notation_stays_available_on_request():
    assert numtag.spell("1" + "0" * 24, "eu", scientific=True)[0].text == "bat bider hamar ber hogeita lau"


WRITERS_WITH_A_READER = [path.stem for path in sorted(LEXICONS.glob("*.json"))
                         if path.stem in READERS and json.loads(path.read_text(encoding="utf-8")).get("writer")]
# ar and its lects write the maximum with a count of «تريليون» that holds مليار, which the reader ends before «تريليون».
COUNTED_TRILLIONS = pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/161")
ARABIC = ("acw", "aeb", "afb", "apc", "ar", "arq", "ars", "ary", "arz")


def test_every_reader_with_a_writer_is_in_the_maximum_test():
    assert len(WRITERS_WITH_A_READER) == 69 and set(ARABIC) <= set(WRITERS_WITH_A_READER)


@pytest.mark.parametrize("lang", [pytest.param(name, marks=COUNTED_TRILLIONS) if name in ARABIC else name
                                  for name in WRITERS_WITH_A_READER])
def test_the_writer_maximum_reads_back_as_one_mention(lang):
    maximum = writer._writer(lang).spec(numtag.SpokenForm.CARDINAL, None)["maximum"]
    text = numtag.spell(maximum, lang)[0].text
    assert [str(m.value) for m in tag_numbers(text, lang)] == [maximum]


def test_a_fraction_with_a_zero_denominator_is_a_value_error():
    for value in ("1/0", "-1/0", "0/0"):
        with pytest.raises(ValueError, match="^denominator is zero: "):
            numtag.spell(value, "en")


class TestNoWriter(unittest.TestCase):
    def test_a_language_with_a_lexicon_and_no_writer_raises_no_writer_error(self):
        # every reader has a writer, so the test drops the writer block of a copy of mt
        from test_writer import Variants
        data = json.loads((LEXICONS / "mt.json").read_text(encoding="utf-8"))
        del data["writer"]
        Variants(self).write("mt", data)
        with pytest.raises(numtag.NoWriterError, match="^no writer for language 'mt'$"):
            numtag.spell("3", "mt")


def test_no_writer_error_is_an_unsupported_language_error():
    assert issubclass(numtag.NoWriterError, UnsupportedLanguageError)
    assert "NoWriterError" in numtag.__all__


def test_a_language_with_no_lexicon_is_no_no_writer_error():
    with pytest.raises(UnsupportedLanguageError, match="^no lexicon for language 'ko'$") as raised:
        numtag.spell("3", "ko")
    assert not isinstance(raised.value, numtag.NoWriterError)


@pytest.mark.parametrize("gender", ["f", "m", "male", "Feminine", ""])
def test_an_unknown_gender_raises_and_lists_the_accepted_values(gender):
    with pytest.raises(ValueError, match=r"^en: no gender '.*'; use 'masculine', 'feminine', 'neuter', 'plural'$"):
        numtag.spell("3", "en", gender=gender)


def test_a_valid_gender_that_the_language_does_not_use_reads_the_default():
    assert [s.text for s in numtag.spell("3", "en", gender="feminine")] == ["three"]
    assert [s.text for s in numtag.spell("3", "en", gender="plural")] == ["three"]


def test_an_unknown_case_raises_and_lists_the_cases_of_the_language():
    with pytest.raises(ValueError, match=r"^en: no case 'dative'; it has \[\]$"):
        numtag.spell("3", "en", case="dative")
    with pytest.raises(ValueError, match=r"^ru: no case 'dativ'; it has \['ablative', 'accusative', 'dative'"):
        numtag.spell("3", "ru", case="dativ")


# (language, digits of the largest cardinal): hand-typed from the first value past it.
ORDINAL_MAXIMA = [("da", 24), ("nb", 24), ("hi", 18), ("ne", 15), ("mwr", 14), ("id", 18), ("ms", 18)]


@pytest.mark.parametrize(("lang", "figures"), ORDINAL_MAXIMA)
def test_an_ordinal_above_the_scale_words_raises_and_names_the_maximum(lang, figures):
    with pytest.raises(ValueError, match=f"^{lang}: the lexicon writes no number above {'9' * figures}$"):
        numtag.spell("1" + "0" * 45, lang, form=numtag.SpokenForm.ORDINAL)


@pytest.mark.parametrize(("lang", "figures"), ORDINAL_MAXIMA[:5])
def test_a_negative_ordinal_above_the_scale_words_raises_and_names_the_maximum(lang, figures):
    with pytest.raises(ValueError, match=f"^{lang}: the lexicon writes no number above {'9' * figures}$"):
        numtag.spell("-1" + "0" * 45, lang, form=numtag.SpokenForm.ORDINAL)


def test_a_negative_ordinal_below_the_maximum_still_spells():
    assert numtag.spell("-3", "da", form=numtag.SpokenForm.ORDINAL)[0].text == "minus tredje"


def test_the_largest_ordinal_of_id_spells_and_the_next_raises():
    text = numtag.spell("9" * 18, "id", form=numtag.SpokenForm.ORDINAL)[0].text
    assert text.startswith("kesembilan ratus sembilan puluh sembilan ribu sembilan ratus sembilan puluh sembilan triliun")
    assert text.endswith("sembilan juta sembilan ratus sembilan puluh sembilan ribu sembilan ratus sembilan puluh sembilan")
    with pytest.raises(ValueError, match="^id: the lexicon writes no number above 999999999999999999$"):
        numtag.spell("1" + "0" * 18, "id", form=numtag.SpokenForm.ORDINAL)


FRACTIONS_ABOVE_THE_MAXIMUM = [("1/1" + "0" * 45, "en", 33), ("1" + "0" * 45 + "/3", "en", 33),
                               ("1" + "0" * 45 + "/2", "de", 24), ("-1/1" + "0" * 45, "da", 24),
                               ("1/" + "9" * 19, "id", 18)]


@pytest.mark.parametrize(("value", "lang", "figures"), FRACTIONS_ABOVE_THE_MAXIMUM)
def test_a_fraction_with_a_term_above_the_scale_words_raises_and_names_the_maximum(value, lang, figures):
    with pytest.raises(ValueError, match=f"^{lang}: the lexicon writes no number above {'9' * figures}$"):
        numtag.spell(value, lang)


def test_a_fraction_within_the_scale_words_still_spells():
    assert numtag.spell("3/4", "en")[0].text == "three quarters"


def test_the_spelling_reasons_are_the_ones_that_a_lexicon_uses():
    assert [reason.value for reason in numtag.SpellingReason] == [
        "standard", "no_conjunction", "variant_spelling", "strong"]


def test_a_form_that_the_writer_lacks_raises_unsupported_form_error():
    with pytest.raises(numtag.UnsupportedFormError, match="^an: no ordinal form$"):
        numtag.spell("3", "an", form=numtag.SpokenForm.ORDINAL)


def test_a_fraction_in_a_language_with_no_ordinal_raises_unsupported_form_error():
    with pytest.raises(numtag.UnsupportedFormError, match="^an: no fraction form$"):
        numtag.spell("3/4", "an")


def test_a_language_with_no_fraction_words_raises_unsupported_form_error():
    with pytest.raises(numtag.UnsupportedFormError, match="^eo: no fraction form$"):
        numtag.spell("3/4", "eo")


def test_an_ordinal_past_the_maximum_of_the_form_raises_out_of_range_error():
    """Ferreira, "Ls numarales" (2008), II.1: past ten the cardinal stands in place of the ordinal."""
    with pytest.raises(numtag.OutOfRangeError, match="^mwl: the lexicon writes no number above 10$"):
        numtag.spell("11", "mwl", form=numtag.SpokenForm.ORDINAL)


def test_a_language_with_no_scientific_reading_raises_unsupported_form_error():
    with pytest.raises(numtag.UnsupportedFormError, match="^zh: no scientific form$"):
        numtag.spell("1500", "zh", scientific=True)


def test_an_unsupported_form_error_is_an_unsupported_language_error_and_no_writer_error_is_not_one():
    assert issubclass(numtag.UnsupportedFormError, UnsupportedLanguageError)
    assert not issubclass(numtag.UnsupportedFormError, numtag.NoWriterError)
    assert "UnsupportedFormError" in numtag.__all__


def test_a_problem_of_the_value_is_no_unsupported_language_error():
    for call in (lambda: numtag.spell("1/0", "en"), lambda: numtag.spell("3", "en", gender="f"),
                 lambda: numtag.spell("1" + "0" * 40, "en")):
        with pytest.raises(ValueError) as raised:
            call()
        assert not isinstance(raised.value, UnsupportedLanguageError)


def test_a_zero_denominator_comes_before_the_missing_ordinal():
    with pytest.raises(ValueError, match="^denominator is zero: 1/0$") as raised:
        numtag.spell("1/0", "an")
    assert not isinstance(raised.value, UnsupportedLanguageError)


def test_decimals_as_a_fraction_in_a_language_without_the_reading_raises_unsupported_form_error():
    with pytest.raises(numtag.UnsupportedFormError, match="^en: no fraction reading of decimals$"):
        numtag.spell("2.5", "en", decimals="fraction")


def test_decimals_as_a_fraction_in_a_language_with_the_reading_spells():
    assert numtag.spell("0.5", "gl", decimals="fraction")[0].text


@pytest.mark.parametrize("number, case, message", [
    ("1000000", "inessive", "^eu: the lexicon writes no number above 999999$"),
    ("1000000", "genitive-plural", "^eu: the lexicon writes no number above 999999$"),
    ("0", "inessive-plural", "^eu: case 'inessive-plural' has no form for 0$"),
    ("-3", "absolutive", "^eu: case 'absolutive' has no form for -3$"),
])
def test_a_case_form_outside_its_range_names_the_language_and_no_rule_set(number, case, message):
    with pytest.raises(ValueError, match=message):
        numtag.spell(number, "eu", case=case)


SPELL_ERRORS = [numtag.InvalidNumberError, numtag.UnsupportedFormError, numtag.OutOfRangeError, numtag.NoWriterError]


@pytest.mark.parametrize("error", SPELL_ERRORS)
def test_each_error_of_spell_is_a_value_error_and_is_exported(error):
    assert issubclass(error, ValueError)
    assert error.__name__ in numtag.__all__


@pytest.mark.parametrize("value, message", [
    ("+5", r"^'\+5' is not a digit string$"),
    (".5", r"^'\.5' is not a digit string$"),
    ("abc", r"^'abc' is not a digit string$"),
    ("", r"^'' is not a digit string$"),
    ("1 1/2", r"^'1 1/2' is not a fraction of two whole numbers$"),
    ("1/0", r"^denominator is zero: 1/0$"),
])
def test_a_value_that_is_no_number_raises_invalid_number_error(value, message):
    with pytest.raises(numtag.InvalidNumberError, match=message):
        numtag.spell(value, "en")


@pytest.mark.parametrize("value, lang, kwargs, missing, message", [
    ("3", "an", {"form": "ordinal"}, "form", r"^an: no ordinal form$"),
    ("3/4", "an", {}, "form", r"^an: no fraction form$"),
    ("3", "ru", {"case": "genitive"}, "gender", r"^ru: case 'genitive' needs a gender of "),
    ("3", "en", {"case": "dative"}, "case", r"^en: no case 'dative'; it has \[\]$"),
    ("0", "eu", {"case": "inessive-plural"}, "case", r"^eu: case 'inessive-plural' has no form for 0$"),
    ("-1", "kab", {}, "sign", r"^rule set 'cardinal' has no rule for negative numbers$"),
    ("-3", "eu", {"case": "absolutive"}, "sign", r"^eu: case 'absolutive' has no form for -3$"),
    ("-3", "ar", {"form": "ordinal"}, "sign", r"^ordinals must be whole numbers from 1$"),
    ("2.5", "ar", {"form": "ordinal"}, "decimal", r"^ordinals must be whole numbers from 1$"),
    ("0.5", "kk", {}, "decimal", r"^kk: no decimal word; a number with decimals has no reading$"),
    ("2.5", "en", {"decimals": "fraction"}, "decimal", r"^en: no fraction reading of decimals$"),
    ("1500", "zh", {"scientific": True}, "scientific", r"^zh: no scientific form$"),
])
def test_a_reading_that_the_language_lacks_raises_unsupported_form_error(value, lang, kwargs, missing, message):
    with pytest.raises(numtag.UnsupportedFormError, match=message) as raised:
        numtag.spell(value, lang, **kwargs)
    assert raised.value.missing == missing


@pytest.mark.parametrize("value, lang, kwargs, maximum", [
    ("1" + "0" * 33, "en", {}, "9" * 33),
    ("1" + "0" * 45, "da", {"form": "ordinal"}, "9" * 24),
    ("1/1" + "0" * 45, "en", {}, "9" * 33),
    ("1000000", "eu", {"case": "inessive"}, "999999"),
])
def test_a_value_above_the_maximum_raises_out_of_range_error(value, lang, kwargs, maximum):
    with pytest.raises(numtag.OutOfRangeError, match=f"^{lang}: the lexicon writes no number above {maximum}$") as raised:
        numtag.spell(value, lang, **kwargs)
    assert raised.value.maximum == maximum


@pytest.mark.parametrize("call, message", [
    (lambda: numtag.spell("3", "en", gender="femenine"), r"^en: no gender 'femenine'; use "),
    (lambda: numtag.spell("3", "ru", case="dativ"), r"^ru: no case 'dativ'; it has "),
])
def test_a_name_that_no_language_has_is_a_plain_value_error(call, message):
    with pytest.raises(ValueError, match=message) as raised:
        call()
    assert type(raised.value) is ValueError


# he writes no masculine ordinal 2 (#782); tests/test_capabilities.py holds the strict xfail
REFUSED_CELLS = {("he", "ordinal", None), ("he", "ordinal", "masculine")}


@pytest.mark.parametrize("lang", numtag.writer_languages())
def test_capabilities_says_what_spell_writes(lang):
    table = numtag.capabilities(lang)
    for form, spec in table["forms"].items():
        if (lang, form, None) not in REFUSED_CELLS:
            assert numtag.spell("2", lang, form=form)
        for gender in spec["genders"]:
            if (lang, form, gender) not in REFUSED_CELLS:
                assert numtag.spell("2", lang, form=form, gender=gender)
        for case, genders in spec["cases"].items():
            for gender in genders:
                assert numtag.spell("2", lang, form=form, case=case, gender=gender)
        with pytest.raises(numtag.OutOfRangeError):
            numtag.spell(writer.digits.add(spec["maximum"], "1"), lang, form=form)
    if table["negative"]:
        assert numtag.spell("-2", lang)
    else:
        with pytest.raises(numtag.UnsupportedFormError) as raised:
            numtag.spell("-2", lang)
        assert raised.value.missing == "sign"
    if table["decimals"]:
        assert numtag.spell("0.5", lang)
    else:
        with pytest.raises(numtag.UnsupportedFormError) as raised:
            numtag.spell("0.5", lang)
        assert raised.value.missing == "decimal"


DUMP_VALUES = ["0", "7", "21", "300", "1" + "0" * 24, "1" + "0" * 60, "-1", "-2", "-0.5", "0.5", "3.14", "1/2", "5/21",
               "-1/2", "+5", ".5", "007", "1 1/2", "1/0", "abc", ""]


@pytest.mark.parametrize("lang", numtag.writer_languages())
def test_every_error_of_spell_has_a_public_class(lang):
    public = {name for name in numtag.__all__ if name.endswith("Error")}
    table = numtag.capabilities(lang)
    calls = [{"form": form} for form in numtag.SpokenForm]
    calls += [{"gender": "femenine"}, {"case": "dative"}, {"case": "dativ"}, {"scientific": True}]
    for spec in table["forms"].values():
        calls += [{"case": case} for case in spec["cases"]]
    for kwargs in calls:
        for value in DUMP_VALUES:
            try:
                numtag.spell(value, lang, **kwargs)
            except ValueError as error:
                assert type(error) is ValueError or (type(error).__module__.startswith("numtag")
                                                     and type(error).__name__ in public), (value, kwargs, error)
