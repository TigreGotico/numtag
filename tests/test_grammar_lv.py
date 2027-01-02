"""Latvian grammar rules. Each expected value is worked out by hand in the comment beside it; sources are in
numtag/lexicon/lv.json."""
import unittest

import pytest

from numtag import SpokenForm, UnsupportedFormError, numbers_to_digits, spell
from helpers import read, sure

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"
ISSUE_979 = "https://github.com/TigreGotico/numtag/issues/979"

# Kalnača and Lokmane 2021, section 2.3: the cardinals 0 to 20, and the tens with the stem of the unit before «desmit»
MASCULINE = ["nulle", "viens", "divi", "trīs", "četri", "pieci", "seši", "septiņi", "astoņi", "deviņi"]
FEMININE = ["nulle", "viena", "divas", "trīs", "četras", "piecas", "sešas", "septiņas", "astoņas", "deviņas"]
TEENS = ["desmit", "vienpadsmit", "divpadsmit", "trīspadsmit", "četrpadsmit", "piecpadsmit", "sešpadsmit", "septiņpadsmit",
         "astoņpadsmit", "deviņpadsmit"]
TENS = ["divdesmit", "trīsdesmit", "četrdesmit", "piecdesmit", "sešdesmit", "septiņdesmit", "astoņdesmit", "deviņdesmit"]


