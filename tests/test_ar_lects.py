"""The Arabic lects that extend ar. Each word is typed by hand from the table of ovos-number-parser AR_LECT_FORMS
(origin/dev f3f56a0), which cites the grammar of each lect: arz Dirr 1904, acw Omar 1975, afb Qafisheh 1970, ars
Ingham 1994 and Van Wagoner 1977, ary Wiktionary, aeb Wikipedia, arq Ben Sedira 1882, apc English Wikipedia
"Levantine Arabic grammar" and Wikibooks "Levantine Arabic/Numbers". The acw words are typed from the Arabic column
of Omar 1975, printed pp. 59, 68 and 69 (PDF pp. 76, 85, 86), and the emphatic acw teens from the transliteration
of p. 68. The apc count before a million is not in that table: it is typed from Haddad & Albright 1927."""
import pytest

from numtag import capabilities, spell, tag_numbers
from numtag.tagger import lexicon_name

TABLES = {
    "arz": {2: "اتنين", 3: "تلاتة", 8: "تمانية", 11: "حداشر", 12: "اتناشر", 13: "تلتاشر", 14: "اربعتاشر",
            15: "خمستاشر", 16: "ستاشر", 17: "سبعتاشر", 18: "تمنتاشر", 19: "تسعتاشر", 30: "تلاتين", 80: "تمانين",
            100: "مية", 200: "ميتين", 300: "تلتمية", 400: "ربعمية", 500: "خمسمية", 600: "ستمية", 700: "سبعمية",
            800: "تمنمية", 900: "تسعمية"},
    "acw": {2: "اثنين", 3: "ثلاثة", 8: "ثمانية", 11: "إحدعش", 12: "إثنعش", 13: "ثلثعش", 14: "اربعتعش",
            15: "خمستعش", 16: "ستّعش", 17: "سبعتعش", 18: "ثمنتعش", 19: "تسعتعش", 30: "ثلاثين", 80: "ثمانين",
            100: "مية", 200: "ميتين", 300: "ثلثمية", 400: "اربعمية", 500: "خمسمية", 600: "ستمية", 700: "سبعمية",
            800: "ثمنمية", 900: "تسعمية"},
    "afb": {11: "حدعش", 12: "ثنعش", 13: "ثلاطعش", 14: "اربعطعش", 15: "خمسطعش", 16: "سطعش", 17: "سبعطعش",
            18: "ثمنطعش", 19: "تسعطعش", 100: "مية", 200: "ميتين", 300: "ثلاثمية", 400: "اربعمية", 500: "خمسمية",
            600: "ستمية", 700: "سبعمية", 800: "ثمنمية", 900: "تسعمية"},
    "ars": {11: "احدعش", 12: "ثنعش", 13: "ثلاثطعش", 14: "اربعطعش", 15: "خمسطعش", 16: "ستطعش", 17: "سبعطعش",
            18: "ثمانطعش", 19: "تسعطعش", 100: "مية", 200: "ميتين", 300: "ثلاث مية", 400: "اربع مية",
            500: "خمس مية", 600: "ست مية", 700: "سبع مية", 800: "ثمان مية", 900: "تسع مية"},
    "ary": {2: "تنين", 3: "تلاتة", 4: "ربعة", 8: "تمنية", 11: "حداش", 12: "تناش", 13: "تلتاش", 14: "ربعتاش",
            15: "خمستاش", 16: "ستاش", 17: "سبعتاش", 18: "تمنتاش", 19: "تسعتاش", 30: "تلاتين", 40: "ربعين",
            80: "تمانين", 100: "مية", 200: "ميتين", 300: "تلتمية", 400: "ربعمية", 500: "خمسمية", 600: "ستمية",
            700: "سبعمية", 800: "تمنمية", 900: "تسعمية", 10000: "عشر آلاف", 100000: "مية ألف"},
    "aeb": {11: "احداش", 12: "اثناش", 13: "ثلطاش", 14: "أربعطاش", 15: "خمسطاش", 16: "سطاش", 17: "سبعطاش",
            18: "ثمنطاش", 19: "تسعطاش", 100: "مية", 200: "ميتين", 300: "ثلاثة مية", 400: "أربعة مية",
            700: "سبعة مية", 900: "تسعة مية"},
    "arq": {11: "احداش", 12: "اثناش", 13: "ثلثاش", 14: "اربعتاش", 15: "خمستاش", 16: "ستاش", 17: "سبعتاش",
            18: "ثمنتاش", 19: "تسعتاش", 100: "مية", 200: "ميتين", 300: "ثلثمية", 400: "اربعمية"},
    "apc": {2: "تنين", 3: "تلاتة", 8: "تمانية", 11: "حدعش", 12: "تنعش", 13: "تلتعش", 14: "أربعتعش", 15: "خمستعش",
            16: "ستعش", 17: "سبعتعش", 18: "تمنتعش", 19: "تسعتعش", 30: "تلاتين", 80: "تمانين", 100: "مية",
            200: "ميتين", 300: "تلتمية", 400: "أربعمية", 500: "خمسمية", 600: "ستمية", 700: "سبعمية", 800: "تمنمية",
            900: "تسعمية", 3000: "تلتة آلاف", 11000: "حدعشر ألف", 12000: "تنعشر ألف", 13000: "تلتعشر ألف",
            14000: "أربعتعشر ألف", 15000: "خمستعشر ألف", 16000: "ستعشر ألف", 17000: "سبعتعشر ألف",
            18000: "تمنتعشر ألف", 19000: "تسعتعشر ألف"},
}
ROWS = [(lect, value, word) for lect, table in TABLES.items() for value, word in table.items()]


