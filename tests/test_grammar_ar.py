"""Arabic grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/ar.json."""
import unittest

import pytest

from helpers import read, sure
from numtag import tag_numbers

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"


def ar(text: str) -> list[tuple[str, str, str]]:
    return read(text, "ar")


class TestArabic(unittest.TestCase):
    def test_the_unit_comes_before_the_ten(self):
        # 5 + 20 = 25; 1000 + 900 + 5 + 80 = 1985
        self.assertEqual(ar("خمسة وعشرون"), [("خمسة وعشرون", "25", C)])
        self.assertEqual(ar("ألف وتسعمائة وخمسة وثمانون"), [("ألف وتسعمائة وخمسة وثمانون", "1985", C)])

    def test_group_words_then_an_ordinal_is_one_ordinal(self):
        # Makkah Academy fatwa 2091: "الصفحة المئة والثالثة والعشرون"; 100 + 23, 1000 + 100 + 12, 1000000 + 1
        self.assertEqual(ar("المئة والثالثة والعشرون"), [("المئة والثالثة والعشرون", "123", O)])
        self.assertEqual(ar("الألف والمئة والثاني عشر"), [("الألف والمئة والثاني عشر", "1112", O)])
        self.assertEqual(ar("المليون والأول"), [("المليون والأول", "1000001", O)])
        # a ten before an ordinal stays two numbers: 20 and the first
        self.assertEqual(ar("عشرون والأول"), [("عشرون", "20", C), ("الأول", "1", O)])

    def test_group_words_and_the_ordinal_agree_in_the_article(self):
        # Wright section 330: a defined compound takes the article on both parts; "مئة" is indefinite,
        # "الثاني" is definite, so they are two numbers: 1st, 100, 2nd, 90
        self.assertEqual(ar("حصل الأول على مئة والثاني على تسعين"),
                         [("الأول", "1", O), ("مئة", "100", C), ("الثاني", "2", O), ("تسعين", "90", C)])
        self.assertEqual(ar("الصفحة المئة والثالثة والعشرون"), [("المئة والثالثة والعشرون", "123", O)])
        self.assertEqual(ar("حصل المئة والثاني"), [("المئة والثاني", "102", O)])
        self.assertEqual(ar("حصل على المئة والثاني"), [("المئة والثاني", "102", O)])
        self.assertEqual(ar("حصل الأول على المئة والثاني"), [("الأول", "1", O), ("المئة والثاني", "102", O)])
        self.assertEqual(ar("الطالب الأول نال مئة والثالث نال ثمانين"),
                         [("الأول", "1", O), ("مئة", "100", C), ("الثالث", "3", O), ("ثمانين", "80", C)])
        self.assertEqual(ar("الفائز بالمركز الأول نال مئتين والثاني مئة"),
                         [("الأول", "1", O), ("مئتين", "200", C), ("الثاني", "2", O), ("مئة", "100", C)])
        self.assertEqual(ar("دفعت مئة والثانية دفعت خمسين"), [("مئة", "100", C), ("الثانية", "2", O), ("خمسين", "50", C)])

    def test_a_lone_definite_six_reads_nothing(self):
        # "الست" is "the lady"; the definite numeral is "الستة". It reads as 6 only inside a number that reads without it
        self.assertEqual(ar("جاءت الست إلى البيت"), [])
        self.assertEqual(ar("قالت الست لابنتها اشتري خمسة أرغفة"), [("خمسة", "5", C)])
        self.assertEqual(ar("الستة"), [("الستة", "6", C)])
        self.assertEqual(ar("الست مئة"), [("الست مئة", "600", C)])
        for text in ("قالت الست لابنتها", "سلمت على الست", "والست جاءت", "للست هدية", "بالست", "كالست"):
            self.assertEqual(ar(text), [], text)

    def test_a_definite_six_joins_only_a_multiplier_or_a_definite_ten(self):
        # SILVER, by the rule of Wright section 330 for the ordinal compounds: a defined compound takes the article
        # on both parts, so "الست وعشرون" is "the lady and twenty" (20) and "الست والعشرون" is 26; a minus word
        # before "الست" is no sign
        self.assertEqual(ar("جاءت الست وعشرون طالبة"), [("عشرون", "20", C)])
        self.assertEqual(ar("زارتنا الست وأربعون امرأة"), [("أربعون", "40", C)])
        self.assertEqual(ar("جاءت الست ونصف العائلة"), [("نصف", "0.5", F)])
        self.assertEqual(ar("الست والعشرون"), [("الست والعشرون", "26", C)])
        self.assertEqual(ar("الست آلاف"), [("الست آلاف", "6000", C)])
        for text in ("الحفل ناقص الست", "البيت ناقص الست", "سالب الست"):
            self.assertEqual(ar(text), [], text)
        self.assertEqual(read("ناقص الست", "apc"), [])

    def test_a_definite_six_that_joins_nothing_ends_the_number(self):
        # "الست" stays a word: it neither joins its neighbours nor reads alone
        self.assertEqual(ar("مئة الست وعشرون"), [("مئة", "100", C), ("عشرون", "20", C)])
        self.assertEqual(ar("ألف الست وخمسمئة"), [("ألف", "1000", C), ("خمسمئة", "500", C)])
        self.assertEqual(ar("أعطت الست المئة دينار لابنها"), [("المئة", "100", C)])
        self.assertEqual(ar("الست والثاني"), [("الثاني", "2", O)])
        self.assertEqual([m.text for m in tag_numbers("مئة الست وعشرون", "ar")], ["مئة", "عشرون"])

    def test_a_definite_six_that_ends_a_mention_is_a_word(self):
        # a minus word or a number with a joiner before "الست" does not make it a number
        self.assertEqual(ar("العشاء ناقص الست والاثنين اللي معها"), [("الاثنين", "2", C)])
        self.assertEqual(ar("الفريق ناقص الست والثاني غائب"), [("الثاني", "2", O)])
        self.assertEqual(ar("ناقص الست مئتين"), [("مئتين", "200", C)])
        self.assertEqual(ar("للأب مئة والست مئتان"), [("مئة", "100", C), ("مئتان", "200", C)])
        self.assertEqual(ar("ألف والست والثاني"), [("ألف", "1000", C), ("الثاني", "2", O)])
        self.assertEqual(ar("ناقص الست مئة"), [("ناقص الست مئة", "-600", C)])

    def test_a_definite_six_before_a_teen_word(self):
        # Wright section 322 Rem. c: the compounds 11 to 19 "are usually indeclinable, even when they take the article"
        self.assertEqual(ar("خلال السنوات الست عشرة الماضية"), [("الست عشرة", "16", C)])
        self.assertEqual(ar("الست-مئة"), [("الست-مئة", "600", C)])

    def test_the_joiner_keeps_its_marks_and_its_tatweel(self):
        # "and twenty": the joiner with three tatweel signs, with a fatha, and with both; the span is the number word.
        # 100 + 20 = 120. The hamza above makes another letter of the joiner
        twenty = "عشرون"
        for joiner in ("و\u0640\u0640\u0640", "و\u064e", "و\u0640\u064e", "و\u064e\u0640"):
            with self.subTest(joiner=ascii(joiner)):
                self.assertEqual(ar(joiner + twenty), [(twenty, "20", "cardinal")])
        self.assertEqual(ar("مئة و\u0640\u0640" + twenty), [("مئة و\u0640\u0640" + twenty, "120", "cardinal")])
        self.assertEqual(ar("و\u0654" + twenty), [])

    def test_a_definite_group_and_one_ordinal_word_is_a_homograph(self):
        # "المئة والثاني" is the 102nd or "the hundred, and the second"; the ordinal with its ten is one number
        def confidences(text):
            return [(m.value, m.confidence) for m in tag_numbers(text, "ar")]
        self.assertEqual(confidences("حصل الأول على المئة والثاني على التسعين"), [("1", 1.0), ("102", 0.4), ("90", 1.0)])
        self.assertEqual(confidences("أخذ أحمد الألف والثاني أخذ الباقي"), [("1002", 0.4)])
        self.assertEqual(confidences("الصفحة المئة والثالثة والعشرون"), [("123", 1.0)])

    def test_a_minus_word_before_a_preposition_is_no_sign(self):
        # "ناقص بثلاثة" is "less, by three": the weight is 3
        self.assertEqual(ar("الوزن ناقص بثلاثة كيلوغرامات"), [("بثلاثة", "3", C)])
        self.assertEqual(ar("الوزن ناقص لثلاثة كيلوغرامات"), [("لثلاثة", "3", C)])

    def test_the_article_comes_off_before_a_two_letter_number_word(self):
        # الست مئة is "the six hundred", 6 x 100; the one-letter prepositions keep لست ("I am not") a word
        self.assertEqual(ar("الست مئة"), [("الست مئة", "600", C)])
        self.assertEqual(ar("لست عالما"), [])

    def test_quadrillion(self):
        # CLDR RBNF ar: "1000000000000000: كوادرليون"; a thousand trillions is the same number
        self.assertEqual(ar("ثلاثة كوادرليونات"), [("ثلاثة كوادرليونات", "3000000000000000", C)])
        self.assertEqual(ar("ألف ترليون"), [("ألف ترليون", "1000000000000000", C)])

    def test_minus_before_an_article_word(self):
        # the sign word ناقص (-) stands before the word with the article ال, a separate run
        self.assertEqual(ar("ناقص الألف"), [("ناقص الألف", "-1000", C)])
        self.assertEqual(ar("ناقص المليون"), [("ناقص المليون", "-1000000", C)])
        self.assertEqual(ar("ناقص الأول"), [("ناقص الأول", "-1", O)])
        self.assertEqual(ar("ناقص الثلاثون"), [("ناقص الثلاثون", "-30", C)])
        self.assertEqual(ar("الألف"), [("الألف", "1000", C)])

    def test_teens_and_bound_units(self):
        # 3 + 10 = 13; أحد and اثنا stand only in compounds
        self.assertEqual(ar("ثلاثة عشر"), [("ثلاثة عشر", "13", C)])
        self.assertEqual(ar("أحد عشر كوكبا"), [("أحد عشر", "11", C)])
        self.assertEqual(ar("اثنا عشر"), [("اثنا عشر", "12", C)])
        self.assertEqual(ar("يوم الأحد"), [])

    def test_digits_glued_to_the_joiner_prefix(self):
        # 2 x 10^6 + 500 x 10^3 = 2500000; with no scale word after them
        # the digits start a new number
        self.assertEqual(ar("2 مليون و500 ألف"), [("2 مليون و500 ألف", "2500000", C)])
        self.assertEqual(ar("2 مليون و 500 ألف"), [("2 مليون و 500 ألف", "2500000", C)])
        self.assertEqual(ar("بين 15 و20"), [("15", "15", C), ("20", "20", C)])
        self.assertEqual(ar("mp3"), [])

    def test_the_span_starts_after_an_unused_joiner(self):
        # و (and) is a prefix that starts a new number: the span is the number word
        for text, word, value in [("عندي خمس تفاحات وسبع برتقالات", "سبع", "7"),
                                  ("بين عشرة وعشرين شخصا", "عشرين", "20"),
                                  ("المراكز الرابع والخامس", "الخامس", "5"),
                                  ("بين 15 و20 درجة", "20", "20")]:
            start = text.index(word)
            mention = tag_numbers(text, "ar")[-1]
            self.assertEqual((mention.char_span, mention.text, mention.value), ((start, start + len(word)), word, value), text)
        # the joiner inside a number stays in the span: 5 + 20 = 25
        self.assertEqual([(m.char_span, m.text) for m in tag_numbers("خمسة وعشرون", "ar")], [((0, 11), "خمسة وعشرون")])

    def test_the_dual_holds_its_count(self):
        # ألفان = 2 x 1000, + 500 = 2500; مليونان = 2 x 10^6
        self.assertEqual(ar("ألفان وخمسمائة"), [("ألفان وخمسمائة", "2500", C)])
        self.assertEqual(ar("مليونان"), [("مليونان", "2000000", C)])
        self.assertEqual(ar("ثلاثة آلاف"), [("ثلاثة آلاف", "3000", C)])

    def test_harakat_and_letter_forms_read_the_same(self):
        self.assertEqual(ar("ثَلَاثَةٌ"), [("ثَلَاثَةٌ", "3", C)])
        self.assertEqual(ar("ثلاثه"), [("ثلاثه", "3", C)])
        # tanwin on the accusative: 11 x 1000 = 11000
        self.assertEqual(ar("أحد عشر ألفاً"), [("أحد عشر ألفاً", "11000", C)])

    def test_the_hamza_sets_and_eleven_apart_from_one(self):
        # و + أحد عشر after a hundred: 100 + 11 = 111; "واحد" is one, and the
        # hamza-less "احد" still reads as أحد
        self.assertEqual(ar("مئة وأحد عشر"), [("مئة وأحد عشر", "111", C)])
        self.assertEqual(ar("ألف وإحدى عشرة"), [("ألف وإحدى عشرة", "1011", C)])
        self.assertEqual(ar("واحد"), [("واحد", "1", C)])
        self.assertEqual(ar("احد عشر"), [("احد عشر", "11", C)])

    def test_the_first_starts_no_compound_ordinal(self):
        # 11th is "الحادي عشر", so "الأولى" stays the 1st and 10 x 1000 follows
        self.assertEqual(ar("الدفعة الأولى عشرة آلاف"), [("الأولى", "1", O), ("عشرة آلاف", "10000", C)])

    def test_cldr_spellings_and_the_construct_dual(self):
        # CLDR "إثنا عشر" = 12; "مليوني" = 2 x 10^6 before a noun
        self.assertEqual(ar("الطابق إثنا عشر"), [("إثنا عشر", "12", C)])
        self.assertEqual(ar("رصدنا مليوني ريال"), [("مليوني", "2000000", C)])

    def test_ordinals_read_unit_first(self):
        # 1 + 20 = 21st; 5 + 10 = 15th
        self.assertEqual(ar("القرن الحادي والعشرون"), [("الحادي والعشرون", "21", O)])
        self.assertEqual(ar("الخامس عشر"), [("الخامس عشر", "15", O)])
        self.assertEqual(ar("الفصل الثالث"), [("الثالث", "3", O)])
        # الحادي stands only before عشر or a ten
        self.assertEqual(ar("الحادي"), [])

    def test_a_bare_article_ten_reads_cardinal(self):
        # Wright §330 p. 261: the ordinal tens are "identical in form with the cardinals"; only an ordinal unit before the
        # ten makes the ordinal
        self.assertEqual(ar("العشرون"), [("العشرون", "20", C)])
        self.assertEqual(ar("العشرين"), [("العشرين", "20", C)])
        self.assertEqual(ar("الثلاثون"), [("الثلاثون", "30", C)])
        self.assertEqual(ar("التسعين"), [("التسعين", "90", C)])
        self.assertEqual(ar("عشرون"), [("عشرون", "20", C)])
        self.assertEqual(ar("عشرين"), [("عشرين", "20", C)])
        self.assertEqual(ar("القرن الحادي والعشرين"), [("الحادي والعشرين", "21", O)])
        self.assertEqual(ar("الحادية والعشرون"), [("الحادية والعشرون", "21", O)])
        self.assertEqual(ar("الثلاثة والعشرون"), [("الثلاثة والعشرون", "23", C)])

    def test_a_half_after_a_thousand_is_half_of_it(self):
        # 1000 + 500 = 1500; 3 + 1/2 = 3.5
        self.assertEqual(ar("ألف ونصف"), [("ألف ونصف", "1500", C)])
        self.assertEqual(ar("ثلاثة ونصف"), [("ثلاثة ونصف", "3.5", F)])

    def test_fraction_nouns(self):
        # ثلث = 1/3; ثلاثة أرباع = 3/4
        self.assertEqual(ar("ثلث"), [("ثلث", "1/3", F)])
        self.assertEqual(ar("ثلاثة أرباع"), [("ثلاثة أرباع", "0.75", F)])

    def test_the_part_words_of_a_half_to_a_tenth(self):
        # 2/5 = 0.4; 3/5 = 0.6; 3/2 = 1.5; 7/8 = 0.875; 3/10 = 0.3
        self.assertEqual(ar("خمسان"), [("خمسان", "0.4", F)])
        self.assertEqual(ar("ثلاثة أخماس"), [("ثلاثة أخماس", "0.6", F)])
        self.assertEqual(ar("ثلاثة أنصاف"), [("ثلاثة أنصاف", "1.5", F)])
        self.assertEqual(ar("سبعة أثمان"), [("سبعة أثمان", "0.875", F)])
        self.assertEqual(ar("ثلاثة أعشار"), [("ثلاثة أعشار", "0.3", F)])

    def test_a_part_over_ten_names_the_parts_of_the_denominator(self):
        # 1/11; 2/11; 3/11; 11/20 = 0.55; 1/5; the singular «خمس» alone is the numeral 5
        self.assertEqual(ar("جزء من أحد عشر"), [("جزء من أحد عشر", "1/11", F)])
        self.assertEqual(ar("جزءان من أحد عشر"), [("جزءان من أحد عشر", "2/11", F)])
        self.assertEqual(ar("ثلاثة أجزاء من أحد عشر"), [("ثلاثة أجزاء من أحد عشر", "3/11", F)])
        self.assertEqual(ar("أحد عشر جزء من عشرين"), [("أحد عشر جزء من عشرين", "0.55", F)])
        self.assertEqual(ar("جزء من خمسة"), [("جزء من خمسة", "0.2", F)])
        self.assertEqual(ar("خمس"), [("خمس", "5", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#890: the reader folds the vowel marks of «خُمْس»")
    def test_a_vowelled_part_word_is_a_fraction(self):
        # خُمْس (Thatcher p. 228, ⅕) is 1/5; خَمْس is the numeral 5
        self.assertEqual(ar("خُمْس"), [("خُمْس", "0.2", F)])

    def test_a_count_of_11_or_more_before_the_singular(self):
        # 11/4 = 2.75
        self.assertEqual(ar("أحد عشر ربع"), [("أحد عشر ربع", "2.75", F)])

    def test_arabic_indic_digits(self):
        # ١٢٬٣٤٥٫٦ = 12345.6
        self.assertEqual(ar("١٢٬٣٤٥٫٦ دينار"), [("١٢٬٣٤٥٫٦", "12345.6", D)])

    def test_a_preposition_needs_three_letters_after_it(self):
        # ب + خمسة = with five; لست is "I am not", not ل + ست
        self.assertEqual(ar("بخمسة دولارات"), [("بخمسة", "5", C)])
        self.assertEqual(ar("لست أدري"), [])

    def test_a_word_with_a_preposition_starts_a_new_number(self):
        # "بالمائة" is "per hundred": the hundred is no part of 2.7
        self.assertEqual(ar("اثنان فاصل سبعة بالمائة"),
                         [("اثنان فاصل سبعة", "2.7", D), ("بالمائة", "100", C)])

    def test_the_spoken_hundred_takes_a_count(self):
        # 5 x 100; 3 x 100; alone it is also water
        self.assertEqual(ar("خمس مية"), [("خمس مية", "500", C)])
        self.assertEqual(ar("ثلاث مية ريال"), [("ثلاث مية", "300", C)])
        self.assertEqual(sure("شربت مية", "ar"), [("مية", "100", 0.4)])
        self.assertEqual(sure("مائة ريال", "ar"), [("مائة", "100", 1.0)])

    def test_the_spoken_hundreds_are_fused_words(self):
        # 200 to 900, each spelled with ة and with ه (the spelling of ميه)
        for value, words in [("200", ["ميتين"]), ("300", ["ثلاثمية", "تلتمية"]),
                             ("400", ["اربعمية", "أربعمية", "ربعمية"]), ("500", ["خمسمية", "خمسميه"]),
                             ("600", ["ستمية"]), ("700", ["سبعمية"]),
                             ("800", ["تمنمية", "ثمنمية", "ثمانمية"]), ("900", ["تسعمية", "تسعميه"])]:
            for word in words:
                self.assertEqual(ar(word + " كيلو"), [(word, value, C)], word)

    def test_the_spoken_hundreds_join_with_the_joiner(self):
        # 1000 + 200 = 1200; 300 + 11 = 311; 400 + 50 = 450; 300 + 25 = 325
        self.assertEqual(ar("الف وميتين"), [("الف وميتين", "1200", C)])
        self.assertEqual(ar("ثلاثمية وواحد عشر"), [("ثلاثمية وواحد عشر", "311", C)])
        self.assertEqual(ar("اربعمية وخمسين"), [("اربعمية وخمسين", "450", C)])
        self.assertEqual(ar("ثلاثمية وخمسة وعشرين"), [("ثلاثمية وخمسة وعشرين", "325", C)])
        # 600 + 10 x 1000 + 200 = 610200
        self.assertEqual(ar("ستمية وعشرة الاف وميتين"), [("ستمية وعشرة الاف وميتين", "610200", C)])

    def test_the_homograph_hundred_reads_as_before(self):
        # water, and a hundred before a number: 100 + 2 = 102
        self.assertEqual(sure("شربت مية", "ar"), [("مية", "100", 0.4)])
        self.assertEqual(ar("مية واثنين"), [("مية واثنين", "102", C)])
        # ميتين is also "dead" (plural): alone it reads 200 at the homograph confidence
        self.assertEqual(sure("ناس ميتين", "ar"), [("ميتين", "200", 0.4)])


class TestSpokenArabic(unittest.TestCase):
    def test_the_spoken_teens_are_one_word(self):
        # Egyptian 11, South Levantine 15, North Levantine 13, Moroccan 16
        for word, value in (("حداشر", "11"), ("خمستعش", "15"), ("تلطعش", "13"), ("ستاش", "16"), ("هدعش", "11")):
            with self.subTest(word=word):
                self.assertEqual(ar(word), [(word, value, C)])

    def test_spoken_tens_and_hundreds_join_a_number(self):
        # 3 + 30 = 33; 1000 + 15 = 1015; 500 with ه for ة; 1000 + 200 = 1200
        self.assertEqual(ar("ثلاث وتلاتين"), [("ثلاث وتلاتين", "33", C)])
        self.assertEqual(ar("الف وخمستعش"), [("الف وخمستعش", "1015", C)])
        self.assertEqual(ar("خمسميه"), [("خمسميه", "500", C)])
        self.assertEqual(ar("الف وميتين"), [("الف وميتين", "1200", C)])

    def test_two_hundred_alone_is_weak(self):
        # "ميتين" is also the plural of "dead"
        self.assertEqual(sure("ناس ميتين", "ar"), [("ميتين", "200", 0.4)])

    def test_standard_arabic_words_stay_words(self):
        # the dragon, the price, the spouse; Monday and Tuesday
        for text in ("ثم ظهر التنين", "ثمن السيارة", "زوج أختي", "يوم الاتنين", "ويوم التلاتة"):
            with self.subTest(text=text):
                self.assertEqual(ar(text), [])

    def test_illiteracy_and_umayya_read_no_number(self):
        # "امية" is the plain-alif spelling of "illiteracy" and of the name Umayya
        for text in ("محو الامية", "نسبة الامية في مصر", "بنو امية", "امية بن ابي الصلت"):
            with self.subTest(text=text):
                self.assertEqual(sure(text, "ar"), [])


class TestOpenIssues(unittest.TestCase):
    # Rows each open issue lists. The expected value is the issue's, worked out by hand.

    def test_decimal_comma_before_a_scale_word(self):
        self.assertEqual(read("55,5 مليار", "ar"), [("55,5 مليار", "55500000000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/267")
    def test_proclitic_ba_stays_outside_the_span(self):
        self.assertEqual(read("بخمسمية الف", "ar"), [("خمسمية الف", "500000", C)])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/161")
@pytest.mark.parametrize("text, expected", [
    ('ألفان ومليون', [('ألفان ومليون', '1002000', C)]),
    ('خمسة آلاف ومليون', [('خمسة آلاف ومليون', '1005000', C)]),
])
def test_ar_a_larger_scale_joined_with_and_adds(text, expected):
    # 2000 + 1000000 = 1002000; 5000 + 1000000 = 1005000
    assert read(text, "ar") == expected


class TestSignsAndMarks(unittest.TestCase):
    def test_a_minus_word_before_a_day_word_keeps_its_sign(self):
        # #934: -(2 x 100) = -200
        self.assertEqual([m.value for m in tag_numbers("ناقص الاثنين مية", "ar")], ["-200"])
        self.assertEqual([m.value for m in tag_numbers("ناقص اثنين مية", "ar")], ["-200"])

    def test_a_comma_that_cannot_group_marks_decimals(self):
        # #238: 55.5 x 10^9 and 5.5 x 10^6; three digits after the comma are a group
        for text, value in (("55,5 مليار", "55500000000"), ("5,5 مليون", "5500000"), ("55,500", "55500")):
            with self.subTest(text=text):
                self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "ar")], [(text, value)])


class TestCommaPairs(unittest.TestCase):
    def test_a_bare_comma_pair_is_no_decimal(self):
        # pages, verses, questions, a score, a time and a date
        for text in ("الصفحات 5,6", "الآيات 12,13", "الأسئلة 3,4 و 5", "فاز الفريق 2,1", "الساعة 8,30 صباحا", "يوم 12,11"):
            with self.subTest(text=text):
                self.assertNotIn("decimal", [m.kind.value for m in tag_numbers(text, "ar")])

    def test_a_scale_word_or_a_sign_marks_the_decimal(self):
        # 2.5 x 10^6; 50.5 before a percent sign; 2.5 after a currency sign
        for text, value in (("2,5 مليون", "2500000"), ("50,5%", "50.5"), ("$2,50", "2.5")):
            with self.subTest(text=text):
                self.assertEqual([m.value for m in tag_numbers(text, "ar")], [value])


if __name__ == "__main__":
    unittest.main()