def words(number: int, units: list[str] = MASCULINE) -> str:
    """The words of 0 to 100: the ten, then the unit («divdesmit viens»)."""
    if number == 100:
        return "simt"
    if number < 10:
        return units[number]
    if number < 20:
        return TEENS[number - 10]
    return TENS[number // 10 - 2] + (" " + units[number % 10] if number % 10 else "")


def lv(text: str) -> list[tuple[str, str, str]]:
    return read(text, "lv")


class TestCounting(unittest.TestCase):
    def test_spell_counts_from_0_to_100_in_the_masculine_nominative(self):
        self.assertEqual([words(n) for n in (0, 1, 2, 3, 11, 21, 99)],
                         ["nulle", "viens", "divi", "trīs", "vienpadsmit", "divdesmit viens", "deviņdesmit deviņi"])
        for number in range(101):
            with self.subTest(number=number):
                self.assertEqual(spell(str(number), "lv", first=True)[0].text, words(number))

    def test_every_number_from_0_to_100_reads(self):
        for number in range(101):
            for units in (MASCULINE, FEMININE):
                with self.subTest(text=words(number, units)):
                    self.assertEqual(lv(words(number, units)), [(words(number, units), str(number), C)])

    def test_the_feminine_is_a_gender_of_spell(self):
        for number in range(101):
            with self.subTest(number=number):
                self.assertEqual(spell(str(number), "lv", gender="feminine", first=True)[0].text, words(number, FEMININE))

    def test_a_spoken_menu_goes_back_to_digits(self):
        self.assertEqual(numbers_to_digits("viens, pica; divi, makaroni; trīs, zupa", "lv"), "1, pica; 2, makaroni; 3, zupa")


class TestCaseForms(unittest.TestCase):
    def test_the_dative_of_a_teen(self):
        for value, word in enumerate(TEENS[1:], 11):
            with self.subTest(word=word):
                self.assertEqual(lv(f"līdz {word}iem"), [(f"{word}iem", str(value), C)])

    def test_the_singular_cases_of_nulle(self):
        for word in ("nullei", "nulli", "nullē"):
            with self.subTest(word=word):
                self.assertEqual(lv(word), [(word, "0", C)])

    def test_nulles_is_a_number_only_before_komats(self):
        # 0 + 5/10
        self.assertEqual(lv("nulles komats piecas"), [("nulles komats piecas", "0.5", D)])
        for text, numbers in (("Termometrs rādīja 25 grādus zem nulles.", [("25", "25", C)]),
                              ("divas nulles", [("divas", "2", C)]),
                              ("divas lielas nulles", [("divas", "2", C)]),
                              ("Skaitlim 1000 ir 3 nulles.", [("1000", "1000", C), ("3", "3", C)]),
                              ("trīs nulles punkta moduļi", [("trīs", "3", C)]),
                              ("simts nulles", [("simts", "100", C)]),
                              ("visas nulles", []), ("nulles punktu", []), ("nulles meridiānu", []),
                              ("Tika pieņemta nulles hipotēze.", []), ("nulles", [])):
            with self.subTest(text=text):
                self.assertEqual(lv(text), numbers)


class TestLargerNumbers(unittest.TestCase):
    # (value, the words that spell writes): each text is read by hand from the rules of scripts/cldr/lv.xml
    WRITTEN = [(101, "simt viens"),                                           # 100 + 1
               (228, "divsimt divdesmit astoņi"),                             # 200 + 20 + 8
               (953, "deviņsimt piecdesmit trīs"),                            # 900 + 50 + 3
               (1001, "tūkstoš viens"),                                       # 1000 + 1
               (1999, "tūkstoš deviņsimt deviņdesmit deviņi"),                # 1000 + 900 + 90 + 9
               (2345, "divtūkstoš trīssimt četrdesmit pieci"),                # 2000 + 300 + 40 + 5
               (8525, "astoņtūkstoš piecsimt divdesmit pieci"),               # 8000 + 500 + 20 + 5
               (10000, "desmit tūkstoši"),                                    # 10 x 1000
               (21000, "divdesmit viens tūkstotis"),                          # 21 x 1000
               (123456, "simt divdesmit trīs tūkstoši četrsimt piecdesmit seši"),  # 123 x 1000 + 400 + 50 + 6
               (200000, "divsimt tūkstoši"),                                  # 200 x 1000
               (1000000, "viens miljons"),
               (2000000, "divi miljoni"),
               (3500000, "trīs miljoni piecsimt tūkstoši"),                   # 3 x 10^6 + 500 x 1000
               (21000000, "divdesmit viens miljons"),                         # 21 x 10^6
               (1000000000, "viens miljards"),
               (5000000000, "pieci miljardi"),
               (1000000000000, "viens triljons"),
               (3000000000000, "trīs triljoni"),
               (1000000000000000, "viens kvadriljons")]
    # forms that a grammar prints and the writer does not write
    READ_ONLY = [(101, "simtu viens"),                                        # Kalnača and Lokmane 2021, p. 177
                 (215, "divi simti piecpadsmit"),                             # 2 x 100 + 15
                 (234, "divi simti trīsdesmit četri"),                        # 2 x 100 + 30 + 4
                 (1999, "tūkstoš deviņi simti deviņdesmit deviņi"),           # 1000 + 9 x 100 + 90 + 9
                 (5000, "pieci tūkstoši"),                                    # 5 x 1000
                 (5000, "piectūkstoš"),
                 (1000, "tūkstotis"),
                 (100, "simts")]

    def test_spell_writes_twenty_larger_numbers(self):
        self.assertEqual(len(self.WRITTEN), 20)
        for value, text in self.WRITTEN:
            with self.subTest(value=value):
                self.assertEqual(spell(str(value), "lv", first=True)[0].text, text)

    def test_each_written_number_reads_back(self):
        for value, text in self.WRITTEN + self.READ_ONLY:
            with self.subTest(text=text):
                self.assertEqual(lv(text), [(text, str(value), C)])

    def test_a_cardinal_reads_in_its_cases(self):
        # the dative, the accusative and the locative of 4; the genitive of 5; the dative of 3
        for form, value in (("četriem", "4"), ("četrus", "4"), ("četros", "4"), ("četrām", "4"), ("četrās", "4"),
                            ("piecu", "5"), ("trim", "3"), ("trijām", "3")):
            with self.subTest(form=form):
                self.assertEqual(lv(form), [(form, value, C)])
        # only the last word of a compound declines: 2 x 100 + 30 + 4
        self.assertEqual(lv("ar divi simti trīsdesmit četrām"), [("divi simti trīsdesmit četrām", "234", C)])

    def test_a_scale_noun_reads_in_its_cases(self):
        # 2 x 1000; 200 x 1000; 11 x 1000; 12 x 10^9
        self.assertEqual(lv("divus tūkstošus"), [("divus tūkstošus", "2000", C)])
        self.assertEqual(lv("ap divsimt tūkstošiem latviešu"), [("divsimt tūkstošiem", "200000", C)])
        self.assertEqual(lv("Pirms 11 tūkstošiem gadu"), [("11 tūkstošiem", "11000", C)])
        self.assertEqual(lv("12 miljardu ASV dolāru"), [("12 miljardu", "12000000000", C)])

    def test_a_plural_scale_noun_with_no_count_is_no_number(self):
        self.assertEqual(lv("Viņu taču ir tik daudz – vairāki tūkstoši, bet jūs – tikai četri."), [("četri", "4", C)])

    def test_an_unknown_count_of_a_scale_noun_is_no_number(self):
        # "several hundred", "a few million", "tens of thousands": no exact number
        for text in ("vairāku simtu cilvēku", "dažu simtu eiro", "pāris simtu", "vairāku miljonu eiro vērtībā", "daudzu miljonu",
                     "vairāku miljardu eiro", "desmitiem miljonu", "simtiem triljonu", "miljonu", "vairākos miljonos", "simtos",
                     "tūkstošos", "tūkstotī", "vairāku desmitu", "vairākos desmitos", "desmitiem"):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [])

    def test_a_count_before_a_genitive_a_locative_or_an_accusative(self):
        for text, value in (("vienu miljonu", 1_000_000), ("divu simtu", 200), ("piecu miljonu", 5_000_000),
                            ("divos simtos", 200), ("piecos miljonos", 5_000_000), ("divos tūkstošos", 2000),
                            ("vienā miljonā", 1_000_000), ("vienā tūkstotī", 1000), ("trijos miljardos", 3 * 10 ** 9)):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [(text, str(value), C)])

    def test_a_count_before_a_singular_noun(self):
        # 21 x 10^6; 21 x 1000; 1 x 100; 1 x 100; 1.5 x 100; 1000 + 1 x 100
        for text, value in (("divdesmit vienā miljonā", 21_000_000), ("divdesmit vienā tūkstotī", 21000), ("vienā simtā", 100),
                            ("viens simts", 100), ("pusotrs simts", 150), ("tūkstotis viens simts", 1100)):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [(text, str(value), C)])

    def test_the_accusative_singular_with_no_count_is_one(self):
        # 100; 100; 100 + 50; 100 + 50 + 2
        for text, found, value in (("samaksāja simtu eiro", "simtu", 100), ("vairāk nekā simtu", "simtu", 100),
                                   ("simtu piecdesmit eiro", "simtu piecdesmit", 150),
                                   ("maksāja simtu piecdesmit divus eiro", "simtu piecdesmit divus", 152)):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [(found, str(value), C)])

    def test_the_genitive_plural_after_an_unknown_count_is_no_number(self):
        for text in ("vairāku simtu", "dažu simtu eiro", "pāris simtu", "daudzu simtu", "desmitiem simtu", "vairāku simtu tūkstošu",
                     "vairāku miljonu", "daudzu miljonu", "daudz simtu"):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [])

    def test_a_time_phrase_after_miljonu_does_not_join(self):
        # "earned a million in one year / in the first year / in ten years", "several million within five years"
        for text, rest in (("nopelnīja miljonu vienā gadā", ("vienā", "1", C)), ("miljonu pirmajā gadā", ("pirmajā", "1", O)),
                           ("miljonu desmit gados", ("desmit", "10", C)), ("miljonu trīs gados", ("trīs", "3", C)),
                           ("vairāku miljonu piecu gadu laikā", ("piecu", "5", C))):
            with self.subTest(text=text):
                self.assertEqual([m for m in lv(text) if m[0] != "miljonu"], [rest])

    def test_a_part_of_a_number_after_miljonu_is_no_number(self):
        # 500000 is only a part of 1500000, and 200 x 10^6 of 1200000000
        for text in ("maksā miljonu piecsimt tūkstošu eiro", "miljardu divsimt miljonu", "miljonu desmit tūkstošu"):
            with self.subTest(text=text):
                self.assertNotIn(str(500000), [value for _, value, _ in lv(text)])
                self.assertEqual([m for m in lv(text) if m[0] != text], [])

    def test_a_time_phrase_after_simtu_does_not_join(self):
        # "paid a hundred in one day / on the first day / in two years"
        for text, rest in (("samaksāja simtu vienā dienā", ("vienā", "1", C)), ("simtu pirmajā dienā", ("pirmajā", "1", O)),
                           ("simtu divu gadu laikā", ("divu", "2", C)), ("simtu vienam cilvēkam", ("vienam", "1", C))):
            with self.subTest(text=text):
                self.assertEqual([m for m in lv(text) if m[0] != "simtu"], [rest])

    def test_a_count_before_desmiti(self):
        # 2 x 10; 3 x 10; 2 x 10 of the genitive; 5 x 10 + 3
        for text, value in (("divi desmiti", 20), ("trīs desmiti", 30), ("divu desmitu", 20), ("pieci desmiti trīs", 53)):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [(text, str(value), C)])

    def test_the_part_nouns(self):
        # 1/6; 5/8; 5/6; 3/4 in the locative; 1/4 in the accusative; 2/100
        for text, value in (("viena sestdaļa", "1/6"), ("piecas astotdaļas", "0.625"), ("piecas sestdaļas", "5/6"),
                            ("trijās ceturtdaļās", "0.75"), ("vienu ceturtdaļu", "0.25"), ("divas simtdaļas", "0.02"),
                            ("divu septītdaļu", "2/7")):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [(text, value, F)])

    def test_digits_decimals_and_the_minus_word(self):
        self.assertEqual(lv("gandrīz 10 000 sociālā riska ģimeņu"), [("10 000", "10000", C)])
        self.assertEqual(lv("Skaitlis 0,75"), [("0,75", "0.75", D)])
        self.assertEqual(lv("četri komats pieci"), [("četri komats pieci", "4.5", D)])
        self.assertEqual(lv("mīnus 15 grādi"), [("mīnus 15", "-15", C)])
        self.assertEqual(lv("mīnus pieci kilogrami"), [("mīnus pieci", "-5", C)])