@pytest.mark.parametrize(("lect", "value", "word"), ROWS)
def test_a_lect_writes_the_word_of_its_table(lect, value, word):
    assert spell(str(value), lect)[0].text == word


@pytest.mark.parametrize(("lect", "value", "word"), ROWS)
def test_a_lect_reads_the_word_of_its_table(lect, value, word):
    assert [(m.text, m.value) for m in tag_numbers(f"عندي {word} كتب", lect)] == [(word, str(value))]


@pytest.mark.parametrize(("word", "value"), [
    ("اتنين", "2"), ("تلاتة", "3"), ("تمنية", "8"), ("اتنعش", "12"), ("تلاطعش", "13"), ("اربعطعش", "14"),
    ("خمسطعش", "15"), ("سطعش", "16"), ("سبعطعش", "17"), ("تمنطعش", "18"), ("تسعطعش", "19"), ("تلاتين", "30"),
    ("تمانين", "80"), ("تلتمية", "300"), ("تمنمية", "800"),
])
def test_hijazi_reads_the_spellings_of_the_transliteration(word, value):
    # Omar 1975 transliterates itneen, talaata, tamanya, itna9š, talaṭa9š ... tamanmiyya; ovos-number-parser spells
    # these with the letters of the transliteration.
    assert [(m.text, m.value) for m in tag_numbers(f"عندي {word} كتب", "acw")] == [(word, value)]


@pytest.mark.parametrize(("value", "word"), [
    (13, "تلطعش"), (14, "اربعطعش"), (15, "خمسطعش"), (16, "سطعش"), (17, "سبعطعش"), (18, "تمنطعش"), (19, "تسعطعش"),
])
def test_hijazi_names_the_teens_of_the_transliteration_emphatic(value, word):
    # Omar 1975, p. 68: talaṭa9š, arba9ṭa9š, xamasṭa9š, siṭṭa9š, saba9ṭa9š, tamanṭa9š, tisa9ṭa9š, beside an Arabic
    # column with «ت». P. xiv writes ṭ as «ط» (ṭiin «طين»). Each word is the consonants of the transliteration.
    column = TABLES["acw"][value]
    assert [(s.text, sorted(s.names)) for s in spell(str(value), "acw")] == [(column, []), (word, ["colloquial", "emphatic"])]
    assert [s.text for s in spell(str(value), "acw", variant="emphatic")] == [word]
    assert [(m.text, m.value) for m in tag_numbers(f"عندي {word} كتب", "acw")] == [(word, str(value))]


@pytest.mark.parametrize(("value", "options", "words"), [
    ("115", {}, "مية وخمسطعش"),
    ("2015", {}, "ألفين وخمسطعش"),
    ("2015", {"case": "nominative"}, "ألفان وخمسطعش"),
    ("15000", {}, "خمسطعش ألف"),
    ("13013", {}, "تلطعش ألف وتلطعش"),
    ("15000", {"gender": "feminine"}, "خمسطعش ألف"),
    ("-17", {}, "ناقص سبعطعش"),
    ("19.5", {}, "تسعطعش فاصل خمسة"),
])
def test_the_emphatic_teen_stands_in_a_longer_hijazi_number(value, options, words):
    assert spell(value, "acw", variant="emphatic", first=True, **options)[0].text == words


