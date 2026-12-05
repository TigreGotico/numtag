"""Bengali grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/bn.json."""
import unittest

import pytest

from helpers import read, sure
from numtag import SpokenForm, spell

C, O, F = "cardinal", "ordinal", "fraction"


def bn(text: str) -> list[tuple[str, str, str]]:
    return read(text, "bn")


class TestCardinals(unittest.TestCase):
    def test_each_number_below_a_hundred_is_one_word(self):
        # 27 has two forms, and 99 has no tens-and-units rule
        self.assertEqual(bn("সাতাশ"), [("সাতাশ", "27", C)])
        self.assertEqual(bn("নিরানব্বই"), [("নিরানব্বই", "99", C)])

    def test_two_words_below_a_hundred_stay_two_numbers(self):
        # "বিশ" 20 and "পাঁচ" 5 never join, because 25 is "পঁচিশ"
        self.assertEqual(bn("বিশ পাঁচ"), [("বিশ", "20", C), ("পাঁচ", "5", C)])

    def test_the_hundred_takes_a_count(self):
        # 2 * 100 = 200; 5 * 100 + 50 = 550
        self.assertEqual(bn("দুই শ"), [("দুই শ", "200", C)])
        self.assertEqual(bn("পাঁচ শ পঞ্চাশ"), [("পাঁচ শ পঞ্চাশ", "550", C)])

    def test_the_one_word_hundreds_take_a_rest(self):
        # 6000 + 700 + 99 = 6799; 13000 + 900 + 1 = 13901; 100 + 1 = 101
        self.assertEqual(bn("ছয় হাজার সাতশো নিরানব্বই"), [("ছয় হাজার সাতশো নিরানব্বই", "6799", C)])
        self.assertEqual(bn("তেরো হাজার নয়শো এক"), [("তেরো হাজার নয়শো এক", "13901", C)])
        self.assertEqual(bn("একশ এক"), [("একশ এক", "101", C)])
        self.assertEqual(bn("দুশো"), [("দুশো", "200", C)])
        self.assertEqual(bn("দুইশো পাঁচ"), [("দুইশো পাঁচ", "205", C)])

    def test_a_hundred_counts_the_koti(self):
        # (100 + 47) * 10^7 = 1470000000
        self.assertEqual(bn("একশো সাতচল্লিশ কোটি"), [("একশো সাতচল্লিশ কোটি", "1470000000", C)])

    def test_a_glued_classifier_ends_the_number(self):
        # the classifier adds nothing: 21, 47, 3, 2, 482
        self.assertEqual(bn("একুশটি"), [("একুশটি", "21", C)])
        self.assertEqual(bn("সাতচল্লিশটা"), [("সাতচল্লিশটা", "47", C)])
        self.assertEqual(bn("তিনটে"), [("তিনটে", "3", C)])
        self.assertEqual(bn("দুটো"), [("দুটো", "2", C)])
        self.assertEqual(bn("চারশো বিরাশিটি"), [("চারশো বিরাশিটি", "482", C)])
        self.assertEqual(bn("পাঁচখানা"), [("পাঁচখানা", "5", C)])
        self.assertEqual(bn("দুজন"), [("দুজন", "2", C)])

    def test_the_indian_scale(self):
        # 3 * 10^7 + 50 * 10^5 = 35000000; 10 * 10^5 = 1000000
        self.assertEqual(bn("তিন কোটি পঞ্চাশ লাখ"), [("তিন কোটি পঞ্চাশ লাখ", "35000000", C)])
        self.assertEqual(bn("দশ লক্ষ"), [("দশ লক্ষ", "1000000", C)])