class TestOrdinals(unittest.TestCase):
    def test_the_definite_ordinals_from_1_to_10(self):
        stems = ["pirm", "otr", "treš", "ceturt", "piekt", "sest", "septīt", "astot", "devīt", "desmit"]
        for value, stem in enumerate(stems, 1):
            for ending in ("ais", "ā", "ajam", "o", "ajā"):
                with self.subTest(form=stem + ending):
                    self.assertEqual(lv(stem + ending), [(stem + ending, str(value), O)])

    def test_only_the_last_word_of_an_ordinal_is_ordinal(self):
        # 30 + 5; 60 + 4; 1000 + 900 + 90 + 9
        self.assertEqual(lv("trīsdesmit piektais"), [("trīsdesmit piektais", "35", O)])
        self.assertEqual(lv("sešdesmit ceturtais"), [("sešdesmit ceturtais", "64", O)])
        self.assertEqual(lv("tūkstoš deviņi simti deviņdesmit devītais"),
                         [("tūkstoš deviņi simti deviņdesmit devītais", "1999", O)])

    def test_the_round_ordinals(self):
        self.assertEqual(lv("divdesmitais"), [("divdesmitais", "20", O)])
        self.assertEqual(lv("deviņdesmitais gads"), [("deviņdesmitais", "90", O)])
        self.assertEqual(lv("simtais"), [("simtais", "100", O)])
        self.assertEqual(lv("tūkstošais apmeklētājs"), [("tūkstošais", "1000", O)])
        self.assertEqual(lv("simtā diena"), [("simtā", "100", O)])

    def test_a_period_after_digits_makes_an_ordinal(self):
        self.assertEqual(lv("3. klase, 16. janvāris"), [("3", "3", O), ("16", "16", O)])
        self.assertEqual(lv("5 puķes, 27 galdi"), [("5", "5", C), ("27", "27", C)])


