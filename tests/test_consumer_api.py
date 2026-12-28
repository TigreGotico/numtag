"""The adapter rules that consumers of numtag need: the ``number`` of a mention, ``numbers_to_digits``,
``spell`` of a Python number, Eastern digits and underscores. Each expected value is typed by hand
from the tests of ovos-number-parser (test_numtag_readers.py, test_numtag_writers.py)."""
import json
import re
import sys
import unicodedata
import unittest
from decimal import Decimal
from pathlib import Path

import pytest

import numtag
from numtag.pynumber import digit_string
from numtag import InvalidNumberError, UnsupportedLanguageError, numbers_to_digits, spell, tag_numbers


def _reading(mention) -> tuple:
    """A mention without its text, which holds an underscore where the other holds a space."""
    return (mention.char_span, mention.value, mention.kind, mention.form, mention.confidence, mention.reasons,
            [(part.role, part.char_span, part.value) for part in mention.parts])


def number(text: str, lang: str = "en"):
    return tag_numbers(text, lang)[0].number


class TestNumber(unittest.TestCase):
    def test_types(self):
        self.assertIs(type(number("two hundred and five")), int)
        self.assertEqual(number("two point five"), 2.5)
        self.assertEqual(number("one third"), 1 / 3)

    def test_a_float_that_drops_the_point_rounds_half_up(self):
        # 12000000000000000345.5 has no float with the .5, so the value is the whole number rounded half up
        self.assertEqual(number("12000000000000000345.5"), 12000000000000000346)
        self.assertEqual(number("-12000000000000000345.25"), -12000000000000000345)

    def test_a_value_past_float_range_rounds_half_up_and_never_raises(self):
        # 400 nines and one half is 10**400 - 1/2, which rounds half up to 10**400
        nines = "9" * 400
        self.assertEqual(number(nines + ".5"), 10 ** 400)
        self.assertEqual(number("-" + nines + ".5"), -(10 ** 400))
        self.assertEqual(len(numbers_to_digits(nines + " y medio", "es")), 401)

    def test_a_digit_run_str_cannot_write_is_none(self):
        for text in ("0." + "9" * 5000, "0," + "9" * 5000):
            self.assertIsNone(number(text, "pt"))
        self.assertIsNone(number("9" * (sys.get_int_max_str_digits() + 1)))

    def test_it_is_no_field(self):
        mention = tag_numbers("five", "en")[0]
        self.assertEqual(mention, tag_numbers("five", "en")[0])
        self.assertNotIn("number", mention.__dataclass_fields__)


