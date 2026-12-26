"""Persian grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/fa.json."""
import unittest

import pytest

from helpers import read, sure
from numtag import Scale, spell, tag_numbers

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"


def fa(text: str) -> list[tuple[str, str, str]]:
    return read(text, "fa")


class TestPersian(unittest.TestCase):
    def test_a_weekday_name_written_with_a_space_holds_no_number(self):
        # "سه شنبه" is Tuesday, "پنج شنبه" Thursday: no 3 or 5
        for name in ("یک شنبه", "دو شنبه", "سه شنبه", "چهار شنبه", "پنج شنبه"):
            with self.subTest(name=name):
                self.assertEqual(fa(name), [])
        self.assertEqual(fa("هر سه شنبه در ساعت 10 30"), [("10", "10", C), ("30", "30", C)])
        self.assertEqual(fa("سه شنبه ساعت پنج"), [("پنج", "5", C)])
        # a number before another noun keeps its value
        self.assertEqual(fa("سه کتاب"), [("سه", "3", C)])

    def test_every_part_takes_the_joiner(self):
        # 20 + 5 = 25; 1000 + 900 + 80 + 4 = 1984
        self.assertEqual(fa("بیست و پنج"), [("بیست و پنج", "25", C)])
        self.assertEqual(fa("هزار و نهصد و هشتاد و چهار"), [("هزار و نهصد و هشتاد و چهار", "1984", C)])

    def test_a_thousand_counts_a_milliard(self):
        # هزار میلیارد = 10^3 x 10^9 = 10^12
        self.assertEqual(fa("هزار میلیارد"), [("هزار میلیارد", "1000000000000", C)])
        # CLDR 49 writes it as one word
        self.assertEqual(fa("هزارمیلیارد تومان"), [("هزارمیلیارد", "1000000000000", C)])
        self.assertEqual(fa("۲ هزارمیلیارد"), [("۲ هزارمیلیارد", "2000000000000", C)])
        self.assertEqual(fa("۲٫۵ هزارمیلیارد"), [("۲٫۵ هزارمیلیارد", "2500000000000", C)])

    def test_a_trillion_is_a_thousand_milliards(self):
        # تریلیون = هزار میلیارد = 10^3 x 10^9 = 10^12, written as 1 and 12 zeros
        self.assertEqual(fa("یک تریلیون"), [("یک تریلیون", "1000000000000", C)])
        # 2 x 10^12
        self.assertEqual(fa("دو تریلیون"), [("دو تریلیون", "2000000000000", C)])

    def test_a_trillion_is_a_million_million_in_the_long_scale(self):
        # the word is the third -illion: short scale 10^(3 x 3 + 3) = 10^12, long scale 10^(6 x 3) = 10^18
        for scale, value in ((None, "1000000000000"), (Scale.SHORT, "1000000000000"), (Scale.LONG, "1000000000000000000")):
            with self.subTest(scale=scale):
                found = tag_numbers("یک تریلیون", "fa", **({} if scale is None else {"scale": scale}))
                self.assertEqual([(m.value, m.number_scale) for m in found], [(value, scale or Scale.SHORT)])

    def test_persian_and_arabic_digits(self):
        # ۱۲٬۳۴۵٫۶۷ = 12345.67
        self.assertEqual(fa("۱۲٬۳۴۵٫۶۷ تومان"), [("۱۲٬۳۴۵٫۶۷", "12345.67", D)])
        self.assertEqual(fa("٣٤٥"), [("٣٤٥", "345", C)])
        self.assertEqual(fa("۳4"), [])

    def test_the_fraction_takes_the_ordinal(self):
        # دو سوم = 2/3; سه چهارم = 3/4
        self.assertEqual(fa("دو سوم"), [("دو سوم", "2/3", F)])
        self.assertEqual(fa("سه چهارم"), [("سه چهارم", "0.75", F)])

    def test_the_ordinal_suffix_goes_on_the_last_word(self):
        # 20 + 1 = 21; سی‌ام with the zero-width non-joiner is 30
        self.assertEqual(fa("قرن بیست و یکم"), [("بیست و یکم", "21", O)])
        self.assertEqual(fa("روز سی‌ام"), [("سی‌ام", "30", O)])
        # the same word typed without the non-joiner
        self.assertEqual(fa("روز سیام"), [("سیام", "30", O)])

    def test_arabic_letters_read_as_persian(self):
        # Arabic yeh in يک reads as Persian ی; یک before a noun is weak
        self.assertEqual(fa("يک کتاب"), [("يک", "1", C)])

    def test_nine_alone_is_also_no(self):
        # 9 alone at low confidence; 9 x 1000
        self.assertEqual(sure("نه", "fa"), [("نه", "9", 0.4)])
        self.assertEqual(sure("نه هزار", "fa"), [("نه هزار", "9000", 1.0)])
        self.assertEqual(sure("هشت", "fa"), [("هشت", "8", 1.0)])

    def test_hifdah_is_seventeen(self):
        # "هیفده" is "هفده": 17; 100 + 17 = 117
        self.assertEqual(read("صد و هیفده", "fa"), [("صد و هیفده", "117", "cardinal")])
        self.assertEqual(read("هیفده", "fa"), [("هیفده", "17", "cardinal")])


