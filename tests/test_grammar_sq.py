"""Albanian grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/sq.json."""
import unittest

import pytest

from helpers import read
from numtag import tag_numbers

C = "cardinal"


def sq(text: str) -> list[tuple[str, str, str]]:
    return read(text, "sq")


class TestCardinals(unittest.TestCase):
    def test_e_joins_a_ten_and_a_unit(self):
        # 20 + 5
        self.assertEqual(sq("njëzet e pesë"), [("njëzet e pesë", "25", C)])
        # 50 is pesë + dhjetë in one word, then 50 + 7
        self.assertEqual(sq("pesëdhjetë e shtatë"), [("pesëdhjetë e shtatë", "57", C)])

    def test_a_teen_is_a_unit_and_mbëdhjetë_in_one_word(self):
        # 3 + 10, 9 + 10
        self.assertEqual(sq("trembëdhjetë"), [("trembëdhjetë", "13", C)])
        self.assertEqual(sq("nëntëmbëdhjetë"), [("nëntëmbëdhjetë", "19", C)])

    def test_a_hundred_is_a_count_and_qind_in_one_word(self):
        # 2 x 100 + 30 + 8
        self.assertEqual(sq("dyqind e tridhjetë e tetë"), [("dyqind e tridhjetë e tetë", "238", C)])

    def test_the_thousands_stand_apart_and_e_joins_the_rest(self):
        # 2 x 1000 + 3 x 100
        self.assertEqual(sq("dy mijë e treqind"), [("dy mijë e treqind", "2300", C)])
        # 12 x 1000
        self.assertEqual(sq("dymbëdhjetë mijë"), [("dymbëdhjetë mijë", "12000", C)])

    def test_without_e_two_numbers_stay_two(self):
        # "dy" and "tre" with no joiner
        self.assertEqual(sq("dy tre"), [("dy", "2", C), ("tre", "3", C)])


class TestHundredAndThousandAlone(unittest.TestCase):
    def test_qind_alone_is_100(self):
        self.assertEqual(sq("qind"), [("qind", "100", C)])
        # 100 + 20, 100 x 1000
        self.assertEqual(sq("qind e njëzet"), [("qind e njëzet", "120", C)])
        self.assertEqual(sq("qind mijë"), [("qind mijë", "100000", C)])

    def test_njemije_in_one_word_is_1000(self):
        self.assertEqual(sq("njëmijë lekë"), [("njëmijë", "1000", C)])
        # 1000 + 1, 1000 + 900
        self.assertEqual(sq("njëmijë e një"), [("njëmijë e një", "1001", C)])
        self.assertEqual(sq("njëmijë e nëntëqind"), [("njëmijë e nëntëqind", "1900", C)])


class TestPercent(unittest.TestCase):
    def test_qind_behind_per_is_the_percent_sign(self):
        self.assertEqual(sq("pesë për qind"), [("pesë", "5", C)])
        self.assertEqual(sq("njëqind për qind"), [("njëqind", "100", C)])
        self.assertEqual(sq("Aty përpunohet mbi 90 për qind e vëllimit."), [("90", "90", C)])
        self.assertEqual(sq("pesëmbëdhjetë deri në njëzet e pesë për qind të ujit"),
                         [("pesëmbëdhjetë", "15", C), ("njëzet e pesë", "25", C)])
        self.assertEqual(sq("sa për qind"), [])

    def test_each_spelling_reads_alike(self):
        for number, value, kind in (("pesë", "5", C), ("një", "1", C), ("njëqind", "100", C), ("25", "25", C),
                                    ("6,8", "6.8", "decimal"), ("3.4", "3.4", "decimal")):
            for percent in ("për qind", "përqind", "per qind", "perqind"):
                with self.subTest(number=number, percent=percent):
                    self.assertEqual(sq(f"{number} {percent} e popullsisë"), [(number, value, kind)])

    def test_a_price_of_a_hundred_keeps_its_number(self):
        self.assertEqual(sq("për njëqind euro"), [("njëqind", "100", C)])
        # 100 + 20
        self.assertEqual(sq("për qind e njëzet euro"), [("qind e njëzet", "120", C)])