class TestNumbersToDigits(unittest.TestCase):
    def test_digits_and_ordinals_stay_as_written(self):
        self.assertEqual(numbers_to_digits("Version 2.0 is the third of five", "en"), "Version 2.0 is the third of 5")

    def test_ordinals_become_digits_when_asked(self):
        text = "the twenty-first of march"
        self.assertEqual(numbers_to_digits(text, "en", ordinals=True), "the 21 of march")
        self.assertEqual(numbers_to_digits(text, "en"), text)

    def test_a_sign_word_gives_the_signed_value(self):
        self.assertEqual(numbers_to_digits("minus five degrees", "en"), "-5 degrees")

    def test_eastern_digits_become_western_digits(self):
        self.assertEqual(numbers_to_digits("٠٠٧ and ١٢٫٥", "en"), "007 and 12.5")

    def test_portuguese_keeps_the_words_of_a_fraction(self):
        self.assertEqual(numbers_to_digits("dois e meio", "pt"), "2 e meio")
        self.assertEqual(numbers_to_digits("doze vinte e cinco avos", "pt"), "12 25 avos")
        self.assertEqual(numbers_to_digits("dois milhões e meio de euros", "pt"), "2500000 de euros")
        self.assertEqual(numbers_to_digits("dois milhões e um quarto", "pt-BR"), "2000000 e 1 quarto")

    def test_other_languages_write_a_fraction_as_its_decimal(self):
        self.assertEqual(numbers_to_digits("one third of the cake", "en"), f"{1 / 3} of the cake")

    def test_a_small_decimal_has_all_its_zeros(self):
        # 10^-9, and 1 / 3000000
        self.assertEqual(numbers_to_digits("one billionth", "en"), "0.000000001")
        self.assertEqual(numbers_to_digits("o miliardime", "ro"), "0.000000001")
        self.assertRegex(numbers_to_digits("one three-millionth", "en"), r"^0\.0000003{9,}\d?$")

    def test_a_hebrew_prefix_stays_before_the_digits(self):
        # he.wikipedia "מקף": «חיבור תחיליות עבריות לסט תווים אחר, כגון מספרים (ב־1948, כ־100 איש)»
        for text, written, value in (
                ("הוא קם בשש", "הוא קם ב-6", "6"), ("לשבע קטגוריות", "ל-7 קטגוריות", "7"), ("כשלושים ילדים", "כ-30 ילדים", "30"),
                ("אחת מארבע אחיות", "1 מ-4 אחיות", "4"), ("השניים הלכו", "ה-2 הלכו", "2"), ("ששלושה אנשים", "ש-3 אנשים", "3"),
                ("לעשרים וחמישה", "ל-25", "25"), ("לשלוש וחצי", "ל-3.5", "3.5"), ("בחצי", "ב-0.5", "0.5"),
                # the joiner stays as written, and the prefix behind it too
                ("ובשלושה ימים", "וב-3 ימים", "3"),
                # the vowel mark of the prefix stays with its letter
                ("בְּשָׁלוֹשׁ", "בְּ-3", "3"),
                # the first letter of these words is no prefix
                ("מאה ספרים", "100 ספרים", "100"), ("שש דקות", "6 דקות", "6"), ("מינוס שלוש", "-3", "-3"),
                # digits stay as written
                ("ב-6", "ב-6", "6"), ("ל־7", "ל־7", "7")):
            with self.subTest(text=text):
                self.assertEqual(numbers_to_digits(text, "he"), written)
                self.assertEqual([m.value for m in tag_numbers(text, "he")][-1], value)
                self.assertEqual([m.value for m in tag_numbers(written, "he")][-1], value)

    def test_the_span_of_a_hebrew_number_holds_the_prefix(self):
        self.assertEqual([(m.text, m.char_span) for m in tag_numbers("הוא קם בשש", "he")], [("בשש", (7, 10))])

    def test_a_german_time_with_a_point_takes_a_colon(self):
        self.assertEqual(numbers_to_digits("um 13.30 Uhr", "de"), "um 13:30 Uhr")
        self.assertEqual(numbers_to_digits("um 5.3 Uhr", "de"), "um 5:30 Uhr")
        self.assertEqual(numbers_to_digits("um 13.30 PM", "de"), "um 13:30 PM")
        self.assertEqual(numbers_to_digits("um 13.30 Uhrzeit", "de"), "um 13.30 Uhrzeit")
        self.assertEqual(numbers_to_digits("um 13.30 Uhr", "en"), "um 13.30 Uhr")

    def test_an_eastern_decimal_mark_is_written_as_the_decimal_mark_of_the_language(self):
        self.assertEqual(numbers_to_digits("١٢٫٣٤٥ Grad", "de"), "12,345 Grad")
        self.assertEqual(numbers_to_digits("١٢٫٥ graus", "pt"), "12,5 graus")
        self.assertEqual(numbers_to_digits("١٢٫٥ degrees", "en"), "12.5 degrees")

    def test_the_words_of_a_fraction_split_at_the_joiner_of_the_language(self):
        from test_writer import Variants  # Spanish and French lexicons that keep the words of a fraction
        variants = Variants(self)
        for name in ("es", "fr-FR"):
            data = json.loads((Path(numtag.__file__).parent / "lexicon" / f"{name}.json").read_text(encoding="utf-8"))
            data["settings"]["fraction_words_kept"] = {"value": True, "source": "test"}
            variants.write(name, data)
        self.assertEqual(numbers_to_digits("veinte y un cuarto", "es"), "20 y 1 cuarto")
        self.assertEqual(numbers_to_digits("deux millions et un quart", "fr-FR"), "2000000 et 1 quart")

    def test_a_clock_time_keeps_the_words_of_its_half_hour(self):
        for lang, text, expected in (
                ("es", "a las cinco y media", "a las 5 y media"),
                ("es", "a las 5 y media", "a las 5 y media"),
                ("ca", "a les cinc i mitja de la tarda", "a les 5 i mitja de la tarda"),
                ("it", "alle cinque e mezza", "alle 5 e mezza"),
                ("it", "alle 5 e mezzo", "alle 5 e mezzo"),
                ("ast", "a les cinco y media", "a les 5 y media"),
                ("an", "a las cinco y meya", "a las 5 y meya"),
                ("oc", "a cinc oras e mièja", "a 5 oras e mièja"),
                ("oc", "a miègjorn e mièg", "a miègjorn e mièg"),
                ("fr-FR", "à cinq heures et demie", "à 5 heures et demie"),
                ("fr-FR", "dans deux heures et demie", "dans 2 heures et demie"),
                ("fr-FR", "à midi et demi", "à midi et demi"),
                ("fr-CH", "à cinq heures et demie", "à 5 heures et demie"),
                ("gl", "ás cinco e media", "ás 5 e media"),
                ("gl", "dentro de dúas horas e media", "dentro de 2 horas e media")):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(numbers_to_digits(text, lang), expected)

    def test_a_count_with_the_word_of_the_half_hour_keeps_its_value(self):
        for lang, text, expected, value in (
                ("es", "cinco y media tazas", "5 y media tazas", "5.5"),
                ("es", "cinco_y_media tazas", "5 y media tazas", "5.5"),
                ("es", "menos dos y media", "-2 y media", "-2.5"),
                ("it", "cinque e mezzo", "5 e mezzo", "5.5"),
                ("fr-FR", "deux et demie heures", "2 et demie heures", "2.5")):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(numbers_to_digits(text, lang), expected)
                self.assertEqual([m.value for m in tag_numbers(expected, lang)], [value])

    def test_a_fraction_with_no_word_of_the_half_hour_is_its_value(self):
        for lang, text, expected in (
                ("es", "cinco y medio", "5.5"), ("es", "tres cuartos", "0.75"), ("ca", "cinc i mig", "5.5"),
                ("ast", "cinco y mediu", "5.5"), ("an", "cinco y meyo", "5.5"), ("oc", "cinc e mièg", "5.5"),
                ("fr-FR", "deux et demi", "2.5"), ("fr-FR", "trois quarts", "0.75"), ("gl", "cinco e medio", "5.5"),
                ("gl", "tres cuartos", "0.75")):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(numbers_to_digits(text, lang), expected)

    def test_a_half_of_a_scale_or_collective_noun_is_part_of_the_whole_number(self):
        for lang, text, expected in (
                ("es", "dos millones y medio", "2500000"), ("fr-FR", "deux millions et demi", "2500000"),
                ("gl", "unha ducia e media de ovos", "18 de ovos"), ("it", "una dozzina e mezza di uova", "18 di uova")):
            with self.subTest(lang=lang, text=text):
                self.assertEqual(numbers_to_digits(text, lang), expected)

    def test_a_language_with_no_lexicon_raises(self):
        with self.assertRaises(UnsupportedLanguageError):
            numbers_to_digits("хоёр", "mn")


