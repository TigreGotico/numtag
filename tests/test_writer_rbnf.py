"""The writer-only lexicons of scripts/writer_rbnf.py spell what the ICU rules of their CLDR RBNF file give.

Each expected text comes from the rule text of scripts/cldr/<lang>.xml, read by hand with the rules of ICU.
"""
import unittest

from numtag import OutOfRangeError, SpokenForm, capabilities, spell

ZWSP = "​"


def first(value: str, lang: str, form: SpokenForm = SpokenForm.CARDINAL) -> str:
    return spell(value, lang, form=form)[0].text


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


if __name__ == "__main__":
    unittest.main()
