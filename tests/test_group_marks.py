"""Each lexicon's group and decimal marks against the CLDR latn number symbols.

CLDR 49.0.0 (unicode-org/cldr-json, cldr-numbers-full/main/<locale>/numbers.json,
main.<locale>.numbers.symbols-numberSystem-latn) gives (group, decimal) below;
pt-BR reads the "pt" file, fr-FR the "fr" file and en-US the "en" file.
zh and ja come from CLDR 47 common/main: zh.xml lines 8280-8282 and ja.xml lines
7213-7215 give the latn decimal and group as "↑↑↑", which inherits root.xml
lines 3455-3457 (decimal ".", group ",").
ko comes from CLDR 47 common/main/ko.xml, which gives both latn symbols as "↑↑↑" too.
vi comes from CLDR 47 common/main/vi.xml: "<decimal>,</decimal>" and "<group>.</group>".
"""
import itertools
import json
import unittest
from pathlib import Path

import numtag.lexicon
from numtag.lexicon import is_reader, load
import pytest
from helpers import read

CLDR = {
    "ar": (",", "."), "ast": (".", ","), "az": (".", ","), "be": ("\xa0", ","), "bg": (" ", ","), "ca": (".", ","), "ca-ES-valencia": (".", ","),
    "bs": (".", ","), "cs": (" ", ","), "da": (".", ","), "de": (".", ","), "de-CH": ("'", "."), "de-LI": ("'", "."), "el": (".", ","), "en": (",", "."), "en-US": (",", "."),
    "es": (".", ","), "eo": ("\u202f", ","), "et": (" ", ","), "eu": (".", ","), "fa": (",", "."), "fi": (" ", ","),
    "fr-BE": (" ", ","), "fr-CH": ("'", ","), "fr-FR": (" ", ","), "fy": (".", ","),
    "gl": (" ", ","), "he": (",", "."), "hr": (".", ","), "hu": (" ", ","), "bn": (",", "."), "hi": (",", "."), "mwr": (",", "."), "ne": (",", "."), "id": (".", ","),
    "it": (".", ","), "kab": (" ", ","), "lt": (" ", ","), "lv": ("\xa0", ","), "mk": (".", ","), "ms": (",", "."), "mt": (",", "."), "nb": (" ", ","),
    "nl": (".", ","), "nn": (" ", ","), "oc": (" ", ","), "pl": (" ", ","), "pt-BR": (".", ","),
    "pt-PT": (" ", ","), "ro": (".", ","), "ru": (" ", ","), "sk": (" ", ","),
    "sl": (".", ","), "sq": ("\xa0", ","), "sr": (".", ","), "sr-Latn": (".", ","), "sv": (" ", ","), "sw": (",", "."), "tr": (".", ","), "uk": (" ", ","),
    "ja": (",", "."), "zh": (",", "."), "ko": (",", "."), "vi": (".", ","), "th": (",", "."), "lb": (".", ","),
}
#: Written pt and gl text groups digits with a dot ("1.500"), where CLDR gives a no-break space.
#: Each lexicon keeps the dot; the ruling is in docs/reading-rules.md.
DOT_EXCEPTIONS = {"cs": ".", "gl": ".", "oc": ".", "pt-PT": "."}
NO_BREAK_SPACE_LANGS = ("et", "fi", "hu", "lt", "nb", "nn", "sv")
#: CLDR 49.0.0 has no numbers file for Aragonese, and Mirandese and the Arabic lects have no CLDR locale.
NO_CLDR_DATA = ("acw", "aeb", "afb", "an", "apc", "arq", "ars", "ary", "arz", "mwl")
#: A plain space, a no-break space and a narrow no-break space.
SPACES = (" ", "\u00a0", "\u202f")
#: The readers. scripts/writer_rbnf.py gives the marks of a writer-only lexicon from CLDR common/main, and no reader uses them.
LEXICONS = sorted(path.stem for path in Path(numtag.lexicon.__file__).parent.glob("*.json") if is_reader(path.stem))
SPACE_GROUP_LANGS = [lang for lang in LEXICONS if load(lang).space_groups]


