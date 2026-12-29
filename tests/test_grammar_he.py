"""Hebrew grammar rules. Each expected value is worked out by hand in the
comment beside it; sources are in numtag/lexicon/he.json."""
import subprocess
import sys
import unittest

import pytest

from helpers import read, sure
from numtag import tag_numbers

C, O, F, D = "cardinal", "ordinal", "fraction", "decimal"


def he(text: str) -> list[tuple[str, str, str]]:
    return read(text, "he")


class TestHebrew(unittest.TestCase):
    def test_the_joiner_is_glued_to_the_last_part(self):
        # 20 + 3 = 23; 1000 + 900 + 80 + 4 = 1984
        self.assertEqual(he("עשרים ושלוש"), [("עשרים ושלוש", "23", C)])
        self.assertEqual(he("אלף תשע מאות שמונים וארבע"), [("אלף תשע מאות שמונים וארבע", "1984", C)])

    def test_a_teen_is_a_unit_and_a_teen_word(self):
        # 3 + 10 = 13, masculine and feminine; שנים and שתים stand only in teens
        self.assertEqual(he("שלושה עשר ילדים"), [("שלושה עשר", "13", C)])
        self.assertEqual(he("שלוש עשרה בנות"), [("שלוש עשרה", "13", C)])
        self.assertEqual(he("שנים עשר"), [("שנים עשר", "12", C)])
        self.assertEqual(he("לפני שנים"), [])

    def test_plural_hundreds_take_a_count(self):
        # 3 x 100 = 300
        self.assertEqual(he("שלוש מאות"), [("שלוש מאות", "300", C)])

    def test_digits_count_hundreds_below_a_thousand(self):
        # 3 x 100 = 300
        self.assertEqual(he("3 מאות"), [("3 מאות", "300", C)])
        # a count of a thousand or more takes no hundred noun: 1000 x 100 is no number here
        self.assertNotIn("100000", [value for _, value, _ in he("1000 מאות")])
        # 0 x 100 is no count of hundreds
        self.assertEqual(he("0 מאות"), [])

    def test_the_dual_holds_its_count(self):
        # אלפיים = 2 x 1000; + 20 + 5 = 2025
        self.assertEqual(he("אלפיים ועשרים וחמש"), [("אלפיים ועשרים וחמש", "2025", C)])
        self.assertEqual(he("שלושת אלפים"), [("שלושת אלפים", "3000", C)])

    def test_a_half_after_a_scale_word_is_half_of_it(self):
        # 10^6 + 10^6 / 2 = 1500000; 3 + 1/2 = 3.5
        self.assertEqual(he("מיליון וחצי"), [("מיליון וחצי", "1500000", C)])
        self.assertEqual(he("שלוש וחצי"), [("שלוש וחצי", "3.5", F)])

    def test_a_lone_fraction_noun_is_one_part(self):
        # רבע = 1/4; שני שלישים = 2/3
        self.assertEqual(he("רבע שעה"), [("רבע", "0.25", F)])
        self.assertEqual(he("שני שלישים"), [("שני שלישים", "2/3", F)])

    def test_prefixes_stay_in_the_span(self):
        # ב + שש = at six; ה + שלישית = the third (feminine)
        self.assertEqual(he("בשש בבוקר"), [("בשש", "6", C)])
        self.assertEqual(he("הפעם השלישית"), [("השלישית", "3", O)])

    def test_the_span_starts_after_an_unused_joiner(self):
        # ו (and) is written joined to the word and starts a new number: the
        # span is the number word, so it starts one character after the ו
        for text, word, value in [
            ("יש לי מכונית ושלוש אופניים", "שלוש", "3"),
            ("קניתי ספר ועשרה עטים", "עשרה", "10"),
            ("ושלושה ילדים", "שלושה", "3"),
            ("שלושה וארבעה", "ארבעה", "4"),
            ("ושליש", "שליש", "1/3"),
            ("ורבע", "רבע", "0.25"),
        ]:
            start = text.index(word)
            mention = tag_numbers(text, "he")[-1]
            self.assertEqual((mention.char_span, mention.text, mention.value), ((start, start + len(word)), word, value), text)
        # the ו is no part of the second number, and the first keeps its own span
        self.assertEqual([(m.char_span, m.text, m.value) for m in tag_numbers("ספר אחד ושני עטים", "he")],
                         [((4, 7), "אחד", "1"), ((9, 12), "שני", "2")])

    def test_a_clitic_after_the_joiner_stays_in_the_span(self):
        # ו comes off; ה and ב stay: "והשלושה" is ו + השלושה, "ובשלושה" is ו + בשלושה
        self.assertEqual([(m.char_span, m.text) for m in tag_numbers("והשלושה הלכו", "he")], [((1, 7), "השלושה")])
        self.assertEqual([(m.char_span, m.text) for m in tag_numbers("ובשלושה", "he")], [((1, 7), "בשלושה")])

    def test_the_joiner_inside_a_number_stays_in_the_span(self):
        # 20 + 3 = 23: the ו joins the unit to the ten
        self.assertEqual([(m.char_span, m.text, m.value) for m in tag_numbers("יש עשרים ושלוש", "he")],
                         [((3, 14), "עשרים ושלוש", "23")])

    def test_niqqud_and_bidi_marks(self):
        # the points do not change the word; a mark before a digit is no gap
        self.assertEqual(he("שְׁלוֹשָׁה"), [("שְׁלוֹשָׁה", "3", C)])
        self.assertEqual(he("‏-5"), [("-5", "-5", C)])

    def test_billion_has_one_value(self):
        # CLDR "1000000000000: ביליון": 10^12 on either scale, so no scale is reported
        mention, = tag_numbers("ביליון", "he")
        self.assertEqual((mention.value, mention.number_scale), ("1000000000000", None))

    def test_the_trillion_is_a_thousand_milliards(self):
        # he.wikipedia: 10^12; 3 x 10^12
        self.assertEqual(he("שלושה טריליון שקלים"), [("שלושה טריליון", "3000000000000", C)])
        self.assertEqual(he("טריליון"), [("טריליון", "1000000000000", C)])
        self.assertEqual(he("מיליארד"), [("מיליארד", "1000000000", C)])

    def test_the_century_and_monday_are_low_confidence(self):
        self.assertEqual(sure("המאה העשרים", "he"), [("המאה", "100", 0.4), ("העשרים", "20", 1.0)])
        self.assertEqual(sure("יום שני", "he"), [("שני", "2", 0.4)])
        self.assertEqual(sure("מאה שקלים", "he"), [("מאה", "100", 1.0)])
        self.assertEqual(sure("שני מיליון", "he"), [("שני מיליון", "2000000", 1.0)])