class TestOrdinalsAndHalf(unittest.TestCase):
    def test_the_first_ten_ordinals(self):
        self.assertEqual(bn("প্রথম"), [("প্রথম", "1", O)])
        self.assertEqual(bn("দশম"), [("দশম", "10", O)])

    def test_an_ordinal_past_ten_is_the_cardinal_and_tomo(self):
        # 58; 100 + 58 = 158; 1000; 1000 + 700 + 30 = 1730
        self.assertEqual(bn("দাদুর সংগ্রহের আটান্নতম ডাকটিকিটটাই ছিল সবচেয়ে দামি।"), [("আটান্নতম", "58", O)])
        self.assertEqual(bn("লাইব্রেরিটা এবার তার একশো আটান্নতম প্রতিষ্ঠাদিবস পালন করছে।"),
                         [("একশো আটান্নতম", "158", O)])
        self.assertEqual(bn("এটা আমাদের এক হাজারতম অনুষ্ঠান।"), [("এক হাজারতম", "1000", O)])
        self.assertEqual(bn("লাইনে আমি এক হাজার সাতশো ত্রিশতম।"), [("এক হাজার সাতশো ত্রিশতম", "1730", O)])

    def test_the_sanskrit_ordinals_from_eleven_to_twenty(self):
        # Wiktionary rows 11 and 20, Ordinal column
        self.assertEqual(bn("একাদশ শ্রেণির ছাত্র"), [("একাদশ", "11", O)])
        self.assertEqual(bn("বিংশ শতাব্দী"), [("বিংশ", "20", O)])

    def test_a_decimal_reads_each_digit_after_doshomik(self):
        # 337 + 0.97 = 337.97; 20 + 0.38 = 20.38
        self.assertEqual(bn("জমিটার মোট আয়তন তিনশো সাঁইত্রিশ দশমিক নয় সাত বর্গমিটার।"),
                         [("তিনশো সাঁইত্রিশ দশমিক নয় সাত", "337.97", "decimal")])
        self.assertEqual(bn("নদীর জলের তাপমাত্রা ছিল বিশ দশমিক তিন আট ডিগ্রি।"),
                         [("বিশ দশমিক তিন আট", "20.38", "decimal")])

    @pytest.mark.xfail(strict=True, raises=AssertionError,
                       reason="TigreGotico/numtag#455: ঋণ is also 'loan, debt', so the reader does not take it as minus")
    def test_a_negative_takes_rin(self):
        # -(5) = -5
        self.assertEqual(bn("তাপমাত্রা ঋণ পাঁচ ডিগ্রি"), [("ঋণ পাঁচ", "-5", C)])

    def test_rin_the_loan_keeps_a_positive_number(self):
        # ঋণ "loan": 10 × 1000 = 10000 owed; 5 per cent
        self.assertEqual(bn("ব্যাংকের ঋণ দশ হাজার টাকা বাকি।"), [("দশ হাজার", "10000", C)])
        self.assertEqual(bn("কৃষি ঋণ পাঁচ শতাংশ সুদে দেওয়া হয়।"), [("পাঁচ", "5", C)])

    def test_adha_is_a_half(self):
        self.assertEqual(bn("মা আধা কেজি মিষ্টি কিনে আনলেন।"), [("আধা", "0.5", F)])

    def test_half(self):
        self.assertEqual(bn("আধ"), [("আধ", "0.5", F)])


class TestFractions(unittest.TestCase):
    def test_parts_of_parts_put_the_denominator_first(self):
        # "x ভাগের y ভাগ" is y/x: 6/10 = 0.6, 1/8 = 0.125, 51/100 = 0.51
        self.assertEqual(bn("দশ ভাগের ছয় ভাগ"), [("দশ ভাগের ছয় ভাগ", "0.6", F)])
        self.assertEqual(bn("আট ভাগের এক ভাগ"), [("আট ভাগের এক ভাগ", "0.125", F)])
        self.assertEqual(bn("একশো ভাগের একান্ন ভাগ"), [("একশো ভাগের একান্ন ভাগ", "0.51", F)])

    def test_the_closing_part_word_is_required(self):
        # "তিন ভাগের দুই জন" names no fraction: two numbers, 3 and 2
        self.assertEqual(bn("তিন ভাগের দুই জন"), [("তিন", "3", C), ("দুই", "2", C)])

    def test_shotokora_is_parts_of_a_hundred(self):
        # 6/100 = 0.06
        self.assertEqual(bn("শতকরা ছয় ভাগ"), [("শতকরা ছয় ভাগ", "0.06", F)])

    def test_named_parts_with_or_without_a_hyphen(self):
        # 2/3 has no decimal form; 3/4 = 0.75; 1/4 = 0.25; 1/10 = 0.1
        self.assertEqual(bn("দুই-তৃতীয়াংশ"), [("দুই-তৃতীয়াংশ", "2/3", F)])
        self.assertEqual(bn("তিন-চতুর্থাংশ"), [("তিন-চতুর্থাংশ", "0.75", F)])
        self.assertEqual(bn("এক চতুর্থাংশ"), [("এক চতুর্থাংশ", "0.25", F)])
        self.assertEqual(bn("এক দশমাংশ"), [("এক দশমাংশ", "0.1", F)])


