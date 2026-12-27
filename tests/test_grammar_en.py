"""English grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/en.json."""
import time
import unittest

import pytest

from helpers import read, sure
from numtag import Scale, tag_numbers

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"


def en(text: str, **options) -> list[tuple[str, str, str]]:
    return read(text, "en", **options)


class TestCardinals(unittest.TestCase):
    def test_a_ten_cannot_follow_a_unit(self):
        self.assertEqual(en("twenty one twenty"), [("twenty one", "21", C), ("twenty", "20", C)])

    def test_tens_and_units_take_a_hyphen_or_a_space(self):
        self.assertEqual(en("twenty-one"), [("twenty-one", "21", C)])
        self.assertEqual(en("twenty and one"), [("twenty", "20", C), ("one", "1", C)])

    def test_and_after_hundred_is_optional(self):
        # 100 + 5 = 105
        self.assertEqual(en("one hundred and five"), [("one hundred and five", "105", C)])
        self.assertEqual(en("one hundred five"), [("one hundred five", "105", C)])
        self.assertEqual(en("a hundred and one dalmatians"), [("a hundred and one", "101", C)])

    def test_hundreds_counted_by_a_teen(self):
        # 12 x 100 = 1200
        self.assertEqual(en("twelve hundred"), [("twelve hundred", "1200", C)])

    def test_groups_descend(self):
        # 2 x 10^6 + 300 x 10^3 = 2300000; 2000 + 5 = 2005
        self.assertEqual(en("two million three hundred thousand"),
                         [("two million three hundred thousand", "2300000", C)])
        self.assertEqual(en("two thousand and five"), [("two thousand and five", "2005", C)])
        # a second group of the same scale starts a new number
        self.assertEqual(en("ten thousand two thousand"), [("ten thousand", "10000", C), ("two thousand", "2000", C)])
        self.assertEqual(en("two hundred million ten million"),
                         [("two hundred million", "200000000", C), ("ten million", "10000000", C)])

    def test_a_count_belongs_to_the_multiplier_after_it(self):
        self.assertEqual(en("one hundred and two hundred"),
                         [("one hundred", "100", C), ("two hundred", "200", C)])

    def test_a_cardinal_counts_a_larger_scale_noun(self):
        # (2000 + 500) x 10^6; 1000 x 10^6; 10000 x 10^6
        self.assertEqual(en("two thousand five hundred million"),
                         [("two thousand five hundred million", "2500000000", C)])
        self.assertEqual(en("a thousand million"), [("a thousand million", "1000000000", C)])
        self.assertEqual(en("ten thousand million"), [("ten thousand million", "10000000000", C)])

    def test_only_a_cardinal_with_thousand_counts_a_larger_scale_noun(self):
        self.assertEqual(en("between two million and three billion dollars"),
                         [("two million", "2000000", C), ("three billion", "3000000000", C)])
        self.assertEqual(en("one million two billion"),
                         [("one million", "1000000", C), ("two billion", "2000000000", C)])

    def test_a_group_fits_below_the_digits_of_the_count_before_it(self):
        # 2500 x 10^6 leaves eight zeros; 600 x 10^6 has nine digits
        self.assertEqual(en("two thousand five hundred million and six hundred million"),
                         [("two thousand five hundred million", "2500000000", C),
                          ("six hundred million", "600000000", C)])
        # 2 x 10^6 leaves six zeros; 1500 x 10^3 has seven digits
        self.assertEqual(en("two million fifteen hundred thousand"),
                         [("two million", "2000000", C), ("fifteen hundred thousand", "1500000", C)])
        self.assertEqual(en("one million and fifteen hundred thousand"),
                         [("one million", "1000000", C), ("fifteen hundred thousand", "1500000", C)])

    def test_a_count_of_several_words_after_a_group_starts_a_new_number(self):
        # 10^9; 2500 x 10^6
        self.assertEqual(en("between one billion and two thousand five hundred million"),
                         [("one billion", "1000000000", C), ("two thousand five hundred million", "2500000000", C)])

    def test_a_count_below_a_thousand_belongs_to_the_scale_word_after_it(self):
        # 10^6; 25 x 10^6
        self.assertEqual(en("between one million and twenty-five million dollars"),
                         [("one million", "1000000", C), ("twenty-five million", "25000000", C)])
        # 2 x 10^6; 150 x 10^6
        self.assertEqual(en("between two million and one hundred and fifty million"),
                         [("two million", "2000000", C), ("one hundred and fifty million", "150000000", C)])
        # with no range cue too
        self.assertEqual(en("two million and one hundred and fifty million"),
                         [("two million", "2000000", C), ("one hundred and fifty million", "150000000", C)])

    def test_a_unit_after_thousand_and_counts_the_larger_noun_alone(self):
        # 500 x 1000; 2 x 10^6. English has "billion", so nobody counts 500002 million
        self.assertEqual(en("five hundred thousand and two million"),
                         [("five hundred thousand", "500000", C), ("two million", "2000000", C)])

    def test_and_after_thousand_takes_only_a_last_group_below_a_hundred(self):
        # "two thousand and five hundred" is no count of "million": 2000 and
        # 500 x 10^6
        self.assertEqual(en("two thousand and five hundred million"),
                         [("two thousand", "2000", C), ("five hundred million", "500000000", C)])
        # (2000 + 50) x 10^6: a group below a hundred
        self.assertEqual(en("two thousand and fifty million"),
                         [("two thousand and fifty million", "2050000000", C)])
        self.assertEqual(en("two thousand and one million"),
                         [("two thousand", "2000", C), ("one million", "1000000", C)])

    def test_two_numbers_split_where_the_fewest_digits_are(self):
        # 2000 and 150 x 1000 tie with 2100 and 50 x 1000 on significant
        # digits (1 + 2 = 2 + 1); a split inside "one hundred and fifty"
        # wins only with fewer digits
        self.assertEqual(en("two thousand and one hundred and fifty thousand"),
                         [("two thousand", "2000", C), ("one hundred and fifty thousand", "150000", C)])
        # 10^9 and 1500 x 10^6: 1 + 2 = 3, against 1000001000 and 500 x 10^6: 7 + 1 = 8
        self.assertEqual(en("one thousand million and one thousand five hundred million"),
                         [("one thousand million", "1" + "0" * 9, C),
                          ("one thousand five hundred million", "15" + "0" * 8, C)])
        # A split keeps the words of the second number: "one thousand and
        # five hundred" is no count of "million", so 10^9 + 1000 and 500 x 10^6
        self.assertEqual(en("a thousand million and one thousand and five hundred million"),
                         [("a thousand million and one thousand", "1000001000", C),
                          ("five hundred million", "500000000", C)])

    def test_a_joiner_at_the_end_of_the_words_splits_nothing(self):
        self.assertEqual(en("between two and"), [("two", "2", C)])
        self.assertEqual(en("between -1 and"), [("-1", "-1", C)])
        # digits glued to a word are dropped, so "and20" leaves a final joiner
        self.assertEqual(en("between 15 and20"), [("15", "15", C)])

    def test_a_scale_word_keeps_the_singular_after_a_count(self):
        self.assertEqual(en("two million"), [("two million", "2000000", C)])
        # (1000 + 11) x 10^6
        self.assertEqual(en("one thousand and eleven million"),
                         [("one thousand and eleven million", "1011000000", C)])
        self.assertEqual(en("one thousand and one million"),
                         [("one thousand", "1000", C), ("one million", "1000000", C)])

    def test_the_first_number_takes_a_plain_group_before_a_compound_count(self):
        # 10^6 + 500 x 1000 = 1500000; 2 x 10^6
        self.assertEqual(en("one million five hundred thousand and two million"),
                         [("one million five hundred thousand", "1500000", C), ("two million", "2000000", C)])

    def test_a_range_cue_ends_the_first_number_at_the_range_joiner(self):
        # 500 x 1000; 2 x 10^6
        self.assertEqual(en("between five hundred thousand and two million"),
                         [("five hundred thousand", "500000", C), ("two million", "2000000", C)])
        # 10^6 + 200 x 1000 = 1200000; 2 x 10^6
        self.assertEqual(en("between one million two hundred thousand and two million"),
                         [("one million two hundred thousand", "1200000", C), ("two million", "2000000", C)])
        # 2000 and 150000 tie with 2100 and 50000 on significant digits; a
        # split inside "one hundred and fifty" wins only with fewer digits
        self.assertEqual(en("between two thousand and one hundred and fifty thousand"),
                         [("two thousand", "2000", C), ("one hundred and fifty thousand", "150000", C)])

    def test_a_group_that_counts_the_scale_word_after_it_starts_a_new_number(self):
        # "two million" counts "billion", so it does not join "one trillion";
        # the reading of "two million billion" is plan open question 6
        self.assertEqual(en("one trillion two million billion")[0], ("one trillion", "1000000000000", C))

    def test_a_scale_noun_after_a_group_starts_a_new_number(self):
        # 2000 x 10^6; 3000 x 10^6
        self.assertEqual(en("two thousand million and three thousand million"),
                         [("two thousand million", "2000000000", C), ("three thousand million", "3000000000", C)])

    def test_an_ordinal_scale_word_names_the_scale(self):
        mentions = tag_numbers("the billionth visitor", "en")
        self.assertEqual([(m.value, m.kind.value, m.number_scale) for m in mentions],
                         [("1" + "0" * 9, O, Scale.SHORT)])

    def test_a_scale_noun_needs_a_count(self):
        self.assertEqual(en("a million"), [("a million", "1000000", C)])
        self.assertEqual(en("the million"), [])
        self.assertEqual(en("hundred"), [])

    def test_a_plural_with_no_count_is_no_number(self):
        for text in ("millions of people", "thousands of years", "hundreds of birds", "dozens of eggs"):
            with self.subTest(text=text):
                self.assertEqual(en(text), [])

    def test_the_short_scale_and_the_long_scale(self):
        self.assertEqual(en("a billion")[0][1], "1" + "0" * 9)
        self.assertEqual(en("a billion", scale="long")[0][1], "1" + "0" * 12)
        # short scale: 10^(3 x 10 + 3)
        self.assertEqual(en("a decillion")[0][1], "1" + "0" * 33)

    def test_a_billion_class_word_names_the_scale_of_its_value(self):
        mentions = tag_numbers("one billion", "en")
        self.assertEqual([(m.value, m.number_scale) for m in mentions], [("1" + "0" * 9, Scale.SHORT)])
        mentions = tag_numbers("one billion", "en", scale=Scale.LONG)
        self.assertEqual([(m.value, m.number_scale) for m in mentions], [("1" + "0" * 12, Scale.LONG)])

    def test_a_value_that_is_the_same_in_both_scales_has_no_scale(self):
        for text in ("a million", "two thousand", "1,000,000,000", "a thousand million"):
            with self.subTest(text=text):
                self.assertEqual([(m.text, m.number_scale) for m in tag_numbers(text, "en")],
                                 [(text, None)])

    def test_a_centillion(self):
        # short scale 10^(3 x 100 + 3)
        self.assertEqual(en("a centillion")[0][1], "1" + "0" * 303)

    def test_an_en_region_tag_reads_en(self):
        self.assertEqual(read("twenty-one", "en-US"), [("twenty-one", "21", C)])


    def test_a_last_round_group_joins_with_or_without_and(self):
        # English "and" before the last group is optional (Cambridge
        # Dictionary, "Numbers"): 1000 + 200, 1000 + 2, 2000000 + 500000
        self.assertEqual(en("one thousand two hundred"), [("one thousand two hundred", "1200", C)])
        self.assertEqual(en("one thousand two"), [("one thousand two", "1002", C)])
        self.assertEqual(en("one thousand and two"), [("one thousand and two", "1002", C)])
        self.assertEqual(en("two million five hundred thousand"),
                         [("two million five hundred thousand", "2500000", C)])

    def test_a_comma_links_a_class_of_a_hundred_or_more(self):
        # 2 x 10^6 + 300 x 10^3 = 2300000; before a group below a hundred the
        # comma ends the number
        self.assertEqual(en("two million, three hundred thousand"), [("two million, three hundred thousand", "2300000", C)])
        self.assertEqual(en("one thousand, nine hundred"), [("one thousand, nine hundred", "1900", C)])
        self.assertEqual(en("two thousand, five"), [("two thousand", "2000", C), ("five", "5", C)])
        self.assertEqual(en("five million, three million"), [("five million", "5000000", C), ("three million", "3000000", C)])
        # the class after the comma is smaller than the one before it
        self.assertEqual(en("two thousand, million people"), [("two thousand", "2000", C)])