COLLOQUIAL = {2: "اتنين", 3: "تلاتة", 8: "تمانية", 12: "إتنعش", 13: "تلطعش", 14: "اربعطعش", 15: "خمسطعش", 16: "سطعش", 17: "سبعطعش",
              18: "تمنطعش", 19: "تسعطعش", 30: "تلاتين", 80: "تمانين", 300: "تلتمية", 800: "تمنمية"}


@pytest.mark.parametrize(("value", "word"), COLLOQUIAL.items())
def test_hijazi_writes_the_consonants_of_the_transliteration_colloquial(value, word):
    # Omar 1975, pp. 59, 68 and 69: itneen, talaata, tamanya, itna9š, talaṭa9š ..., talaatiin, tamaniin, talatmiyya and
    # tamanmiyya. The letter table of pp. x-xi gives «ت» for t and «ط» for ṭ. The other letters are those of the column.
    column = TABLES["acw"][value]
    assert spell(str(value), "acw")[0].text == column
    assert [s.text for s in spell(str(value), "acw", variant="colloquial")] == [word]
    assert spell(str(value), "acw", variant="colloquial", first=True)[0].text == word
    assert [(m.text, m.value) for m in tag_numbers(f"عندي {word} كتب", "acw")] == [(word, str(value))]


@pytest.mark.parametrize(("value", "options", "words"), [
    ("23", {}, "تلاتة وعشرين"),
    ("38", {}, "تمانية وتلاتين"),
    ("313", {}, "تلتمية وتلطعش"),
    ("1832", {}, "ألف وتمنمية واتنين وتلاتين"),
    ("3000", {}, "تلاتة آلاف"),
    ("12000", {}, "إتنعش ألف"),
    ("30000", {}, "تلاتين ألف"),
    ("8000000", {}, "تمانية ملايين"),
    ("-3", {}, "ناقص تلاتة"),
    ("2.3", {}, "اتنين فاصل تلاتة"),
    ("38", {"case": "nominative"}, "تمانية وتلاتين"),
])
def test_the_colloquial_word_stands_in_a_longer_hijazi_number(value, options, words):
    assert spell(value, "acw", variant="colloquial", first=True, **options)[0].text == words
    assert [(m.text, m.value) for m in tag_numbers(words, "acw")] == [(words, value)]


@pytest.mark.parametrize(("value", "words"), [
    ("3", "ثلاث"), ("33", "ثلاث وثلاثين"), ("38", "ثمان وثلاثين"), ("83", "ثلاث وثمانين"), ("313", "ثلثمية وثلاث عشرة"),
])
def test_a_feminine_hijazi_number_has_no_colloquial_spelling(value, words):
    # Omar 1975 gives one count for both genders, and the feminine words of the lexicon are those of Standard Arabic.
    assert spell(value, "acw", gender="feminine", variant="colloquial") == spell(value, "acw", gender="feminine")
    assert spell(value, "acw", gender="feminine", variant="colloquial", first=True)[0].text == words
    assert spell(value, "acw", gender="feminine", variant=("colloquial", "joined"), first=True)[0].text == words
    assert not any("colloquial" in s.names for s in spell(value, "acw", form="ordinal"))


def test_a_hijazi_ordinal_has_the_standard_spellings_only():
    for value in ("3", "13", "11000", "2300000"):
        assert not any(s.names for s in spell(value, "acw", form="ordinal"))
        assert spell(value, "acw", form="ordinal")[0].text == spell(value, "ar", form="ordinal")[0].text


def test_only_the_count_of_a_hijazi_fraction_is_colloquial():
    assert spell("3/8", "acw", variant="colloquial")[0].text == "تلاتة أثمان"


def test_a_hijazi_number_that_the_two_columns_write_alike_has_no_colloquial_spelling():
    # Omar 1975: arba9a «اربعة», xamsa «خمسة», 9išriin «عشرين», miyya «مية»
    for value in ("4", "5", "20", "100", "425"):
        assert spell(value, "acw", variant="colloquial") == spell(value, "acw")
    names = {lect: capabilities(lect)["forms"]["cardinal"]["names"] for lect in ("ar", *TABLES)}
    assert [lect for lect in names if "colloquial" in names[lect]] == ["acw"]


