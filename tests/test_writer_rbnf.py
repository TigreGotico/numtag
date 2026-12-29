"""The writers of scripts/writer_rbnf.py spell what the ICU rules of their CLDR RBNF file give.

Each expected text comes from the rule text of scripts/cldr/<lang>.xml, read by hand with the rules of ICU.
The expected texts of a class that names a grammar come from that grammar.
"""
import unittest
from fractions import Fraction

import pytest

from numtag import (OutOfRangeError, SpokenForm, UnsupportedFormError, UnsupportedLanguageError, capabilities,
                    languages, spell, tag_numbers, writer_languages)

ZWSP = "​"


def first(value: str, lang: str, form: SpokenForm = SpokenForm.CARDINAL, gender: str | None = None) -> str:
    return spell(value, lang, form=form, gender=gender)[0].text


def texts(lang: str, values: list[str], **options) -> list[str]:
    return [spell(value, lang, **options)[0].text for value in values]


VALUES = ["0", "1", "2", "11", "21", "100", "101", "1000", "1001", "1000000"]


class TestKazakhDecimals(unittest.TestCase):
    """kk.xml %spellout-cardinal "x.x: ←← бүтін →%%fractions→;", %%fractions "10: оннан ←%spellout-cardinal←;",
    "100: жүзден ←%spellout-cardinal←;", "1000: мыңнан ←%spellout-cardinal←;", "1000000: миллионнан ←%spellout-cardinal←;"."""

    def test_the_power_of_ten_comes_before_the_count(self):
        # kaz-tili.kz has the same two forms: "нөл бүтін оннан бес" and "сексен төрт бүтін жүзден он үш"
        self.assertEqual(texts("kk", ["0.5", "84.13", "3.5", "3.14", "3.05", "2.125"]),
                         ["нөл бүтін оннан бес", "сексен төрт бүтін жүзден он үш", "үш бүтін оннан бес", "үш бүтін жүзден он төрт",
                          "үш бүтін жүзден бес", "екі бүтін мыңнан жүз жиырма бес"])

    def test_the_places_and_the_sign(self):
        self.assertEqual(texts("kk", ["3.14159", "-1.5", "2.0"]), ["үш бүтін мыңнан жүз қырық екі", "минус бір бүтін оннан бес", "екі"])
        self.assertEqual(first("0.000001", "kk"), "нөл бүтін миллионнан бір")
        # a whole number has no decimals to refuse; kk.xml %spellout-cardinal "2: екі;"
        self.assertEqual(texts("kk", ["2", "2.00", "-2"], decimals="digits"), ["екі", "екі", "минус екі"])
        with self.assertRaisesRegex(UnsupportedFormError, "^kk: no fraction form$"):
            spell("1/2", "kk", decimals="digits")
        self.assertEqual(texts("kk", ["3.14159"], places=1), ["үш бүтін оннан бір"])


class TestRollback(unittest.TestCase):
    def test_af_ordinal_of_an_even_hundred_takes_the_rule_before(self):
        # af.xml %spellout-ordinal "20: =%spellout-numbering=ste;" before "102: ←%spellout-numbering← honderd→%%ord-ste→;",
        # and %spellout-numbering "200: ←←honderd[ →→];"
        self.assertEqual(first("200", "af", SpokenForm.ORDINAL), "tweehonderdste")
        self.assertEqual(first("900", "af", SpokenForm.ORDINAL), "negehonderdste")

    def test_af_ordinal_past_an_even_hundred_keeps_the_rule(self):
        # %%ord-ste "1: ' en =%spellout-ordinal=;": the apostrophe keeps the space before "en"
        self.assertEqual(first("201", "af", SpokenForm.ORDINAL), "twee honderd en eerste")
        self.assertEqual(first("1000", "af", SpokenForm.ORDINAL), "een duisendste")

    def test_my_even_hundreds_and_thousands_take_the_rule_before(self):
        # my.xml %spellout-cardinal "100: ←←ရာ;" before "101: ←←ရာ့[→→];", "1000: ←←ထောင်;" before "1001: ←←ထောင့်[→→];"
        self.assertEqual(first("200", "my"), "နှစ်ရာ")
        self.assertEqual(first("2000", "my"), "နှစ်ထောင်")
        self.assertEqual(first("201", "my"), "နှစ်ရာ့တစ်")


class TestScriptAndRange(unittest.TestCase):
    def test_lo_writes_lao_words_for_the_thai_words_of_the_file(self):
        # lo.xml "0: ศูนย์;", "100: ←←​ร้อย[​→→];", %spellout-ordinal "0: ที่​=%spellout-cardinal=;"
        self.assertEqual(first("0", "lo"), "ສູນ")
        self.assertEqual(first("200", "lo"), f"ສອງ{ZWSP}ຮ້ອຍ")
        self.assertEqual(first("1", "lo", SpokenForm.ORDINAL), f"ທີ່{ZWSP}ໜຶ່ງ")

    def test_km_stops_below_its_digit_fallback(self):
        # km.xml %spellout-numbering "1000000000000: =#,##0=;"
        self.assertEqual(capabilities("km")["forms"]["cardinal"]["maximum"], "999999999999")
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000", "km")

    def test_a_writer_from_cldr_rbnf_writes_no_fraction(self):
        for lang in ("af", "th"):
            with self.subTest(lang=lang):
                self.assertFalse(capabilities(lang)["fraction"])
                self.assertFalse(capabilities(lang)["reader"])



