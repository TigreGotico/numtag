"""The options of the Arabic writer: the decimal word, two variant names together, and the numbers from 10^18.

Each expected string is typed by hand. The decimal word «فاصلة» and the accusative decimals come from en.wiktionary
«فاصلة», revision 92636743: «مِحْرَارٌ يُظْهِرُ مِئَتَيْنِ وَاثْنَتَيْنِ وَثَلَاثِينَ، فَاصِلَةً، ثَمَانِيًا وَسَبْعِينَ دَرَجَةً مِئَوِيَّةً» (232.78). The count of
«تريليون» from 10^18 comes from ar.wikipedia «كوينتليون», revision 73540045: «كوينتليون هو عدد يساوي مليون تريليون». The
construct of a dual before it is that of "مائتا ألف", Wright, vol. 1, §326 p. 259. The joined hundreds and the
spelling «تريليون» are those of the rule sets of ar."""
import pytest

from numtag import OutOfRangeError, UnsupportedFormError, spell, tag_numbers

LECTS = ("acw", "aeb", "afb", "apc", "arq", "ars", "ary", "arz")
GROUP = "تسع مئة وتسعة وتسعون"  # 999
BELOW_TRILLION = f"{GROUP} مليار و{GROUP} مليون و{GROUP} ألف و{GROUP}"  # 10^12 - 1


def text(value, lang="ar", **options):
    return spell(value, lang, first=True, **options)[0].text


@pytest.mark.parametrize(("value", "lang", "options", "words"), [
    ("2.5", "ar", {}, "اثنان فاصلة خمسة"),
    ("2.5", "ar", {"case": "genitive"}, "اثنين فاصلة خمسة"),
    ("2.25", "ar", {"decimals": "number"}, "اثنان فاصلة خمسة وعشرون"),
    ("-0.5", "ar", {}, "ناقص صفر فاصلة خمسة"),
    ("2.5", "acw", {"case": "genitive"}, "اثنين فاصلة خمسة"),
    ("2.5", "apc", {}, "تنين فاصلة خمسة"),
    # the example of the source, with 70 for its 78: the whole part and the decimals are oblique
    ("232.70", "ar", {"case": "accusative", "gender": "feminine", "decimals": "number"}, "مئتين واثنتين وثلاثين فاصلة سبعين"),
])
def test_the_decimal_word_of_the_call_stands_between_the_parts(value, lang, options, words):
    assert text(value, lang, decimal_word="فاصلة", **options) == words


def test_the_second_decimal_word_of_ar_comes_after_the_first():
    assert [(s.text, s.reason.value) for s in spell("2.5", "ar")] == [
        ("اثنان فاصل خمسة", "standard"), ("اثنان فاصلة خمسة", "variant_spelling")]
    assert text("2.5", "ar", decimal_word="فاصل") == "اثنان فاصل خمسة"
    assert [s.text for s in spell("5", "ar", decimal_word="فاصلة")] == [s.text for s in spell("5", "ar")]


@pytest.mark.parametrize("lang", LECTS)
@pytest.mark.parametrize("case", [None, "nominative", "genitive", "accusative"])
@pytest.mark.parametrize("decimals", [None, "digits", "number"])
def test_each_lect_and_case_takes_the_decimal_word(lang, case, decimals):
    words = text("7.25", lang, case=case, decimals=decimals, decimal_word="فاصلة").split()
    assert words.count("فاصلة") == 1 and "فاصل" not in words


@pytest.mark.parametrize(("lang", "word", "allowed"), [
    ("ar", "نقطة", "['فاصل', 'فاصلة']"), ("acw", "نقطة", "['فاصل', 'فاصلة']"), ("apc", "فاصل", "['فاصلة']"),
    ("en", "comma", "['point']"),
])
def test_a_decimal_word_that_the_lexicon_lacks_is_refused_with_the_words_it_has(lang, word, allowed):
    for value in ("2.5", "2"):
        with pytest.raises(UnsupportedFormError) as caught:
            spell(value, lang, decimal_word=word)
        assert caught.value.missing == "decimal" and repr(word) in str(caught.value) and allowed in str(caught.value)


def test_the_one_decimal_word_of_a_lexicon_is_accepted():
    assert text("2.5", "en", decimal_word="point") == "two point five"
    assert spell("2.5", "en", decimal_word="point") == spell("2.5", "en")


@pytest.mark.parametrize(("value", "names", "words"), [
    ("2000000000300", ("joined", "yaa"), "تريليونان وثلاثمئة"),
    ("2000000000300", ("yaa", "joined"), "تريليونان وثلاثمئة"),
    ("2000000000300", ("alif", "joined", "yaa"), "تريليونان وثلاثمائة"),
    ("2000000000300", ("alif", "yaa"), "تريليونان وثلاث مائة"),
    ("3000000000900", ("joined", "yaa"), "ثلاثة تريليونات وتسعمئة"),
    ("2300", ("joined", "yaa"), "ألفان وثلاثمئة"),  # 2300 has no trillion: the name yaa is skipped
    ("45", ("joined", "yaa"), "خمسة وأربعون"),      # 45 has no spelling of either name
])
def test_a_tuple_of_variant_names_gives_the_spelling_that_holds_each_name(value, names, words):
    assert text(value, variant=names) == words
    assert [s.text for s in spell(value, "ar", variant=names)][0] == words