class TestOpenIssues(unittest.TestCase):
    # Rows each open issue lists. The expected value is the issue's, worked out by hand.

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/264")
    def test_persian_fiftieth_with_the_am_suffix(self):
        self.assertEqual(read("پنجاه‌ام", "fa"), [("پنجاه‌ام", "50", O)])


class TestHalfSpaceAndParts(unittest.TestCase):
    Z = "\u200c"

    def test_the_half_space_spelling_reads_as_the_spaced_one(self):
        # #780: 10^6, 2 x 1000, 20 + 1, 30 + 6, 100 x 10^9, 11 x 1000; 1/4 and 2/5
        for text, value, kind in (("یک_میلیون", "1000000", C), ("دو_هزار", "2000", C), ("بیست_ویکم", "21", O),
                                  ("بیست_ویک", "21", C), ("سی_و_ششمین", "36", O), ("صد_میلیارد", "100000000000", C),
                                  ("یازده_هزار", "11000", C), ("یک_چهارم", "0.25", F), ("دو_پنجم", "0.4", F)):
            text = text.replace("_", self.Z)
            with self.subTest(text=text):
                self.assertEqual(fa(text), [(text, value, kind)])

    def test_a_half_space_word_that_is_no_number_stays_unread(self):
        # "سه‌شنبه" is Tuesday and "خانه‌ها" is "houses"
        self.assertEqual(fa(f"سه{self.Z}شنبه"), [])
        self.assertEqual(fa(f"خانه{self.Z}ها"), [])

    def test_zero_parts_are_one_mention_of_value_zero(self):
        # #778: 0/3 and 0/5
        self.assertEqual(fa("صفر سوم"), [("صفر سوم", "0", C)])
        self.assertEqual(fa("صفر پنجم"), [("صفر پنجم", "0", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/845")
    def test_the_writer_spelling_of_a_round_hundred_of_parts_reads_back(self):
        # 100/2 = 50
        for spelling in spell("100/2", "fa"):
            self.assertEqual([value for _, value, _ in fa(spelling.text)], ["50"], spelling.text)

    def test_the_ordinal_of_a_round_hundred_with_the_joiner(self):
        self.assertEqual(fa("صد و دوم"), [("صد و دوم", "102", O)])
        self.assertEqual(fa("صد هزارم"), [("صد هزارم", "100000", O)])

    def test_the_ordinal_of_a_round_thousand(self):
        # #776: 2 x 1000 and 3 x 1000
        self.assertEqual(fa("دو هزارمین"), [("دو هزارمین", "2000", O)])
        self.assertEqual(fa("سه هزارمین"), [("سه هزارمین", "3000", O)])

    def test_first_and_quadrillion_spellings(self):
        # #779: 1; #832: 10^15
        self.assertEqual(fa("اولین"), [("اولین", "1", O)])
        for text in ("یک کوادریلیون", "یک کوآدریلیون"):
            with self.subTest(text=text):
                self.assertEqual(fa(text), [(text, "1000000000000000", C)])


class TestHalfSpaceInsideALongerNumber(unittest.TestCase):
    def test_a_listed_hundred_with_a_half_space_is_one_piece(self):
        # 100 x 1000; 700 x 1000; 700 + 50; 600 + 20; 800 x 10^6; 300 + 5
        for text, value in (("یک_صد_هزار", "100000"), ("هفت_صد_هزار", "700000"), ("هفت_صد_و_پنجاه", "750"),
                            ("هفت_صد_وپنجاه", "750"), ("شش_صد_وبیست", "620"), ("هشت_صد_میلیون", "800000000"),
                            ("سی_صد_و_پنج", "305")):
            text = text.replace("_", "\u200c")
            with self.subTest(text=text):
                self.assertEqual(fa(text), [(text, value, C)])

    def test_a_half_space_word_that_is_two_numbers_stays_unread(self):
        for text in ("دو_سه روز", "سه_شنبه", "ده_ها", "دو_قلو"):
            with self.subTest(text=text):
                self.assertEqual(fa(text.replace("_", "\u200c")), [])

    def test_zero_before_a_date_keeps_the_day(self):
        self.assertEqual(fa("از ساعت صفر سوم فروردین"), [("صفر", "0", C), ("سوم", "3", O)])

    def test_a_scale_word_before_an_ordinal_keeps_the_ordinal(self):
        # 1000 + 3; 1000 + 300 + 5
        self.assertEqual(fa("هزار سوم"), [("هزار سوم", "1003", O)])
        self.assertEqual(fa("هزار و سیصد پنجم"), [("هزار و سیصد پنجم", "1305", O)])


if __name__ == "__main__":
    unittest.main()