class TestCollectivesAndHalves(unittest.TestCase):
    def test_a_dozen_after_thousand_counts_the_whole_cardinal(self):
        # 1024 x 12 = 12288; 1002 x 12 = 12024; 3000 x 12 = 36000
        self.assertEqual(en("one thousand twenty-four dozen"), [("one thousand twenty-four dozen", "12288", C)])
        self.assertEqual(en("one thousand and two dozen"), [("one thousand and two dozen", "12024", C)])
        self.assertEqual(en("three thousand dozen"), [("three thousand dozen", "36000", C)])

    def test_a_dozen_after_million_counts_only_the_class_after_it(self):
        # 10^6 + 300000 x 12 = 4600000; 10^6 + 2 x 12 = 1000024
        self.assertEqual(en("one million three hundred thousand dozen"),
                         [("one million three hundred thousand dozen", "4600000", C)])
        self.assertEqual(en("one million and two dozen"), [("one million and two dozen", "1000024", C)])

    def test_a_portuguese_thousand_noun_still_closes_its_group(self):
        # pt requires the joiner, so "milhar" closes its group as "milhão"
        # does: 2 x 1000 + 2 x 12 = 2024; "dúzias" with no joiner counts
        # nothing after "milhares"
        self.assertEqual(read("dois milhares e duas dúzias", "pt-PT"), [("dois milhares e duas dúzias", "2024", C)])
        self.assertEqual(read("quatorze milhares dúzias", "pt-PT"), [("quatorze milhares", "14000", C)])

    def test_dozen(self):
        # 12; 2 x 12 = 24
        self.assertEqual(en("a dozen eggs"), [("a dozen", "12", C)])
        self.assertEqual(en("two dozen"), [("two dozen", "24", C)])

    def test_half_a_dozen_and_a_dozen_and_a_half(self):
        # 12 / 2 = 6; 12 + 6 = 18
        self.assertEqual(en("half a dozen"), [("half a dozen", "6", C)])
        self.assertEqual(en("a dozen and a half"), [("a dozen and a half", "18", C)])

    def test_score_takes_an_addend(self):
        # 4 x 20 + 7 = 87
        self.assertEqual(en("four score and seven years ago"), [("four score and seven", "87", C)])

    def test_a_half_after_a_scale_noun_is_half_the_noun(self):
        # 10^6 + 10^6 / 2 = 1500000
        self.assertEqual(en("a million and a half"), [("a million and a half", "1500000", C)])

    def test_a_whole_and_a_half_counts_a_scale(self):
        # 2.5 x 10^6 = 2500000
        self.assertEqual(en("two and a half million"), [("two and a half million", "2500000", C)])

    def test_the_conway_guy_names_below_a_centillion_are_scale_words(self):
        # (rank, short-scale zeros 3 x rank + 3, long-scale zeros 6 x rank)
        for text, rank in (("quadragintillion", 40), ("unquadragintillion", 41), ("novenquadragintillion", 49),
                           ("quinquagintillion", 50), ("novenonagintillion", 99), ("uncentillion", 101),
                           ("trestrigintillion", 33), ("sexagintillion", 60)):
            with self.subTest(text=text):
                self.assertEqual(en(f"one {text}"), [(f"one {text}", "1" + "0" * (3 * rank + 3), C)])
                self.assertEqual(en(f"one {text}", scale=Scale.LONG), [(f"one {text}", "1" + "0" * (6 * rank), C)])

    def test_a_plural_conway_guy_name_takes_a_count(self):
        # 2 x 10^183
        self.assertEqual(en("two sexagintillions"), [("two sexagintillions", "2" + "0" * 183, C)])

    def test_a_googol_is_ten_to_the_hundredth(self):
        # 1 followed by 100 zeros; 2 followed by 100 zeros; 300 x 10^100
        self.assertEqual(en("one googol"), [("one googol", "1" + "0" * 100, C)])
        self.assertEqual(en("a googol"), [("a googol", "1" + "0" * 100, C)])
        self.assertEqual(en("two googols"), [("two googols", "2" + "0" * 100, C)])
        self.assertEqual(en("three hundred googol"), [("three hundred googol", "3" + "0" * 102, C)])

    def test_a_googol_alone_names_no_number(self):
        # as "million" alone names none
        self.assertEqual(en("googol"), [])
        self.assertEqual(en("googols"), [])

    def test_digits_and_a_half_count_a_scale(self):
        # 2.5 x 10^6 = 2500000; 12.5 x 10^3 = 12500; 3.5 x 10^6 = 3500000
        self.assertEqual(en("2 and a half million"), [("2 and a half million", "2500000", C)])
        self.assertEqual(en("12 and a half thousand"), [("12 and a half thousand", "12500", C)])
        self.assertEqual(en("it cost 3 and a half million dollars"),
                         [("3 and a half million", "3500000", C)])

    def test_a_decimal_before_a_half_is_its_own_number(self):
        # 2.5 and 10^6 / 2
        self.assertEqual(en("2.5 and a half million"), [("2.5", "2.5", D), ("a half million", "500000", C)])

    def test_a_zero_before_a_half_adds_no_scale(self):
        # 0 + 1/2
        self.assertEqual(en("0 and a half million"), [("0 and a half", "0.5", F)])

    def test_a_year_before_a_bound_half_stays_its_own_number(self):
        # 2023, then 10^6 / 2: the half of ru, uk and id needs no joiner, so it is no half of the year
        self.assertEqual(read("В 2023 полмиллиона человек уехали из страны.", "ru"),
                         [("2023", "2023", C), ("полмиллиона", "500000", C)])
        self.assertEqual(read("Pada tahun 2023 setengah juta orang", "id"),
                         [("2023", "2023", C), ("setengah juta", "500000", C)])
        self.assertEqual(read("У 2023 півмільйона людей виїхали.", "uk"),
                         [("2023", "2023", C), ("півмільйона", "500000", C)])

    def test_digits_and_a_half_without_a_scale_stay_a_fraction(self):
        self.assertEqual(en("2 and a half"), [("2 and a half", "2.5", F)])

    def test_a_whole_and_a_half(self):
        self.assertEqual(en("two and a half"), [("two and a half", "2.5", F)])

    def test_half_a_million(self):
        self.assertEqual(en("half a million"), [("half a million", "500000", C)])

    def test_an_article_before_a_half(self):
        # 10^6 / 2 = 500000; 12 / 2 = 6
        self.assertEqual(en("a half million"), [("a half million", "500000", C)])
        self.assertEqual(en("a half dozen eggs"), [("a half dozen", "6", C)])
        self.assertEqual(en("a half"), [("a half", "0.5", F)])


