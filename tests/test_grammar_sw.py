"""Swahili grammar rules. Each expected value is worked out by hand in the comment beside it; sources are in
numtag/lexicon/sw.json."""
import unittest

import pytest

from numtag import numbers_to_digits, spell, tag_numbers
from helpers import read, sure

C, O, D, F = "cardinal", "ordinal", "decimal", "fraction"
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
    # (value, the words that spell writes): each text is read by hand from the rules of scripts/cldr/sw.xml,
    # and «na» before a last part below 100 is the form of Wikipedia ya Kiswahili, "elfu mbili na sita (2006)"
    WRITTEN = [(101, "mia moja na moja"),                                    # 100 + 1
               (110, "mia moja na kumi"),                                    # 100 + 10
               (125, "mia moja na ishirini na tano"),                        # 100 + 20 + 5
               (200, "mia mbili"),                                           # 2 x 100
               (250, "mia mbili na hamsini"),                                # 200 + 50
               (750, "mia saba na hamsini"),                                 # 700 + 50
               (999, "mia tisa na tisini na tisa"),                          # 900 + 90 + 9
               (1000, "elfu moja"),                                          # 1 x 1000
               (1001, "elfu moja na moja"),                                  # 1000 + 1
               (2006, "elfu mbili na sita"),                                 # 2 x 1000 + 6
               (2011, "elfu mbili na kumi na moja"),                         # 2 x 1000 + 10 + 1
               (9099, "elfu tisa na tisini na tisa"),                        # 9 x 1000 + 90 + 9
               (1001001, "milioni moja, elfu moja na moja"),                 # 10^6 + 1000 + 1
               (1234, "elfu moja, mia mbili na thelathini na nne"),          # 1000 + 200 + 30 + 4
               (2000, "elfu mbili"),
               (1100, "elfu moja na mia moja"),                              # 1000 + 100
               (3200, "elfu tatu na mia mbili"),                             # 3000 + 200
               (4500, "elfu nne na mia tano"),                               # 4 x 1000 + 5 x 100
               (6500, "elfu sita na mia tano"),                              # 6 x 1000 + 5 x 100
               (9900, "elfu tisa na mia tisa"),                              # 9 x 1000 + 9 x 100
               (1101, "elfu moja, mia moja na moja"),                        # 1000 + 100 + 1
               (2999, "elfu mbili, mia tisa na tisini na tisa"),             # 2000 + 900 + 90 + 9
               (1002500, "milioni moja, elfu mbili na mia tano"),            # 10^6 + 2000 + 500
               (10500, "elfu kumi, mia tano"),                               # 10 x 1000 + 500
               (100500, "elfu mia moja, mia tano"),                          # 100 x 1000 + 500
               (10000, "elfu kumi"),                                         # 10 x 1000
               (21000, "elfu ishirini na moja"),                             # 21 x 1000
               (9999, "elfu tisa, mia tisa na tisini na tisa"),              # 9000 + 900 + 90 + 9
               (1000000, "milioni moja"),
               (2000000, "milioni mbili"),
               (5003000, "milioni tano, elfu tatu"),                         # 5 x 10^6 + 3 x 1000
               (100000, "elfu mia moja"),                                    # 100 x 1000
               (150000, "elfu mia moja na hamsini"),                         # 150 x 1000, and not 100000 + 50
               (999000, "elfu mia tisa na tisini na tisa"),                  # 999 x 1000
               (500200000, "milioni mia tano, elfu mia mbili"),              # 500 x 10^6 + 200 x 1000
               (12 * 10 ** 12, "trilioni kumi na mbili")]                    # 12 x 10^12
    # from 10000 the writer puts a comma before a last part below 100, and the reader does not join it
    WRITTEN_WITH_A_COMMA = [(10001, "elfu kumi, moja"),                      # 10 x 1000 + 1
                            (20005, "elfu ishirini, tano"),                  # 20 x 1000 + 5
                            (9000009, "milioni tisa, tisa")]                 # 9 x 10^6 + 9
    # forms that a source prints and the writer does not write
    READ_ONLY = [(100, "mia"),
                 (125, "mia moja ishirini na tano"),                         # 100 + 20 + 5, with no «na» after the hundreds
                 (250, "mia mbili hamsini"),                                 # 200 + 50
                 (999, "mia tisa tisini na tisa"),                           # 900 + 90 + 9
                 (1100, "elfu moja, mia moja"),                              # 1000 + 100
                 (1230, "elfu moja mia mbili na thelathini"),                # 1000 + 200 + 30
                 (4500, "elfu nne mia tano"),                                # 4 x 1000 + 5 x 100
                 (19340, "elfu kumi na tisa mia tatu na arobaini"),          # 19 x 1000 + 300 + 40
                 (24000, "elfu ishirini na wanne"),                          # 24 x 1000, for a noun of the class of «watu»
                 (61000, "elfu sitini na mmoja"),                            # 61 x 1000
                 (140000, "laki moja na elfu arobaini"),                     # 100000 + 40 x 1000
                 (500000, "laki tano"),                                      # 5 x 100000
                 (1000000, "laki kumi"),                                     # 10 x 100000
                 (250000, "laki mbili na elfu hamsini"),                     # 2 x 100000 + 50 x 1000
                 (31000000, "milioni 31"),                                   # 31 x 10^6
                 (50000, "elfu 50"),
                 (5003000, "milioni 5 na elfu 3"),                           # 5 x 10^6 + 3 x 1000
                 (10 ** 9, "milioni elfu moja"),                             # 1000 x 10^6
                 (10 ** 6, "elfu elfu"),                                     # 1000 x 1000
                 (1000, "elfu"),
                 (1001, "elfu na moja"),                                     # 1000 + 1
                 (2000, "alfu mbili"),
                 (500000, "mia tano elfu"),                                  # 500 x 1000: the scale word has no count after it
                 (12000, "kumi na mbili elfu")]                              # 12 x 1000

    def test_spell_writes_larger_numbers(self):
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
        self.assertEqual(sw("dola milioni 1.5"), [("milioni 1.5", "1500000", C)])                   # 1.5 x 10^6
        self.assertEqual(sw("bilioni 2.4"), [("bilioni 2.4", "2400000000", C)])                     # 2.4 x 10^9
        self.assertEqual(sw("elfu moja nukta tano"), [("elfu moja nukta tano", "1000.5", D)])       # as spell writes 1000.5

    def test_the_minus_words(self):
        self.assertEqual(sw("kasoro tano"), [("kasoro tano", "-5", C)])
        # the Arabic decimal separator at the end of the text is a point, so the text holds only the two words
        self.assertEqual([(m.text, m.value) for m in tag_numbers("kasoro ٣٫", "sw", native_digits=True)], [("kasoro ٣", "-3")])
        self.assertEqual(sw("joto ni hasi tano leo"), [("hasi tano", "-5", C)])
        # «kasoro» is also a defect: "the car has three defects", "two defects were found", "only one defect"
        for text, found, value in (("gari lina kasoro tatu", "tatu", "3"), ("kasoro mbili zilipatikana", "mbili", "2"),
                                   ("kasoro moja tu", "moja", "1")):
            with self.subTest(text=text):
                self.assertEqual(sw(text), [(found, value, C)])

    def test_a_scale_word_takes_the_count_beside_it_and_no_other(self):
        # two numbers: 10 people and 1000; 1984 and 5 x 10^6
        self.assertEqual(sw("watu kumi elfu moja"), [("kumi", "10", C), ("elfu moja", "1000", C)])
        self.assertEqual(sw("mwaka 1984 milioni 5"), [("1984", "1984", C), ("milioni 5", "5000000", C)])
        # 2 x 10^6 + 1000; 100000 and 50: a comma before a last part below 100 is a list
        self.assertEqual(sw("milioni mbili elfu"), [("milioni mbili elfu", "2001000", C)])
        self.assertEqual(sw("elfu mia moja, hamsini"), [("elfu mia moja", "100000", C), ("hamsini", "50", C)])
        # the scale words above «elfu» name no number alone
        for text in ("milioni ya watu", "bilioni", "alfu lela ulela"):
            with self.subTest(text=text):
                self.assertEqual(sw(text), [])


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

    def test_the_number_of_a_year_is_no_ordinal(self):
        # the years 1984 and 2000, and the third year
        self.assertEqual(sw("mwaka wa 1984"), [("1984", "1984", C)])
        self.assertEqual(sw("mwaka wa elfu mbili"), [("elfu mbili", "2000", C)])
        self.assertEqual(sw("mwaka wa tatu"), [("wa tatu", "3", O)])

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
        self.assertEqual(sw("Nenda moja kwa moja tu."), [])
        self.assertEqual(numbers_to_digits("moja kwa moja", "sw"), "moja kwa moja")
        self.assertEqual(sw("moja kwa kumi"), [("moja", "1", C), ("kumi", "10", C)])
        self.assertEqual(sure("Ndiyo, kuna moja.", "sw"), [("moja", "1", 1.0)])


    def test_usiku_wa_manane_is_the_dead_of_night(self):
        self.assertEqual(sw("usiku wa manane"), [])

    def test_a_half_after_a_number(self):
        # 6.5 x 100000; 5.5 x 1000; 1 + 1/2, and the clock time keeps its words
        self.assertEqual(sw("laki sita na nusu"), [("laki sita na nusu", "650000", C)])
        self.assertEqual(sw("elfu tano na nusu"), [("elfu tano na nusu", "5500", C)])
        self.assertEqual(sw("saa moja na nusu asubuhi"), [("moja na nusu", "1.5", "fraction")])
        self.assertEqual(numbers_to_digits("saa mbili na nusu", "sw"), "saa 2 na nusu")
        # "half": the word alone also starts a compound noun
        self.assertEqual(sure("nusu", "sw"), [("nusu", "0.5", 0.4)])

    def test_the_largest_number_of_the_writer_reads_back(self):
        # 10^18 - 1: each class has a count of hundreds
        text = spell("9" * 18, "sw", first=True)[0].text
        self.assertEqual(sw(text), [(text, "9" * 18, C)])