class TestLargeNumbers(unittest.TestCase):
    def test_the_scale_is_long(self):
        # a milliard is 10^9 and a bilion 10^12
        self.assertEqual(sq("tre miliarë"), [("tre miliarë", "3000000000", C)])
        self.assertEqual(sq("dy bilionë"), [("dy bilionë", "2000000000000", C)])

    def test_the_count_of_a_plural_scale_noun_takes_the_feminine_three(self):
        # 20 + 3 million, "tri" is the feminine of "tre"
        self.assertEqual(sq("njëzet e tre milionë"), [("njëzet e tre milionë", "23000000", C)])

    def test_the_noun_with_no_plural_ending_takes_each_count(self):
        # 2 x 10^6, 2 x 10^6, 3 x 10^9, 2.5 x 10^6, 2 x 10^12
        for text, value in (("dy milion", "2000000"), ("2 milion", "2000000"), ("3 miliard", "3000000000"),
                            ("2,5 milion", "2500000"), ("dy bilion", "2000000000000")):
            self.assertEqual(sq(text), [(text, value, C)])
        # 2 x 10^6 + 2 x 100000
        self.assertEqual(sq("dy milion e dyqind mijë"), [("dy milion e dyqind mijë", "2200000", C)])

    def test_the_plural_noun_takes_the_count_one(self):
        self.assertEqual(sq("një milionë viktima"), [("një milionë", "1000000", C)])

    def test_the_words_of_the_dictionary_in_both_scales(self):
        # miliard is 10^9 and trilion 10^12 with each scale; bilion is 10^12, and 10^9 in the short scale
        for text, long, short in (("2 miliardë", "2000000000", "2000000000"), ("2 trilionë", "2000000000000", "2000000000000"),
                                  ("2 bilionë", "2000000000000", "2000000000")):
            with self.subTest(text=text):
                self.assertEqual([m.value for m in tag_numbers(text, "sq")], [long])
                self.assertEqual([m.value for m in tag_numbers(text, "sq", scale="short")], [short])

    def test_thousands_and_a_unit_before_a_scale_noun_are_two_numbers(self):
        # "miliar" is the word for a thousand million, so nobody counts 100001 million
        for text, first, second, values in (
                ("njëqind mijë e një milion", "njëqind mijë", "një milion", ("100000", "1000000")),
                ("Fituan përkatësisht njëqind mijë e një milion euro", "njëqind mijë", "një milion", ("100000", "1000000")),
                ("dhjetë mijë e një milion", "dhjetë mijë", "një milion", ("10000", "1000000")),
                ("një mijë e një milion", "një mijë", "një milion", ("1000", "1000000")),
                ("njëqind mijë e dy milion", "njëqind mijë", "dy milion", ("100000", "2000000")),
                ("midis njëqind mijë e një milion", "njëqind mijë", "një milion", ("100000", "1000000")),
                ("ndërmjet njëqind mijë e dy milionë", "njëqind mijë", "dy milionë", ("100000", "2000000"))):
            with self.subTest(text=text):
                self.assertEqual(sq(text), [(first, values[0], C), (second, values[1], C)])

    def test_one_count_with_the_joiner(self):
        # 21, 31 and 101 million; 2500 million; 1000 million, the definition of miliard in the dictionary
        for text, value in (("njëzet e një milion", "21000000"), ("tridhjetë e një milion", "31000000"),
                            ("njëqind e një milion", "101000000"), ("dy mijë e pesëqind milionë", "2500000000"),
                            ("një mijë milionë", "1000000000"), ("1500 milion", "1500000000")):
            with self.subTest(text=text):
                self.assertEqual(sq(text), [(text, value, C)])
        self.assertEqual(sq("midis njëzet e pesë shtetesh"), [("njëzet e pesë", "25", C)])

    def test_the_plural_with_a_case_ending_takes_a_count(self):
        for text, mention, value in (("prej 360 milionëve", "360 milionëve", "360000000"), ("dy miliardëve", "dy miliardëve", "2000000000"),
                                     ("dy trilionëve", "dy trilionëve", "2000000000000")):
            with self.subTest(text=text):
                self.assertEqual(sq(text), [(mention, value, C)])

    def test_miliona_after_a_year_is_a_great_quantity(self):
        # "in 2020 millions of people": the dictionary has miliona and miliarda only with no count
        self.assertEqual(sq("Në vitin 2020 miliona njerëz"), [("2020", "2020", C)])
        self.assertEqual(sq("Në vitin 2020 miliarda dollarë"), [("2020", "2020", C)])

    def test_a_plural_with_no_count_is_no_number(self):
        for text in ("miliona njerëz", "ka me miliarda", "qindra milionëve"):
            self.assertEqual(sq(text), [])

    def test_the_million_after_one(self):
        self.assertEqual(sq("një milion e dyqind mijë"), [("një milion e dyqind mijë", "1200000", C)])


class TestArticle(unittest.TestCase):
    def test_një_before_a_noun_is_the_indefinite_article(self):
        mentions = read("Dua një gotë ujë.", "sq")
        self.assertEqual(mentions, [("një", "1", C)])
        self.assertLess(tag_numbers("Dua një gotë ujë.", "sq")[0].confidence, 0.5)


class TestDecimals(unittest.TestCase):
    def test_presje_and_the_comma(self):
        self.assertEqual(sq("tre presje pesë"), [("tre presje pesë", "3.5", "decimal")])
        self.assertEqual(sq("2,75 kg"), [("2,75", "2.75", "decimal")])

    def test_a_no_break_space_groups_digits(self):
        self.assertEqual(sq("10 000 lekë"), [("10 000", "10000", C)])


@pytest.mark.parametrize("text, values", [
    # Fjalorthi: «milionët», «milionat» and «miliardët» are the definite plural; a count takes «milionë» and «miliardë»
    ("Në vitin 2020 miliardët u rritën", ["2020"]), ("Në vitin 2020 milionat e njerëzve", ["2020"]),
    ("2020 milionë", ["2020000000"]), ("5 milionët", ["5000000"]), ("2500 miliardët", ["2500000000000"])])
def test_a_year_before_a_definite_plural_is_no_count(text, values):
    assert [m.value for m in tag_numbers(text, "sq")] == values