class TestFractions(unittest.TestCase):
    def test_numerator_and_denominator(self):
        self.assertEqual(en("a third"), [("a third", "1/3", F)])
        self.assertEqual(en("two thirds"), [("two thirds", "2/3", F)])
        self.assertEqual(en("three quarters"), [("three quarters", "0.75", F)])
        self.assertEqual(en("one hundredth"), [("one hundredth", "0.01", F)])

    def test_digits_count_the_parts_of_a_denominator(self):
        # 1/6; 3/4; 2/3; 1/2
        self.assertEqual(en("1 sixth"), [("1 sixth", "1/6", F)])
        self.assertEqual(en("3 quarters"), [("3 quarters", "0.75", F)])
        self.assertEqual(en("2 thirds of the cake"), [("2 thirds", "2/3", F)])
        self.assertEqual(en("1 half"), [("1 half", "0.5", F)])
        self.assertEqual(en("-1 sixth"), [("-1 sixth", "-1/6", F)])

    def test_digits_before_an_ordinal_word_stay_two_numbers(self):
        self.assertEqual(en("1 second"), [("1", "1", C), ("second", "2", O)])
        self.assertEqual(en("1.5 sixth"), [("1.5", "1.5", D), ("sixth", "6", O)])
        self.assertEqual(en("0 sixths"), [("0", "0", C)])

    def test_a_decimal_counts_the_parts_as_a_product(self):
        # 2.5 x 1/6 = 5/12, never the digits 25 over 6; 2.5 x 1/3 = 5/6
        self.assertEqual(en("2.5 sixths"), [("2.5 sixths", "5/12", F)])
        self.assertEqual(read("2,5 terços", "pt-PT"), [("2,5 terços", "5/6", F)])

    def test_digits_before_a_denominator_that_is_also_a_noun_stay_a_count(self):
        # "quartos" and "cuartos" are also rooms: three bedrooms, not 3/4
        for lang in ("pt-PT", "pt-BR"):
            with self.subTest(lang=lang):
                self.assertEqual(read("O apartamento tem 3 quartos e uma sala.", lang)[0], ("3", "3", C))
        self.assertEqual(read("Un piso de 3 cuartos", "es")[1], ("3", "3", C))
        self.assertEqual(read("2 quarti", "it")[0], ("2", "2", C))

    def test_a_count_equal_to_its_denominator_is_a_count_of_things(self):
        # 2/2 and 4/4 are one: in digits that is a count of places or parts
        self.assertEqual(read("Команда заняла 2 вторых места и 3 третьих места.", "ru"),
                         [("2", "2", C), ("вторых", "2", O), ("3", "3", C), ("третьих", "3", O)])
        self.assertEqual(read("Команда посіла 2 других місця.", "uk"), [("2", "2", C), ("других", "2", O)])
        self.assertEqual(read("2 drugie miejsca", "pl"), [("2", "2", C), ("drugie", "2", O)])
        self.assertEqual(en("the 4 quarters of the game"), [("4", "4", C)])
        self.assertEqual(en("2 halves"), [("2", "2", C)])
        # 3/2; 10/3; 2/3; 3/6 = 1/2
        self.assertEqual(en("3 halves"), [("3 halves", "1.5", F)])
        self.assertEqual(en("10 thirds"), [("10 thirds", "10/3", F)])
        self.assertEqual(read("2 terços", "pt-PT"), [("2 terços", "2/3", F)])
        self.assertEqual(read("3 sextos", "pt-PT"), [("3 sextos", "0.5", F)])

    def test_a_digit_after_a_slash_counts_no_parts(self):
        # 5 + 1/2 and 1 + 1/2: the slash fraction keeps its terms
        self.assertEqual(en("5 1/2 quarters")[0], ("5 1/2", "5.5", F))
        self.assertEqual(en("1 1/2 thirds")[0], ("1 1/2", "1.5", F))

    def test_a_spaced_slash_feeds_no_count(self):
        # no slash fraction forms with spaces, so the digit after it is a plain number
        self.assertEqual(en("1 / 2 quarters"), [("1", "1", C), ("2", "2", C)])
        self.assertEqual(en("5 1 / 2 quarters"), [("5", "5", C), ("1", "1", C), ("2", "2", C)])

    def test_a_digit_after_a_decimal_marker_counts_no_parts(self):
        # the 5 of "2 point 5" is a decimal digit, as in "2.5 sixths"
        self.assertEqual(en("2 point 5 quarters"), [("2", "2", C), ("5", "5", C)])
        self.assertEqual(read("2 vírgula 5 terços", "pt-PT"), [("2", "2", C), ("5", "5", C)])
        self.assertEqual(read("2 vírgula 5 terços", "pt-BR"), [("2", "2", C), ("5", "5", C)])
        self.assertEqual(read("2 coma 5 tercios", "es"), [("2", "2", C), ("5", "5", C)])

    def test_a_marker_word_with_no_number_before_it_is_a_noun(self):
        # "point" with no number before it is no decimal marker: 3/4 = 0.75
        self.assertEqual(en("At that point 3 quarters of the votes were counted."), [("3 quarters", "0.75", F)])
        self.assertEqual(en("point 3 quarters"), [("3 quarters", "0.75", F)])
        # a number right before the marker keeps the digit a decimal digit
        self.assertEqual(en("two point 5 quarters"), [("two", "2", C), ("5", "5", C)])

    def test_a_marker_word_at_the_end_leaves_a_first_digit_its_count(self):
        # short phrases: the digit is the first word, and the marker word at the
        # end is no decimal marker of it; 3/4 = 0.75, 2/3
        self.assertEqual(en("3 quarters of a percentage point"), [("3 quarters", "0.75", F)])
        self.assertEqual(en("It fell 3 quarters of a percentage point"), [("3 quarters", "0.75", F)])
        self.assertEqual(read("2 terços vêm antes da vírgula", "pt-PT"), [("2 terços", "2/3", F)])
        self.assertEqual(read("2 tercios del texto van antes de la coma", "es"), [("2 tercios", "2/3", F)])

    def test_digits_count_the_parts_in_portuguese_and_german(self):
        # 1/3; 2/6 = 1/3
        self.assertEqual(read("1 terço", "pt-PT"), [("1 terço", "1/3", F)])
        self.assertEqual(read("2 Sechstel", "de"), [("2 Sechstel", "1/3", F)])

    def test_a_billionth_is_one_part_of_a_billion(self):
        # short scale: 1 / 10^9 and 1 / 10^12; 3 / 10^9
        self.assertEqual(en("a billionth"), [("a billionth", "0.000000001", F)])
        self.assertEqual(en("a trillionth"), [("a trillionth", "0.000000000001", F)])
        self.assertEqual(en("three billionths"), [("three billionths", "0.000000003", F)])
        # long scale: a billion is 10^12 and a trillion is 10^18
        self.assertEqual(en("a billionth", scale=Scale.LONG), [("a billionth", "0.000000000001", F)])
        self.assertEqual(en("a trillionth", scale=Scale.LONG), [("a trillionth", "0.000000000000000001", F)])
        # a millionth is 10^-6 in both scales
        self.assertEqual(en("a millionth", scale=Scale.LONG), [("a millionth", "0.000001", F)])

    def test_a_billionth_states_the_scale_it_used(self):
        self.assertEqual(tag_numbers("three billionths", "en")[0].number_scale, Scale.SHORT)
        self.assertEqual(tag_numbers("three billionths", "en", scale=Scale.LONG)[0].number_scale, Scale.LONG)
        # a millionth is the same in both scales
        self.assertIsNone(tag_numbers("three millionths", "en")[0].number_scale)

    def test_the_billionth_is_an_ordinal(self):
        # the 10^9-th and the 10^12-th place
        self.assertEqual(en("the billionth customer"), [("billionth", "1000000000", O)])
        self.assertEqual(en("the billionth customer", scale=Scale.LONG), [("billionth", "1000000000000", O)])

    def test_a_fraction_of_a_collective_is_that_part_of_it(self):
        # 12 / 3 = 4; 3 x 12 / 4 = 9
        self.assertEqual(en("one third of a dozen"), [("one third of a dozen", "4", C)])
        self.assertEqual(en("three quarters of a dozen eggs"), [("three quarters of a dozen", "9", C)])

    def test_a_count_before_a_singular_ordinal_is_an_ordinal(self):
        # 20 + 3 = 23
        self.assertEqual(en("twenty third"), [("twenty third", "23", O)])