class TestClassifierCases(unittest.TestCase):
    def test_the_classifier_takes_case_endings(self):
        # the number keeps its value under -টায়, -টার, -টোয়, -টোর, -টেয়
        self.assertEqual(bn("বারোটায়"), [("বারোটায়", "12", C)])
        self.assertEqual(bn("তিনটোর"), [("তিনটোর", "3", C)])
        self.assertEqual(bn("একটোয়"), [("একটোয়", "1", C)])
        self.assertEqual(bn("পাঁচটেয়"), [("পাঁচটেয়", "5", C)])
        self.assertEqual(bn("পাঁচটার সময় আসব"), [("পাঁচটার", "5", C)])

    def test_the_short_stems_take_every_classifier_form(self):
        # দু 2, ছ 6, ন 9 occur only with a classifier
        self.assertEqual(bn("ছটা বাজে"), [("ছটা", "6", C)])
        self.assertEqual(bn("দুটা"), [("দুটা", "2", C)])
        self.assertEqual(bn("নটায়"), [("নটায়", "9", C)])
        self.assertEqual(bn("দু"), [])

    def test_classifier_forms_with_another_sense_are_homographs(self):
        # Samsad p. 552 নটে "a kind of pot-herb", p. 374 ছটা "glow, shine, lustre";
        # alone each reads at the homograph score
        self.assertEqual(sure("নটে শাক খেতে ভালো লাগে।", "bn"), [("নটে", "9", 0.4)])
        self.assertEqual(sure("রূপের ছটা দেখো", "bn"), [("ছটা", "6", 0.4)])
        # নটি is the formal count of 9; its sense নটী "actress" has no source
        self.assertEqual(sure("নটি আপেল", "bn"), [("নটি", "9", 1.0)])
        # a count noun gives no lift yet: #514 (count-noun or clock cue)
        self.assertEqual(sure("ছটা আপেল", "bn"), [("ছটা", "6", 0.4)])
        # the case forms have no other sense: 9, 6, 2
        self.assertEqual(sure("নটার সময়", "bn"), [("নটার", "9", 1.0)])
        self.assertEqual(sure("ছটায়", "bn"), [("ছটায়", "6", 1.0)])
        self.assertEqual(sure("দুটোই", "bn"), [("দুটোই", "2", 1.0)])


class TestHourAddends(unittest.TestCase):
    def test_a_quarter_or_a_half_before_a_count(self):
        # 2 + 1/4 = 2.25; 5 + 1/2 = 5.5; 7 - 1/4 = 6.75
        self.assertEqual(bn("সোয়া দুটোয়"), [("সোয়া দুটোয়", "2.25", F)])
        self.assertEqual(bn("সওয়া বারোটায় ট্রেন আসবে।"), [("সওয়া বারোটায়", "12.25", F)])
        self.assertEqual(bn("আজ সকাল সাড়ে পাঁচটায় হাঁটতে বেরোব।"), [("সাড়ে পাঁচটায়", "5.5", F)])
        self.assertEqual(bn("আজ সন্ধ্যা পৌনে সাতটায় দোকানে যাব।"), [("পৌনে সাতটায়", "6.75", F)])
        self.assertEqual(bn("সোয়া দুই ঘণ্টা"), [("সোয়া দুই", "2.25", F)])

    def test_one_and_a_half_and_two_and_a_half(self):
        # দেড় 1 1/2, আড়াই 2 1/2, with the classifier
        self.assertEqual(bn("দেড়টায়"), [("দেড়টায়", "1.5", F)])
        self.assertEqual(bn("আজ দুপুর আড়াইটেয় ডাক্তারের কাছে যাব।"), [("আড়াইটেয়", "2.5", F)])

    def test_sowa_alone_is_one_and_a_quarter(self):
        # 1 + 1/4 = 1.25
        self.assertEqual(bn("সওয়া ঘন্টা"), [("সওয়া", "1.25", F)])

    def test_the_case_and_the_emphatic_ending_keep_the_addend(self):
        # 4 + 1/4 = 4.25; 6 + 1/4 = 6.25; 9 - 1/4 = 8.75
        self.assertEqual(bn("আজ ভোর সোয়া চারটেকেই"), [("সোয়া চারটেকেই", "4.25", F)])
        self.assertEqual(bn("আজ সকাল সওয়া ছটাতেই"), [("সওয়া ছটাতেই", "6.25", F)])
        self.assertEqual(bn("আজ রাত পৌনে ন'টায়"), [("পৌনে ন'টায়", "8.75", F)])


class TestDaysOfTheMonth(unittest.TestCase):
    def test_day_words_are_ordinals(self):
        self.assertEqual(bn("পয়লা"), [("পয়লা", "1", O)])
        self.assertEqual(bn("দোসরা"), [("দোসরা", "2", O)])
        self.assertEqual(bn("তেসরা"), [("তেসরা", "3", O)])
        self.assertEqual(bn("পাঁচই"), [("পাঁচই", "5", O)])
        self.assertEqual(bn("বিশে"), [("বিশে", "20", O)])
        self.assertEqual(bn("একুশে"), [("একুশে", "21", O)])