class TestOpenIssues(unittest.TestCase):
    # Rows each open issue lists. The expected value is the issue's, worked out by hand.

    def test_definite_article_ordinal_is_an_ordinal(self):
        self.assertEqual(read("השני", "he"), [("השני", "2", O)])


class TestPartWordsAndLoneDozen(unittest.TestCase):
    def test_the_definite_masculine_second_is_the_ordinal(self):
        # #782: "היום השני" is the second day; "שני ספרים" is two books
        self.assertEqual(he("היום השני"), [("השני", "2", O)])
        self.assertEqual(he("שני ספרים"), [("שני", "2", C)])

    def test_the_bare_masculine_second_is_the_ordinal_where_no_word_follows(self):
        # Hebrew Wikipedia: «פרק ראשון, פרק שני»; CLDR he: the count that stands alone is «שניים». «יום שני», the second day, is Monday
        for text in ("שני", "פרק שני", "פרק שני.", "(פרק שני)", 'ה"פרק שני"', "יום שני", "ביום שני!", "פרק שני \n",
                     "פרק שני: מבוא", "(פרק שני). מבוא", "פרק שני...", "פרק שני\u200f", "פרק שני\u200f. מבוא"):
            with self.subTest(text=text):
                self.assertEqual(he(text)[0], ("שני", "2", O))

    def test_the_bare_masculine_second_is_the_count_before_a_word(self):
        # two children, two "experts", two (or three) books, Shani Cohen, on Monday morning
        for text in ("שני ילדים", 'שני "מומחים"', "שני (או שלושה) ספרים", "שני – ארוכים", "שני, שלושה ילדים", "שני, 3 ילדים", "שני כהן", "ביום שני בבוקר", "שני\nילדים"):
            with self.subTest(text=text):
                self.assertEqual(he(text)[0], ("שני", "2", C))

    def test_the_count_keeps_its_noun_behind_a_mark(self):
        # in 2 (two) copies; within 2 (two) business days; "two" children; two, (and) maybe three, children; two... children
        for text in ("(שני) ילדים", '"שני" ילדים', "שני, אולי שלושה, ילדים", "שני, ואולי שלושה, ילדים", "שני... ילדים", "שני… ילדים",
                     "שני\u200f ילדים", "שני ₪", "שני %", "פרק שני, קבוצה שנייה"):
            with self.subTest(text=text):
                self.assertEqual(he(text)[0], ("שני", "2", C))
        for text in ("ב-2 (שני) עותקים", "תוך 2 (שני) ימי עסקים"):
            with self.subTest(text=text):
                self.assertEqual(he(text), [("2", "2", C), ("שני", "2", C)])

    def test_a_row_of_dots_in_a_table_of_contents(self):
        # chapter two, on page 12. A pattern that can split the row takes hours for 60 dots, so another process
        # reads the text and the limit stops it
        code = "\n".join(("from numtag import tag_numbers", "for dots in 60, 5000:",
                          "    print([(m.value, m.kind.value) for m in tag_numbers('פרק שני ' + '.' * dots + ' 12', 'he')])"))
        run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60, check=True)
        self.assertEqual(run.stdout, "[('2', 'cardinal'), ('12', 'cardinal')]\n" * 2)

    def test_the_masculine_second_keeps_its_count_in_a_longer_number(self):
        # 2/3; 20 + 2 = 22; 2 x 1000000; -2
        self.assertEqual(he("שני שלישים"), [("שני שלישים", "2/3", F)])
        self.assertEqual(he("עשרים ושני"), [("עשרים ושני", "22", C)])
        self.assertEqual(he("שני מיליון"), [("שני מיליון", "2000000", C)])
        self.assertEqual(he("מינוס שני"), [("מינוס שני", "-2", C)])

    def test_a_plural_part_word_takes_the_count(self):
        # 3/1000 = 0.003 (#784); 3/9 = 1/3 (#783); 3/4 = 0.75 and 12/16 = 0.75 (#785)
        self.assertEqual(he("שלוש אלפיות"), [("שלוש אלפיות", "0.003", F)])
        self.assertEqual(he("שלוש תשיעיות"), [("שלוש תשיעיות", "1/3", F)])
        self.assertEqual(he("שלושה חלקי ארבעה"), [("שלושה חלקי ארבעה", "0.75", F)])
        self.assertEqual(he("שתים עשרה חלקי שש עשרה"), [("שתים עשרה חלקי שש עשרה", "0.75", F)])

    def test_zero_parts_are_one_mention_of_value_zero(self):
        # #787: 0/5, 0/100 and 0/10
        for text in ("אפס חמישיות", "אפס מאיות", "אפס עשיריות"):
            with self.subTest(text=text):
                self.assertEqual(he(text), [(text, "0", C)])

    def test_a_dozen_needs_no_count(self):
        # #919: 12, and 2 x 12 = 24
        self.assertEqual(he("קניתי תריסר ביצים."), [("תריסר", "12", C)])
        self.assertEqual(he("שני תריסר"), [("שני תריסר", "24", C)])