class TestCompoundDenominators(unittest.TestCase):
    """GPO Style Manual 6.38: "twenty-three thirtieths", "twenty-one thirty-seconds"."""

    def test_a_plural_compound_ordinal_after_a_count_names_its_parts(self):
        # 3/25 = 0.12; 21/32 = 0.65625; 23/30; 3/21 = 1/7; 3/22; 2/99
        self.assertEqual(en("three twenty-fifths"), [("three twenty-fifths", "0.12", F)])
        self.assertEqual(en("twenty-one thirty-seconds"), [("twenty-one thirty-seconds", "0.65625", F)])
        self.assertEqual(en("twenty-three thirtieths"), [("twenty-three thirtieths", "23/30", F)])
        self.assertEqual(en("three twenty-firsts"), [("three twenty-firsts", "1/7", F)])
        self.assertEqual(en("three twenty-seconds"), [("three twenty-seconds", "3/22", F)])
        self.assertEqual(en("two ninety-ninths"), [("two ninety-ninths", "2/99", F)])
        self.assertEqual(en("about three twenty-fifths of the vote"), [("three twenty-fifths", "0.12", F)])

    def test_a_ten_ordinal_is_a_denominator(self):
        # 1/30; 7/40 = 0.175
        self.assertEqual(en("one thirtieth"), [("one thirtieth", "1/30", F)])
        self.assertEqual(en("seven fortieths"), [("seven fortieths", "0.175", F)])

    def test_one_before_a_compound_ordinal_is_one_part_at_the_end(self):
        # 1/21; 1/25 = 0.04; 1/64 = 0.015625; 2 + 1/21 = 43/21
        self.assertEqual(en("one twenty-first"), [("one twenty-first", "1/21", F)])
        self.assertEqual(en("a twenty-first"), [("a twenty-first", "1/21", F)])
        self.assertEqual(en("I ate one sixty-fourth."), [("one sixty-fourth", "0.015625", F)])
        self.assertEqual(en("two and one twenty-first"), [("two and one twenty-first", "43/21", F)])

    def test_a_day_of_the_month_after_a_clock_hour_stays_a_day(self):
        # "one, the twenty-first of May": the hour 1 and the 21st; the 21st; the 25th
        self.assertEqual(en("at one twenty-first of May"), [("one", "1", C), ("twenty-first", "21", O)])
        self.assertEqual(en("one twenty-first of May"), [("one", "1", C), ("twenty-first", "21", O)])
        # "half" before "past" reads 0.5 as on dev; the day stays apart
        self.assertEqual(en("half past one twenty-first of May"),
                         [("half", "0.5", F), ("one", "1", C), ("twenty-first", "21", O)])

    def test_one_part_of_a_compound_ordinal_is_a_homograph(self):
        self.assertEqual(sure("one twenty-first", "en"), [("one twenty-first", "1/21", 0.4)])

    def test_an_ordinal_before_a_noun_stays_an_ordinal(self):
        # 21st; 64th
        self.assertEqual(en("the twenty-first day"), [("twenty-first", "21", O)])
        self.assertEqual(en("on the twenty-first of March"), [("twenty-first", "21", O)])
        self.assertEqual(en("one twenty-first century building"), [("one", "1", C), ("twenty-first", "21", O)])
        self.assertEqual(en("a twenty-first birthday party"), [("twenty-first", "21", O)])
        self.assertEqual(en("a sixty-fourth note"), [("sixty-fourth", "64", O)])

    def test_a_count_and_an_ordinal_with_no_part_sense_stay(self):
        # 1st and 21; 21st; 21st; 20 + 1/5 x 21 = 21/5 = 4.2
        self.assertEqual(en("the first twenty-one"), [("first", "1", O), ("twenty-one", "21", C)])
        self.assertEqual(en("twenty first"), [("twenty first", "21", O)])
        self.assertEqual(en("21st"), [("21st", "21", O)])
        self.assertEqual(en("twenty-one fifths"), [("twenty-one fifths", "4.2", F)])

    def test_a_plural_ordinal_reads_only_after_a_hyphen(self):
        self.assertEqual(en("fifths"), [])
        self.assertEqual(en("a few seconds later"), [])
        self.assertEqual(en("wait 30 seconds"), [("30", "30", C)])
        self.assertEqual(en("twenty seconds"), [("twenty", "20", C)])

    def test_a_count_of_hundreds_before_a_compound_ordinal_is_a_homograph(self):
        # 300/25 = 12 (or 3/125); 200/32 = 6.25 (or 2/132); a whole value reads as a cardinal, as "four halves"
        self.assertEqual(sure("three hundred twenty-fifths", "en"), [("three hundred twenty-fifths", "12", 0.4)])
        self.assertEqual(sure("two hundred thirty-seconds", "en"), [("two hundred thirty-seconds", "6.25", 0.4)])
        self.assertEqual(sure("one thousand twenty-fifths", "en"), [("one thousand twenty-fifths", "40", 0.4)])
        self.assertEqual(sure("three hundred twenty-fifths of the vote", "en"),
                         [("three hundred twenty-fifths", "12", 0.4)])
        # 21/32 = 0.65625: a count with no round last word stays sure
        self.assertEqual(sure("twenty-one thirtieths of an inch", "en"), [("twenty-one thirtieths", "0.7", 1.0)])

    def test_a_denominator_that_ends_in_seconds_is_a_homograph(self):
        # 3/22; 3/62; 21/32 = 0.65625; 5/32 = 0.15625
        self.assertEqual(sure("it took three twenty-seconds", "en"), [("three twenty-seconds", "3/22", 0.4)])
        self.assertEqual(sure("he ran three sixty-seconds laps", "en"), [("three sixty-seconds", "3/62", 0.4)])
        self.assertEqual(sure("twenty-one thirty-seconds", "en"), [("twenty-one thirty-seconds", "0.65625", 0.4)])
        self.assertEqual(sure("five thirty-seconds of an inch", "en"),
                         [("five thirty-seconds", "0.15625", 1.0)])
        self.assertEqual(sure("three twenty-fifths", "en"), [("three twenty-fifths", "0.12", 1.0)])