class TestReaderLanguages(unittest.TestCase):
    """eo, lt, lv, mt, sq, sr and sw: a writer block spliced into a reader lexicon."""

    def test_each_reads_and_writes(self):
        for lang in ("eo", "lt", "lv", "mt", "sq", "sr", "sw"):
            with self.subTest(lang=lang):
                self.assertIn(lang, languages())
                self.assertIn(lang, writer_languages())
                self.assertTrue(capabilities(lang)["reader"])

    def test_eo(self):
        # eo.xml %spellout-cardinal "10: dek[ →→];", "20: ←←dek[ →→];", "100: cent[ →→];", "1000: mil[ →→];",
        # "1000000: miliono[ →→];", "2000000: ←← milionoj[ →→];"
        self.assertEqual(texts("eo", VALUES), ["nulo", "unu", "du", "dek unu", "dudek unu", "cent", "cent unu", "mil",
                                               "mil unu", "miliono"])
        self.assertEqual(texts("eo", ["200", "2000", "2000000"]), ["ducent", "du mil", "du milionoj"])
        # %spellout-ordinal "0: =%spellout-cardinal=a;"
        self.assertEqual(texts("eo", ["1", "2", "11", "21", "100", "1000"], form=SpokenForm.ORDINAL),
                         ["unua", "dua", "dek unua", "dudek unua", "centa", "mila"])

    def test_eo_stops_below_biliardo(self):
        # eo.xml "1000000000000000: biliardo[ →→];": the eo reader has no «biliardo»
        self.assertEqual(capabilities("eo")["forms"]["cardinal"]["maximum"], "999999999999999")
        self.assertEqual(capabilities("eo")["forms"]["ordinal"]["maximum"], "999999999999999")
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000000", "eo")

    def test_lt(self):
        # CLDR 48 lt.xml %spellout-cardinal-masculine "11: =%%spellout-cardinal-stem-few=a;" with "11: vienuolik;",
        # "20: <%spellout-cardinal-feminine-accusative<dešimt[ >>];" with %spellout-cardinal-feminine-accusative "2: dvi;",
        # "100: šimtas[ >>];", "1000: tūkstantis[ >>];", "1000000: <%spellout-cardinal-masculine< $(cardinal,one{milijonas}...)$"
        self.assertEqual(texts("lt", VALUES), ["nulis", "vienas", "du", "vienuolika", "dvidešimt vienas", "šimtas",
                                               "šimtas vienas", "tūkstantis", "tūkstantis vienas", "vienas milijonas"])
        # "2000: <%spellout-cardinal-masculine< $(cardinal,one{tūkstantis}few{tūkstančiai}other{tūkstančių})$[ >>];"
        self.assertEqual(texts("lt", ["2000", "10000", "21000"]),
                         ["du tūkstančiai", "dešimt tūkstančių", "dvidešimt vienas tūkstantis"])
        # %spellout-cardinal-feminine "1: viena;", "2: dvi;", "4: =%%spellout-cardinal-stem-few=ios;"
        self.assertEqual(texts("lt", ["1", "2", "4", "21"], gender="feminine"),
                         ["viena", "dvi", "keturios", "dvidešimt viena"])
        self.assertEqual(first("21", "lt", gender="masculine"), "dvidešimt vienas")
        self.assertNotIn("ordinal", capabilities("lt")["forms"])

    def test_lt_a_scale_word_takes_the_plural_category_of_its_count(self):
        # CLDR 48 lt.xml "1000000: <%spellout-cardinal-masculine< $(cardinal,one{milijonas}few{milijonai}other{milijonų})$[ >>];"
        # and the same for milijardas and trilijonas; CLDR plural rules lt: one "n % 10 = 1 and n % 100 != 11..19",
        # few "n % 10 = 2..9 and n % 100 != 11..19". VLKK: "3 milijonai"
        counts = ["1", "2", "5", "10", "11", "21", "22"]
        self.assertEqual(texts("lt", [c + "000000" for c in counts]),
                         ["vienas milijonas", "du milijonai", "penki milijonai", "dešimt milijonų", "vienuolika milijonų",
                          "dvidešimt vienas milijonas", "dvidešimt du milijonai"])
        self.assertEqual(texts("lt", [c + "000000000" for c in counts]),
                         ["vienas milijardas", "du milijardai", "penki milijardai", "dešimt milijardų", "vienuolika milijardų",
                          "dvidešimt vienas milijardas", "dvidešimt du milijardai"])
        self.assertEqual(texts("lt", [c + "000000000000" for c in counts]),
                         ["vienas trilijonas", "du trilijonai", "penki trilijonai", "dešimt trilijonų", "vienuolika trilijonų",
                          "dvidešimt vienas trilijonas", "dvidešimt du trilijonai"])
        self.assertEqual(first("2000000", "lt", gender="feminine"), "du milijonai")

    def test_lt_reads_a_decimal_with_kablelis(self):
        # CLDR 44 lt.xml "x.x: ←← kablelis →→;"; CLDR 48 reads a fraction, which the writer block has no reading for
        self.assertEqual(first("3.5", "lt"), "trys kablelis penki")

    def test_lt_writes_the_dictionary_form_of_minus(self):
        # lt.xml "-x: mīnus →→;"; the lexicon writes "minus", the form that its reader reads
        self.assertEqual(first("-5", "lt"), "minus penki")

    def test_lv(self):
        # CLDR 47 lv.xml %spellout-cardinal-masculine "0: nulle;", "1: viens;", "2: divi;",
        # "11: →%%spellout-prefixed→padsmit;" and "20: ←%%spellout-prefixed←desmit[ →→];" with %%spellout-prefixed
        # "1: vien;", "2: div;", "100: simt[ →→];", "1000: tūkstoš[ →→];", "1000000: viens miljons[ →→];"
        self.assertEqual(texts("lv", VALUES), ["nulle", "viens", "divi", "vienpadsmit", "divdesmit viens", "simt",
                                               "simt viens", "tūkstoš", "tūkstoš viens", "viens miljons"])
        # "30: ←%%spellout-prefixed←desmit[ →→];" with "3: trīs;" to "9: deviņ;", and "9: deviņi;"
        self.assertEqual(texts("lv", ["30", "40", "50", "60", "70", "80", "90", "99"]),
                         ["trīsdesmit", "četrdesmit", "piecdesmit", "sešdesmit", "septiņdesmit", "astoņdesmit",
                          "deviņdesmit", "deviņdesmit deviņi"])
        # "200: ←%%spellout-prefixed←simt[ →→];", "2000: ←%%spellout-prefixed←tūkstoš[ →→];"
        self.assertEqual(texts("lv", ["200", "999", "2000", "2345"]),
                         ["divsimt", "deviņsimt deviņdesmit deviņi", "divtūkstoš", "divtūkstoš trīssimt četrdesmit pieci"])
        # %spellout-cardinal-feminine "1: viena;", "2: divas;", "3: trīs;", "4: četras;", "10: =%spellout-cardinal-masculine=;"
        self.assertEqual(texts("lv", ["1", "2", "3", "4", "9", "11", "21", "102"], gender="feminine"),
                         ["viena", "divas", "trīs", "četras", "deviņas", "vienpadsmit", "divdesmit viena", "simt divas"])
        self.assertEqual(first("21", "lv", gender="masculine"), "divdesmit viens")
        self.assertNotIn("ordinal", capabilities("lv")["forms"])

    def test_lv_a_scale_word_is_singular_after_a_count_that_ends_in_one(self):
        # "10000: ←%spellout-cardinal-masculine← tūkstoši[ →→];" writes the plural after every count. The count 21 is
        # in the CLDR plural category one of lv, and the noun after it is singular: the lexicon gives the source.
        self.assertEqual(texts("lv", ["10000", "21000", "22000", "111000"]),
                         ["desmit tūkstoši", "divdesmit viens tūkstotis", "divdesmit divi tūkstoši",
                          "simt vienpadsmit tūkstoši"])
        # "1000000: viens miljons[ →→];", "2000000: ←%spellout-cardinal-masculine← miljoni[ →→];"
        self.assertEqual(texts("lv", ["2000000", "21000000", "1000000000", "5000000000", "31000000000"]),
                         ["divi miljoni", "divdesmit viens miljons", "viens miljards", "pieci miljardi",
                          "trīsdesmit viens miljards"])
        # the count of a scale word stays masculine in the feminine
        self.assertEqual(first("2000000", "lv", gender="feminine"), "divi miljoni")

    def test_lv_the_scale_words_above_miljards_are_the_short_scale_words(self):
        # "1000000000000: viens biljons[ →→];" and "2000000000000: ←%spellout-cardinal-masculine← biljoni[ →→];"
        # with «triljons» for «biljons», "1000000000000000: viens biljards[ →→];" with «kvadriljons» for «biljards»:
        # the lexicon gives the source of each word.
        self.assertEqual(texts("lv", ["1000000000000", "3000000000000", "21000000000000"]),
                         ["viens triljons", "trīs triljoni", "divdesmit viens triljons"])
        self.assertEqual(texts("lv", ["1000000000000000", "2000000000000000"]), ["viens kvadriljons", "divi kvadriljoni"])
        # "1000000000000000000: =#,##0=;" is the digit fallback
        self.assertEqual(capabilities("lv")["forms"]["cardinal"]["maximum"], "999999999999999999")
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000000000", "lv")

    def test_lv_a_decimal_and_a_negative_number(self):
        # "x.x: ←← komats →→;" and "-x: mīnus →→;"
        self.assertEqual(first("3.5", "lv"), "trīs komats pieci")
        self.assertEqual(first("-5", "lv"), "mīnus pieci")

    def test_mt(self):
        # mt.xml %%spellout-cardinal-type-b-masculine, the rule set of %spellout-numbering: "11: ħdax;",
        # "20: [→→ u ]għoxrin;", "100: mija[ u →→];", "1000: elf[→%%and-type-b-masculine→];" with
        # %%and-type-b-masculine "0: ;" and "1: ' u =%%spellout-cardinal-type-b-masculine=;", "1000000: miljun[...];"
        self.assertEqual(texts("mt", VALUES), ["żero", "wieħed", "tnejn", "ħdax", "wieħed u għoxrin", "mija",
                                               "mija u wieħed", "elf", "elf u wieħed", "miljun"])
        # "3000: ←%%thousands← elef[...]" with %%thousands "3: tlitt;"; "11000/1000: ←%spellout-cardinal-masculine← elf[...]"
        # and "11000000/1,000: ←%spellout-cardinal-masculine← miljun[...]" with %spellout-cardinal-masculine "11: ħdax-il;"
        self.assertEqual(texts("mt", ["3000", "11000", "2000000", "11000000"]),
                         ["tlitt elef", "ħdax-il elf", "żewġ miljuni", "ħdax-il miljun"])
        # %%spellout-cardinal-type-b-feminine "1: waħda;"
        self.assertEqual(texts("mt", ["1", "21"], gender="feminine"), ["waħda", "waħda u għoxrin"])

    def test_mt_forms_before_a_noun_are_the_attributive_variant(self):
        # %spellout-cardinal-masculine "2: żewġ;", "100: mitt;"; %spellout-cardinal-feminine "1: waħda;"
        self.assertEqual([(s.text, sorted(s.names)) for s in spell("2", "mt")], [("tnejn", []), ("żewġ", ["attributive"])])
        self.assertEqual([s.text for s in spell("100", "mt", gender="masculine")], ["mija", "mitt"])
        self.assertEqual([s.text for s in spell("1", "mt", gender="feminine")], ["waħda"])

    def test_mt_before_a_noun_a_ten_keeps_the_counting_form_of_its_unit(self):
        # Laws of Malta: «tmienja u erbgħin siegħa» (chapter 68, article 6), «erbgħa u għoxrin siegħa» (chapter 452);
        # Wiktionary, Module:number list/data/mt: an attributive form for 2 to 19 and for none of 20 to 99
        self.assertEqual([[s.text for s in spell(n, "mt")] for n in ("20", "22", "24", "48", "99")],
                         [["għoxrin"], ["tnejn u għoxrin"], ["erbgħa u għoxrin"], ["tmienja u erbgħin"],
                          ["disgħa u disgħin"]])
        self.assertEqual([spell(n, "mt", variant="attributive")[0].text for n in ("5", "12", "19", "48", "148")],
                         ["ħames", "tnax-il", "dsatax-il", "tmienja u erbgħin", "mija u tmienja u erbgħin"])

    def test_mt_before_a_noun_the_hundreds_read_mitt(self):
        # Laws of Malta: «ħames mitt euro» (chapter 9), «tliet mitt ġurnata» (chapter 16), «mija u għaxar snin»
        # (chapter 12), «mija u sittax-il euro» (chapter 68), «tliet mija u disgħa u għoxrin euro» (chapter 9)
        self.assertEqual([spell(n, "mt", variant="attributive")[0].text for n in ("100", "300", "500", "110", "116", "329")],
                         ["mitt", "tliet mitt", "ħames mitt", "mija u għaxar", "mija u sittax-il",
                          "tliet mija u disgħa u għoxrin"])
        self.assertEqual(texts("mt", ["100", "300", "500", "110", "116"]),
                         ["mija", "tliet mija", "ħames mija", "mija u għaxra", "mija u sittax"])

    def test_mt_a_decimal_before_a_noun_keeps_the_counting_form(self):
        # Laws of Malta: «tnejn punt ħamsa metri» (chapter 10), «sebgħa punt ħamsa ċenteżmi» (chapter 123)
        self.assertEqual([spell(n, "mt", variant="attributive")[0].text for n in ("2.5", "7.5")],
                         ["tnejn punt ħamsa", "sebgħa punt ħamsa"])
        self.assertEqual([s.text for s in spell("2.5", "mt")], ["tnejn punt ħamsa"])
        self.assertEqual([s.text for s in spell("25", "mt", form="digits", variant="attributive")], ["tnejn ħamsa"])

    def test_mt_a_count_before_a_scale_word_is_a_number_before_a_noun(self):
        # Laws of Malta: «sitta u erbgħin elf» and «ħamsa u għoxrin miljun» (chapter 386), «ħames mitt elf» (chapter 9)
        self.assertEqual(texts("mt", ["46000", "25000000", "100000", "500000"]),
                         ["sitta u erbgħin elf", "ħamsa u għoxrin miljun", "mitt elf", "ħames mitt elf"])

    def test_sq(self):
        # sq.xml %spellout-cardinal-masculine "11: →%spellout-cardinal-masculine→mbëdhjetë;", "20: njëzet[ e →→];",
        # "100: ←%spellout-cardinal-masculine←qind[ e →→];", "1000: ←%spellout-cardinal-masculine← mijë[ e →→];",
        # "1000000: një milion[ e →→];"
        self.assertEqual(texts("sq", VALUES), ["zero", "një", "dy", "njëmbëdhjetë", "njëzet e një", "njëqind",
                                               "njëqind e një", "një mijë", "një mijë e një", "një milion"])
        # %spellout-cardinal-masculine "3: tre;", %spellout-cardinal-feminine "3: tri;"
        self.assertEqual(first("3", "sq"), "tre")
        self.assertEqual(first("3", "sq", gender="feminine"), "tri")
        self.assertEqual(first("23", "sq", gender="feminine"), "njëzet e tri")

    def test_sr(self):
        # sr.xml %spellout-cardinal-masculine "20: двадесет[ и →→];", "100: сто[ →→];", "1000: хиљаду[ →→];",
        # "1000000: милион[ →→];"
        self.assertEqual(texts("sr", VALUES), ["нула", "један", "два", "једанаест", "двадесет и један", "сто",
                                               "сто један", "хиљаду", "хиљаду један", "милион"])
        # "2000: ←%spellout-cardinal-feminine← $(cardinal,one{хиљада}few{хиљаде}other{хиљада})$[ →→];" and the
        # plural rules of sr: 21 is one, 2 and 22 are few, 5 is other
        self.assertEqual(texts("sr", ["2000", "5000", "21000", "22000000000", "5000000000"]),
                         ["две хиљаде", "пет хиљада", "двадесет и једна хиљада", "двадесет и две милијарде",
                          "пет милијарди"])
        self.assertEqual(texts("sr", ["1", "2"], gender="feminine"), ["једна", "две"])
        self.assertEqual(texts("sr", ["1", "2"], gender="neuter"), ["једно", "два"])

    def test_sr_ordinal(self):
        # %spellout-ordinal "1: први;", "11: једанаести;", "20: двадесет→%%ordi→;" with %%ordi "0: и;" and
        # "1: ' и =%spellout-ordinal=;", "100: сто→%%ordti→;" with %%ordti "0: ти;" and "1: ' =%spellout-ordinal=;"
        self.assertEqual(texts("sr", ["1", "2", "11", "20", "21", "100", "101", "999"], form=SpokenForm.ORDINAL),
                         ["први", "други", "једанаести", "двадесети", "двадесет и први", "стоти", "сто први",
                          "деветсто деведесет и девети"])

    def test_sr_round_hundred_ordinals_add_ti_to_the_form_in_sto(self):
        # sr.xml "200: двеста→%%ordti→;" writes «двестати»; Wiktionary "trista": "tristoti (“three hundredth”)",
        # as "400: ←%spellout-cardinal-feminine←сто→%%ordti→;" writes «четиристоти»
        self.assertEqual(texts("sr", ["200", "201", "300", "301", "400"], form=SpokenForm.ORDINAL),
                         ["двестоти", "двеста први", "тристоти", "триста први", "четиристоти"])

    def test_sr_ordinal_stops_below_1000(self):
        # %spellout-ordinal has no rule from 1000: its last rule "400: ←%spellout-cardinal-feminine←сто→%%ordti→;"
        # reads 1000 as «десетстоти»
        self.assertEqual(capabilities("sr")["forms"]["ordinal"]["maximum"], "999")
        with self.assertRaises(OutOfRangeError):
            spell("1000", "sr", form=SpokenForm.ORDINAL)

    def test_sw(self):
        # CLDR 47 sw.xml %spellout-cardinal "0: sifuri;", "1: moja;", "2: mbili;", "10: kumi[ na →→];",
        # "20: ishirini[ na →→];", "100: mia ←←[ na →→];", "1000: elfu ←←[, →→];", "1000000: milioni ←←[, →→];"
        self.assertEqual(texts("sw", VALUES), ["sifuri", "moja", "mbili", "kumi na moja", "ishirini na moja", "mia moja",
                                               "mia moja na moja", "elfu moja", "elfu moja na moja", "milioni moja"])
        # "30: thelathini[ na →→];" to "90: tisini[ na →→];", "9: tisa;"
        self.assertEqual(texts("sw", ["10", "30", "40", "50", "60", "70", "80", "90", "99"]),
                         ["kumi", "thelathini", "arobaini", "hamsini", "sitini", "sabini", "themanini", "tisini",
                          "tisini na tisa"])
        # Wikipedia ya Kiswahili: "elfu mbili na sita (2006)", "elfu mbili na kumi na moja (2011)"; from 10000 the CLDR comma
        self.assertEqual(texts("sw", ["2006", "2011", "9099", "10001", "1001001", "1000001"]),
                         ["elfu mbili na sita", "elfu mbili na kumi na moja", "elfu tisa na tisini na tisa", "elfu kumi, moja",
                          "milioni moja, elfu moja na moja", "milioni moja, moja"])
        # Peace Corps book, ERIC ED402737, PDF page 68 (printed 60) "elfu moja na mia moja" (1100) and PDF page 256
        # (printed 256) "elfu sita na mia tano" (6500); a hundred with a rest, and every hundred from 10000, keeps the CLDR comma
        self.assertEqual(texts("sw", ["1100", "6500", "9900", "1101", "2999", "10500"]),
                         ["elfu moja na mia moja", "elfu sita na mia tano", "elfu tisa na mia tisa", "elfu moja, mia moja na moja",
                          "elfu mbili, mia tisa na tisini na tisa", "elfu kumi, mia tano"])
        # the count follows the scale word, and a comma stands before the next class
        self.assertEqual(texts("sw", ["125", "200", "1234", "21000", "20001", "2000000", "1000000000"]),
                         ["mia moja na ishirini na tano", "mia mbili", "elfu moja, mia mbili na thelathini na nne",
                          "elfu ishirini na moja", "elfu ishirini, moja", "milioni mbili", "bilioni moja"])

    def test_sw_ordinal_holds_the_particle_of_one_noun_class(self):
        # %spellout-ordinal "1: kwanza;", "2: pili;", "3: wa =%spellout-cardinal=;"
        self.assertEqual(texts("sw", ["1", "2", "3", "21", "100"], form=SpokenForm.ORDINAL),
                         ["kwanza", "pili", "wa tatu", "wa ishirini na moja", "wa mia moja"])

    def test_sw_a_decimal_and_a_negative_number(self):
        # "x.x: ←← nukta →→;" and "-x: kasoro →→;"
        self.assertEqual(first("3.5", "sw"), "tatu nukta tano")
        self.assertEqual(first("-5", "sw"), "kasoro tano")

    def test_sw_stops_below_its_digit_fallback(self):
        # "1000000000000000000: =#,##0.#=;"
        self.assertEqual(capabilities("sw")["forms"]["cardinal"]["maximum"], "999999999999999999")
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000000000", "sw")


