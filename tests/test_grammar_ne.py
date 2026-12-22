"""Nepali grammar rules. The expected words come from the saved CLDR 47 ne file and the Roberts (1966)
renders, not from the lexicon; sources are in numtag/lexicon/ne.json."""
import unittest

from helpers import read
from numtag import spell, tag_numbers

C, O, D, F = "cardinal", "ordinal", "decimal", "fraction"

# CLDR 47 RBNF ne, %spellout-numbering, lines 26 to 125 of common/rbnf/ne.xml (commit 2ef784e3a416).
CLDR_0_TO_99 = """शुन्य एक दुई तिन चार पाँच छ सात आठ नौ दस एघार बाह्र तेह्र चौध पन्ध्र सोह्र सत्र अठार उन्नाइस बिस एक्काइस बाइस
तेइस चौबिस पच्चिस छब्बिस सत्ताइस अट्ठाइस उनन्तिस तिस एकतिस बत्तिस तेत्तिस चौँतिस पैँतिस छत्तिस सैँतिस अठतिस उनन्चालिस
चालिस एकचालिस बयालिस त्रिचालिस चवालिस पैँतालिस छयालिस सतचालिस अठचालिस उनन्चास पचास एकाउन्न बाउन्न त्रिपन्न चवन्न
पचपन्न छपन्न सन्ताउन्न अन्ठाउन्न उनन्साठी साठी एकसट्ठी बयसट्ठी त्रिसट्ठी चौसट्ठी पैँसट्ठी छयसट्ठी सतसट्ठी अठसट्ठी
उनन्सत्तरी सत्तरी एकहत्तर बहत्तर त्रिहत्तर चौहत्तर पचहत्तर छयहत्तर सतहत्तर अठहत्तर उनासी असी एकासी बयासी त्रियासी
चौरासी पचासी छयासी सतासी अठासी उनान्नब्बे नब्बे एकानब्बे बयानब्बे त्रियानब्बे चौरानब्बे पन्चानब्बे छयानब्बे सन्तानब्बे
अन्ठानब्बे उनान्सय""".split()


def ne(text: str) -> list[tuple[str, str, str]]:
    return read(text, "ne")


class TestCardinals(unittest.TestCase):
    def test_the_writer_spells_0_to_99_as_cldr(self):
        self.assertEqual(len(CLDR_0_TO_99), 100)
        for n, word in enumerate(CLDR_0_TO_99):
            with self.subTest(n=n):
                self.assertEqual(spell(str(n), "ne")[0].text, word)

    def test_0_to_100_read_back(self):
        for n in range(101):
            with self.subTest(n=n):
                text = spell(str(n), "ne")[0].text
                self.assertEqual(ne(text), [(text, str(n), C)])

    def test_hundred_is_say(self):
        # CLDR line 126 "100: ←← सय[ →→]": 1 x 100, 2 x 100 + 50
        self.assertEqual(spell("100", "ne")[0].text, "एक सय")
        self.assertEqual(ne("दुई सय पचास"), [("दुई सय पचास", "250", C)])

    def test_indian_scale(self):
        # लाख 10^5, करोड 10^7 (CLDR lines 128, 129)
        self.assertEqual(ne("एक लाख"), [("एक लाख", "100000", C)])
        self.assertEqual(ne("दुई करोड"), [("दुई करोड", "20000000", C)])
        # 12 x 10^7 + 34 x 10^5 + 56 x 10^3 + 7 x 100 + 89
        self.assertEqual(spell("123456789", "ne")[0].text, "बाह्र करोड चौँतिस लाख छपन्न हजार सात सय उनान्नब्बे")

    def test_arab_needs_a_count(self):
        # अरब also names the Arabs
        self.assertEqual(ne("अरब देश"), [])
        self.assertEqual(ne("दुई अरब"), [("दुई अरब", "2000000000", C)])

    def test_devanagari_digits(self):
        self.assertEqual(ne("२५"), [("२५", "25", C)])
        self.assertEqual(ne("१,२३४"), [("१,२३४", "1234", C)])

    def test_silver_shunya(self):
        self.assertEqual(ne("शून्य"), [("शून्य", "0", C)])

    def test_minus(self):
        # CLDR line 23 "-x: ऋणात्मक →→"
        self.assertEqual(spell("-7", "ne")[0].text, "ऋणात्मक सात")
        self.assertEqual(ne("ऋणात्मक सात"), [("ऋणात्मक सात", "-7", C)])


class TestDecimals(unittest.TestCase):
    def test_dashamalav(self):
        # CLDR line 24 "x.x: ←← दशमलव →→"
        self.assertEqual(spell("3.25", "ne")[0].text, "तिन दशमलव दुई पाँच")
        self.assertEqual(ne("तिन दशमलव दुई पाँच"), [("तिन दशमलव दुई पाँच", "3.25", D)])