class TestDecimalCountOfParts(unittest.TestCase):
    def test_a_decimal_counts_the_parts_of_a_plural_part_word(self):
        # 2.5 x 1/3 = 5/6, a fraction; 2.5 x 1/100 = 0.025, a decimal
        self.assertEqual(en("two point five thirds"), [("two point five thirds", "5/6", F)])
        self.assertEqual(en("The gap was 2.5 hundredths."), [("2.5 hundredths", "0.025", D)])

    def test_a_word_that_is_no_part_word_leaves_the_decimal(self):
        self.assertEqual(en("1.5 seconds"), [("1.5", "1.5", D)])


class TestFractionOfAScale(unittest.TestCase):
    def test_a_fraction_of_a_scale_word_is_that_part_of_it(self):
        # 1/4 x 10^6 = 250000; 3/4 x 10^6 = 750000; 1/4 x 10^3 = 250
        self.assertEqual(en("a quarter of a million"), [("a quarter of a million", "250000", C)])
        self.assertEqual(en("three quarters of a million"), [("three quarters of a million", "750000", C)])
        self.assertEqual(en("a quarter of a thousand"), [("a quarter of a thousand", "250", C)])

    def test_a_part_that_is_no_whole_number_is_a_fraction_value(self):
        # 10^9 / 3 and 2 x 10^6 / 3
        self.assertEqual(en("a third of a billion"), [("a third of a billion", "1000000000/3", F)])
        self.assertEqual(en("two thirds of a million"), [("two thirds of a million", "2000000/3", F)])

    def test_the_number_ends_at_the_scale_word(self):
        self.assertEqual(en("He inherited a quarter of a million pounds."),
                         [("a quarter of a million", "250000", C)])

    def test_half_a_million_is_unchanged(self):
        self.assertEqual(en("half a million"), [("half a million", "500000", C)])

    def test_a_fraction_before_a_plural_or_a_count_stays_apart(self):
        self.assertEqual(en("a quarter of millions of people"), [("a quarter", "0.25", F)])
        self.assertEqual(en("a quarter of two million"), [("a quarter", "0.25", F), ("two million", "2000000", C)])

    def test_a_fraction_of_a_unit_that_is_no_scale_word_is_unchanged(self):
        self.assertEqual(en("a quarter of an hour"), [("a quarter", "0.25", F)])

    def test_a_scale_word_that_starts_a_longer_number_is_not_the_whole_part(self):
        # The grammar has no reading for a fraction of a compound number, so each
        # of these keeps the reading of two numbers: 1/4 and 10^9; 1/3 and 1200.
        self.assertEqual(en("a quarter of a thousand million"),
                         [("a quarter", "0.25", F), ("a thousand million", "1000000000", C)])
        self.assertEqual(en("a third of a thousand two hundred"),
                         [("a third", "1/3", F), ("a thousand two hundred", "1200", C)])
        # constructed short phrase: 1/4 and 1500000
        self.assertEqual(en("a quarter of a million and a half"),
                         [("a quarter", "0.25", F), ("a million and a half", "1500000", C)])

    def test_only_the_linker_word_joins_a_fraction_to_a_scale_word(self):
        self.assertEqual(en("a quarter in a million"), [("a quarter", "0.25", F), ("a million", "1000000", C)])