class TestPartNouns(unittest.TestCase):
    """University of Kansas, Kiswahili lesson 14, "Fractions [akisami]": the count follows the part."""

    def test_one_part_and_a_count_of_parts(self):
        for text, value in (("robo", "0.25"), ("robo moja", "0.25"), ("robo tatu", "0.75"), ("thuluthi mbili", "2/3"),
                            ("humusi nne", "0.8"), ("sudusi tano", "5/6"), ("subui mbili", "2/7"),
                            ("thumuni tatu", "0.375"), ("tusui nane", "8/9"), ("ushuri tisa", "0.9")):
            with self.subTest(text=text):
                self.assertEqual(sw(text), [(text, value, F)])

    def test_a_count_that_is_no_count_of_the_parts(self):
        self.assertEqual(sw("robo kumi"), [("robo", "0.25", F), ("kumi", "10", C)])

    def test_a_whole_number_and_a_part(self):
        self.assertEqual(sw("saa mbili na robo"), [("mbili na robo", "2.25", F)])             # 2 + 1/4
        self.assertEqual(sw("saa mbili na robo tatu"), [("mbili na robo tatu", "2.75", F)])   # 2 + 3/4
        # half of a scale word is half of its unit ("laki sita na nusu" is 650000), and so is a quarter
        self.assertEqual(sw("milioni mbili na robo"), [("milioni mbili na robo", "2250000", C)])

    def test_less_a_quarter(self):
        """Madan 1903, «Kasa»: "saa sita k. robo, a quarter to twelve o'clock (lit. six hours less a quarter)"."""
        self.assertEqual(sw("saa sita kasoro robo"), [("sita kasoro robo", "5.75", F)])       # 6 - 1/4
        self.assertEqual(sw("saa sita kasorobo"), [("sita kasorobo", "5.75", F)])
        self.assertEqual(sw("saa 4 kasoro robo"), [("4 kasoro robo", "3.75", F)])
        self.assertEqual(sw("milioni mbili kasoro robo"), [("milioni mbili kasoro robo", "1750000", C)])
        # "K. robo, three quarters (of a dollar)": the unit has no name, so the words give no number
        self.assertEqual(sw("kasoro robo"), [])

    def test_the_hours_keep_their_part_words_in_digits(self):
        self.assertEqual(numbers_to_digits("saa mbili na robo", "sw"), "saa 2 na robo")
        self.assertEqual(numbers_to_digits("saa nne kasoro robo", "sw"), "saa 4 kasoro robo")
        self.assertEqual(numbers_to_digits("Saa kumi na mbili kasoro robo", "sw"), "Saa 12 kasoro robo")
        self.assertEqual(numbers_to_digits("saa kumi na mbili  kasoro  robo", "sw"), "saa 12  kasoro  robo")
        self.assertEqual(numbers_to_digits("saa kumi na moja kasorobo", "sw"), "saa 11 kasorobo")
        self.assertEqual(numbers_to_digits("saa kumi na moja kasa robo", "sw"), "saa 11 kasa robo")
        self.assertEqual(numbers_to_digits("saa kumi na moja na robo", "sw"), "saa 11 na robo")

    def test_a_quarter_final_and_a_half_final_hold_no_number(self):
        """Wikipedia ya Kiswahili, «AFC Leopards»: "1994 - robo fainali"."""
        self.assertEqual(sw("alifikia robo fainali"), [])
        self.assertEqual(sw("nusu fainali"), [])