@pytest.mark.parametrize("lect", TABLES)
def test_the_one_word_part_of_a_lect_is_the_spelling_named_fuel(lect):
    # Haddad & Albright 1927, pp. 22-23: «خُمس», «سُبع», «ثُمن», «تُسع», «عُشر»; Ben Sedira 1882, pp. 156 and 289: «عُشُر», «ثُمُن»;
    # Feghali 2008, p. 58: xums, subʕ, θumn, tusʕ, ʕuʃur
    parts = {n: spell(f"1/{n}", lect, variant="fuel") for n in (5, 7, 8, 9, 10)}
    assert [[s.text for s in found] for found in parts.values()] == [["خمس"], ["سبع"], ["ثمن"], ["تسع"], ["عشر"]]
    assert spell("1/5", lect)[0].text == "جزء من خمسة"


def test_only_a_hijazi_number_with_a_teen_has_an_emphatic_spelling():
    assert [(s.text, sorted(s.names)) for s in spell("20", "acw", variant="emphatic")] == [("عشرين", [])]
    assert [(s.text, sorted(s.names)) for s in spell("15", "acw", gender="feminine")] == [("خمس عشرة", [])]
    names = {lect: capabilities(lect)["forms"]["cardinal"]["names"] for lect in ("ar", *TABLES)}
    assert [lect for lect in names if "emphatic" in names[lect]] == ["acw"]


@pytest.mark.parametrize(("word", "value"), [("تنين", "2"), ("ربعة", "4")])
def test_a_moroccan_word_that_is_also_a_noun_is_weak_alone(word, value):
    # تنين is also "dragon" (English Wiktionary «تنين», revision 92916615); ربعة is also "of medium build"
    # (Ibn Sīda, al-Mukhaṣṣaṣ, vol. 1 p. 184).
    assert [(m.text, m.value, m.confidence) for m in tag_numbers(word, "ary")] == [(word, value, 0.4)]
    assert [(m.value, m.confidence) for m in tag_numbers(f"{word} وعشرين", "ary")] == [(str(20 + int(value)), 1.0)]


def test_egyptian_writes_the_row_of_text2spoken_ar_014():
    # Dirr 1904, pp. 24 and 26: etnén, mítén, telátín.
    assert [spell(value, "arz-EG")[0].text for value in ("7", "42", "1234")] == [
        "سبعة", "اتنين وأربعين", "ألف وميتين وأربعة وتلاتين"]


@pytest.mark.parametrize(("lect", "value", "oblique", "nominative"), [
    ("afb", "2", "اثنين", "اثنان"),
    ("afb", "20", "عشرين", "عشرون"),
    ("ars", "2002", "ألفين واثنين", "ألفان واثنان"),
    ("aeb", "90", "تسعين", "تسعون"),
    ("arq", "40", "أربعين", "أربعون"),
    ("arz", "42", "اتنين وأربعين", "اتنين وأربعون"),
])
def test_a_lect_writes_the_oblique_case_unless_the_call_names_a_case(lect, value, oblique, nominative):
    assert spell(value, lect)[0].text == oblique
    assert spell(value, lect, case="genitive")[0].text == oblique
    assert spell(value, lect, case="nominative")[0].text == nominative


def test_literary_arabic_keeps_the_nominative():
    assert spell("20", "ar")[0].text == "عشرون"
    assert capabilities("ar")["forms"]["cardinal"]["default_case"] is None
    assert capabilities("arz")["forms"]["cardinal"]["default_case"] == "genitive"


@pytest.mark.parametrize(("lect", "text", "value"), [
    ("arz", "خمسة وعشرون", "25"), ("ary", "ثلاثمائة", "300"), ("afb", "اثنان", "2"), ("aeb", "ألفين", "2000"),
    ("arq", "ثلاثة عشر", "13"), ("acw", "مليونان", "2000000"), ("ars", "تسعمائة", "900"), ("apc", "عشرون", "20"),
])
def test_a_lect_reads_the_literary_words_of_ar(lect, text, value):
    assert [m.value for m in tag_numbers(text, lect)] == [value]


def test_moroccan_reads_its_forty_and_literary_arabic_its_two_quarters():
    assert [m.value for m in tag_numbers("ربعين", "ary")] == ["40"]
    assert [m.value for m in tag_numbers("ربعين", "ar")] == ["0.5"]