def test_each_spelling_of_a_tuple_holds_every_name_that_the_number_has():
    spellings = spell("2000000000300", "ar", variant=("joined", "yaa"))
    assert [(s.text, sorted(s.names)) for s in spellings] == [
        ("تريليونان وثلاثمئة", ["joined", "yaa"]), ("تريليونان وثلاثمائة", ["alif", "joined", "yaa"])]
    assert [(s.text, sorted(s.names)) for s in spell("2000000000300", "ar", case="genitive", variant=("joined", "yaa"))][0] == (
        "تريليونين وثلاثمئة", ["joined", "yaa"])


@pytest.mark.parametrize("value", ["45", "500", "2300", "2000000000300", "2.5", "-17", "3/4"])
@pytest.mark.parametrize("name", ["joined", "alif", "yaa", "fuel", "phrase"])
def test_a_tuple_of_one_name_is_the_name(value, name):
    assert spell(value, "ar", variant=(name,)) == spell(value, "ar", variant=name)
    assert spell(value, "ar", variant=(name,), first=True) == spell(value, "ar", variant=name, first=True)
    assert spell(value, "ar", variant=()) == spell(value, "ar")


def test_a_variant_name_that_the_form_lacks_is_refused_in_a_tuple():
    with pytest.raises(UnsupportedFormError) as caught:
        spell("500", "ar", variant=("joined", "emphatic"))
    assert caught.value.missing == "form" and "'emphatic'" in str(caught.value) and "'joined'" in str(caught.value)


def test_the_emphatic_hijazi_teen_goes_with_a_second_name():
    # acw has no joined spelling of 15, so the name is skipped
    assert text("15", "acw", variant=("joined", "emphatic")) == "خمسطعش"
    # no acw spelling holds both names: the first name of the tuple decides
    assert all("emphatic" in s.names for s in spell("2000000000015", "acw", variant=("emphatic", "yaa")))
    assert all("yaa" in s.names for s in spell("2000000000015", "acw", variant=("yaa", "emphatic")))


ABOVE = [
    ("1000000000000000000", "مليون تريليون"),
    ("1000000000000000005", "مليون تريليون وخمسة"),
    ("1001000000000000000", "مليون وألف تريليون"),
    ("1500000000000000000", "مليون وخمس مئة ألف تريليون"),
    ("1000000000000000000000", "مليار تريليون"),
    ("1000200000000000000", "مليون ومئتا تريليون"),
    ("1002000000000000000", "مليون وألفا تريليون"),
    ("2000000000000000000", "مليونا تريليون"),
    ("2000005000000000000", "مليونان وخمسة تريليون"),
    ("2000000000000000000000", "مليارا تريليون"),
    ("999999999999999999999999", f"{BELOW_TRILLION} تريليون و{BELOW_TRILLION}"),
]
BELOW = [
    ("999000000000000000", f"{GROUP} كوادرليون"),
    ("999999999999999999", f"{GROUP} كوادرليون و{GROUP} ترليون و{BELOW_TRILLION}"),
]


@pytest.mark.parametrize(("value", "words"), ABOVE + BELOW)
def test_ar_counts_the_trillions_from_the_quintillion(value, words):
    assert text(value) == words


@pytest.mark.parametrize(("value", "words"), BELOW + [
    pytest.param(*row, marks=pytest.mark.xfail(strict=True, raises=AssertionError,
                                               reason="https://github.com/TigreGotico/numtag/issues/161")) for row in ABOVE])
def test_the_reader_reads_the_number_back(value, words):
    # The reader takes no scale word as the count of a larger one: «مليون تريليون» is 1000000 and 1000000000000.
    assert [(m.text, m.value) for m in tag_numbers(words, "ar")] == [(words, value)]


@pytest.mark.parametrize(("value", "options", "words"), [
    ("1000000000000000000", {"case": "genitive"}, "مليون تريليون"),
    ("2000000000000000000", {"case": "accusative"}, "مليوني تريليون"),
    ("2000000000000000002", {"case": "genitive"}, "مليوني تريليون واثنين"),
    ("1000000000000000002", {"gender": "feminine"}, "مليون تريليون واثنتان"),
    ("1000000000000000000", {"variant": "yaa"}, "مليون تريليون"),
    ("1000000000000000300", {"variant": "joined"}, "مليون تريليون وثلاثمئة"),
    ("-1000000000000000000", {}, "ناقص مليون تريليون"),
    ("1000000000000000000.5", {}, "مليون تريليون فاصل خمسة"),
])
def test_the_count_of_trillions_takes_the_options_of_the_call(value, options, words):
    assert text(value, **options) == words


@pytest.mark.parametrize("lang", ("ar",) + LECTS)
def test_no_number_holds_the_quadrillion_and_the_trillion_of_the_count(lang):
    for value in ("1000000000000000000", "1001000000000000000", "999999999999999999999999"):
        words = text(value, lang)
        assert "كوادرليون" not in words and "ترليون" not in words.replace("تريليون", "")
    assert "كوادرليون" in text("999999999999999999", lang)


@pytest.mark.parametrize("lang", ("ar",) + LECTS)
def test_the_words_stop_below_ten_to_the_24(lang):
    with pytest.raises(OutOfRangeError) as caught:
        spell("1000000000000000000000000", lang)
    assert caught.value.maximum == "9" * 24


def test_a_list_of_variant_names_is_an_error():
    with pytest.raises(ValueError, match=r"^variant is a name or a tuple of names, not \['joined'\]$"):
        spell("500", "ar", variant=["joined"])


@pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/994")
@pytest.mark.parametrize(("value", "words"), [("103000", "مئة وثلاثة آلاف"), ("110000", "مئة وعشرة آلاف")])
def test_the_last_numeral_of_a_count_governs_the_scale_noun(value, words):
    # Wright, vol. 2, §104 p. 239: "the noun denoting the things numbered falls under the government of the last numeral"
    assert text(value) == words