class TestOrdinals(unittest.TestCase):
    def test_only_the_last_word_is_ordinal(self):
        # 20 + 1 = 21; 100 + 1 = 101
        self.assertEqual(en("twenty-first"), [("twenty-first", "21", O)])
        self.assertEqual(en("one hundred and first"), [("one hundred and first", "101", O)])
        self.assertEqual(en("one hundred twenty-third"), [("one hundred twenty-third", "123", O)])

    def test_a_unit_ordinal_joins_a_ten_as_a_unit_does(self):
        # "ten" is below 21 and takes no unit; a ten and a unit take no "and"
        self.assertEqual(en("ten fifth"), [("ten", "10", C), ("fifth", "5", O)])
        self.assertEqual(en("forty and eighth"), [("forty", "40", C), ("eighth", "8", O)])
        self.assertEqual(en("forty eighth"), [("forty eighth", "48", O)])
        self.assertEqual(en("two thousand and fifth"), [("two thousand and fifth", "2005", O)])

    def test_the_makes_one_hundredth_an_ordinal(self):
        # after "the": 100th and 1000th; with no article: 1/100
        self.assertEqual(en("the one hundredth anniversary"), [("one hundredth", "100", O)])
        self.assertEqual(en("the one hundredth"), [("one hundredth", "100", O)])
        self.assertEqual(en("the one thousandth visitor"), [("one thousandth", "1000", O)])
        self.assertEqual(en("one hundredth of a dollar"), [("one hundredth", "0.01", F)])

    def test_an_ordinal_scale_word(self):
        # 2 x 100 = 200
        self.assertEqual(en("hundredth"), [("hundredth", "100", O)])
        self.assertEqual(en("two hundredth"), [("two hundredth", "200", O)])

    def test_an_ordinal_scale_word_multiplies_only_the_last_group(self):
        # 6000 + 2 x 100 = 6200; 1000 + 2 x 100 = 1200; 156000 + 2 x 100 = 156200
        self.assertEqual(en("six thousand two hundredth"), [("six thousand two hundredth", "6200", O)])
        self.assertEqual(en("one thousand two hundredth"), [("one thousand two hundredth", "1200", O)])
        self.assertEqual(en("one hundred fifty-six thousand two hundredth"),
                         [("one hundred fifty-six thousand two hundredth", "156200", O)])
        # 8 x 10^12 + 830 x 10^9 + 874 x 10^6 + 156 x 10^3 + 2 x 100
        text = "eight trillion eight hundred thirty billion eight hundred seventy-four million one hundred fifty-six thousand two hundredth"
        self.assertEqual(en(text), [(text, "8830874156200", O)])
        # 2000000 + 300 x 1000 = 2300000; 10^9 + 5 x 1000 = 1000005000
        self.assertEqual(en("two million three hundred thousandth"),
                         [("two million three hundred thousandth", "2300000", O)])
        self.assertEqual(en("one billion five thousandth"), [("one billion five thousandth", "1000005000", O)])
        # 10^9 + 200 x 10^6 = 1200000000; 3 x 10^12 + 4 x 10^6 = 3000004000000
        self.assertEqual(en("one billion two hundred millionth"),
                         [("one billion two hundred millionth", "1200000000", O)])
        self.assertEqual(en("three trillion four millionth"), [("three trillion four millionth", "3000004000000", O)])
        # one group: 200 x 1000 = 200000
        self.assertEqual(en("two hundred thousandth"), [("two hundred thousandth", "200000", O)])
        # 2 x 1000 does not fit below "one thousand": no reading of 3000
        self.assertEqual(en("one thousand two thousandth"),
                         [("one thousand two", "1002", C), ("thousandth", "1000", O)])

    def test_an_ordinal_cannot_fill_a_place_already_taken(self):
        self.assertEqual(en("twenty-one first"), [("twenty-one", "21", C), ("first", "1", O)])

    def test_digit_ordinals(self):
        self.assertEqual(en("the 21st and the 3rd"), [("21st", "21", O), ("3rd", "3", O)])

    def test_second_is_marked_ambiguous(self):
        # "second" is also a unit of time, so it gets a weak score
        mentions = tag_numbers("read the second chapter", "en")
        self.assertEqual([m.value for m in mentions], ["2"])
        self.assertLess(mentions[0].confidence, 0.5)