class TestNativeDigitsAndUnderscore(unittest.TestCase):
    def test_eastern_digits_read_when_asked_and_keep_their_offsets(self):
        text = "twenty_one and ٣"
        self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "en", native_digits=True)],
                         [("twenty_one", "21"), ("٣", "3")])
        self.assertEqual([m.value for m in tag_numbers(text, "en")], ["21"])
        for m in tag_numbers(text, "en", native_digits=True):
            self.assertEqual(text[slice(*m.char_span)], m.text)
            self.assertTrue(all(text[slice(*p.char_span)] == p.text for p in m.parts))

    def test_a_language_that_reads_its_own_digits_is_the_same_with_the_option(self):
        self.assertEqual(tag_numbers("١٢٬٣٤٥٫٦ دينار", "ar"), tag_numbers("١٢٬٣٤٥٫٦ دينار", "ar", native_digits=True))

    def test_an_underscore_between_words_is_a_space_and_next_to_a_digit_is_none(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers("one_hundred_and_five", "en")],
                         [("one_hundred_and_five", "105")])
        self.assertEqual([m.value for m in tag_numbers("item_5 and x_1", "en")], ["5", "1"])

    def test_an_underscore_between_letters_reads_as_a_space_in_every_gold_row(self):
        def joined(text):  # a space between two letters, or after a combining mark, becomes an underscore
            return "".join("_" if c == " " and 0 < k < len(text) - 1
                           and unicodedata.category(text[k - 1])[0] in "LM" and unicodedata.category(text[k + 1])[0] == "L"
                           else c for k, c in enumerate(text))
        differ = []
        for path in sorted((Path(__file__).parent / "gold").glob("*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                text = json.loads(line)["text"] if line.strip() else ""
                joined_text = joined(text)
                if joined_text == text:
                    continue
                spaced, underscored = tag_numbers(text, path.stem), tag_numbers(joined_text, path.stem)
                if [_reading(m) for m in spaced] != [_reading(m) for m in underscored] or any(
                        joined_text[slice(*m.char_span)] != m.text for m in underscored):
                    differ.append((path.stem, joined_text))
        self.assertEqual(differ, [])


    def test_an_underscore_after_a_combining_mark_is_a_space(self):
        # a vowel sign or a haraka ends the word before the underscore
        self.assertEqual([m.value for m in tag_numbers("दो_सौ", "hi")], ["200"])
        self.assertEqual([m.value for m in tag_numbers("পনেরো_হাজার", "bn")], ["15000"])
        self.assertEqual([m.value for m in tag_numbers("خَمْسَةٌ_وَعِشْرُونَ", "ar")], ["25"])

    def test_the_words_of_an_underscored_fraction(self):
        self.assertEqual(numbers_to_digits("dois_e_meio", "pt"), "2 e meio")


class TestSpellOfAPythonNumber(unittest.TestCase):
    def say(self, value, lang="id"):
        return spell(value, lang)[0].text

    def test_an_int_a_float_and_a_decimal_are_their_digit_strings(self):
        self.assertEqual(self.say(0), "nol")
        self.assertEqual(self.say(-12), "minus dua belas")
        self.assertEqual(self.say(2.0, "en"), "two")
        self.assertEqual(self.say(Decimal("2.25"), "en"), "two point two five")
        self.assertEqual(self.say(Decimal("2.50"), "en"), "two point five")

    def test_a_float_with_an_exponent_has_no_exponent(self):
        self.assertEqual(self.say(1e-05, "en"), "zero point zero zero zero zero one")
        self.assertEqual(digit_string(1e-05), "0.00001")
        self.assertEqual(digit_string(-0.0), "0")
        self.assertEqual(digit_string(Decimal("1E+3")), "1000")

    def test_a_float_that_is_not_finite_raises(self):
        for value in (float("inf"), float("nan")):
            with self.assertRaises(InvalidNumberError):
                spell(value, "en")


# "in a hundred" and "the hundred": the lexicon has the two words with their prefix
@pytest.mark.parametrize("text, digits", [
    ("במאה אנשים", "ב-100 אנשים"), ("אני בטוח במאה אחוז", "אני בטוח ב-100 אחוז"), ("במאה מיליארד דולר", "ב-100000000000 דולר"),
    ("אני אקח את המאה דולר", "אני אקח את ה-100 דולר"), ("במאה ועשרים שקל", "ב-120 שקל"), ("ובמאה ימים", "וב-100 ימים"),
    # with vowel marks
    ("בְּמֵאָה אֲנָשִׁים", "בְּ-100 אֲנָשִׁים"),
    # a word with no prefix, a prefix that is no part of the lexicon word, and a first letter of the number word
    ("מאה אנשים", "100 אנשים"), ("למאה אנשים", "ל-100 אנשים"), ("שלושה ימים", "3 ימים"), ("שמונה ילדים", "8 ילדים"),
])
def test_the_prefix_of_a_hundred_stays_before_the_digits(text, digits):
    assert numbers_to_digits(text, "he") == digits


# the preposition ب and لـ of Arabic, and "fit-" (in the) of Maltese, stay in the text
@pytest.mark.parametrize("text, lang, start", [("بالثلاثة", "ar", "ب"), ("لثلاثة أيام", "ar", "ل"), ("fit-tlieta", "mt", "fit-")])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1140: numbers_to_digits drops the preposition of a number word")
def test_a_preposition_stays_before_the_digits(text, lang, start):
    assert numbers_to_digits(text, lang).startswith(start)


if __name__ == "__main__":
    unittest.main()