class TestOrdinalAfterYa(unittest.TestCase):

    def test_ya_after_a_noun_of_things_in_order(self):
        """Steere 1894: "The fourth house, nyumba ya 'nne.", "Ya tatu, third."."""
        self.assertEqual(sw("nyumba ya nne"), [("ya nne", "4", O)])
        self.assertEqual(sw("ya tatu"), [("ya tatu", "3", O)])
        self.assertEqual(sw("siku ya kumi na mbili"), [("ya kumi na mbili", "12", O)])
        self.assertEqual(sw("karne ya 18"), [("ya 18", "18", O)])
        self.assertEqual(sw("hii ni mara ya tatu"), [("ya tatu", "3", O)])
        self.assertEqual(sw("siku ya mia moja"), [("ya mia moja", "100", O)])

    def test_a_price_or_a_year_after_ya_is_a_cardinal(self):
        for text, number, value in (("nyumba ya milioni hamsini", "milioni hamsini", "50000000"),
                                    ("nyumba ya laki tano", "laki tano", "500000"),
                                    ("albamu ya 1994", "1994", "1994"), ("kanuni ya 2004", "2004", "2004")):
            with self.subTest(text=text):
                self.assertEqual(sw(text), [(number, value, C)])
        self.assertEqual(numbers_to_digits("Nilinunua nyumba ya milioni hamsini", "sw"), "Nilinunua nyumba ya 50000000")

    def test_a_number_after_another_word_and_ya_is_an_amount(self):
        """Steere 1919: "Between, katikati ya", "Over, juu ya (of place), zayidi ya"."""
        for before in ("zaidi ya", "zaidi kidogo ya", "pungufu ya", "takriban ya", "hadi ya", "baada ya", "noti ya",
                       "sarafu ya", "faini ya", "tiketi ya", "halijoto ya", "alama ya", "idadi ya"):
            with self.subTest(before=before):
                self.assertEqual(sw(f"{before} tano"), [("tano", "5", C)])
        self.assertEqual(sw("tiketi ya elfu mbili"), [("elfu mbili", "2000", C)])
        self.assertEqual(sw("kati ya tano na kumi"), [("tano", "5", C), ("kumi", "10", C)])

    def test_a_number_after_a_number_and_ya_is_no_ordinal(self):
        self.assertEqual(sw("asilimia 20 ya mia mbili"), [("20", "20", C), ("mia mbili", "200", C)])
        self.assertEqual(sw("mara mbili ya tano"), [("mbili", "2", C), ("tano", "5", C)])
        self.assertEqual(sw("nusu ya kumi"), [("nusu", "0.5", F), ("kumi", "10", C)])
        self.assertEqual(sw("robo ya nane"), [("robo", "0.25", F), ("nane", "8", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_an_average_is_an_amount(self):
        self.assertEqual(sw("wastani wa tano"), [("tano", "5", C)])

    def test_the_first_quarter_of_a_year(self):
        self.assertEqual(sure("Robo ya kwanza ya mwaka", "sw"), [("Robo", "0.25", 0.4), ("kwanza", "1", 1.0)])


class TestKenda(unittest.TestCase):
    def test_nine_beside_the_verb_he_has_gone(self):
        """Madan 1903: "Kenda, n. and a., nine.", "Kenda zake, he has gone away."."""
        self.assertEqual(sure("vitabu kenda", "sw"), [("kenda", "9", 0.4)])
        self.assertEqual(sw("kumi na kenda"), [("kumi na kenda", "19", C)])
        self.assertEqual(sw("Kenda zake nyumbani"), [])


class TestMaraMoja(unittest.TestCase):

    def test_once_and_at_once(self):
        """Steere 1919: "Mara moja, once, at once.": a count of times and an adverb, so the number is not sure."""
        for text in ("Dawa hii inywe mara moja kwa siku", "mara moja tu", "zaidi ya mara moja", "Njoo mara moja!"):
            with self.subTest(text=text):
                self.assertEqual(sure(text, "sw"), [("moja", "1", 0.4)])
        self.assertEqual(sw("mara moja au mbili"), [("moja", "1", C), ("mbili", "2", C)])

    def test_a_longer_count_of_times_is_a_number(self):
        self.assertEqual(sw("mara mbili"), [("mbili", "2", C)])
        self.assertEqual(sw("mara kumi na moja"), [("kumi na moja", "11", C)])
        self.assertEqual(sw("mara moja na nusu"), [("moja na nusu", "1.5", F)])


class TestFormsThatDoNotRead(unittest.TestCase):
    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_the_hundred_word_takes_a_count_in_digits(self):
        # 5 x 100, as «elfu 5» is 5 x 1000
        self.assertEqual(sw("mia 5"), [("mia 5", "500", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_985)
    def test_a_third_is_a_fraction(self):
        # 1/3, as CLDR writes it
        self.assertEqual(sw("moja wa tatu"), [("moja wa tatu", "1/3", "fraction")])