class TestDecimalsAndDigits(unittest.TestCase):
    def test_point(self):
        self.assertEqual(en("two point five"), [("two point five", "2.5", D)])
        self.assertEqual(en("zero point zero five"), [("zero point zero five", "0.05", D)])
        self.assertEqual(en("three point one four one six"), [("three point one four one six", "3.1416", D)])

    def test_a_multiplier_after_the_decimals_multiplies_the_decimal(self):
        # 1.2 x 100, as "one point two million" is 1.2 x 10^6
        self.assertEqual(en("one point two hundred"), [("one point two hundred", "120", C)])
        # 1.25 x 100
        self.assertEqual(en("one point two five hundred"), [("one point two five hundred", "125", C)])
        self.assertEqual(en("one point two million"), [("one point two million", "1200000", C)])

    def test_digits_around_a_spoken_point_are_one_decimal(self):
        # 2 + 5/10; 2.5 x 10^6; -(2 + 5/10)
        self.assertEqual(en("2 point 5"), [("2 point 5", "2.5", D)])
        self.assertEqual(en("two point 5"), [("two point 5", "2.5", D)])
        self.assertEqual(en("2 point five"), [("2 point five", "2.5", D)])
        self.assertEqual(en("2 point 5 million"), [("2 point 5 million", "2500000", C)])
        self.assertEqual(en("-2 point 5"), [("-2 point 5", "-2.5", D)])

    def test_a_point_with_no_digit_after_it_ends_the_number(self):
        self.assertEqual(en("2 point"), [("2", "2", C)])
        self.assertEqual(en("point 5"), [("5", "5", C)])
        self.assertEqual(en("2 point 5 5"), [("2 point 5", "2.5", D), ("5", "5", C)])
        # the digits after the point stand alone: no word joins them
        self.assertEqual(en("2 point 5 five"), [("2 point 5", "2.5", D), ("five", "5", C)])

    def test_a_decimal_in_digits_takes_no_second_point(self):
        self.assertEqual(en("2.5 point 5"), [("2.5", "2.5", D), ("5", "5", C)])
        self.assertEqual(read("2,5 vírgula 5", "pt-PT"), [("2,5", "2.5", D), ("5", "5", C)])

    def test_the_word_for_the_point_is_no_marker_where_a_comma_marks_decimals(self):
        # the comma marks the decimals: "o artigo 5 ponto 3" is article 5, item 3
        for lang in ("pt-PT", "pt-BR"):
            with self.subTest(lang=lang):
                self.assertEqual(read("o artigo 5 ponto 3", lang), [("5", "5", C), ("3", "3", C)])
                self.assertEqual(read("cinco ponto três", lang), [("cinco", "5", C), ("três", "3", C)])
        for text, lang in (("Artikel 5 Punkt 3", "de"), ("l'article 5 point 3", "fr-FR"),
                           ("articolo 5 punto 3", "it"), ("l'article 5 punt 3", "ca"),
                           ("o artigo 5 punto 3", "gl"), ("l artigo 5 ponto 3", "mwl"),
                           ("l artículu 5 puntu 3", "ast")):
            with self.subTest(lang=lang):
                self.assertEqual(read(text, lang), [("5", "5", C), ("3", "3", C)])

    def test_spanish_keeps_punto_as_a_decimal_marker(self):
        # Spanish writes either mark: 2 + 5/10; a section number is the known cost
        self.assertEqual(read("El valor es dos punto cinco.", "es"), [("dos punto cinco", "2.5", D)])
        self.assertEqual(read("el apartado 3 punto 2", "es"), [("3 punto 2", "3.2", D)])

    def test_digits_after_the_first_group_take_no_point(self):
        # "2 milhões e 500" is two numbers, so "2 milhões e 500 vírgula 5" is too
        self.assertEqual(en("2 million and 3 point 5"),
                         [("2 million", "2000000", C), ("3 point 5", "3.5", D)])
        self.assertEqual(read("2 milhões e 500 vírgula 5", "pt-PT"),
                         [("2 milhões", "2000000", C), ("500 vírgula 5", "500.5", D)])

    def test_oh_nought_and_o_after_point_are_the_digit_zero(self):
        # 1 + 05/100; 1 + 005/1000; 1 + 505/1000
        self.assertEqual(en("one point oh five"), [("one point oh five", "1.05", D)])
        self.assertEqual(en("one point o five"), [("one point o five", "1.05", D)])
        self.assertEqual(en("one point nought five"), [("one point nought five", "1.05", D)])
        self.assertEqual(en("one point oh oh five"), [("one point oh oh five", "1.005", D)])
        self.assertEqual(en("one point five oh five"), [("one point five oh five", "1.505", D)])
        # 2 + 0/10
        self.assertEqual(en("two point oh"), [("two point oh", "2", C)])

    def test_a_zero_digit_before_a_scale_word_keeps_the_decimal(self):
        # 1.50 x 10^6 = 1500000
        self.assertEqual(en("one point five oh million"), [("one point five oh million", "1500000", C)])

    def test_oh_is_no_digit_outside_the_decimals(self):
        self.assertEqual(en("oh five"), [("five", "5", C)])
        self.assertEqual(en("one oh five"), [("one", "1", C), ("five", "5", C)])

    def test_a_ten_and_its_unit_after_point_are_one_part(self):
        # 3 + 25/100 = 3.25, not 3.205
        self.assertEqual(en("three point twenty five"), [("three point twenty five", "3.25", D)])
        self.assertEqual(en("three point twenty-five"), [("three point twenty-five", "3.25", D)])
        self.assertEqual(en("zero point one two three"), [("zero point one two three", "0.123", D)])

    def test_a_long_decimal_reads_in_linear_time(self):
        # 16 pairs "twenty one" took 22 s when every split was a reading
        text = "three point" + " twenty one" * 16
        started = time.perf_counter()
        mentions = en(text)
        elapsed = time.perf_counter() - started
        self.assertEqual(mentions, [(text, "3." + "21" * 16, D)])
        self.assertLess(elapsed, 0.5)

    def test_digit_marks(self):
        self.assertEqual(en("1,000,000.5"), [("1,000,000.5", "1000000.5", D)])
        self.assertEqual(en("1.5"), [("1.5", "1.5", D)])
        self.assertEqual(en("1,5"), [])

    def test_a_lone_decimal_point_before_digits(self):
        self.assertEqual(en("about .5 percent"), [(".5", "0.5", D)])
        # the comma only groups digits
        self.assertEqual(en(",5"), [("5", "5", C)])
        self.assertEqual(en("about -.5 percent"), [("-.5", "-0.5", D)])

    def test_a_decimal_point_after_a_leading_zero(self):
        self.assertEqual(en("weighs 0.500 kg"), [("0.500", "0.5", D)])
        # the comma groups digits, and a group never follows a leading zero
        self.assertEqual(en("weighs 0,500 kg"), [])

    def test_a_whole_value_is_cardinal_even_with_a_decimal_point(self):
        self.assertEqual(en("two point zero"), [("two point zero", "2", C)])

    def test_digits_and_a_scale_word(self):
        self.assertEqual(en("3 million"), [("3 million", "3000000", C)])