def test_a_lect_writes_the_literary_ordinal():
    for lect in TABLES:
        assert spell("3", lect, form="ordinal")[0].text == spell("3", "ar", form="ordinal")[0].text, lect


def test_levantine_two_has_a_feminine_and_the_numbers_above_two_have_none():
    # English Wikipedia, Levantine Arabic grammar: 2 m تنين, f تنتين; "Numbers larger than 3 do not have gender".
    assert [spell(value, "apc", gender="feminine")[0].text for value in ("2", "3", "5", "12", "13", "102")] == [
        "تنتين", "تلاتة", "خمسة", "تنعش", "تلتعش", "مية وتنتين"]
    assert [m.value for m in tag_numbers("تنتين", "apc")] == ["2"]


@pytest.mark.parametrize(("value", "words"), [
    ("3000000", "تلت ملايين"), ("4000000", "أربع ملايين"), ("8000000", "تمن ملايين"), ("10000000", "عشر ملايين"),
    ("13000000", "تلتعشر مليون"), ("113000000", "مية وتلتعشر مليون"), ("3000000000", "تلت مليارات"),
    ("12000000000", "تنعشر مليار"), ("4000", "أربعة آلاف"), ("8000", "تمانية آلاف"),
])
def test_a_levantine_count_takes_the_form_before_a_noun_but_for_the_thousands(value, words):
    # Haddad & Albright 1927, p. 20 §6: from three to ten "the ة at the end of the number is dropped" before a noun;
    # pp. 20-21 §7: 11 to 19 "take the ending ـَر". The spellings تلت and تمن are those of the column "Followed by
    # noun" of English Wikipedia, Levantine Arabic grammar, which excepts ألف.
    assert spell(value, "apc")[0].text == words
    assert spell(value, "apc", gender="feminine")[0].text == words
    assert [(m.text, m.value) for m in tag_numbers(words, "apc")] == [(words, value)]


def test_levantine_writes_the_cells_of_its_table():
    # English Wikipedia, Levantine Arabic grammar, the numerals table.
    assert [spell(value, "apc")[0].text for value in ("102", "200", "300", "3000", "10000", "11000", "100000")] == [
        "مية وتنين", "ميتين", "تلتمية", "تلتة آلاف", "عشرة آلاف", "حدعشر ألف", "مية ألف"]


# Cowell 1964 p. 170, "Numeral construct forms", the absolute and the construct form: tlāte, tlətt; ʔarbʕa, ʔarbaʕ; xamse,
# xams; sətte, sətt; sabʕa, sab(ə)ʕ; tmānye, tmənn; təsʕa, təs(ə)ʕ; ʕašara, ʕaš(ə)r; ḥdaʕ(ə)š, ḥdaʕšar; ṭnaʕ(ə)š, ṭnaʕšar;
# tləṭṭaʕ(ə)š, tləṭṭaʕšar, and so on to təsa(ʕ)ṭaʕšar. The Arabic spellings of 3 to 10 are those of the column "Followed by
# noun" of English Wikipedia, Levantine Arabic grammar, and those of 11 to 19 are the attributive forms of English Wikibooks,
# Levantine Arabic/Numbers.
BEFORE_A_NOUN = {3: ("تلاتة", "تلت"), 4: ("أربعة", "أربع"), 5: ("خمسة", "خمس"), 6: ("ستة", "ست"), 7: ("سبعة", "سبع"),
                 8: ("تمانية", "تمن"), 9: ("تسعة", "تسع"), 10: ("عشرة", "عشر"), 11: ("حدعش", "حدعشر"), 12: ("تنعش", "تنعشر"),
                 13: ("تلتعش", "تلتعشر"), 14: ("أربعتعش", "أربعتعشر"), 15: ("خمستعش", "خمستعشر"), 16: ("ستعش", "ستعشر"),
                 17: ("سبعتعش", "سبعتعشر"), 18: ("تمنتعش", "تمنتعشر"), 19: ("تسعتعش", "تسعتعشر")}