class TestSerbianLatin(unittest.TestCase):
    """sr-Latn writes the words of sr in Latin letters: љ lj, њ nj, џ dž, and one letter for each other letter."""

    def test_the_words(self):
        self.assertEqual(texts("sr-Latn", ["0", "1", "4", "6", "11", "21", "200", "500", "1000", "2000", "5000", "1000000"]),
                         ["nula", "jedan", "četiri", "šest", "jedanaest", "dvadeset i jedan", "dvesta", "petsto", "hiljadu",
                          "dve hiljade", "pet hiljada", "milion"])
        self.assertEqual(texts("sr-Latn", ["1", "2"], gender="feminine"), ["jedna", "dve"])
        self.assertEqual(first("-5", "sr-Latn"), "minus pet")
        self.assertEqual(first("2.5", "sr-Latn"), "dva koma pet")

    def test_the_ordinals(self):
        self.assertEqual(texts("sr-Latn", ["3", "21", "200", "201", "300", "500"], form=SpokenForm.ORDINAL),
                         ["treći", "dvadeset i prvi", "dvestoti", "dvesta prvi", "tristoti", "petstoti"])

    def test_a_tag_gets_its_script(self):
        # CLDR 49 likelySubtags.xml: <likelySubtag from="sr_ME" to="sr_Latn_ME"/>, and sr alone is sr_Cyrl_RS
        for tag, words in (("sr-Latn", "dvesta"), ("sr-Latn-RS", "dvesta"), ("sr_latn_rs", "dvesta"), ("sr", "двеста"),
                           ("sr-RS", "двеста"), ("sr-Cyrl", "двеста"), ("sr-Cyrl-RS", "двеста"), ("sr-BA", "двеста"),
                           ("sr-ME", "dvesta"), ("sr-Cyrl-ME", "двеста")):
            with self.subTest(tag=tag):
                self.assertEqual(first("200", tag), words)

    def test_a_latin_tag_of_another_region_writes_latin(self):
        self.assertEqual([first("200", tag) for tag in ("sr-Latn-BA", "sr-Latn-ME", "sr-Latn-XK")], ["dvesta"] * 3)

    def test_both_tags_read_both_scripts(self):
        for tag in ("sr", "sr-Latn", "sr-Latn-BA"):
            for text, value in (("dvesta", "200"), ("petstoti", "500"), ("dvestoti", "200"), ("двестоти", "200")):
                with self.subTest(tag=tag, text=text):
                    self.assertEqual([(m.text, m.value) for m in tag_numbers(text, tag)], [(text, value)])