class TestWordsNearANumber(unittest.TestCase):
    def test_pirms_is_before_and_no_ordinal(self):
        self.assertEqual(lv("spuldzīte izdegusi pirms divām nedēļām"), [("divām", "2", C)])
        self.assertEqual(lv("piecas dienas pirms pirmizrādes"), [("piecas", "5", C)])

    def test_a_day_name_is_no_ordinal(self):
        self.assertEqual(lv("Starp pirmdienu un otrdienu gulējām divas stundas."), [("divas", "2", C)])

    def test_a_compound_noun_with_a_number_stem_is_no_number(self):
        for text in ("simtgade", "Šogad pilsēta svin simtgadi.", "desmitgade", "tūkstošgade", "Simtnieks", "vienība"):
            with self.subTest(text=text):
                self.assertEqual(lv(text), [])

    def test_viens_pats_is_alone(self):
        # «viens pats» is «alone»: the word is not sure
        self.assertEqual(sure("Viņš dzīvo viens pats.", "lv"), [("viens", "1", 0.4)])
        self.assertEqual(sure("viena pati", "lv"), [("viena", "1", 0.4)])
        self.assertEqual(sure("vienam pašam", "lv"), [("vienam", "1", 0.4)])
        self.assertEqual(sure("Man ir viens gads.", "lv"), [("viens", "1", 1.0)])

    def test_otrs_is_second_and_other(self):
        # the indefinite form is also «the other»
        self.assertEqual(sure("otrs cilvēks", "lv"), [("otrs", "2", 0.4)])
        self.assertEqual(sure("otrā māja", "lv"), [("otrā", "2", 1.0)])