class TestGroupMarks(unittest.TestCase):
    def test_group_mark_follows_cldr_except_the_named_dot_languages(self):
        for lang, (group, _) in CLDR.items():
            with self.subTest(lang=lang):
                self.assertEqual(load(lang).group_mark, DOT_EXCEPTIONS.get(lang, group))

    def test_the_writer_only_lexicons_with_a_space_have_the_no_break_space_of_cldr(self):
        # CLDR 44, common/main/{af,hy,ka,kk}.xml: "<group> </group>", U+00A0
        folder = Path(numtag.lexicon.__file__).parent  # load() refuses a lexicon with no reader
        for lang in ("af", "hy", "ka", "kk"):
            with self.subTest(lang=lang):
                settings = json.loads((folder / f"{lang}.json").read_text(encoding="utf-8"))["settings"]
                self.assertEqual(settings["group_mark"]["value"], "\u00a0")

    def test_each_exception_differs_from_cldr(self):
        for lang, mark in DOT_EXCEPTIONS.items():
            with self.subTest(lang=lang):
                self.assertNotEqual(CLDR[lang][0], mark)

    def test_decimal_mark_follows_cldr(self):
        for lang, (_, decimal) in CLDR.items():
            with self.subTest(lang=lang):
                self.assertEqual(load(lang).decimal_mark, decimal)

    def test_a_plain_space_and_a_no_break_space_both_group_digits(self):
        for lang in NO_BREAK_SPACE_LANGS:
            for mark in (" ", " "):
                with self.subTest(lang=lang, mark=mark):
                    text = f"Han fick 1{mark}234{mark}567 stk."
                    self.assertEqual(read(text, lang), [(f"1{mark}234{mark}567", "1234567", "cardinal")])

    def test_every_lexicon_has_a_cldr_row_or_is_named_as_a_gap(self):
        self.assertEqual(sorted(set(LEXICONS) - set(CLDR)), list(NO_CLDR_DATA))
        self.assertEqual(sorted(set(CLDR) - set(LEXICONS)), [])

    def test_every_lexicon_that_groups_with_a_space_is_checked_for_mixed_marks(self):
        self.assertIn("sv", SPACE_GROUP_LANGS)
        self.assertEqual(sorted(set(NO_BREAK_SPACE_LANGS) - set(SPACE_GROUP_LANGS)), [])


class TestMixedMarks(unittest.TestCase):
    """One number may hold a plain space, a no-break space and a narrow no-break space,
    in any order. The value is the digits joined: 1 + 000 + 000 is 1000000."""

    def test_two_group_marks_in_any_order(self):
        for lang in SPACE_GROUP_LANGS:
            for first, second in itertools.product(SPACES, repeat=2):
                text = f"1{first}000{second}000"
                with self.subTest(lang=lang, first=first, second=second):
                    self.assertEqual(read(text, lang), [(text, "1000000", "cardinal")])

    def test_three_group_marks_in_any_order(self):
        for lang in SPACE_GROUP_LANGS:
            for marks in itertools.product(SPACES, repeat=3):
                text = "12" + "".join(f"{mark}{group}" for mark, group in zip(marks, ("345", "678", "901")))
                with self.subTest(lang=lang, marks=marks):
                    self.assertEqual(read(text, lang), [(text, "12345678901", "cardinal")])

    def test_mixed_marks_before_a_decimal(self):
        for lang in SPACE_GROUP_LANGS:
            if load(lang).decimal_mark != ",":
                continue
            for first, second in itertools.product(SPACES, repeat=2):
                text = f"1{first}000{second}000,5"
                with self.subTest(lang=lang, first=first, second=second):
                    self.assertEqual(read(text, lang), [(text, "1000000.5", "decimal")])


@pytest.mark.parametrize("lang, text, expected", [
    ('fr-FR', 'le 10 000e visiteur', [('10 000e', "10000", "ordinal")]),
    ('fr-FR', 'le 10\u00a0000e visiteur', [('10\u00a0000e', "10000", "ordinal")]),
    ('ru', '10 000-й посетитель', [('10 000-й', "10000", "ordinal")]),
    ('ru', '10\u00a0000-й посетитель', [('10\u00a0000-й', "10000", "ordinal")]),
    ('sv', 'Han var den 10 000:e besökaren.', [('10 000:e', "10000", "ordinal")]),
    ('sv', 'Han var den 10\u00a0000:e besökaren.', [('10\u00a0000:e', "10000", "ordinal")]),
    ('fi', 'Hän oli museon 10 000. kävijä.', [('10 000', "10000", "ordinal")]),
    ('fi', 'Hän oli museon 10\u00a0000. kävijä.', [('10\u00a0000', "10000", "ordinal")]),
    ('hu', 'a 10 000. látogató', [('10 000', "10000", "ordinal")]),
    ('hu', 'a 10\u00a0000. látogató', [('10\u00a0000', "10000", "ordinal")]),
    ('et', '10 000. külastaja', [('10 000', "10000", "ordinal")]),
    ('et', '10\u00a0000. külastaja', [('10\u00a0000', "10000", "ordinal")]),
])
def test_a_grouped_digit_ordinal_is_one_ordinal(lang, text, expected):
    assert read(text, lang) == expected