@pytest.mark.parametrize(("value", "words"), BEFORE_A_NOUN.items())
def test_levantine_names_the_form_of_3_to_19_before_a_noun_attributive(value, words):
    alone, before = words
    assert [(s.text, sorted(s.names)) for s in spell(str(value), "apc")] == [(alone, []), (before, ["attributive"])]
    for options in ({}, {"gender": "feminine"}, {"case": "nominative"}, {"case": "genitive", "gender": "masculine"}):
        assert [s.text for s in spell(str(value), "apc", variant="attributive", **options)] == [before]
    assert spell(str(value), "apc", variant="attributive", first=True)[0].text == before
    assert [(m.text, m.value) for m in tag_numbers(f"{before} كتاب", "apc")] == [(before, str(value))]


@pytest.mark.parametrize("value", ["0", "1", "2", "20", "23", "103", "113", "3000", "3000000", "-3", "-13",
                                   "0.3", "3.5", "13.4", "-3.5"])
def test_any_other_levantine_number_has_no_attributive_spelling(value):
    assert spell(value, "apc", variant="attributive") == spell(value, "apc")
    assert spell(value, "apc", variant="attributive", first=True) == spell(value, "apc", first=True)
    assert not [s for s in spell(value, "apc") if "attributive" in s.names]


@pytest.mark.parametrize(("value", "options", "words"), [
    ("-3", {}, "ناقص تلاتة"), ("3.5", {}, "تلاتة فاصلة خمسة"), ("0.3", {}, "صفر فاصلة تلاتة"),
    ("13.4", {}, "تلتعش فاصلة أربعة"), ("3.50", {"decimals": "number"}, "تلاتة فاصلة خمسين"),
    ("357", {"form": "digits"}, "تلاتة خمسة سبعة"),
])
def test_a_levantine_number_that_stands_before_no_noun_keeps_the_absolute_form(value, options, words):
    assert spell(value, "apc", variant="attributive", first=True, **options)[0].text == words
    assert [s.text for s in spell(value, "apc", variant="attributive", **options)][0] == words


def test_a_levantine_count_of_parts_is_a_number_before_a_noun():
    # Cowell 1964 p. 318: "tlatt ərbāʕ 'three fourths'"
    assert spell("3/4", "apc", variant="attributive", first=True)[0].text == "تلت أرباع"


@pytest.mark.xfail(strict=True, reason="https://github.com/TigreGotico/numtag/issues/993")
@pytest.mark.parametrize(("value", "words"), [("3/4", "تلت أرباع"), ("4/5", "أربع أخماس")])
def test_a_levantine_count_of_parts_reads_in_the_construct_form_by_default(value, words):
    # Cowell 1964 p. 318: "tlatt ərbāʕ 'three fourths'", "ʔarbaʕ(t) xmās 'four fifths'"
    assert spell(value, "apc", first=True)[0].text == words


def test_attributive_is_a_name_of_the_levantine_cardinal():
    assert "attributive" in capabilities("apc")["forms"]["cardinal"]["names"]
    assert "attributive" not in capabilities("ar")["forms"]["cardinal"]["names"]


@pytest.mark.parametrize(("lexicon", "tags"), [
    ("arz", ["arz", "arz-EG", "arz-Arab", "arz-Arab-EG"]),
    ("acw", ["acw", "acw-SA", "acw-Arab"]),
    ("afb", ["afb", "afb-AE", "afb-BH", "afb-KW", "afb-OM", "afb-QA", "afb-SA", "afb-IQ"]),
    ("ars", ["ars", "ars-SA"]),
    ("ary", ["ary", "ary-MA"]),
    ("aeb", ["aeb", "aeb-TN"]),
    ("arq", ["arq", "arq-DZ"]),
    ("apc", ["apc", "apc-SY", "apc-LB", "apc-PS", "ajp"]),
    ("ar", ["ar", "arb", "ar-EG", "ar-SA", "ar-MA", "ar-TN", "ar-DZ", "aao", "abh", "acm", "ayl", "aec", "avl",
            "acx", "adf", "shu", "apd", "acq", "ayn", "ayh", "abv", "auz", "ayp", "ssh"]),
])
def test_the_tags_that_each_lexicon_answers_to(lexicon, tags):
    assert {tag: lexicon_name(tag) for tag in tags} == dict.fromkeys(tags, lexicon)


@pytest.mark.parametrize("value,lang,name,words", [("2", "lb", "older", "zwou"), ("21", "cy", "vigesimal", "dau ddeg un")])
def test_a_variant_that_the_feminine_lacks_gives_the_standard_words(value, lang, name, words):
    assert spell(value, lang, gender="feminine", variant=name, first=True)[0].text == words