class TestHalvesWithArPus(unittest.TestCase):
    """Krauze-Krūze and Kacare 1999, "Skaitļa vārdi": "divarpus, piecarpus", "divi ar pus, pieci ar pus"."""

    def test_the_two_words(self):
        self.assertEqual(lv("divi ar pus"), [("divi ar pus", "2.5", F)])                    # 2 + 1/2
        # Tēzaurs.lv, "biljons": "sešus ar pusi gadus ilgajā ceļojumā"
        self.assertEqual(lv("sešus ar pusi gadus"), [("sešus ar pusi", "6.5", F)])          # 6 + 1/2
        self.assertEqual(lv("2 ar pusi"), [("2 ar pusi", "2.5", F)])
        self.assertEqual(lv("pieci ar pusi miljoni"), [("pieci ar pusi miljoni", "5500000", C)])  # 5.5 x 10^6

    def test_the_compounds(self):
        stems = ("div", "trīs", "četr", "piec", "seš", "septiņ", "astoņ", "deviņ")
        for whole, stem in enumerate(stems, 2):
            with self.subTest(stem=stem):
                self.assertEqual(lv(f"{stem}arpus gadi"), [(f"{stem}arpus", f"{whole}.5", F)])

    def test_the_words_with_no_number_before_them(self):
        for text in ("strādā ar pus slodzi", "divi ar pusotru", "ar pusi"):
            with self.subTest(text=text):
                self.assertNotIn("2.5", [value for _, value, _ in lv(text)])


class TestFormsThatDoNotReadOrWrite(unittest.TestCase):
    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_a_decimal_with_commas_around_komats(self):
        # 4 + 5/10
        self.assertEqual(lv("četri, komats, pieci"), [("četri, komats, pieci", "4.5", D)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_a_mixed_number_with_vesels(self):
        # 1 + 3/4
        self.assertEqual(lv("viens vesels un trīs ceturtdaļas"), [("viens vesels un trīs ceturtdaļas", "1.75", F)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_the_ordinal_of_a_compound_thousand(self):
        self.assertEqual(lv("divtūkstošais"), [("divtūkstošais", "2000", O)])

    @pytest.mark.xfail(strict=True, raises=UnsupportedFormError, reason=ISSUE_979)
    def test_spell_writes_an_ordinal(self):
        self.assertEqual(spell("1", "lv", form=SpokenForm.ORDINAL, first=True)[0].text, "pirmais")

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_miljonu_before_a_smaller_scale_word(self):
        # 10^6 + 500 x 1000
        self.assertEqual(lv("miljonu piecsimt tūkstošu"), [("miljonu piecsimt tūkstošu", "1500000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_miljonu_before_a_longer_count_of_a_scale_word(self):
        # 10^6 + 250 x 1000
        self.assertEqual(lv("miljonu divsimt piecdesmit tūkstošu"), [("miljonu divsimt piecdesmit tūkstošu", "1250000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_miljonu_un_and_a_smaller_scale_word(self):
        # 10^6 + 500 x 1000
        self.assertEqual(lv("miljonu un piecsimt tūkstošu"), [("miljonu un piecsimt tūkstošu", "1500000", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_miljonu_before_a_time_phrase(self):
        # a million, in five years
        self.assertEqual(lv("nopelnīja miljonu piecos gados"), [("miljonu", "1000000", C), ("piecos", "5", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_vienu_miljonu_before_a_time_phrase(self):
        # 1 x 10^6, in five years
        self.assertEqual(lv("vienu miljonu piecos gados"), [("vienu miljonu", "1000000", C), ("piecos", "5", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_simtu_before_a_unit_in_another_case(self):
        # a hundred, within two years
        self.assertEqual(lv("simtu divu gadu laikā"), [("simtu", "100", C), ("divu", "2", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_simtu_before_a_count_of_days_with_no_ending(self):
        # a hundred, in three days
        self.assertEqual(lv("samaksāja simtu trīs dienās"), [("simtu", "100", C), ("trīs", "3", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_simtu_before_ten_days(self):
        # a hundred, in ten days
        self.assertEqual(lv("samaksāja simtu desmit dienās"), [("simtu", "100", C), ("desmit", "10", C)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason=ISSUE_979)
    def test_digits_before_simts(self):
        # 5 x 100
        self.assertEqual(lv("5 simts eiro"), [("5 simts", "500", C)])