class TestNonAsciiDigits(unittest.TestCase):
    def test_digits_of_other_scripts_are_no_number(self):
        for text in ("٣", "３", "१२", "1٣", "١٢٣٤"):
            with self.subTest(text=text):
                self.assertEqual(en(f"I have {text} apples"), [])


class TestMinusAndArticles(unittest.TestCase):
    def test_minus_words(self):
        self.assertEqual(en("minus five"), [("minus five", "-5", C)])
        self.assertEqual(en("negative two point five"), [("negative two point five", "-2.5", D)])

    def test_a_minus_word_with_no_number_after_it_is_no_number(self):
        for text in ("the temperature is negative", "that is negative, sadly", "minus"):
            with self.subTest(text=text):
                self.assertEqual(en(text), [])

    def test_an_article_alone_is_no_number(self):
        self.assertEqual(en("I have a dog"), [])

    def test_one_is_a_numeral(self):
        mentions = tag_numbers("one dog", "en")
        self.assertEqual([(m.value, m.confidence) for m in mentions], [("1", 1.0)])


class TestDigitDecimalTakesAMultiplier(unittest.TestCase):
    def test_a_digit_decimal_takes_hundred_as_the_word_decimal_does(self):
        # 2.5 x 100 = 250, as "two point five hundred" is
        self.assertEqual(en("two point five hundred"), [("two point five hundred", "250", C)])
        self.assertEqual(en("2 point 5 hundred"), [("2 point 5 hundred", "250", C)])
        self.assertEqual(en("2.5 hundred"), [("2.5 hundred", "250", C)])
        self.assertEqual(en("12.5 hundred"), [("12.5 hundred", "1250", C)])


class TestOpenIssues(unittest.TestCase):
    # Rows each open issue lists. The expected value is the issue's, worked out by hand.

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/228")
    def test_en_digit_groups_of_thousand_and_hundred(self):
        self.assertEqual(read("5 thousand 2 hundred", "en"), [("5 thousand 2 hundred", "5200", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/273")
    def test_en_digit_before_hundred(self):
        self.assertEqual(read("2 hundred", "en"), [("2 hundred", "200", C)])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/166")
@pytest.mark.parametrize("text, expected", [
    ('two point five million three hundred', [('two point five million three hundred', '2500300', C)]),
    ('one point five million two thousand', [('one point five million two thousand', '1502000', C)]),
])
def test_en_a_group_after_a_decimal_scale_adds(text, expected):
    # 2.5 x 1000000 + 300 = 2500300; 1.5 x 1000000 + 2000 = 1502000
    assert read(text, "en") == expected



class TestDecimalBeforeAPart(unittest.TestCase):
    def test_the_one_before_a_part_word_is_no_decimal_digit(self):
        # "one half" is 1/2 = 0.5, so the decimal is 3 + 5/10 = 3.5
        self.assertEqual(read("three point five one half", "en"),
                         [("three point five", "3.5", D), ("one half", "0.5", F)])
        # 3 + 1/10 = 3.1
        self.assertEqual(read("three point one", "en"), [("three point one", "3.1", D)])

    def test_a_first_one_after_the_point_is_a_decimal_before_a_half(self):
        self.assertEqual([v for _, v, _ in read("the rate stood at two point one half a year ago", "en")],
                         ["2.1", "0.5"])
        self.assertEqual([v for _, v, _ in read("prices rose zero point one half on half", "en")],
                         ["0.1", "0.5", "0.5"])

    def test_the_one_before_a_part_that_is_no_half_stays_a_decimal_digit(self):
        # growth of 0.1 per cent, one quarter compared with the quarter before: 0 + 1/10 = 0.1
        self.assertEqual(read("GDP grew zero point one quarter on quarter", "en"),
                         [("zero point one", "0.1", D)])


if __name__ == "__main__":
    unittest.main()


@pytest.mark.parametrize("text, values", [
    # OALD, «million»: "You say a, one, two, several, etc. million without a final ‘s’ on ‘million’"
    ("in 2020 millions of people lost their jobs", ["2020"]), ("In 1945 thousands of soldiers came home", ["1945"]),
    ("Since 2008 billions of dollars and trillions of yen", ["2008"]), ("By 2030 millions more will need care", ["2030"]),
    # the counted form, a group mark and a number that is no year keep the count: 2020 x 10^6, 12 x 10^6, 2500 x 10^6
    ("2020 million people", ["2020000000"]), ("2,020 millions", ["2020000000"]), ("12 millions", ["12000000"]),
    ("2500 millions", ["2500000000"]), ("in 2020 3 million people", ["2020", "3000000"]),
    # money is no year: 2000 x 10^6, 1200 x 10^6, 1500 x 10^6
    ("$2000 millions", ["2000000000"]), ("€1200 millions of debt", ["1200000000"]), ("USD 1500 millions", ["1500000000"]),
    ("$1500-2000 millions", ["1500", "2000000000"]), ("$20 in 2020 millions of people", ["20", "2020"]),
    ("a $5 fee in 2020 millions paid", ["5", "2020"])])
def test_a_year_before_a_plural_scale_noun_is_no_count(text, values):
    assert [m.value for m in tag_numbers(text, "en")] == values