class TestOrdinals(unittest.TestCase):
    def test_first_five_masculine_and_feminine(self):
        # CLDR lines 149-153 and 179-183
        masculine = "पहिलो दोस्रो तेस्रो चौथो पाँचौँ".split()
        feminine = "पहिली दोस्री तेस्री चौथी पाँचवी".split()
        for n in range(1, 6):
            with self.subTest(n=n):
                self.assertEqual(spell(str(n), "ne", form="ordinal", gender="masculine")[0].text, masculine[n - 1])
                self.assertEqual(spell(str(n), "ne", form="ordinal", gender="feminine")[0].text, feminine[n - 1])
                self.assertEqual(ne(masculine[n - 1]), [(masculine[n - 1], str(n), O)])
                self.assertEqual(ne(feminine[n - 1]), [(feminine[n - 1], str(n), O)])

    def test_suffix_by_range(self):
        # CLDR "13: =%spellout-numbering=ौँ", "60: …औँ"
        self.assertEqual(spell("13", "ne", form="ordinal")[0].text, "तेह्रौँ")
        self.assertEqual(spell("60", "ne", form="ordinal")[0].text, "साठीऔँ")

    def test_after_a_scale_word(self):
        # %%consonant-suffix: "0: ौँ", "1: ' =%spellout-numbering=ौँ", "2: ' दुयौँ", "5: ' =%spellout-ordinal-masculine="
        self.assertEqual(spell("100", "ne", form="ordinal")[0].text, "एक सयौँ")
        self.assertEqual(spell("101", "ne", form="ordinal")[0].text, "एक सय एकौँ")
        self.assertEqual(spell("102", "ne", form="ordinal")[0].text, "एक सय दुयौँ")
        self.assertEqual(spell("105", "ne", form="ordinal")[0].text, "एक सय पाँचौँ")

    def test_ordinals_read_back(self):
        for n in [*range(0, 120), 1000, 1105, 100000, 2000000, 30000000]:
            for gender in ("masculine", "feminine"):
                with self.subTest(n=n, gender=gender):
                    text = spell(str(n), "ne", form="ordinal", gender=gender)[0].text
                    self.assertEqual(ne(text), [(text, str(n), O)])


class TestFractions(unittest.TestCase):
    def test_prefix_with_a_count(self):
        # Roberts p. 142: "paune eghāra" 10¾, "sawā eghāra" 11¼, "sāḍhe eghāra" 11½
        self.assertEqual(ne("पौने एघार"), [("पौने एघार", "10.75", F)])
        self.assertEqual(ne("सवा एघार"), [("सवा एघार", "11.25", F)])
        self.assertEqual(ne("साढे एघार"), [("साढे एघार", "11.5", F)])
        # Turner p. 593: "s˚ cār four and a quarter"
        self.assertEqual(ne("सवा चार"), [("सवा चार", "4.25", F)])

    def test_fraction_words(self):
        self.assertEqual(ne("आधा"), [("आधा", "0.5", F)])
        self.assertEqual(ne("डेढ"), [("डेढ", "1.5", F)])
        self.assertEqual(ne("अढाई"), [("अढाई", "2.5", F)])

    def test_fractions_read_back(self):
        for value in ["1/2", "5/4", "3/2", "5/2", "9/4", "23/2", "43/4", "1/3", "2/5"]:
            with self.subTest(value=value):
                text = spell(value, "ne")[0].text
                [match] = tag_numbers(text, "ne")
                self.assertEqual((match.text, match.kind.value), (text, F))
                top, bottom = value.split("/")
                self.assertAlmostEqual(float(match.value.split("/")[0]) / float((match.value.split("/") + ["1"])[1]),
                                       int(top) / int(bottom))
        self.assertEqual(spell("43/4", "ne")[0].text, "पौने एघार")
        self.assertEqual(spell("45/4", "ne")[0].text, "सवा एघार")
        self.assertEqual(spell("23/2", "ne")[0].text, "साढे एघार")


class TestClassifier(unittest.TestCase):
    def test_ta_and_ota(self):
        # Roberts p. 144: "euṭā, duiṭā, tinoṭā, chāroṭā, pachoṭā, chhaoṭā"
        for text, value in [("एउटा", "1"), ("दुईटा", "2"), ("तिनओटा", "3"), ("तीनओटा", "3"), ("चारओटा", "4"),
                            ("पाँचओटा", "5"), ("छओटा", "6")]:
            with self.subTest(text=text):
                self.assertEqual(ne(text), [(text, value, C)])

    def test_silver_vata(self):
        self.assertEqual(ne("तिनवटा"), [("तिनवटा", "3", C)])
        self.assertEqual(ne("दुईवटा"), [("दुईवटा", "2", C)])

    def test_classifier_closes_the_number(self):
        self.assertEqual(ne("एक सय तिनओटा किताब"), [("एक सय तिनओटा", "103", C)])
        self.assertEqual(ne("तिनओटा चार"), [("तिनओटा", "3", C), ("चार", "4", C)])


class TestTags(unittest.TestCase):
    def test_regional_tags_read_ne(self):
        from numtag.tagger import lexicon_name
        for tag in ("ne", "ne-NP", "ne-IN", "ne_NP"):
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), "ne")

