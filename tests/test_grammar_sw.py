"""Swahili grammar rules. Each expected value is worked out by hand in the comment beside it; sources are in
numtag/lexicon/sw.json."""
import unittest

import pytest

from numtag import numbers_to_digits, spell
from helpers import read, sure

C, O, D = "cardinal", "ordinal", "decimal"
ISSUE_985 = "https://github.com/TigreGotico/numtag/issues/985"

# CLDR 47 RBNF sw.xml, and the sums of the FSI Swahili Basic Course, unit 85
UNITS = ["sifuri", "moja", "mbili", "tatu", "nne", "tano", "sita", "saba", "nane", "tisa"]
TENS = ["kumi", "ishirini", "thelathini", "arobaini", "hamsini", "sitini", "sabini", "themanini", "tisini"]


def words(number: int) -> str:
    """The words of 0 to 100: the ten, «na», then the unit («ishirini na moja»)."""
    if number == 100:
        return "mia moja"
    if number < 10:
        return UNITS[number]
    return TENS[number // 10 - 1] + (" na " + UNITS[number % 10] if number % 10 else "")


def sw(text: str) -> list[tuple[str, str, str]]:
    return read(text, "sw")


class TestCounting(unittest.TestCase):
    def test_spell_counts_from_0_to_100_with_no_noun_class(self):
        self.assertEqual([words(n) for n in (0, 1, 2, 3, 11, 21, 99)],
                         ["sifuri", "moja", "mbili", "tatu", "kumi na moja", "ishirini na moja", "tisini na tisa"])
        for number in range(101):
            with self.subTest(number=number):
                self.assertEqual(spell(str(number), "sw", first=True)[0].text, words(number))

    def test_every_number_from_0_to_100_reads(self):
        for number in range(101):
            with self.subTest(text=words(number)):
                self.assertEqual(sw(words(number)), [(words(number), str(number), C)])

    def test_a_spoken_menu_goes_back_to_digits(self):
        self.assertEqual(numbers_to_digits("moja, pizza; mbili, tambi; tatu, supu", "sw"), "1, pizza; 2, tambi; 3, supu")

    def test_the_hundred_word_alone_is_100(self):
        self.assertEqual(sw("Tisini na kumi ni mia"), [("Tisini", "90", C), ("kumi", "10", C), ("mia", "100", C)])


class TestLargerNumbers(unittest.TestCase):
    # (value, the words that spell writes): each text is read by hand from the rules of scripts/cldr/sw.xml
    WRITTEN = [(101, "mia moja na moja"),                                    # 100 + 1
               (110, "mia moja na kumi"),                                    # 100 + 10
               (125, "mia moja na ishirini na tano"),                        # 100 + 20 + 5
               (200, "mia mbili"),                                           # 2 x 100
               (250, "mia mbili na hamsini"),                                # 200 + 50
               (750, "mia saba na hamsini"),                                 # 700 + 50
               (999, "mia tisa na tisini na tisa"),                          # 900 + 90 + 9
               (1000, "elfu moja"),                                          # 1 x 1000
               (1234, "elfu moja, mia mbili na thelathini na nne"),          # 1000 + 200 + 30 + 4
               (2000, "elfu mbili"),
               (3200, "elfu tatu, mia mbili"),                               # 3000 + 200
               (10000, "elfu kumi"),                                         # 10 x 1000
               (21000, "elfu ishirini na moja"),                             # 21 x 1000
               (9999, "elfu tisa, mia tisa na tisini na tisa"),              # 9000 + 900 + 90 + 9
               (1000000, "milioni moja"),
               (2000000, "milioni mbili"),
               (5003000, "milioni tano, elfu tatu")]                         # 5 x 10^6 + 3 x 1000
    # the writer puts a comma before a last part below 100, and the reader does not join it
    WRITTEN_WITH_A_COMMA = [(1001, "elfu moja, moja"),                       # 1000 + 1
                            (5005, "elfu tano, tano"),                       # 5000 + 5
                            (9009009, "milioni tisa, elfu tisa, tisa")]      # 9 x 10^6 + 9 x 1000 + 9
    # forms that a source prints and the writer does not write
    READ_ONLY = [(100, "mia"),
                 (125, "mia moja ishirini na tano"),                         # 100 + 20 + 5, with no «na» after the hundreds
                 (250, "mia mbili hamsini"),                                 # 200 + 50
                 (999, "mia tisa tisini na tisa"),                           # 900 + 90 + 9
                 (1001, "elfu moja na moja"),                                # 1000 + 1
                 (1100, "elfu moja na mia moja"),                            # 1000 + 100
                 (1230, "elfu moja mia mbili na thelathini"),                # 1000 + 200 + 30
                 (4500, "elfu nne na mia tano"),                             # 4 x 1000 + 5 x 100
                 (19340, "elfu kumi na tisa mia tatu na arobaini"),          # 19 x 1000 + 300 + 40
                 (24000, "elfu ishirini na wanne"),                          # 24 x 1000, for a noun of the class of «watu»
                 (61000, "elfu sitini na mmoja"),                            # 61 x 1000
                 (140000, "laki moja na elfu arobaini"),                     # 100000 + 40 x 1000
                 (500000, "laki tano")]                                      # 5 x 100000

    def test_spell_writes_twenty_larger_numbers(self):
        self.assertEqual(len(self.WRITTEN + self.WRITTEN_WITH_A_COMMA), 20)
        for value, text in self.WRITTEN + self.WRITTEN_WITH_A_COMMA:
            with self.subTest(value=value):
                self.assertEqual(spell(str(value), "sw", first=True)[0].text, text)

    def test_each_written_number_reads_back(self):
        for value, text in self.WRITTEN + self.READ_ONLY:
            with self.subTest(text=text):
                self.assertEqual(sw(text), [(text, str(value), C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_a_comma_before_a_last_part_below_100_reads_back(self):
        self.assertEqual([sw(text) for _, text in self.WRITTEN_WITH_A_COMMA],
                         [[(text, str(value), C)] for value, text in self.WRITTEN_WITH_A_COMMA])

    def test_digits_decimals_and_the_minus_word(self):
        self.assertEqual(sw("inafuata 999,999 na kutangulia 1,000,001"), [("999,999", "999999", C), ("1,000,001", "1000001", C)])
        self.assertEqual(sw("mita 2.5"), [("2.5", "2.5", D)])
        self.assertEqual(sw("tatu nukta tano"), [("tatu nukta tano", "3.5", D)])
        self.assertEqual(sw("kasoro tano"), [("kasoro tano", "-5", C)])


class TestAgreement(unittest.TestCase):
    def test_a_numeral_that_agrees_with_its_noun_reads(self):
        # the class of «watu», of «vitu», of «miti» and of «machungwa»
        forms = {"mmoja": 1, "wawili": 2, "watatu": 3, "wanne": 4, "watano": 5, "wanane": 8,
                 "kimoja": 1, "viwili": 2, "vitatu": 3, "vinne": 4, "vitano": 5, "vinane": 8,
                 "miwili": 2, "mitatu": 3, "minne": 4, "mitano": 5, "minane": 8,
                 "mawili": 2, "matatu": 3, "manne": 4, "matano": 5, "manane": 8}
        for form, value in forms.items():
            with self.subTest(form=form):
                self.assertEqual(sw(form), [(form, str(value), C)])

    def test_the_unit_of_a_larger_number_agrees(self):
        # 10 + 5; 20 + 5; 100 + 20 + 5; 10 + 3
        self.assertEqual(sw("vitabu kumi na vitano"), [("kumi na vitano", "15", C)])
        self.assertEqual(sw("vitabu ishirini na vitano"), [("ishirini na vitano", "25", C)])
        self.assertEqual(sw("vitabu mia moja na ishirini na vitano"), [("mia moja na ishirini na vitano", "125", C)])
        self.assertEqual(sw("Ana miaka kumi na mitatu sasa."), [("kumi na mitatu", "13", C)])

    def test_spell_writes_no_agreement(self):
        self.assertEqual(spell("2", "sw", first=True)[0].text, "mbili")


class TestOrdinals(unittest.TestCase):
    def test_kwanza_and_pili_after_the_particle(self):
        self.assertEqual(sw("Orofa ya pili ndio ofisi ya Balozi"), [("pili", "2", O)])
        self.assertEqual(sure("sehemu ya kwanza", "sw"), [("kwanza", "1", 1.0)])

    def test_a_cardinal_after_wa_cha_or_la(self):
        self.assertEqual(sw("mtu wa tatu"), [("wa tatu", "3", O)])
        self.assertEqual(sw("kiti cha tano"), [("cha tano", "5", O)])
        self.assertEqual(sw("darasa la saba"), [("la saba", "7", O)])
        self.assertEqual(sure("kundi la kwanza", "sw"), [("kwanza", "1", 1.0)])

    def test_ya_also_stands_before_a_cardinal(self):
        # "more than 4000", "between 5 and 10"
        self.assertEqual(sw("wanajeshi zaidi ya elfu nne"), [("elfu nne", "4000", C)])
        self.assertEqual(sw("kati ya 5 na 10"), [("5", "5", C), ("10", "10", C)])

    def test_kwanza_with_no_particle_is_also_an_adverb(self):
        self.assertEqual(sure("Ngoja niangalie kwanza.", "sw"), [("kwanza", "1", 0.4)])


class TestWordsNearANumber(unittest.TestCase):
    def test_a_number_inside_a_longer_word_is_no_number(self):
        for text in ("mashindano ya farasi", "mkutano", "ninatumia maziwa", "sabuni na maji", "kusita", "nasita", "pilipili"):
            with self.subTest(text=text):
                self.assertEqual(sw(text), [])

    def test_an_unknown_count_is_no_number(self):
        # "several hundred", "a few hundred", "hundreds", "thousands", "millions", "several thousand"
        for text in ("mia kadhaa", "watu mia chache", "mamia ya watu", "maelfu ya watu", "mamilioni ya watu", "elfu kadhaa",
                     "milioni kadhaa", "laki kadhaa", "makumi ya watu"):
            with self.subTest(text=text):
                self.assertEqual(sw(text), [])
        self.assertEqual(sw("watu mia"), [("mia", "100", C)])

    def test_the_older_tens(self):
        # 2 x 10; 4 x 10 + 1
        self.assertEqual(sw("makumi mawili"), [("makumi mawili", "20", C)])
        self.assertEqual(sw("makumi manne na moja"), [("makumi manne na moja", "41", C)])

    def test_two_tens_with_na_are_two_numbers(self):
        # 20 and 10, and no 30; 15 and 15
        self.assertEqual(sw("Ishirini na kumi ni thelathini"), [("Ishirini", "20", C), ("kumi", "10", C), ("thelathini", "30", C)])
        self.assertEqual(sw("Kumi na tano na kumi na tano ni thelathini"),
                         [("Kumi na tano", "15", C), ("kumi na tano", "15", C), ("thelathini", "30", C)])

    def test_two_units_with_na_are_two_numbers(self):
        self.assertEqual(sw("Tatu na moja ni nne"), [("Tatu", "3", C), ("moja", "1", C), ("nne", "4", C)])

    def test_moja_kwa_moja_is_straight_ahead(self):
        # the adverb «moja kwa moja»: neither word is sure
        self.assertEqual(sure("Nenda moja kwa moja tu.", "sw"), [("moja", "1", 0.4), ("moja", "1", 0.4)])
        self.assertEqual(sure("Ndiyo, kuna moja.", "sw"), [("moja", "1", 1.0)])


class TestFormsThatDoNotRead(unittest.TestCase):
    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_digits_after_a_scale_word(self):
        # 31 x 10^6
        self.assertEqual(sw("Ina idadi ya wakazi takriban milioni 31"), [("milioni 31", "31000000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_a_count_of_hundreds_after_elfu(self):
        # 200 x 1000
        self.assertEqual(sw("elfu mia mbili"), [("elfu mia mbili", "200000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_a_half_after_a_scale_word(self):
        # 6.5 x 100000
        self.assertEqual(sw("laki sita na nusu"), [("laki sita na nusu", "650000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_a_half_after_a_unit(self):
        # 1 + 1/2, in half past seven
        self.assertEqual(sw("saa moja na nusu asubuhi"), [("moja na nusu", "1.5", "fraction")])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_three_quarters(self):
        # 3 x 1/4
        self.assertEqual(sw("robo tatu"), [("robo tatu", "0.75", "fraction")])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_elfu_with_no_count_is_1000(self):
        self.assertEqual(sw("Miaka elfu inaitwa milenia"), [("elfu", "1000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_a_cardinal_after_ya_and_a_noun_is_an_ordinal(self):
        self.assertEqual(sw("nyumba ya nne"), [("ya nne", "4", O)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_usiku_wa_manane_is_the_dead_of_night(self):
        self.assertEqual(sw("usiku wa manane"), [])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_the_largest_number_of_the_writer_reads_back(self):
        # 10^18 - 1: each class has a count of hundreds
        text = spell("9" * 18, "sw", first=True)[0].text
        self.assertEqual(sw(text), [(text, "9" * 18, C)])