def reads_back(lang: str, value: str, **options) -> bool:
    text = spell(value, lang, **options)[0].text
    found = tag_numbers(text, lang)
    return (len(found) == 1 and found[0].char_span == (0, len(text)) and Fraction(found[0].value) == Fraction(value)
            and (options.get("form") != SpokenForm.ORDINAL or found[0].kind.value == "ordinal"))


READ_BACK = [str(n) for n in [*range(1001), -1, -5, -21, 2000, 21000, 10 ** 6 * 2, 10 ** 9 * 22]]


class TestWelsh(unittest.TestCase):
    """The decimal numbers by default, and the vigesimal numbers of J. Morris Jones, A Welsh Grammar (1913), § 154."""

    def test_0_to_20(self):
        # Geiriadur Prifysgol Cymru and cy.xml %spellout-cardinal-masculine; "un deg un", "un deg saith" and "un deg wyth"
        # are in the Arddulliadur of the Welsh Government, which writes the numbers "‘un’ i ‘deg’" as words
        self.assertEqual(texts("cy", [str(n) for n in range(21)]), [
            "dim", "un", "dau", "tri", "pedwar", "pump", "chwech", "saith", "wyth", "naw", "deg",
            "un deg un", "un deg dau", "un deg tri", "un deg pedwar", "un deg pump", "un deg chwech", "un deg saith",
            "un deg wyth", "un deg naw", "dau ddeg"])

    def test_21_to_99(self):
        tens = {20: "dau ddeg", 30: "tri deg", 40: "pedwar deg", 50: "pum deg", 60: "chwe deg", 70: "saith deg",
                80: "wyth deg", 90: "naw deg"}
        units = ["un", "dau", "tri", "pedwar", "pump", "chwech", "saith", "wyth", "naw"]
        for ten, word in tens.items():
            self.assertEqual(texts("cy", [str(ten + n) for n in range(10)]), [word] + [f"{word} {unit}" for unit in units])

    def test_100_to_999(self):
        # "100, cant, cann"; Mathemateg bob dydd 1, section 1.3: the groups of 711 106, 765 228, 7 406 894, 1 655 501,
        # 3 487 887 and 608 910; "376, tri chant", Morris Jones, § 154 iii (3)
        printed = {"100": "cant", "106": "un cant a chwech", "228": "dau gant a dau ddeg wyth",
                   "487": "pedwar cant ac wyth deg saith",
                   "501": "pum cant ac un", "711": "saith cant ac un deg un", "887": "wyth cant ac wyth deg saith",
                   "894": "wyth cant a naw deg pedwar", "910": "naw cant a deg", "300": "tri chant", "600": "chwe chant"}
        self.assertEqual(texts("cy", list(printed)), list(printed.values()))

    def test_the_aspirate_mutation_after_a_hundred(self):
        # "a phum deg pum" in the course, "a thri ar hugain" and "a phedwar ugain" in the Arddulliadur
        written = {"103": "un cant a thri", "204": "dau gant a phedwar", "305": "tri chant a phump",
                   "430": "pedwar cant a thri deg",
                   "541": "pum cant a phedwar deg un", "655": "chwe chant a phum deg pump", "766": "saith cant a chwe deg chwech",
                   "870": "wyth cant a saith deg", "902": "naw cant a dau", "918": "naw cant ac un deg wyth"}
        self.assertEqual(texts("cy", list(written)), list(written.values()))
        self.assertEqual(texts("cy", ["202", "303", "404", "534"], gender="feminine"),
                         ["dau gant a dwy", "tri chant a thair", "pedwar cant a phedair", "pum cant a thri deg pedair"])

    def test_the_vigesimal_variant_after_a_hundred(self):
        # 101: "cant ac un", Morris Jones, § 154 i (1). 980 and the 23 of 223: "mil naw cant a phedwar ugain" and "dwy fil a
        # thri ar hugain", Arddulliadur. Geiriadur Prifysgol Cymru: 112 "cant a deuddeg", «cant»; 153 "cant a ’thri ar ddec a
        # daugain", «saith»; 625 "chwech cant a phumb ar hugain", «pump», in the spelling of today.
        printed = {"101": "cant ac un", "980": "naw cant a phedwar ugain", "223": "dau gant a thri ar hugain",
                   "112": "cant a deuddeg", "153": "cant a thri ar ddeg a deugain", "625": "chwe chant a phump ar hugain"}
        self.assertEqual(texts("cy", list(printed), variant="vigesimal"), list(printed.values()))
        # by the same rule, with no printed example (SILVER)
        written = {"120": "cant ac ugain", "150": "cant a hanner cant", "315": "tri chant a phymtheg"}
        self.assertEqual(texts("cy", list(written), variant="vigesimal"), list(written.values()))

    def test_the_cardinal_stops_at_999(self):
        with self.assertRaises(OutOfRangeError):
            spell("1000", "cy")

    def test_the_vigesimal_variant(self):
        # Morris Jones, § 154 i (1); Geiriadur Prifysgol Cymru, «ugain», «deg», «deuddeg», «pymtheg», «deunaw», «hanner»
        printed = {"5": "pump", "10": "deg", "11": "un ar ddeg", "12": "deuddeg", "13": "tri ar ddeg",
                   "14": "pedwar ar ddeg", "15": "pymtheg", "16": "un ar bymtheg", "17": "dau ar bymtheg", "18": "deunaw",
                   "19": "pedwar ar bymtheg", "20": "ugain", "21": "un ar hugain", "30": "deg ar hugain",
                   "31": "un ar ddeg ar hugain", "32": "deuddeg ar hugain",
                   "35": "pymtheg ar hugain", "38": "deunaw ar hugain", "40": "deugain", "41": "un a deugain",
                   "50": "hanner cant", "52": "deuddeg a deugain", "55": "pymtheg a deugain", "60": "trigain",
                   "61": "un a thrigain", "70": "deg a thrigain", "72": "deuddeg a thrigain", "80": "pedwar ugain",
                   "90": "deg a phedwar ugain", "98": "deunaw a phedwar ugain"}
        self.assertEqual(texts("cy", list(printed), variant="vigesimal"), list(printed.values()))

    def test_the_vigesimal_variant_has_whole_numbers_only(self):
        # Morris Jones and Geiriadur Prifysgol Cymru give no vigesimal decimals; cy.xml "x.x: ←← pwynt →→;"
        self.assertEqual([s.text for s in spell("15.5", "cy", variant="vigesimal")], ["un deg pump pwynt pump"])
        self.assertEqual([s.text for s in spell("2.15", "cy", decimals="number", variant="vigesimal")],
                         ["dau pwynt un deg pump"])

    def test_a_number_that_both_systems_share_has_one_spelling(self):
        for value in ("0", "1", "9", "10", "100"):
            self.assertEqual(len(spell(value, "cy")), 1)
        self.assertEqual([s.text for s in spell("-11", "cy")], ["minws un deg un", "minws un ar ddeg"])

    def test_feminine(self):
        # "2, m. dau; f. dwy", "3, m. tri; f. tair", "4, m. pedwar; f. pedair"; cy.xml %spellout-cardinal-feminine
        self.assertEqual(texts("cy", ["1", "2", "3", "4", "5", "10", "12", "20", "23", "100"], gender="feminine"),
                         ["un", "dwy", "tair", "pedair", "pump", "deg", "un deg dwy", "dau ddeg", "dau ddeg tair", "cant"])

    def test_a_decimal_reads_pwynt_and_each_digit(self):
        # Arddulliadur, on "20.15 y cant": "dau ddeg pwynt un pump"
        self.assertEqual(texts("cy", ["20.15"]), ["dau ddeg pwynt un pump"])

    @pytest.mark.xfail(strict=True, raises=OutOfRangeError, reason="https://github.com/TigreGotico/numtag/issues/981")
    def test_1000_to_3000(self):
        # Morris Jones, § 154 i (1): "1000, mil", "3000, teirmil or tair mil"; "dwy fil", Arddulliadur
        printed = {"1000": "mil", "2000": "dwy fil", "3000": "tair mil"}
        self.assertEqual(texts("cy", list(printed)), list(printed.values()))

    @pytest.mark.xfail(strict=True, raises=UnsupportedLanguageError, reason="https://github.com/TigreGotico/numtag/issues/981")
    def test_0_to_100_reads_back(self):
        self.assertEqual([n for n in range(101) if not reads_back("cy", str(n))], [])