class TestLakhCountsKoti(unittest.TestCase):
    def test_a_count_of_lakhs_counts_koti(self):
        # 2 x 10^5 x 10^7 = 2 x 10^12
        self.assertEqual(bn("দুই লাখ কোটি"), [("দুই লাখ কোটি", "2000000000000", C)])


class TestDigitGrouping(unittest.TestCase):
    def test_indian_digit_grouping(self):
        # 1,00,000 is one lakh: 100000
        self.assertEqual(bn("১,০০,০০০"), [("১,০০,০০০", "100000", C)])



class TestHundredsWrittenAsOneWord(unittest.TestCase):
    """Bangla Academy "চারশো", CLDR "100: <<শো[ >>];" and Wiktionary "একশ" write a hundred as one
    word; the spaced "দুই শ" is read, never written."""

    def spelled(self, value, **kw):
        return [s.text for s in spell(value, "bn", **kw)]

    def test_no_spelling_of_a_hundred_has_a_space_before_sho(self):
        self.assertEqual(self.spelled("200"), ["দুইশো"])
        self.assertEqual(self.spelled("100"), ["একশো"])
        self.assertEqual(self.spelled("120"), ["একশো বিশ", "একশো কুড়ি"])
        self.assertEqual(self.spelled("350"), ["তিনশো পঞ্চাশ"])

    def test_the_reader_still_reads_the_spaced_hundred(self):
        self.assertEqual(bn("দুই শ"), [("দুই শ", "200", C)])
        self.assertEqual(bn("তিন শ পঁচিশ"), [("তিন শ পঁচিশ", "325", C)])

    def test_twenty_nine_is_written_untrisho_first(self):
        # Bangla Academy "উনত্রিশ /উনোত্ত্রিশ/", CLDR "29: উনত্রিশ;"
        self.assertEqual(self.spelled("29"), ["উনত্রিশ"])
        self.assertEqual(self.spelled("29", form=SpokenForm.ORDINAL), ["উনত্রিশতম"])

    def test_the_wiktionary_only_spelling_of_29_is_still_read(self):
        self.assertEqual(bn("উনতিরিশ"), [("উনতিরিশ", "29", C)])

    def test_the_apostrophe_stem_is_read_never_written(self):
        # 9 - 1/4 = 8.75
        self.assertEqual([m[1] for m in bn("পৌনে ন\'টায়")], ["8.75"])
        for value in ("9", "8.75", "1/2"):
            self.assertTrue(all("\'" not in s.text for s in spell(value, "bn")))


class TestCountOfHundredsAboveTen(unittest.TestCase):
    """A count from 11 to 19 glued to শো or শ is that many hundreds."""

    def test_a_year_reads_as_hundreds_and_a_rest(self):
        # 18 x 100 + 82 = 1882; 19 x 100 + 47 = 1947; 19 x 100 + 71 = 1971
        self.assertEqual(bn("আঠারোশো বিরাশি"), [("আঠারোশো বিরাশি", "1882", C)])
        self.assertEqual(bn("উনিশশো সাতচল্লিশ"), [("উনিশশো সাতচল্লিশ", "1947", C)])
        self.assertEqual(bn("উনিশশ সাতচল্লিশ"), [("উনিশশ সাতচল্লিশ", "1947", C)])
        self.assertEqual(bn("উনিশশো একাত্তর"), [("উনিশশো একাত্তর", "1971", C)])

    def test_the_count_of_hundreds_alone(self):
        # 12 x 100 = 1200; 15 x 100 = 1500; 18 x 100 = 1800; 11 x 100 + 50 = 1150
        self.assertEqual(bn("বারোশো"), [("বারোশো", "1200", C)])
        self.assertEqual(bn("পনেরোশো"), [("পনেরোশো", "1500", C)])
        self.assertEqual(bn("আঠারোশ"), [("আঠারোশ", "1800", C)])
        self.assertEqual(bn("এগারোশো পঞ্চাশ"), [("এগারোশো পঞ্চাশ", "1150", C)])

    def test_the_printed_spelling_chouddosho(self):
        # 14 x 100 = 1400; 14 x 100 + 82 = 1482
        self.assertEqual(bn("চৌদ্দশ কুলীর"), [("চৌদ্দশ", "1400", C)])
        self.assertEqual(bn("চৌদ্দশ বিরাশি"), [("চৌদ্দশ বিরাশি", "1482", C)])

    def test_the_small_hundreds_and_the_plain_count_stay(self):
        # 2 x 100 + 5 = 205; 100; the word আঠারো alone is 18
        self.assertEqual(bn("দুইশো পাঁচ"), [("দুইশো পাঁচ", "205", C)])
        self.assertEqual(bn("একশো"), [("একশো", "100", C)])
        self.assertEqual(bn("আঠারো"), [("আঠারো", "18", C)])