#: CLDR common/main/{hi,bn}.xml (commit 951424004be6), latn decimalFormat "#,##,##0.###":
#: one group of three digits, then groups of two. Each value is the digits with the marks removed.
@pytest.mark.parametrize("lang, text, expected", [
    ("hi", "1,00,000 रुपये", [("1,00,000", "100000", "cardinal")]),
    ("hi", "१,००,००० रुपये", [("१,००,०००", "100000", "cardinal")]),
    ("hi", "12,34,56,789 रुपये", [("12,34,56,789", "123456789", "cardinal")]),
    ("hi", "1,00,000.5 किलो", [("1,00,000.5", "100000.5", "decimal")]),
    ("hi", "1,000,000 रुपये", [("1,000,000", "1000000", "cardinal")]),
    ("mwr", "1,00,000 रुपया", [("1,00,000", "100000", "cardinal")]),
    ("bn", "1,00,000 টাকা", [("1,00,000", "100000", "cardinal")]),
    ("bn", "১,০০,০০,০০০ টাকা", [("১,০০,০০,০০০", "10000000", "cardinal")]),
])
def test_indian_digit_grouping_reads_one_number(lang, text, expected):
    assert read(text, lang) == expected


@pytest.mark.parametrize("lang, text", [
    ("hi", "1,0,00"), ("hi", "1,00,00"), ("hi", "1,00,2"), ("bn", "১,০,০০"), ("en", "1,00,000"),
])
def test_another_grouping_is_no_number(lang, text):
    assert read(text, lang) == []



class TestGroupedDigitOrdinals(unittest.TestCase):
    """The suffix on the last group marks the whole number as an ordinal.
    Vikidia, "Vikidia:10 000e article", writes "c'est donc bien Fusée qui est
    le 10 000ème article": 10 000 + "ème" is the ten-thousandth. Each
    suffix is the lexicon's own, with its source there."""

    ROWS = (("fr-FR", "le 10{}000e visiteur", "10{}000e"), ("fr-FR", "le 10{}000ème article", "10{}000ème"),
            ("ru", "10{}000-й посетитель", "10{}000-й"), ("sv", "Han var den 10{}000:e besökaren.", "10{}000:e"),
            ("fi", "Hän oli museon 10{}000. kävijä.", "10{}000"), ("hu", "a 10{}000. látogató", "10{}000"),
            ("et", "10{}000. külastaja", "10{}000"))

    def test_a_space_or_the_group_mark_before_the_last_group(self):
        for lang, text, span in self.ROWS:
            for mark in (" ", " ", load(lang).group_mark):
                with self.subTest(lang=lang, mark=mark):
                    self.assertEqual(read(text.format(mark), lang), [(span.format(mark), "10000", "ordinal")])

    def test_every_group_before_the_suffix_counts(self):
        self.assertEqual(read("le 1 000 000e jour", "fr-FR"), [("1 000 000e", "1000000", "ordinal")])
        self.assertEqual(read("the 10,000th visitor", "en"), [("10,000th", "10000", "ordinal")])

    def test_a_group_of_other_than_three_digits_is_another_number(self):
        self.assertEqual(read("page 10 2e ligne", "fr-FR"), [("10", "10", "cardinal"), ("2e", "2", "ordinal")])

    def test_a_german_period_after_groups_needs_its_cue(self):
        # the cue counts from the first group: "der" makes the period an ordinal mark;
        # five digits with no cue end a sentence
        self.assertEqual(read("der 10 000. Besucher", "de"), [("10 000", "10000", "ordinal")])
        self.assertEqual(read("Es waren 10 000. Danach kam er.", "de"), [("10 000", "10000", "cardinal")])