class TestTheSecondInsideANumber(unittest.TestCase):
    def test_the_definite_second_keeps_its_count_inside_a_number(self):
        # 12; 2 x 1000; 2 x 10^6; 20 + 2; 2/3
        for text, mention in (("הכרך השני-עשר כולל", ("השני-עשר", "12", C)), ("הכרך השני עשר", ("השני עשר", "12", C)),
                              ("בפרק השני עשר", ("השני עשר", "12", C)), ("החודש השני עשר", ("השני עשר", "12", C)),
                              ("השני אלפים", ("השני אלפים", "2000", C)), ("השני מיליון", ("השני מיליון", "2000000", C)),
                              ("העשרים והשני", ("העשרים והשני", "22", C)), ("השני חלקי שלוש", ("השני חלקי שלוש", "2/3", F))):
            with self.subTest(text=text):
                self.assertEqual(he(text), [mention])

    def test_a_lone_definite_second_is_a_homograph(self):
        for text in ("היום השני", "המקום השני והשלישי."):
            with self.subTest(text=text):
                first = tag_numbers(text, "he")[0]
                self.assertEqual((first.text, first.kind.value), ("השני", O))
                self.assertLess(first.confidence, 1.0)


if __name__ == "__main__":
    unittest.main()


class TestDigitDecimalTakesAMultiplier(unittest.TestCase):
    def test_a_digit_decimal_takes_meot_as_the_word_decimal_does(self):
        # 2.5 x 100 = 250, as "שתיים נקודה חמש מאות" is
        self.assertEqual(read("שתיים נקודה חמש מאות", "he"), [("שתיים נקודה חמש מאות", "250", C)])
        self.assertEqual(read("2 נקודה 5 מאות", "he"), [("2 נקודה 5 מאות", "250", C)])


class TestMinusBeforeAPrefix(unittest.TestCase):
    def test_a_preposition_or_an_article_after_the_minus_word_gives_a_positive_number(self):
        # "מינוס בשלושה ימים" is "minus, in three days"; the article ה after the minus word stays positive too
        self.assertEqual(he("מינוס בשלושה ימים"), [("בשלושה", "3", C)])
        self.assertEqual(he("מינוס השלושה"), [("השלושה", "3", C)])


# "the 15th century", "in the 19th century", "the ninth century": the word for a hundred is the century
@pytest.mark.parametrize("text, values", [("המאה ה-15", ["15"]), ("במאה ה-19", ["19"]), ("המאה התשיעית", ["9"])])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="#1139: he: «מאה» before the number of a century reads 100")
def test_the_word_for_a_century_is_no_number(text, values):
    assert [value for _, value, _ in he(text)] == values