class TestIrish(unittest.TestCase):
    """The words that Gramadach na Gaeilge: An Caighdeán Oifigiúil (2017) prints for a number with no noun, § 9.2."""

    def test_0_to_19(self):
        # table 9A, p. 142; "náid" is the first of its two words for 0
        self.assertEqual(texts("ga", [str(n) for n in range(20)]), [
            "náid", "a haon", "a dó", "a trí", "a ceathair", "a cúig", "a sé", "a seacht", "a hocht", "a naoi", "a deich",
            "a haon déag", "a dó dhéag", "a trí déag", "a ceathair déag", "a cúig déag", "a sé déag", "a seacht déag",
            "a hocht déag", "a naoi déag"])

    def test_20_to_99(self):
        # table 9B, p. 142: the tens have no particle, and the unit after a ten has it
        self.assertEqual(texts("ga", [str(n) for n in range(20, 30)]), [
            "fiche", "fiche a haon", "fiche a dó", "fiche a trí", "fiche a ceathair", "fiche a cúig", "fiche a sé",
            "fiche a seacht", "fiche a hocht", "fiche a naoi"])
        printed = {"30": "tríocha", "34": "tríocha a ceathair", "40": "daichead", "47": "daichead a seacht", "50": "caoga",
                   "51": "caoga a haon", "60": "seasca", "65": "seasca a cúig", "70": "seachtó", "78": "seachtó a hocht",
                   "80": "ochtó", "82": "ochtó a dó", "90": "nócha", "96": "nócha a sé"}
        self.assertEqual(texts("ga", list(printed)), list(printed.values()))

    def test_every_ten_takes_the_unit_of_the_twenties(self):
        tens = {30: "tríocha", 40: "daichead", 50: "caoga", 60: "seasca", 70: "seachtó", 80: "ochtó", 90: "nócha"}
        units = ["a haon", "a dó", "a trí", "a ceathair", "a cúig", "a sé", "a seacht", "a hocht", "a naoi"]
        for ten, word in tens.items():
            self.assertEqual(texts("ga", [str(ten + n) for n in range(1, 10)]), [f"{word} {unit}" for unit in units])

    def test_100_to_999(self):
        # tables 9C and 9D, p. 143
        printed = {"100": "céad", "103": "céad a trí", "115": "céad a cúig déag", "120": "céad fiche",
                   "181": "céad ochtó a haon", "200": "dhá chéad", "273": "dhá chéad seachtó a trí",
                   "355": "trí chéad caoga a cúig", "446": "ceithre chéad daichead a sé", "519": "cúig chéad a naoi déag",
                   "657": "sé chéad caoga a seacht", "734": "seacht gcéad tríocha a ceathair",
                   "818": "ocht gcéad a hocht déag", "999": "naoi gcéad nócha a naoi"}
        self.assertEqual(texts("ga", list(printed)), list(printed.values()))

    def test_a_decimal_reads_ponc_and_each_digit(self):
        # § 9.7 (a), p. 168
        self.assertEqual(texts("ga", ["1.7", "22.4", "84.22"]),
                         ["a haon ponc a seacht", "fiche a dó ponc a ceathair", "ochtó a ceathair ponc a dó a dó"])

    def test_1000_to_9999(self):
        # table 9D, p. 143: a last part below 20 has no comma before it
        printed = {"1000": "míle", "1001": "míle a haon", "1126": "míle, céad fiche a sé", "1230": "míle, dhá chéad tríocha",
                   "2915": "dhá mhíle, naoi gcéad a cúig déag", "3824": "trí mhíle, ocht gcéad fiche a ceathair",
                   "4000": "ceithre mhíle", "4733": "ceithre mhíle, seacht gcéad tríocha a trí",
                   "5642": "cúig mhíle, sé chéad daichead a dó", "6551": "sé mhíle, cúig chéad caoga a haon",
                   "7460": "seacht míle, ceithre chéad seasca", "8379": "ocht míle, trí chéad seachtó a naoi",
                   "9288": "naoi míle, dhá chéad ochtó a hocht", "9999": "naoi míle, naoi gcéad nócha a naoi"}
        self.assertEqual(texts("ga", list(printed)), list(printed.values()))
        # the words of the table: "míle" 1000, "naoi gcéad" 900, "ochtó" 80, "a ceathair" 4
        self.assertEqual(texts("ga", ["1984"], form=SpokenForm.YEAR), ["míle, naoi gcéad ochtó a ceathair"])

    def test_10000_to_19999_count_the_thousands_as_a_noun(self):
        # table 9E, p. 144, the first column; "11 aon bhád déag" and "12 dhá oíche dhéag", table 9F, p. 145
        printed = {"13452": "trí mhíle dhéag, ceithre chéad caoga a dó", "18901": "ocht míle dhéag, naoi gcéad a haon",
                   "10000": "deich míle", "11000": "aon mhíle dhéag", "12000": "dhá mhíle dhéag", "19000": "naoi míle dhéag"}
        self.assertEqual(texts("ga", list(printed)), list(printed.values()))

    def test_20000_to_999999_take_the_counting_number_and_a_plain_noun(self):
        # table 9E, p. 144, the second column "Córas na Maoluimhreacha"; § 9.2.2, p. 143; 24,000 in § 9.2.3 (b)
        printed = {"20000": "fiche míle", "24000": "fiche a ceathair míle",
                   "38482": "tríocha a hocht míle, ceithre chéad ochtó a dó", "65155": "seasca a cúig míle, céad caoga a cúig",
                   "74048": "seachtó a ceathair míle, daichead a hocht",
                   "92827": "nócha a dó míle, ocht gcéad fiche a seacht", "116104": "céad a sé déag míle, céad a ceathair",
                   "200000": "dhá chéad míle", "520712": "cúig chéad fiche míle, seacht gcéad a dó dhéag",
                   "974345": "naoi gcéad seachtó a ceathair míle, trí chéad daichead a cúig"}
        self.assertEqual(texts("ga", list(printed)), list(printed.values()))

    def test_millions_and_billions(self):
        # § 9.2.2 (a) and (b) and table 9C, p. 143
        printed = {"1000000": "milliún", "5000000": "cúig mhilliún", "19000000": "naoi milliún déag",
                   "30000000": "tríocha milliún", "1000000000": "billiún", "2000000000": "dhá bhilliún",
                   "8000000000": "ocht mbilliún", "17000000000": "seacht mbilliún déag"}
        self.assertEqual(texts("ga", list(printed)), list(printed.values()))
        # the same comma rule as "1,001 míle a haon" and "74,048 seachtó a ceathair míle, daichead a hocht"
        self.assertEqual(texts("ga", ["1000001", "2500048"]), ["milliún a haon", "dhá mhilliún, cúig chéad míle, daichead a hocht"])

    def test_the_cardinal_stops_below_10_to_the_12(self):
        # the grammar names no word above "billiún"
        self.assertEqual(capabilities("ga")["forms"]["cardinal"]["maximum"], "999999999999")
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000", "ga")

    @pytest.mark.xfail(strict=True, raises=UnsupportedLanguageError, reason="https://github.com/TigreGotico/numtag/issues/980")
    def test_0_to_100_reads_back(self):
        self.assertEqual([n for n in range(101) if not reads_back("ga", str(n))], [])


class TestReadBack(unittest.TestCase):
    """The first spelling of each value reads back to the value with tag_numbers."""

    def test_every_cardinal_and_gender_from_0_to_1000_reads_back(self):
        for lang in ("eo", "lt", "lv", "mt", "sq", "sr", "sr-Latn", "sw"):
            for gender in (None, *capabilities(lang)["forms"]["cardinal"]["genders"]):
                with self.subTest(lang=lang, gender=gender):
                    self.assertEqual([v for v in READ_BACK if not reads_back(lang, v, gender=gender)], [])

    def test_every_ordinal_from_1_to_999_reads_back(self):
        for lang, top in (("eo", 1000), ("sr", 999), ("sr-Latn", 999)):
            with self.subTest(lang=lang):
                values = [str(n) for n in range(1, top + 1)]
                self.assertEqual([v for v in values if not reads_back(lang, v, form=SpokenForm.ORDINAL)], [])

    def test_eo_a_bare_scale_noun_reads_back(self):
        # «miliono kvincent sepdek ok mil sesdek sep», «biliono»
        self.assertTrue(reads_back("eo", "1578067") and reads_back("eo", "1000000000000"))

    def test_eo_the_ordinal_of_a_round_scale_noun_reads_back(self):
        # eo.xml "0: =%spellout-cardinal=a;" gives «du milionoja» for 2 x 10^6
        self.assertTrue(reads_back("eo", "2000000", form=SpokenForm.ORDINAL))

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/901")
    def test_eo_the_ordinal_of_a_round_scale_noun_has_no_noun_ending(self):
        # eo.xml "0: =%spellout-cardinal=a;" puts «a» after the noun ending of «du milionoj»
        try:
            spellings = [s.text for s in spell("2000000", "eo", form=SpokenForm.ORDINAL)]
        except UnsupportedFormError:
            return  # the issue accepts a refusal
        self.assertNotIn("du milionoja", spellings)

    def test_mt_a_unit_with_an_apostrophe_reads_back_inside_a_number(self):
        # «erbaʼ mija u erbaʼ elf», «erbaʼ miljuni u ħames mija u tlieta u tmenin elf»
        self.assertTrue(reads_back("mt", "404000") and reads_back("mt", "4583000"))


if __name__ == "__main__":
    unittest.main()
