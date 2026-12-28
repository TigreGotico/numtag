"""The writer: the golden file, the round trip, the interpreter and the API."""
import json
import random
import re
import sys
import tempfile
import unittest
from collections import Counter
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path
from unittest import mock

import pytest

import numtag
from numtag import Scale, Kind, OutOfRangeError, capabilities, SpokenForm, SpellingReason, UnsupportedLanguageError, spell, tag_numbers
from numtag.lexicon import load
from numtag import lexicon as lexicon_module
from numtag import tagger as tagger_module
from numtag import writer as writer_module
import golden_writers

PACKAGE = Path(numtag.__file__).parent
LEXICONS = PACKAGE / "lexicon"
WRITER_KEY = sorted(path.stem for path in LEXICONS.glob("*.json") if "writer" in json.loads(path.read_text("utf-8")))
WRITERS = sorted(name for name in WRITER_KEY if json.loads((LEXICONS / f"{name}.json").read_text("utf-8"))["writer"])
FRACTION_WRITERS = [name for name in WRITERS
                    if json.loads((LEXICONS / f"{name}.json").read_text("utf-8"))["writer"].get("fraction") is not None]
# The writers that a reader reads back: a writer-only lexicon reads nothing.
READ_BACK = [name for name in WRITERS if lexicon_module.is_reader(name)]
READ_BACK_ORDINALS = [name for name in READ_BACK if "ordinal" in writer_module._writer(name).forms]
# ar and the lects that extend it
ARABIC = {"ar", *(name for name in WRITERS if json.loads((LEXICONS / f"{name}.json").read_text("utf-8")).get("extends") == "ar")}


# https://github.com/TigreGotico/numtag/issues/305: the pt-PT reader splits an ordinal with two scale
# groups and lacks the ordinal scale words above "bilionésimo".
ISSUE_305 = re.compile(r"(?:ilionésim[ao].*){2}|(?:mil|ilion)ésim[ao] .*(?:mil|ilion)ésim[ao]|(?<!b)(?<!m)ilionésim[ao]")


def _issue_305(lang: str, text: str) -> bool:
    return lang in ("pt-PT", "pt-BR") and bool(ISSUE_305.search(text))


ISSUE_315 = re.compile(r"\w+(?:mil|llon)ésim[oa]s?\b|^ésimo$"
                       r"|^(?:un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|cien)avo$")  # the rest part of "treintaiunavo", "mildiezavo"


def _issue_315(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/315: the es reader misses fused scale ordinals ("dosmilésimo"); a unit with "avo" is a
    part of a fused word in the writer rules and no fraction of its own."""
    return lang == "es" and bool(ISSUE_315.search(text))


ISSUE_318 = re.compile(r"(?:bilion|biliard|trilion|quadrilion)[a-z]*esim[oaie]\b|(?:milion|miliard)(?!esim)[a-z]+(?:esim|decim)[oaie]\b")


def _issue_318(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/318: the it reader misses an ordinal of "bilione" and up,
    and a fused scale ordinal with a rest ("milioneunesimo")."""
    return lang == "it" and bool(ISSUE_318.search(text))


ISSUE_323 = re.compile(r"(?:centesim|millesim)[oa] (?:prim|second|decim|undicesim)[oa]$")


def _issue_323(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/323: the it reader reads "centesimo decimo" as two ordinals."""
    return lang == "it" and bool(ISSUE_323.search(text))


ISSUE_325 = re.compile(r"(?:billion|billiard|trillion)ième")


def _issue_325(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/325: the fr reader misses ordinals of "billion" and up."""
    return lang.startswith("fr-") and bool(ISSUE_325.search(text))


ISSUE_329 = re.compile(r"^(?:al|a|de)$|sut[ăe]lea|sut[ae]$|mielea|miilea|mia$|(?:milion|miliard|bilion|biliard|trilion)(?:ulea|a)$|(?:milioan|miliard|bilioan|biliard|trilioan)elea$")


def _issue_360(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/360: the eu reader does not read a part of more than one word
    ("hogeita baten bat"); its last word is also the genitive of the count ("etxe baten")."""
    return lang == "eu" and text in ("baten", "biren", "hiruren", "lauren")


def _sv_fused(lang: str, word: str) -> bool:
    """sv "et" is "ett" fused with "tusen" ("ettusen", "tjugoettusen", CLDR sv %%spellout-numbering-t "1: et;"): a
    part of a word, never a word."""
    return lang == "sv" and word == "et"


def _bn_rin(lang: str, word: str) -> bool:
    """bn "ঋণ" is the minus word of the writer (CLDR bn "-x: ঋণ >>;") and also the noun 'loan, debt', so the
    reader does not take it as minus."""
    return lang == "bn" and word == "ঋণ"


def _issue_373(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/373: the kab bound words read only inside a number."""
    return lang == "kab" and text in ("juǧ", "wis", "tis", "n")


def _issue_329(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/329: the ro reader leaves out the article "al"/"a" and misses
    the ordinals of a counted hundred, thousand or scale word ("al o sutălea", "al două miilea"). The bare words
    "al", "a" and "de" are exempt too: the reader reads "de" only inside a number ("douăzeci de mii")."""
    if lang != "ro":
        return False
    bare = re.sub(r"^(?:al|a) ", "", text)
    if ISSUE_329.search(bare) or ISSUE_329.search(text):
        return True
    return bare != text and [(m.text, m.kind) for m in tag_numbers(bare, lang)] == [(bare, Kind.ORDINAL)]


SCALE_ORDINAL_GL = re.compile(r"\b(?:mil|millon|billon|trillon)ésim[oa]\b")


def _issue_331(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/331: the gl reader splits an ordinal with two scale ordinals."""
    return lang == "gl" and len(SCALE_ORDINAL_GL.findall(text)) >= 2


def _issue_343(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/343: the en reader reads "one hundredth" and ", five hundredth"
    as fractions."""
    return lang in ("en", "en-US") and re.search(r"(^|, )([a-z-]+ )?(hundred|thousand|[a-z]+illion)th$", text) is not None


def _da_hundred(lang: str, text: str) -> bool:
    """sproget.dk «Den 101. dalmatiner»: the ordinal 100 is "hundrede", "fordi den falder helt eller delvis sammen med
    mængdetallet", so a round hundred reads as the cardinal. The ordinal "tusinde" (CLDR da) is also the cardinal
    "tusind(e)" of sproget.dk «Et eller flere ord»."""
    return lang == "da" and text.endswith(("hundrede", "tusinde"))


def _issue_339(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/339: the nl reader splits "een miljoenste" into een + miljoenste."""
    return lang == "nl" and re.fullmatch(r"een \w+(joen|jard)ste", text) is not None


def _issue_890(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/890: «ثمن» is 1/8 and also "price", and the reader finds no number in it."""
    return lang in ARABIC and text == "ثمن"


def _ar_bound(lang: str, text: str) -> bool:
    """The lexicon marks أحد, إحدى and the ordinals الحادي and حادية as bound: they read only before عشر, عشرة or a ten,
    so the bare word is no number. The definite six الست is "the lady" alone and reads only inside a number."""
    return lang in ARABIC and text in ("إحدى", "الحادي", "الحادية", "حادية", "الست")


def _mwl_bint(lang: str, text: str) -> bool:
    """The mwl lexicon holds each of 21 to 29 as one entry ("bint'i un", "bint' uito"), so the rule word "bint'i" or "bint'"
    is part of a form and no number by itself."""
    return lang == "mwl" and text in ("bint'", "bint'i")


def _ast_fused_part(lang: str, text: str) -> bool:
    """The parts of a fused -avu word ("trentaiunavu") in the writer rules: a unit with "avu" is no fraction of
    its own, and a count with no accent is no word outside the fused word."""
    return lang == "ast" and bool(re.fullmatch(r"(?:un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)avu"
                                               r"|dieciseis|ventiun|ventidos|ventitres|ventiseis", text))


def _lt_stem(lang: str, text: str) -> bool:
    """The CLDR 48 lt rule set %%spellout-cardinal-stem-few holds stems ("ketur", "vienuolik") that a rule joins to an
    ending ("=%%spellout-cardinal-stem-few=i" is "keturi"): a stem is no word by itself."""
    return lang == "lt" and bool(re.fullmatch(r"ketur|penk|šeš|septyn|aštuon|devyn|vienuolik|dvylik|trylik|(?:ketur|penk|šeš|septyn|aštuon|devyn)iolik", text))


KO_LONE_DIGIT = re.compile(r"(?:^| )[영일이삼사오육칠팔구]$")


def _issue_982(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/982: the ko reader reads a Sino-Korean digit only inside a longer
    word, so it misses "오" and the last word of "만 일"."""
    return lang == "ko" and KO_LONE_DIGIT.search(text) is not None


def _issue_983(lang: str, text: str) -> bool:
    """https://github.com/TigreGotico/numtag/issues/983: the vi reader reads "không" and "năm" only inside a longer
    number, and so the words "mốt", "tư", "lăm", "nhất" and "nhì" that no number holds alone."""
    return lang == "vi" and text in ("không", "năm", "mốt", "tư", "lăm", "nhất", "nhì")


def _vi_thu(lang: str, text: str) -> bool:
    """vi "thứ" makes the cardinal after it an ordinal, and alone it is the noun "kind"."""
    return lang == "vi" and text == "thứ"


def _issue_985(lang: str, text: str) -> bool:
    """A comma before a last part below 100 gives two numbers, a wrong value for "elfu kumi, moja" (10001): a list looks the same."""
    return lang == "sw" and bool(re.search(r", (?!mia\b|elfu\b|\w+lioni\b)", text))


def _sw_no_count(lang: str, text: str) -> bool:
    """A Swahili scale word above "elfu" needs a count. The ordinal particle "wa" and the comma between two classes are no number."""
    return lang == "sw" and text in (",", "milioni", "bilioni", "trilioni", "kvadrilioni", "wa")


def _lv_prefix(lang: str, text: str) -> bool:
    """The CLDR lv rule set %%spellout-prefixed holds the unit stems that a rule joins to "padsmit", "desmit", "simt" or
    "tūkstoš" ("div" in "divdesmit"): a stem is no word by itself."""
    return lang == "lv" and text in ("vien", "div", "četr", "piec", "seš", "septiņ", "astoņ", "deviņ")


# The known reader defects that each test skips, one language per line. Each predicate also checks its language.
CARDINAL_SKIPS = {
    "ko": (_issue_982,),
    "vi": (_issue_983,),
    "sw": (_issue_985,),
}

UNREAD_WORD_SKIPS = {
    **dict.fromkeys(ARABIC, (_ar_bound, _issue_890)),
    "ast": (_ast_fused_part,),
    "bn": (_bn_rin,),
    "es": (_issue_315,),
    "eu": (_issue_360,),
    "fr": (_issue_325,),
    "kab": (_issue_373,),
    "lt": (_lt_stem,),
    "lv": (_lv_prefix,),
    "mwl": (_mwl_bint,),
    "pt": (_issue_305,),
    "ro": (_issue_329,),
    "vi": (_issue_983, _vi_thu),
    "sv": (_sv_fused,),
    "sw": (_sw_no_count,),
}

ORDINAL_SKIPS = {
    "da": (_da_hundred,),
    "en": (_issue_343,),
    "es": (_issue_315,),
    "fr": (_issue_325,),
    "gl": (_issue_331,),
    "it": (_issue_318, _issue_323),
    "nl": (_issue_339,),
    "pt": (_issue_305,),
    "ro": (_issue_329,),
    "sw": (_issue_985,),
}


def _skipped(skips: dict, lang: str, text: str) -> bool:
    return any(skip(lang, text) for skip in skips.get(lang.split("-")[0], ()))


def _file(name: str) -> dict:
    return json.loads((LEXICONS / f"{name}.json").read_text(encoding="utf-8"))


EU_CASE_RULESETS = ("absolutive", "inessive", "ablative", "allative", "genitive", "locative-genitive", "below-1000000")

class Variants:
    """Lexicons written to a directory that the loader reads in place of the shipped ones."""

    def __init__(self, test: unittest.TestCase):
        directory = tempfile.TemporaryDirectory()
        test.addCleanup(directory.cleanup)
        self.path = Path(directory.name)
        for path in LEXICONS.glob("*.json"):
            (self.path / path.name).symlink_to(path)
        patch = mock.patch.object(lexicon_module, "_HERE", self.path)
        patch.start()
        test.addCleanup(patch.stop)
        names = mock.patch.object(tagger_module, "LEXICONS", tagger_module.LEXICONS)
        names.start()
        test.addCleanup(names.stop)
        test.addCleanup(tagger_module.lexicon_name.cache_clear)
        writer_module._writer.cache_clear()
        test.addCleanup(writer_module._writer.cache_clear)
        writer_module._case_names.cache_clear()
        test.addCleanup(writer_module._case_names.cache_clear)
        test.addCleanup(load.cache_clear)

    def write(self, name: str, data: dict) -> None:
        target = self.path / f"{name}.json"
        target.unlink(missing_ok=True)
        target.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tagger_module.LEXICONS = tuple(sorted({*tagger_module.LEXICONS, name}))
        tagger_module.lexicon_name.cache_clear()
        load.cache_clear()


def _tiny(rules: list[dict], **forms) -> dict:
    """An Indonesian lexicon with a writer block of one cardinal rule set."""
    data = _file("id")
    data["writer"] = {"source": "test", "rulesets": {"cardinal": {"source": "test", "rules": rules}},
                      "forms": {"cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}]}, **forms},
                      "decimal": {"word": "koma", "places": 3, "source": "test"}}
    return data


class TestDecimalFractionWords(unittest.TestCase):
    """https://github.com/TigreGotico/numtag/issues/486: a decimal that the lexicon names as a fraction word
    also takes that word, after the decimal spellings."""

    CASES = [
        ("ne", "2.25", ["दुई दशमलव दुई पाँच", "सवा दुई"]),
        ("ne", "11.5", ["एघार दशमलव पाँच", "साढे एघार"]),
        ("ne", "10.75", ["दस दशमलव सात पाँच", "पौने एघार"]),
        ("ne", "0.5", ["शुन्य दशमलव पाँच", "आधा"]),
        ("ne", "1.25", ["एक दशमलव दुई पाँच", "सवा"]),
        ("ne", "1.5", ["एक दशमलव पाँच", "डेढ"]),
        ("ne", "2.5", ["दुई दशमलव पाँच", "अढाई"]),
        ("hi", "2.5", ["दो दशमलव पाँच", "ढाई"]),
        ("hi", "3.5", ["तीन दशमलव पाँच", "साढ़े तीन"]),
        ("bn", "3.25", ["তিন দশমিক দুই পাঁচ", "সওয়া তিন"]),
        ("bn", "10.5", ["দশ দশমিক পাঁচ", "সাড়ে দশ"]),
        ("bn", "1.5", ["এক দশমিক পাঁচ", "দেড়"]),
    ]

    def test_bn_fraction_words_are_canonical(self):
        # Samsad p. 963 "সওয়া তিন three and a quarter", p. 1002 "সাড়ে দশ ten and a half", p. 515 দেড় 1 1/2
        # Samsad p. 106 আড়াই "two and a half times"; Thompson, Bengali (2012), p. 374 "two and a half arai"
        for value, text, decimal in (("13/4", "সওয়া তিন", "3.25"), ("21/2", "সাড়ে দশ", "10.5"), ("3/2", "দেড়", "1.5"),
                                     ("5/2", "আড়াই", "2.5")):
            with self.subTest(value=value):
                self.assertEqual(spell(value, "bn")[0].text, text)
                self.assertEqual([m.value for m in tag_numbers(text, "bn")], [decimal])

    def test_fraction_word_variants(self):
        for lang, value, expected in self.CASES:
            with self.subTest(lang=lang, value=value):
                spellings = spell(value, lang)
                self.assertEqual([s.text for s in spellings], expected)
                self.assertEqual(spellings[-1].reason, SpellingReason.VARIANT_SPELLING)
                self.assertEqual([m.value for m in tag_numbers(expected[-1], lang)], [value])

    def test_explicit_decimals_keep_digits(self):
        self.assertEqual([s.text for s in spell("2.25", "ne", decimals="digits")], ["दुई दशमलव दुई पाँच"])


# Internetová jazyková příručka §791 (Papers/Languages/Slavic/ijc_prirucka_791_viceslovne_cislovkove_vyrazy.html),
# the first form of each example, with the part word that the page shows in parentheses.
CS_PAGE = {"0.1": "nula celá jedna desetina", "0.2": "nula celá dvě desetiny", "0.5": "nula celá pět desetin",
           "1.2": "jedna celá dvě desetiny", "1.4": "jedna celá čtyři desetiny", "1.9": "jedna celá devět desetin",
           "2.3": "dvě celé tři desetiny", "5.1": "pět celých jedna desetina",
           "25.4": "dvacet pět celých čtyři desetiny", "100.6": "sto celých šest desetin",
           "103.8": "sto tři celé osm desetin", "1000.05": "tisíc celých pět setin",
           "1024.007": "tisíc dvacet čtyři celé sedm tisícin"}
CS_SILVER = {"1.5": "jedna celá pět desetin", "-1.5": "minus jedna celá pět desetin",
             "3.14": "tři celé čtrnáct setin", "12.25": "dvanáct celých dvacet pět setin"}


class TestCzechDecimal(unittest.TestCase):
    def test_a_decimal_reads_as_the_examples_of_the_page(self):
        for value, text in CS_PAGE.items():
            with self.subTest(value):
                self.assertEqual(spell(value, "cs")[0].text, text)

    def test_a_decimal_that_the_page_does_not_show_follows_its_pattern(self):
        for value, text in CS_SILVER.items():
            with self.subTest(value):
                self.assertEqual(spell(value, "cs")[0].text, text)

    def test_a_decimal_reads_back_as_one_mention_of_its_value(self):
        for value in (*CS_PAGE, *CS_SILVER):
            with self.subTest(value):
                found = tag_numbers(spell(value, "cs")[0].text, "cs")
                self.assertEqual([(m.kind, m.value) for m in found], [(Kind.DECIMAL, value)])

    def test_the_short_form_of_the_page_reads_back(self):
        for text, value in (("jedna celá dvě", "1.2"), ("jedna celá dva", "1.2"), ("dvě celé tři", "2.3"),
                            ("pět celých jedna", "5.1"), ("nula celá pět", "0.5"), ("sto tři celých osm", "103.8")):
            with self.subTest(text):
                self.assertEqual([(m.kind, m.value) for m in tag_numbers(text, "cs")], [(Kind.DECIMAL, value)])


class TestDecimalPlural(unittest.TestCase):
    def test_a_lexicon_with_two_categories_reads_as_before(self):
        self.assertEqual(spell("2.5", "ru")[0].text, "две целых пять десятых")
        self.assertEqual(spell("1.5", "ru")[0].text, "одна целая пять десятых")
        self.assertEqual(spell("0.5", "ru")[0].text, "ноль целых пять десятых")


class TestFractionVariantWords(unittest.TestCase):
    """The ``variant_words`` of the fraction block follow the canonical form (#522, #523, #526)."""

    CASES = [
        # Priberam, meio: «metade de um todo»
        ("pt-PT", "1/2", ["um meio", "meio"]),
        ("pt-BR", "1/2", ["um meio", "meio"]),
        # DPD «fraccionarios»: «1/2 mitad o medio medio», «1/3 tercio tercera (parte)»
        ("es-CO", "1/2", ["un medio", "medio"]),
        ("es-CO", "1/3", ["un tercio", "una tercera parte"]),
        # Amtliches Regelwerk § 56 (6.1): «nach drei viertel Stunden», «ein zehntel Millimeter»,
        # «in fünf hundertstel Sekunden»
        ("de", "3/4", ["drei Viertel", "drei viertel"]),
        ("de", "1/10", ["ein Zehntel", "ein zehntel"]),
        ("de", "5/100", ["fünf Hundertstel", "fünf hundertstel"]),
        # e-ANS § 7.3: «een kwart (en twee kwart ( 2 / 4 ), drie kwart ( 3 / 4 ))»
        ("nl", "1/4", ["een vierde", "een kwart"]),
        ("nl", "2/4", ["twee vierde", "twee kwart"]),
        ("nl", "3/4", ["drie vierde", "drie kwart"]),
    ]

    def test_variants_follow_the_canonical(self):
        for lang, value, expected in self.CASES:
            with self.subTest(lang=lang, value=value):
                spellings = spell(value, lang)
                self.assertEqual([s.text for s in spellings], expected)
                self.assertEqual([s.reason for s in spellings[1:]], [SpellingReason.VARIANT_SPELLING])

    def test_every_variant_reads_back(self):
        for lang, value, expected in self.CASES:
            with self.subTest(lang=lang, value=value):
                mentions = tag_numbers(expected[-1], lang)
                self.assertEqual([m.text for m in mentions], [expected[-1]])
                self.assertEqual(Fraction(mentions[0].value), Fraction(value))

    def test_a_pattern_skips_an_improper_or_negative_fraction(self):
        self.assertEqual([s.text for s in spell("5/4", "nl")], ["vijf vierde"])
        self.assertEqual([s.text for s in spell("-3/4", "nl")], ["min drie vierde"])
        self.assertEqual([s.text for s in spell("2.25", "ne", places=2)], ["दुई दशमलव दुई पाँच"])


class TestHindi(unittest.TestCase):
    """CLDR RBNF hi: the Indian scale and the ordinal endings."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "hi", **kw)[0].text

    def test_cardinals_count_in_lakh_and_crore(self):
        self.assertEqual([self.say(n) for n in ("21", "101", "150000", "1000000", "123456789")],
                         ["इक्कीस", "एक सौ एक", "एक लाख पचास हज़ार", "दस लाख",
                          "बारह करोड़ चौंतीस लाख छप्पन हज़ार सात सौ नवासी"])

    def test_hajar_without_the_nukta_comes_after_hazar(self):
        # CLDR RBNF hi "1000: ←← हज़ार[ →→];" first; Guru 1927 §176 p. 128 prints "साढ़े तीन हजार" = 3500 without the nukta
        def every(value):
            return [s.text for s in spell(value, "hi")]
        self.assertEqual(every("1000"), ["एक हज़ार", "एक हजार"])
        self.assertEqual(every("12000"), ["बारह हज़ार", "बारह हजार"])
        self.assertEqual(every("-3000"), ["ऋण तीन हज़ार", "ऋण तीन हजार"])
        self.assertEqual(every("123456"), ["एक लाख तेईस हज़ार चार सौ छप्पन", "एक लाख तेईस हजार चार सौ छप्पन"])
        self.assertEqual(every("2500")[:2], ["दो हज़ार पाँच सौ", "दो हजार पाँच सौ"])
        self.assertEqual(every("999"), ["नौ सौ निन्यानवे"])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#531: the place word of a scale fraction comes from the first cardinal "
                       "rule set; no format 15 key gives it a variant spelling, so साढ़े तीन हजार is not offered")
    def test_hajar_after_a_scale_fraction(self):
        self.assertIn("साढ़े तीन हजार", [s.text for s in spell("3500", "hi")])

    def test_the_reader_reads_every_hajar_spelling_back(self):
        values = [1000, 2500, 12000, 123456, 3500, 100000, 1000000, 99999, 123456789]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 9), 200)
        failures = []
        for value in values:
            spellings = [s.text for s in spell(str(value), "hi")]
            hajar = [spellings[0].replace("हज़ार", "हजार")] if value // 1000 % 100 else []
            # a scale fraction («साढ़े तीन हज़ार») can also have its own spelling with हजार (#531)
            twins = {t.replace("हज़ार", "हजार") for t in spellings[1:] if "हज़ार" in t}
            if ("हज़ार" in spellings[0]) != bool(hajar) or [t for t in spellings if "हजार" in t and t not in twins] != hajar:
                failures.append((value, spellings))
            for text in spellings:
                found = [(m.text, m.value, m.kind) for m in tag_numbers(text, "hi")]
                if found != [(text, str(value), Kind.CARDINAL)]:
                    failures.append((value, text, found))
        self.assertEqual(failures[:5], [])

    def test_ordinals_by_gender(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "4", "6", "7", "9", "100", "101")],
                         ["पहला", "चौथा", "छठा", "सातवाँ", "नवाँ", "एक सौवाँ", "एक सौ एकवाँ"])

    def test_the_standard_words_of_khn(self):
        """KHN 2016 §5.1 p. 52, where it differs from CLDR hi."""
        self.assertEqual([self.say(n) for n in ("15", "44", "53", "63", "87", "88", "91", "99")],
                         ["पंद्रह", "चवालीस", "तिरपन", "तिरसठ", "सतासी", "अठासी", "इक्यानवे", "निन्यानवे"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL, gender="feminine") for n in ("1", "5", "21")],
                         ["पहली", "पाँचवीं", "इक्कीसवीं"])

    def test_the_cldr_spellings_follow_the_khn_words(self):
        """KHN 2016 §5.1 p. 52 writes चवालीस, तिरपन, सतासी; CLDR hi writes चौवालीस, तिरेपन, सत्तासी."""
        rows = {"17387825": "एक करोड़ तिहत्तर लाख सत्तासी हज़ार आठ सौ पच्चीस",
                "16125044": "एक करोड़ इकसठ लाख पच्चीस हज़ार चौवालीस",
                "853": "आठ सौ तिरेपन",
                "6687532": "छियासठ लाख सत्तासी हज़ार पाँच सौ बत्तीस"}
        for value, gold in rows.items():
            self.assertIn(gold, [s.text for s in spell(value, "hi")], value)
            self.assertEqual([(m.text, m.value) for m in tag_numbers(gold, "hi")], [(gold, value)], value)
        self.assertEqual([[s.text for s in spell(n, "hi")] for n in ("44", "53", "87")],
                         [["चवालीस", "चौवालीस"], ["तिरपन", "तिरेपन"], ["सतासी", "सत्तासी"]])

    def test_a_fraction_reads_over(self):
        self.assertEqual([self.say(f) for f in ("1/5", "13/47")], ["एक बटा पाँच", "तेरह बटा सैंतालीस"])

    def test_the_fraction_words_of_khn(self):
        """KHN 2016 §5.3 p. 53: ¼ ½ ¾ 1¼ 1½ 1¾ 2¼ 2½ 2¾ 3¼ 3½; Guru 1927 §174 "तिहाई"."""
        values = ("1/4", "1/2", "3/4", "5/4", "3/2", "7/4", "9/4", "5/2", "11/4", "13/4", "7/2", "1/3", "2/3")
        self.assertEqual([self.say(v) for v in values],
                         ["एक चौथाई", "आधा", "पौन", "सवा", "डेढ़", "पौने दो", "सवा दो", "ढाई", "पौने तीन", "सवा तीन",
                          "साढ़े तीन", "एक तिहाई", "दो-तिहाई"])

    def test_a_quarter_word_before_a_hundred_waits_for_the_scale(self):
        # "सवा सौ" is 125 (Guru §176), so 100¼ and 99¾ (पौने सौ would be 75) read over
        self.assertEqual([self.say(v) for v in ("401/4", "399/4", "199/2")],
                         ["चार सौ एक बटा चार", "तीन सौ निन्यानवे बटा चार", "साढ़े निन्यानवे"])

    def test_the_reader_reads_every_fraction_spelling_back(self):
        failures = []
        for bottom in range(2, 13):
            for top in range(1, 5 * bottom):
                if top % bottom == 0:
                    continue
                for spelling in spell(f"{top}/{bottom}", "hi"):
                    found = [(m.text, Fraction(m.value), m.kind.value) for m in tag_numbers(spelling.text, "hi")]
                    if found != [(spelling.text, Fraction(top, bottom), "fraction")]:
                        failures.append((top, bottom, spelling.text, found))
        self.assertEqual(failures[:5], [])

    def test_a_fraction_word_counts_a_scale_word(self):
        """Guru 1927 §176 p. 128: "सवा सौ" = 125; ढाई सौ = 250; "साढ़े तीन हजार" = 3500; "पौने पाँच लाख" = 475000."""
        cases = (("125", "सवा सौ"), ("250", "ढाई सौ"), ("3500", "साढ़े तीन हज़ार"), ("475000", "पौने पाँच लाख"))
        self.assertEqual([[s.text for s in spell(v, "hi")][-1:] for v, _ in cases], [[text] for _, text in cases])
        self.assertEqual([[(m.text, m.value) for m in tag_numbers(t, "hi")] for _, t in cases],
                         [[(t, v)] for v, t in cases])

    def test_only_a_sourced_fraction_word_counts_a_scale_word(self):
        # no saved source prints "पाव हजार", "पौन सौ", "डेढ़ सौ", "सवा दो सौ", "पौने दस सौ" or "सवा दस सौ"
        values = ("250", "75", "500", "150", "225", "975", "1025", "1250")
        self.assertEqual([[s.text for s in spell(v, "hi")] for v in values],
                         [["दो सौ पचास", "ढाई सौ"], ["पचहत्तर"], ["पाँच सौ"], ["एक सौ पचास"], ["दो सौ पच्चीस"],
                          ["नौ सौ पचहत्तर"], ["एक हज़ार पच्चीस", "एक हजार पच्चीस"],
                          ["एक हज़ार दो सौ पचास", "एक हजार दो सौ पचास", "सवा हज़ार"]])

    def test_pav_is_a_variant_of_a_quarter(self):
        # Guru 1927 §175 p. 127: "पाव = ¼"
        self.assertEqual([s.text for s in spell("1/4", "hi")], ["एक चौथाई", "पाव"])

    def test_the_maximum_is_the_cldr_maximum(self):
        # CLDR RBNF hi spells words below 10^18; "एक लाख खरब" is 10^5 x 10^11
        self.assertEqual(self.say("1" + "0" * 16), "एक लाख खरब")
        with self.assertRaises(ValueError):
            self.say("1" + "0" * 18)


class TestMarwari(unittest.TestCase):
    def say(self, value):
        return spell(value, "mwr")[0].text

    def test_the_fraction_words_of_bahal(self):
        """Bahal 1964 §5.2.2 p. 60: ¼ ½ ¾ 1¼ 1½ 2½ 3½ 4½, and पूणौ, सवा, साढौ before a count: 1¾ 2¼ 3½."""
        values = ("1/4", "1/2", "3/4", "5/4", "3/2", "5/2", "7/2", "9/2", "7/4", "9/4", "11/4", "11/2")
        self.assertEqual([self.say(v) for v in values],
                         ["पाव", "आधौ", "पूणौ", "सवा", "डोढ", "ढाई", "सूटौ", "ढचौ", "पूणौ दो", "सवा दो", "पूणौ तीन",
                          "साढौ पाच"])

    def test_a_fraction_word_counts_a_hundred(self):
        """Bahal 1964 §5.2.2 p. 60: "सवा सौ 125", "डोढ सौ 150"."""
        cases = (("125", "सवा सौ"), ("150", "डोढ सौ"), ("175", "पूणौ दो सौ"))
        self.assertEqual([[s.text for s in spell(v, "mwr")][-1] for v, _ in cases], [t for _, t in cases])
        self.assertEqual([[(m.text, m.value) for m in tag_numbers(t, "mwr")] for _, t in cases],
                         [[(t, v)] for v, t in cases])

    def test_the_three_quarter_variants_of_bahal(self):
        """Bahal 1964 §5.2.2 p. 60: "पूंण~पूंणौ, पूणौ ¾"."""
        self.assertEqual([s.text for s in spell("3/4", "mwr")], ["पूणौ", "पूंणौ", "पूंण"])

    def test_the_variants_of_one_and_a_half_and_three_and_a_half(self):
        """Bahal 1964 §5.2.2 p. 60: "डोड, डोडौ 1½", "साढौ तीन~साढा तीन 3½"."""
        cases = (("3/2", ["डोढ", "डोडौ", "डोड"]), ("7/2", ["सूटौ", "साढौ तीन", "साढा तीन"]))
        self.assertEqual([[s.text for s in spell(v, "mwr")] for v, _ in cases], [texts for _, texts in cases])
        self.assertEqual([[(m.text, m.value) for t in texts for m in tag_numbers(t, "mwr")] for _, texts in cases],
                         [[(t, "1.5") for t in cases[0][1]], [(t, "3.5") for t in cases[1][1]]])

    def test_a_half_counts_three_hundred(self):
        """Bahal 1964 §5.2.2 p. 60: "साढौ तीन ... ३५०"; no other form of 3½ before सौ."""
        self.assertEqual([s.text for s in spell("350", "mwr")], ["तीन सौ पच्चास", "तीन सौ पचास", "साढौ तीन सौ"])
        self.assertEqual([(m.text, m.value) for m in tag_numbers("साढौ तीन सौ", "mwr")], [("साढौ तीन सौ", "350")])
        texts = [s.text for s in spell("450", "mwr")]
        self.assertEqual(texts, ["च्यार सौ पच्चास", "चार सौ पचास", "च्यार सौ पचास", "साढौ च्यार सौ"])
        self.assertEqual([[m.value for m in tag_numbers(t, "mwr")] for t in texts], [["450"]] * 4)

    @pytest.mark.xfail(strict=True, reason="#531: पूण, Bahal's ¾ before सौ, has no place in the fraction block")
    def test_the_three_quarter_hundred_of_bahal(self):
        """Bahal 1964 §5.2.2 p. 60: "पूण सौ 75"."""
        self.assertIn("पूण सौ", [s.text for s in spell("75", "mwr")])

    def test_nepali_has_no_scale_form(self):
        # no saved ne source prints a fraction word before a place word
        self.assertEqual([s.text for s in spell("125", "ne")], ["एक सय पच्चिस"])

    def test_a_fraction_reads_over_and_a_lone_hundred_after_it(self):
        self.assertEqual([self.say(v) for v in ("1/5", "3/8", "24/100", "101/200")],
                         ["एक बटा पाच", "तीन बटा आठ", "चौईस बटा सौ", "एक सौ एक बटा दो सौ"])

    def test_the_lalas_and_hindi_spellings_follow_bahal(self):
        # Bahal §5.2.1 "40. चालीस", "16. सोळे"; Lalas p. 393 "चाळीस", p. 5850 "सोळा"; Lalas "दोय-देखो 'दो'"
        def every(value):
            return [s.text for s in spell(value, "mwr")]
        self.assertEqual(every("16"), ["सोळे", "सोळा"])
        self.assertEqual(every("240"), ["दो सौ चालीस", "दोय सौ चाळीस"])
        self.assertEqual(every("27000000"), ["दो किरोड़ सित्तर लाख", "दोय करोड़ सित्तर लाख", "दो करोड़ सित्तर लाख"])

    def test_the_decimal_word_is_lalas_dasamlav(self):
        # Lalas, Rajasthani Sabad Kos pt 2-2, line 10300: "दसमलव-सं०पु० [सं० दशमलव]"
        self.assertEqual(self.say("2.5"), "दो दसमलव पाच")

    def test_the_hindi_decimal_word_is_a_variant_spelling(self):
        # hi.json: CLDR RBNF hi "x.x: << दशमलव >>;"; the mwr reader reads दशमलव
        found = {s.text: s.reason.value for s in spell("2.5", "mwr")}
        self.assertEqual(found["दो दसमलव पाच"], "standard")
        self.assertEqual(found["दो दशमलव पाच"], "variant_spelling")
        self.assertEqual(found["दोय दशमलव पांच"], "variant_spelling")

    def test_the_vo_and_von_ordinals(self):
        # Swami §100 "दसवो"; line 6908 "पाचवो, सातवो, दसवों"
        every = [s.text for s in spell("10", "mwr", form="ordinal")]
        self.assertIn("दसवो", every)
        self.assertIn("दसवों", every)

    def test_the_reader_reads_every_cardinal_ordinal_and_decimal_spelling_back(self):
        failures = []
        values = [*range(0, 120), 240, 999, 1735, 50000, 1234567, 27000000, 152796498]
        for value in values:
            for form, kind in (("cardinal", "cardinal"), ("ordinal", "ordinal")):
                if form == "ordinal" and value == 0:
                    continue
                for gender in ((None,) if form == "cardinal" else ("masculine", "feminine")):
                    for spelling in spell(str(value), "mwr", form=form, gender=gender):
                        found = [(m.text, m.value, m.kind.value) for m in tag_numbers(spelling.text, "mwr")]
                        if found != [(spelling.text, str(value), kind)]:
                            failures.append((value, spelling.text, found))
        for spelling in spell("424.45", "mwr"):
            found = [(m.value, m.kind.value) for m in tag_numbers(spelling.text, "mwr")]
            if found != [("424.45", "decimal")]:
                failures.append(("424.45", spelling.text, found))
        self.assertEqual(failures[:5], [])

    def test_the_reader_reads_every_fraction_spelling_back(self):
        failures = []
        for bottom in (*range(2, 13), 100, 200):
            for top in range(1, 5 * bottom):
                if top % bottom == 0:
                    continue
                for spelling in spell(f"{top}/{bottom}", "mwr"):
                    found = [(m.text, Fraction(m.value), m.kind.value) for m in tag_numbers(spelling.text, "mwr")]
                    if found != [(spelling.text, Fraction(top, bottom), "fraction")]:
                        failures.append((top, bottom, spelling.text, found))
        self.assertEqual(failures[:5], [])


class TestGolden(unittest.TestCase):
    """The words of ovos-number-parser, for every language that has a writer block."""

    def test_every_row_of_every_writer_language_matches(self):
        rows = [row for row in golden_writers.stored() if golden_writers.has_writer(row["lang"])]
        langs = {row["lang"] for row in rows}
        self.assertTrue({"id", "ms", "pt-PT", "es", "nb"} <= langs)
        self.assertEqual(langs, {row["lang"] for row in golden_writers.stored()} & set(WRITERS))
        # a row script that did not run leaves its writer with no row
        self.assertEqual(set(WRITERS) - langs, set("acw aeb afb apc arq ars ary arz bn ca-ES-valencia de-CH de-LI en-US hi ja mwr ne "
                                                   "sr-Latn vi zh".split()))
        found = golden_writers.mismatches(rows, golden_writers.allowed())
        self.assertEqual([(row, got) for row, got in found[:5]], [])

    def test_the_golden_file_is_the_stored_one(self):
        rows = golden_writers.stored()
        self.assertEqual(golden_writers.stored("sr"), [row for row in rows if row["lang"] == "sr"])  # not sr-Latn
        summary = json.loads((Path(__file__).parents[1] / "benchmarks" / "writers_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(Counter(row["lang"] for row in rows), {row["lang"]: row["n"] for row in summary["rows"]})

    def test_a_changed_rule_makes_the_rows_fail(self):
        variants = Variants(self)
        data = _file("id")
        rules = data["writer"]["rulesets"]["spellout-cardinal"]["rules"]
        next(rule for rule in rules if rule["value"] == "10")["text"] = "sepulu;"
        variants.write("id", data)
        rows = [row for row in golden_writers.stored("id") if row["fn"] == "number"
                and row["arg"] == 10 and "kw" not in row]
        self.assertEqual(len(rows), 1)
        found = golden_writers.mismatches(rows, {})
        self.assertEqual([got for _, got in found], [{"out": "sepulu"}])

    def test_an_allow_list_entry_replaces_the_stored_output_of_its_row(self):
        row = {"lang": "id", "fn": "number", "arg": 10, "out": "sepuluh"}
        wrong = {**row, "out": "sepulu"}
        self.assertEqual(golden_writers.mismatches([wrong], {}), [(wrong, {"out": "sepuluh"})])
        entry = {"lang": "id", "fn": "number", "arg": 10, "out": "sepuluh", "source": "KBBI, \"sepuluh\""}
        self.assertEqual(golden_writers.mismatches([wrong], {golden_writers.key(wrong): entry}), [])

    def test_every_allow_list_entry_names_a_row_that_differs_and_cites_a_source(self):
        rows = {golden_writers.key(row): row for row in golden_writers.stored()}
        for key, entry in golden_writers.allowed().items():
            with self.subTest(row=key):
                self.assertIn(key, rows)
                self.assertTrue(entry["source"])
                self.assertNotEqual(golden_writers.outcome(entry), golden_writers.outcome(rows[key]))


class TestRoundTrip(unittest.TestCase):
    """What the writer says, the reader reads back as the same number."""
    maxDiff = None  # a failure shows the whole list

    @staticmethod
    def numbers(lang: str, form: str = "cardinal") -> list[int]:
        rng = random.Random(7)
        round_numbers = {d * 10 ** k for k in range(1, 13) for d in range(1, 10)} | {10 ** k + 1 for k in range(3, 13)}
        numbers = list(range(0, 1001)) + sorted(round_numbers) + [rng.randint(1001, 10 ** 9) for _ in range(500)]
        maximum = int(writer_module._writer(lang).forms[form].get("maximum") or 10 ** 13)
        return [number for number in numbers if number <= maximum]

    def test_the_reader_reads_every_cardinal_back(self):
        for lang in READ_BACK:
            failures = []
            for number in self.numbers(lang):
                words = spell(str(number), lang)[0].text
                found = [(m.text, m.value, m.kind) for m in tag_numbers(words, lang)]
                if found != [(words, str(number), Kind.CARDINAL)] and not _skipped(CARDINAL_SKIPS, lang, words):
                    failures.append((number, words, found))
            with self.subTest(lang=lang):
                self.assertEqual(failures[:3], [])

    def test_issue_582_the_oc_reader_keeps_cent_after_a_scale_word(self):
        for text, value in (("dos miliards dos milions cent", "2002000100"),
                            ("dos milions dos mila cent", "2002100"),
                            ("cinquanta un milions uèch cents quaranta uèch mila cent cinquanta sèt", "51848157")):
            with self.subTest(text=text):
                self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "oc")], [(text, value)])


    def test_the_mwr_reader_reads_a_lakh_count_before_kirod(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers("दो लाख किरोड़", "mwr")],
                         [("दो लाख किरोड़", "2000000000000")])

    DECIMALS = ("0.5", "2.5", "3.14", "12.75", "100.25", "0.001")

    def decimal_failures(self, lang: str) -> list:
        failures = []
        for value in self.DECIMALS:
            words = spell(value, lang)[0].text
            found = [(m.text, m.value) for m in tag_numbers(words, lang)]
            if found != [(words, value)]:
                failures.append((value, words, found))
        return failures

    def test_the_reader_reads_every_decimal_back_in_id(self):
        self.assertEqual(self.decimal_failures("id"), [])

    def test_the_reader_reads_every_decimal_back_in_ms(self):
        self.assertEqual(self.decimal_failures("ms"), [])

    def test_ms_writes_the_cldr_decimal_word(self):
        """CLDR 48 RBNF ms x.x: "<< perpuluhan >>"."""
        self.assertEqual(spell("2.5", "ms")[0].text, "dua perpuluhan lima")
        self.assertEqual([(m.text, m.value) for m in tag_numbers("dua perpuluhan lima", "ms")],
                         [("dua perpuluhan lima", "2.5")])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="a denominator over 20 is written as a cardinal and an ordinal that the reader "
                       "splits https://github.com/TigreGotico/numtag/issues/295")
    def test_the_reader_reads_a_fraction_with_a_denominator_over_20_back_as_one_mention(self):
        failures = []
        for lang in FRACTION_WRITERS:
            for numerator, denominator in ((1, 21), (3, 25), (1, 100)):
                try:
                    text = spell(f"{numerator}/{denominator}", lang)[0].text
                except writer_module.UnsupportedFormError:
                    continue  # a refused denominator is "not written", not a round-trip failure
                found = [(m.text, Fraction(m.value)) for m in tag_numbers(text, lang)]
                if found != [(text, Fraction(numerator, denominator))]:
                    failures.append((lang, numerator, denominator, text, found))
        self.assertEqual(failures, [])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="a whole part before a fraction reads back as another value, 31/3 as 11/3 and "
                       "32/3 as 4 https://github.com/TigreGotico/numtag/issues/295")
    def test_a_mixed_fraction_reads_as_its_parts_or_as_its_whole_value(self):
        # Whether the reader joins the whole part and the fraction is open in the issue; any other value is wrong.
        failures = []
        for lang in FRACTION_WRITERS:
            for value, allowed in (("31/3", {"10", "1/3", "31/3"}), ("32/3", {"10", "2/3", "32/3"})):
                try:
                    text = spell(value, lang)[0].text
                except writer_module.UnsupportedFormError:
                    if lang not in ("he", "fy"):
                        raise
                    continue  # he writes the counts 2 to 10 over 3 and no count of 31 or 32; fy writes the counts 1 to 19 only
                values = [m.value for m in tag_numbers(text, lang)]
                if not values or set(values) - allowed:
                    failures.append((lang, value, text, values))
        self.assertEqual(failures, [])

    def test_every_literal_word_of_a_rule_is_a_form_of_the_reader(self):
        for lang in READ_BACK:
            lexicon = load(lang)
            # an entry of several words holds each of them: el «δεκάκις χιλιοστό»
            known = {word for key in lexicon.readings for word in (key, *key.split())} \
                | lexicon.minus_words | lexicon.decimal_markers | lexicon.joiners \
                | {word for phrase in (*lexicon.fraction_over, *lexicon.fraction_over_one, *lexicon.fraction_over_two) for word in phrase}
            block = writer_module._writer(lang).block
            parsed = {name: [writer_module._parse(rule["text"], lang) for rule in spec["rules"]]
                      for name, spec in block["rulesets"].items()}
            glued = self.glued(parsed) - self.form_rulesets(block)
            words = set()
            for name, rules in parsed.items():
                if lang == "eu" and name.startswith(EU_CASE_RULESETS):
                    continue  # https://github.com/TigreGotico/numtag/issues/623: the reader does not read the eu case forms
                for tokens in rules:
                    words |= {word.casefold() for text in self.literals(tokens, name in glued)
                              for word in text.replace("\u00ad", " ").split()}
            with self.subTest(lang=lang):
                self.assertTrue(words)
                # the sr reader folds Cyrillic to Latin, so its readings hold the folded words
                unread = [word for word in sorted(words - known) if lexicon.script.fold(word) not in known
                          if [m.text for m in tag_numbers(word, lang)] != [word] and not _skipped(UNREAD_WORD_SKIPS, lang, word)]
                self.assertEqual(unread, [])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/360")
    def test_the_eu_reader_reads_a_part_of_more_than_one_word(self):
        self.assertEqual([m.value for m in tag_numbers("hogeita baten bat", "eu")], ["1/21"])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/305")
    def test_the_pt_PT_reader_reads_an_ordinal_with_two_scale_groups(self):
        text = spell("347713783", "pt-PT", form=SpokenForm.ORDINAL)[0].text
        self.assertEqual([m.value for m in tag_numbers(text, "pt-PT")], ["347713783"])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/305")
    def test_the_pt_PT_reader_reads_the_ordinal_scale_word_of_ten_to_the_eighteenth(self):
        text = spell("1000000000000000000", "pt-PT", form=SpokenForm.ORDINAL)[0].text
        self.assertEqual([m.value for m in tag_numbers(text, "pt-PT")], ["1000000000000000000"])

    @classmethod
    def glued(cls, parsed: dict) -> set:
        """The rule sets that a rule calls straight after a literal with no space ("vent→%tail→")."""
        names = set()
        def walk(tokens):
            for k, (kind, value) in enumerate(tokens):
                if kind == "opt":
                    walk(value)
                elif kind != "lit" and value and k and tokens[k - 1][0] == "lit" and not tokens[k - 1][1][-1:].isspace():
                    names.add(value)
        for rules in parsed.values():
            for tokens in rules:
                walk(tokens)
        return names

    @staticmethod
    def form_rulesets(block: dict) -> set:
        found = set()
        def walk(node):
            if isinstance(node, dict):
                found.update([node["ruleset"]] if isinstance(node.get("ruleset"), str) else [])
                for item in node.values():
                    walk(item)
            elif isinstance(node, list):
                for item in node:
                    walk(item)
        walk(block["forms"])
        return found

    @classmethod
    def literals(cls, tokens: tuple, glued: bool = False):
        """The literal text of the rule, with a fragment fused to a call ("vigesimo" in "vigesimo→→") or to
        the text before a glued rule set ("a" in "trent→%tail→") dropped."""
        for k, (kind, value) in enumerate(tokens):
            if kind == "lit":
                if (k and tokens[k - 1][0] != "lit" or not k and glued) and not value[0].isspace():
                    value = value.partition(" ")[2]
                if k + 1 < len(tokens) and tokens[k + 1][0] not in ("lit",) and not value[-1:].isspace():
                    value = value.rpartition(" ")[0]
                yield value
            elif kind == "opt":
                yield from cls.literals(value, glued and not k)

    def test_the_reader_reads_every_ordinal_back(self):
        for lang in READ_BACK_ORDINALS:
            failures = []
            for number in self.numbers(lang, "ordinal"):
                if number == 0:
                    continue
                try:
                    words = spell(str(number), lang, form=SpokenForm.ORDINAL)[0].text
                except writer_module.UnsupportedFormError:
                    if (lang, number) != ("he", 2):
                        raise
                    continue  # he: the masculine ordinal 2 reads as a cardinal (#782)
                found = [(m.text, m.value, m.kind) for m in tag_numbers(words, lang)]
                # Wright §330: Arabic ordinal tens are "identical in form with the cardinals", so a bare ten reads cardinal,
                # and so does a round hundred or thousand (Makkah Academy fatwa 2091: "ألفاظ العقود وما فوقها ... تبقى على هيئتها")
                kind = Kind.CARDINAL if lang in ARABIC and (number % 100 == 0 or number % 100 >= 20 and number % 10 == 0) else Kind.ORDINAL
                if lang == "he" and number > 10:
                    kind = Kind.CARDINAL  # Hebrew Wikipedia: from 11 on the ordinal is the cardinal with the article
                if found != [(words, str(number), kind)] and not _skipped(ORDINAL_SKIPS, lang, words):
                    failures.append((number, words, found))
            with self.subTest(lang=lang):
                self.assertEqual(failures[:3], [])


class TestRevisions(unittest.TestCase):
    def test_every_lexicon_with_no_writer_has_a_stored_revision_and_keeps_it(self):
        stored = {path.stem: path.read_text(encoding="utf-8").strip()
                  for path in (Path(__file__).parent / "golden" / "revisions").glob("*.txt")}
        names = sorted(path.stem for path in LEXICONS.glob("*.json") if path.stem not in WRITER_KEY)
        self.assertEqual(sorted(stored), names)
        for name, revision in stored.items():
            with self.subTest(lexicon=name):
                self.assertEqual(numtag.revision(name), revision)

    def test_the_writer_lexicons_hold_a_writer_block(self):
        self.assertTrue({"id", "ms", "pt-PT", "pt-BR", "es", "nb"} <= set(WRITERS))
        self.assertTrue(set(WRITERS) <= set(WRITER_KEY))

    def test_a_change_of_a_writer_rule_changes_the_revision(self):
        before = numtag.revision("id")
        variants = Variants(self)
        data = _file("id")
        data["writer"]["decimal"]["places"] = 2
        variants.write("id", data)
        numtag.lexicon.revision.cache_clear()
        self.addCleanup(numtag.lexicon.revision.cache_clear)
        self.assertNotEqual(numtag.lexicon.revision("id"), before)


class TestSpanish(unittest.TestCase):
    """Values from RAE DPD «uno», «ciento» and «fraccionarios», and CLDR RBNF es (unicode-rbnf 2.5.1)."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "es", **kw)[0].text


    def test_issue_642_a_denominator_names_its_own_value(self):
        # SILVER words by the DPD rule ("la terminación -avo" on the cardinal, one word); each names its denominator
        self.assertEqual([spell(f"1/{n}", "es")[0].text for n in ("109", "110", "210", "1010", "1100", "2100")],
                         ["un cientonueveavo", "un cientodiezavo", "un doscientosdiezavo", "un mildiezavo", "un milcienavo",
                          "un dosmilcienavo"])
        words = [spell(f"1/{n}", "es")[0].text for n in range(2, 5001)]
        self.assertEqual(len(set(words)), len(words))

    def test_the_cardinal_takes_the_apocope_only_before_a_noun(self):
        self.assertEqual([self.say("21"), self.say("21", gender="masculine"), self.say("21", gender="feminine")],
                         ["veintiuno", "veintiún", "veintiuna"])

    def test_a_thousand_millions_is_a_count_of_millions(self):
        self.assertEqual(self.say("1000000000"), "mil millones")

    def test_ordinals_fuse_the_count_of_a_scale_word(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("21", "2000", "22000", "1000000000")],
                         ["vigesimoprimero", "dosmilésimo", "veintidosmilésimo", "milmillonésimo"])

    def test_eighteenth_drops_one_o(self):
        self.assertEqual(self.say("18", form=SpokenForm.ORDINAL, gender="feminine"), "decimoctava")

    def test_a_denominator_past_ten_reads_avo(self):
        self.assertEqual([self.say(f) for f in ("2/3", "1/200", "3/56", "21/50")],
                         ["dos tercios", "un doscientosavo", "tres cincuentaiseisavos", "veintiún cincuentavos"])

    def test_the_apocopated_ordinal_is_a_variant_after_the_full_form(self):
        # issue #522, DPD «ordinales» §1: "primero (apocopado primer)", "tercero (apocopado tercer)",
        # "apocopado decimoprimer", "vigesimoprimero [...] (apocopado vigesimoprimer"
        for value, full, short in (("1", "primero", "primer"), ("3", "tercero", "tercer"),
                                   ("11", "undécimo", "decimoprimer"), ("21", "vigesimoprimero", "vigesimoprimer"),
                                   # §4: "también se produce cuando forman parte de ordinales complejos"
                                   ("13", "decimotercero", "decimotercer"), ("23", "vigesimotercero", "vigesimotercer"),
                                   ("31", "trigésimo primero", "trigésimo primer"),
                                   ("41", "cuadragésimo primero", "cuadragésimo primer"),
                                   ("101", "centésimo primero", "centésimo primer")):
            for gender in (None, "masculine"):
                with self.subTest(value=value, gender=gender):
                    self.assertEqual([(s.text, s.reason.value) for s in spell(value, "es", form=SpokenForm.ORDINAL, gender=gender)],
                                     [(full, "standard"), (short, "variant_spelling")])
        # no apocope for the other numbers or for the feminine
        self.assertEqual([s.text for s in spell("2", "es", form=SpokenForm.ORDINAL)], ["segundo"])
        self.assertEqual([s.text for s in spell("3", "es", form=SpokenForm.ORDINAL, gender="feminine")], ["tercera"])
        self.assertEqual([s.text for s in spell("41", "es", form=SpokenForm.ORDINAL, gender="feminine")], ["cuadragésima primera"])

class TestItalian(unittest.TestCase):
    """Values from Accademia della Crusca (consulenza 1077), Treccani «numerali»
    and CLDR RBNF it (unicode-rbnf 2.5.1)."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "it", **kw)[0].text

    def test_cento_keeps_its_vowel_before_otto_and_uno(self):
        self.assertEqual([self.say(n) for n in ("101", "108", "180")], ["centouno", "centootto", "centottanta"])

    def test_issue_588_the_second_spellings_follow_the_standard_one(self):
        """Accademia della Crusca, consulenza 1077: "101: centouno o, ormai abbastanza raro, centuno", "180:
        centottanta o centoottanta", "1.001: milleuno o mille e uno", "1.100: millecento o mille e cento", "21.000:
        ventunomila o ventunmila", "1001: milleunesimo"."""
        self.assertEqual({n: [x.text for x in spell(n, "it")] for n in ("101", "180", "1001", "1100", "21000", "1989", "108")},
                         {"101": ["centouno", "centuno"], "180": ["centottanta", "centoottanta"],
                          "1001": ["milleuno", "mille e uno"], "1100": ["millecento", "mille e cento"],
                          "21000": ["ventunomila", "ventunmila"],
                          "1989": ["millenovecentottantanove", "millenovecentoottantanove"], "108": ["centootto"]})
        self.assertEqual([[x.text for x in spell("1001", "it", form=SpokenForm.ORDINAL, gender=g)] for g in ("masculine", "feminine")],
                         [["millesimo primo", "milleunesimo"], ["millesima prima", "milleunesima"]])
        self.assertEqual({x.reason.value for n in ("101", "180", "1001", "21000") for x in spell(n, "it")[1:]}, {"variant_spelling"})

    def test_a_count_before_mila_and_milioni_keeps_the_full_uno(self):
        self.assertEqual([self.say(n) for n in ("21000", "23000", "21000000")],
                         ["ventunomila", "ventitremila", "ventuno milioni"])

    def test_a_compound_that_ends_in_three_takes_the_accent(self):
        self.assertEqual([self.say(n) for n in ("3", "23", "1003", "2003", "100003", "23000", "1000003")],
                         ["tre", "ventitré", "milletré", "duemilatré", "centomilatré", "ventitremila", "un milione tre"])

    def test_a_masculine_one_offers_the_full_uno_after_the_apocope(self):
        """CLDR RBNF it %spellout-numbering gives the bare «uno»; %spellout-cardinal-masculine the «un» before a noun."""
        rows = {"1": "uno", "171": "centosettantuno", "251": "duecentocinquantuno", "681": "seicentottantuno",
                "5991": "cinquemilanovecentonovantuno", "8341": "ottomilatrecentoquarantuno",
                "21551": "ventunomilacinquecentocinquantuno",
                "2247751": "due milioni duecentoquarantasettemilasettecentocinquantuno",
                "4026501": "quattro milioni ventiseimilacinquecentouno",
                "5284771": "cinque milioni duecentottantaquattromilasettecentosettantuno"}
        for value, gold in rows.items():
            self.assertIn(gold, [s.text for s in spell(value, "it", gender="masculine")], value)
            self.assertEqual([(m.text, m.value) for m in tag_numbers(gold, "it")], [(gold, value)], value)

    def test_only_a_bare_one_takes_the_feminine(self):
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "21")], ["una", "ventuno"])

    def test_ordinals_are_one_word(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("23", "108", "1001", "2000", "1000000")],
                         ["ventitreesimo", "centoottesimo", "millesimo primo", "duemillesimo", "milionesimo"])

    def test_the_euphony_ordinals_are_spaced(self):
        """Vocabolario Treccani «ordinale»: "centesimo decimo, millesimo primo, millesimo secondo, millesimo decimo,
        millesimo undecimo o undicesimo, ecc. (in questi casi la grafia staccata è preferita)"."""
        ordinals = [self.say(n, form=SpokenForm.ORDINAL) for n in ("110", "1001", "1002", "1010", "1011", "1003", "2010")]
        self.assertEqual(ordinals, ["centesimo decimo", "millesimo primo", "millesimo secondo", "millesimo decimo",
                                    "millesimo undicesimo", "milletreesimo", "duemiladecimo"])
        self.assertEqual(self.say("310", form=SpokenForm.ORDINAL, gender="feminine"), "trecentesima decima")

    def test_a_fraction_is_a_cardinal_and_a_plural_ordinal(self):
        self.assertEqual([self.say(f) for f in ("1/2", "2/3", "3/2", "7/1000")],
                         ["un mezzo", "due terzi", "tre mezzi", "sette millesimi"])


class TestFrench(unittest.TestCase):
    """The traditional spelling of the Académie française («Questions de langue: nombres»), and CLDR RBNF fr."""

    def say(self, value: str, lang: str = "fr-FR", **kw) -> str:
        return spell(value, lang, **kw)[0].text

    def test_issue_590_the_decimals_as_one_number_are_the_second_spelling(self):
        # Académie de Lille 2019: «zéro virgule onze», «zéro virgule cent trois», «un virgule quatre-vingt-dix-neuf»
        said = lambda value, lang: [s.text for s in spell(value, lang)]
        self.assertEqual(said("0.11", "fr-FR"), ["zéro virgule un un", "zéro virgule onze"])
        self.assertEqual(said("0.103", "fr-FR"), ["zéro virgule un zéro trois", "zéro virgule cent trois",
                                                   "zéro virgule cent-trois"])
        self.assertEqual(said("1.99", "fr-FR"), ["un virgule neuf neuf", "un virgule quatre-vingt-dix-neuf"])
        self.assertEqual(said("0.75", "fr-BE"), ["zéro virgule sept cinq", "zéro virgule septante-cinq"])
        self.assertEqual(said("0.5", "fr-FR"), ["zéro virgule cinq"])
        # Italian: the second spelling has no saved source (SILVER)
        self.assertEqual(said("3.14", "it"), ["tre virgola uno quattro", "tre virgola quattordici"])
        self.assertEqual(said("100.25", "it"), ["cento virgola due cinque", "cento virgola venticinque"])

    def test_issue_590_written_trailing_zeros_are_read(self):
        said = lambda value, lang, **kw: [s.text for s in spell(value, lang, **kw)]
        self.assertEqual(said("9.90", "it"), ["nove virgola nove zero", "nove virgola novanta"])
        self.assertEqual(said("3.50", "it", decimals="digits"), ["tre virgola cinque zero"])
        self.assertEqual(said("2.500", "en"), ["two point five zero zero"])
        self.assertEqual(said("2.500", "en", places=2), ["two point five zero"])
        self.assertEqual(said("1.0500", "en"), ["one point zero five zero"])
        self.assertEqual(said("3.00", "en"), ["three"])
        # a digit that rounding makes is not a written zero
        self.assertEqual(said("0.4996", "en"), ["zero point five"])
        self.assertEqual(said("1.999", "en", places=2), ["two"])
        for text in ("nove virgola nove zero", "nove virgola novanta"):
            self.assertEqual([m.value for m in tag_numbers(text, "it")], ["9.9"])

    def test_swiss_french_names_the_spelling_with_quatre_vingts(self):
        # Académie 9e, «huitante»: "En Suisse romande. Quatre-vingts."
        def spelled(value, **kw):
            return [(s.text, s.reason.value, sorted(s.names)) for s in spell(value, "fr-CH", **kw)]
        second = ("variant_spelling", ["quatrevingts"])
        self.assertEqual(spelled("80"), [("huitante", "standard", []), ("quatre-vingts", *second)])
        self.assertEqual(spelled("1981"), [("mille neuf cent huitante et un", "standard", []),
                                           ("mille neuf cent quatre-vingt-un", *second),
                                           ("mille-neuf-cent-huitante-et-un", "variant_spelling", ["traitdunion"])])
        self.assertEqual(spelled("80000")[1], ("quatre-vingt mille", *second))
        self.assertEqual(spelled("80000000")[1], ("quatre-vingts millions", *second))
        self.assertEqual(spelled("81", gender="feminine")[1], ("quatre-vingt-une", *second))
        self.assertEqual(spelled("95"), [("nonante-cinq", "standard", [])])
        self.assertEqual(spelled("79"), [("septante-neuf", "standard", [])])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/646")
    def test_issue_646_a_swiss_fraction_with_80_names_the_quatre_vingts_spelling(self):
        named = [s.text for s in spell("80/3", "fr-CH") if "quatrevingts" in s.names]
        self.assertEqual(named, ["quatre-vingts tiers"])
        self.assertEqual(spell("80/3", "fr-BE")[0].text, "quatre-vingts tiers")

    def test_the_swiss_quatre_vingts_spelling_is_the_belgian_one_and_reads_back(self):
        for n in [*range(3000), 80000, 180080, 80000080, 80 * 10 ** 9]:
            named = [s.text for s in spell(str(n), "fr-CH") if "quatrevingts" in s.names]
            belgian = spell(str(n), "fr-BE")[0].text
            self.assertEqual(named, [belgian] if "quatre-vingt" in belgian else [], n)
            for text in named:
                self.assertEqual([m.value for m in tag_numbers(text, "fr-CH")], [str(n)], text)

    def test_et_and_the_hyphen_below_one_hundred(self):
        self.assertEqual([self.say(n) for n in ("21", "71", "72", "81", "99")],
                         ["vingt et un", "soixante et onze", "soixante-douze", "quatre-vingt-un", "quatre-vingt-dix-neuf"])

    def test_vingt_and_cent_take_the_plural_s_only_when_final_or_before_a_noun(self):
        self.assertEqual([self.say(n) for n in ("80", "200", "201", "80000", "200000", "200000000")],
                         ["quatre-vingts", "deux cents", "deux cent un", "quatre-vingt mille", "deux cent mille",
                          "deux cents millions"])

    def test_belgium_and_switzerland(self):
        self.assertEqual([self.say(n, "fr-BE") for n in ("70", "80", "91")], ["septante", "quatre-vingts", "nonante et un"])
        self.assertEqual([self.say(n, "fr-CH") for n in ("80", "81", "80000")], ["huitante", "huitante et un", "huitante mille"])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "5", "9", "21", "80", "1001", "1000000", "1000001")],
                         ["premier", "cinquième", "neuvième", "vingt et unième", "quatre-vingtième", "mille et unième",
                          "millionième", "un million unième"])
        self.assertEqual(self.say("1", form=SpokenForm.ORDINAL, gender="feminine"), "première")

    def test_issue_866_cent_unieme_has_no_et_and_the_rectified_spelling_is_a_variant(self):
        """TLFi «unième»: "vingt et unième, quatre vingt-unième, cent unième, etc."; OQLF BDL 23163: the compound
        ordinals are hyphenated. TLFi prints "La Mille et unième Nuit", so mille keeps its et. The Académie, 9e éd., «unième»: "Ne s'emploie
        qu'avec les nombres vingt, trente, ... cent et mille, souvent précédé de et": «cent et unième» is the second
        spelling."""
        for lang in ("fr-FR", "fr-BE", "fr-CH"):
            got = lambda n, g="masculine": [s.text for s in spell(n, lang, form=SpokenForm.ORDINAL, gender=g)]
            self.assertEqual(got("101"), ["cent unième", "cent-unième", "cent et unième"])
            self.assertEqual(got("201"), ["deux cent unième", "deux-cent-unième", "deux cent et unième"])
            self.assertEqual(got("201", "feminine"), ["deux cent unième", "deux-cent-unième", "deux cent et unième"])
            self.assertEqual([s.text for s in spell("101", lang, form=SpokenForm.ORDINAL, variant="etunieme")],
                             ["cent et unième"])
            self.assertEqual(got("1001"), ["mille et unième", "mille-et-unième"])
            self.assertEqual(got("121", "feminine"), ["cent vingt et unième", "cent-vingt-et-unième"])
            self.assertEqual(got("0"), ["zéroième"])
        self.assertEqual([m.value for m in tag_numbers("vingt-et-unième", "fr-FR")], ["21"])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#880: a decimal read as one number with a hundreds group reads back as two numbers")
    def test_issue_880_decimals_as_one_number_with_hundreds_read_back(self):
        for lang in ("fr-FR", "fr-BE", "fr-CH"):
            mentions = tag_numbers("trente et un virgule huit cent vingt-deux", lang)
            self.assertEqual([(m.value, m.char_span) for m in mentions], [("31.822", (0, 41))])

    def test_the_hyphen_spelling_of_a_cardinal_is_the_variant_traitdunion(self):
        """OQLF BDL 23163: \"Les nombres composés ... sont systématiquement reliés par des traits d'union, y compris
        ceux formés avec les noms million, milliard\": trente-et-un-mille-huit-cent-vingt-deux, deux-millions-sept-cent-mille,
        deux-cents."""
        for lang in ("fr-FR", "fr-BE", "fr-CH"):
            got = lambda n, **kw: [(s.text, sorted(s.names)) for s in spell(n, lang, **kw)]
            self.assertEqual(got("31822"), [("trente et un mille huit cent vingt-deux", []),
                                            ("trente-et-un-mille-huit-cent-vingt-deux", ["traitdunion"])])
            self.assertEqual(got("2700000")[1], ("deux-millions-sept-cent-mille", ["traitdunion"]))
            self.assertEqual(got("200")[1], ("deux-cents", ["traitdunion"]))
            self.assertEqual(got("1240")[1], ("mille-deux-cent-quarante", ["traitdunion"]))
            self.assertEqual(got("21", gender="feminine")[1], ("vingt-et-une", ["traitdunion"]))
            self.assertEqual(got("-21")[1], ("moins vingt-et-un", ["traitdunion"]))
            self.assertEqual(got("21.5")[1], ("vingt-et-un virgule cinq", ["traitdunion"]))
            self.assertEqual(got("101", form=SpokenForm.ORDINAL)[1], ("cent-unième", ["traitdunion"]))
            self.assertEqual([m.value for m in tag_numbers("deux-millions-sept-cent-mille", lang)], ["2700000"])

    def test_vingt_and_cent_before_a_scale_ordinal_take_no_s(self):
        """OQLF BDL 21532: invariable "lorsqu'ils ont une valeur ordinale"; the noun before a rest keeps the s."""
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("80000000", "200000000", "80000001", "100000000")],
                         ["quatre-vingt millionième", "deux cent millionième", "quatre-vingts millions unième",
                          "cent millionième"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/2", "2/3", "3/4", "5/11")],
                         ["un demi", "deux tiers", "trois quarts", "cinq onzièmes"])


class TestGalician(unittest.TestCase):
    """RAG e ILG, Normas ortográficas e morfolóxicas, §16."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "gl", **kw)[0].text

    def test_decimals_with_a_count_of_ten_before_the_part_word_read_back(self):
        """Xunta de Galicia, Matemáticas, unidade 8: «Cento oitenta e tres dez milésimas: 0,0183»."""
        for value, places, words in (
                ("12.3456", 4, "doce unidades e tres mil catrocentas cincuenta e seis dez milésimas"),
                ("12.3456", 6, "doce unidades e tres mil catrocentas cincuenta e seis dez milésimas"),
                ("0.0183", 4, "cento oitenta e tres dez milésimas"), ("0.0001", 4, "unha dez milésima")):
            self.assertIn(words, [s.text for s in spell(value, "gl", places=places, decimals="fraction")], value)
            for spelling in spell(value, "gl", places=places):
                mention, = tag_numbers(spelling.text, "gl")
                self.assertEqual((Fraction(mention.value), mention.char_span),
                                 (Fraction(value), (0, len(spelling.text))), spelling.text)

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("21", "100", "101", "121", "200", "500", "1001", "2000000")],
                         ["vinte e un", "cen", "cento un", "cento vinte e un", "douscentos", "cincocentos", "mil un",
                          "dous millóns"])
        self.assertEqual([self.say(n, gender="feminine") for n in ("21", "22", "200", "2000", "200000")],
                         ["vinte e unha", "vinte e dúas", "duascentas", "dúas mil", "duascentas mil"])

    def test_ordinals_take_the_feminine_on_the_last_word_only(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("7", "11", "12", "21", "101", "3000", "3001")],
                         ["sétimo", "undécimo", "duodécimo", "vixésimo primeiro", "centésimo primeiro",
                          "tres milésimo", "tres milésimo primeiro"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL, gender="feminine") for n in ("11", "13", "21", "3000")],
                         ["undécima", "décimo terceira", "vixésimo primeira", "tres milésima"])

    def test_decimals_read_as_units_and_a_fraction(self):
        """Xunta de Galicia, Matemáticas, unidade 8, sec. 1.1 and exercises 1 and 2 (Papers: Languages/Iberian/Galician/
        xunta_edu_matematicas_unidade8_numeros_racionais_decimais.pdf)."""
        self.assertEqual([self.say(n) for n in ("16.725", "1.324", "12.56", "5.004", "15.11")],
                         ["dezaseis unidades e setecentas vinte e cinco milésimas",
                          "unha unidade e trescentas vinte e catro milésimas",
                          "doce unidades e cincuenta e seis centésimas", "cinco unidades e catro milésimas",
                          "quince unidades e once centésimas"])
        self.assertEqual(self.say("0.0183", places=4), "cento oitenta e tres dez milésimas")
        self.assertEqual(self.say("1.00001", places=5), "unha unidade e unha cenmilésima")

    def test_a_plain_count_before_a_plural_part_word_is_the_numerator(self):
        self.assertEqual([m.value for m in tag_numbers("trescentas milésimas", "gl")], ["0.3"])
        self.assertEqual([m.value for m in tag_numbers("trescentas dez milésimas", "gl")], ["0.31"])
        self.assertEqual([m.value for m in tag_numbers("cento oitenta e tres dez milésimas", "gl")], ["0.0183"])

    def test_the_hundred_thousandth_reads_back(self):
        # Xunta unidade 8, exercise 2: "unha unidade e unha cenmilésima" is 1,00001
        self.assertEqual([[(m.text, m.value) for m in tag_numbers(t, "gl")] for t in
                          ("unha unidade e unha cenmilésima", "cinco unidades e tres cenmilésimas")],
                         [[("unha unidade e unha cenmilésima", "1.00001")],
                          [("cinco unidades e tres cenmilésimas", "5.00003")]])

    def test_the_digit_reading_is_the_second_form(self):
        self.assertEqual([s.text for s in spell("2.5", "gl")], ["dúas unidades e cinco décimas", "dous coma cinco"])
        self.assertEqual([s.text for s in spell("16.725", "gl")][1], "dezaseis coma sete dous cinco")

    def test_a_decimal_below_one_has_no_whole_part(self):
        # SILVER: the Xunta page shows 0,0183 only as the fraction alone
        self.assertEqual([self.say(n) for n in ("0.725", "0.5", "0.07", "-0.5")],
                         ["setecentas vinte e cinco milésimas", "cinco décimas", "sete centésimas", "menos cinco décimas"])

    def test_only_a_count_of_one_takes_the_singular(self):
        # SILVER: the plural after 21, 101 and 100 is by the rule "unha unidade" / "unidades", not printed
        self.assertEqual([self.say(n) for n in ("21.5", "101.5", "100.001", "1.01")],
                         ["vinte e unha unidades e cinco décimas", "cento unha unidades e cinco décimas",
                          "cen unidades e unha milésima", "unha unidade e unha centésima"])

    def test_partitives(self):
        self.assertEqual([self.say(f) for f in ("1/2", "3/2", "2/3", "1/16", "2/29", "7/345", "3/1000")],
                         ["un medio", "tres medios", "dous terzos", "un dezaseisavo", "dous vinte e noveavos",
                          "sete trescentos corenta e cincoavos", "tres milésimos"])


@pytest.mark.parametrize("places", [-1, -2, -1000])
@pytest.mark.parametrize("value, expected", [
    (982, "one times ten to the power of three"),
    (4000, "four times ten to the power of three"),
    (-982, "minus one times ten to the power of three"),
    ("0.004", "four times ten to the power of minus three"),
    (0, "zero"),
])
def test_scientific_negative_places(value, expected, places):
    control = spell(value, "en", scientific=True, places=0)
    assert control[0].text == expected
    assert spell(value, "en", scientific=True, places=places) == control


class TestEnglish(unittest.TestCase):
    """OALD «and» and «billion», GPO Style Manual 6.36 and 12.20, CLDR RBNF en."""

    def say(self, value: str, variant: int = 0, **kw) -> str:
        return spell(value, "en", **kw)[variant].text

    def test_british_and_first_american_second(self):
        self.assertEqual(self.say("2264"), "two thousand two hundred and sixty-four")
        self.assertEqual(self.say("1850", 1), "one thousand eight hundred fifty")
        self.assertEqual(self.say("152305", 1), "one hundred fifty-two thousand three hundred five")
        self.assertEqual(self.say("1000001"), "one million and one")

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("0", "12", "21", "40", "101", "1000000")],
                         ["zeroth", "twelfth", "twenty-first", "fortieth", "one hundred and first", "millionth"])

    def test_the_long_scale_billion_is_a_million_million(self):
        self.assertEqual([self.say(n, scale="long") for n in ("1000000000", "1000000000000")],
                         ["one thousand million", "one billion"])
        self.assertEqual(self.say("1000000000000"), "one trillion")

    def test_en_us_drops_the_and(self):
        self.assertEqual([spell(n, "en-US")[0].text for n in ("2264", "1000001")],
                         ["two thousand two hundred sixty-four", "one million one"])
        self.assertEqual(spell("101", "en-US", form=SpokenForm.ORDINAL)[0].text, "one hundred first")
        self.assertEqual(spell("2264", "en-GB")[0].text, "two thousand two hundred and sixty-four")

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/2", "3/2", "2/3", "3/4", "1/100", "7/1000000")],
                         ["one half", "three halves", "two thirds", "three quarters", "one hundredth", "seven millionths"])

    def test_a_round_power_is_a_bare_ordinal(self):
        """OALD «hundredth»: \"hundredth ordinal number\"; \"one hundredth\" is the fraction 1/100."""
        for lang in ("en", "en-US"):
            got = lambda v: [s.text for s in spell(v, lang, form=SpokenForm.ORDINAL)]
            self.assertEqual([got(v) for v in ("100", "1000", "1000000", "1000000000", "-100")],
                             [["hundredth"], ["thousandth"], ["millionth"], ["billionth"], ["minus hundredth"]])
            self.assertEqual([got(v)[0] for v in ("200", "1100", "1000100", "2000000")],
                             ["two hundredth", "one thousand one hundredth", "one million one hundredth", "two millionth"])
            for v in ("100", "1000", "1000000", "1000000000", "1000000000000", "-1000"):
                self.assertEqual([(m.value, m.kind) for m in tag_numbers(got(v)[0], lang)], [(v, Kind.ORDINAL)])
        self.assertEqual([s.text for s in spell("1/100", "en")], ["one hundredth"])

    def test_a_long_scale_ordinal_at_the_end_reads(self):
        text = spell("1999999999999", "en", form=SpokenForm.ORDINAL, scale="long")[0].text
        tag_numbers(text, "en")  # the short scale reads two mentions and does not raise
        self.assertEqual([(m.value, m.kind) for m in tag_numbers(text, "en", scale=Scale.LONG)],
                         [("1999999999999", Kind.ORDINAL)])


class TestBasque(unittest.TestCase):
    """Euskaltzaindia, 7., 18. and 203. arauak."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "eu", **kw)[0].text

    def test_cardinals_follow_the_examples_of_the_norms(self):
        self.assertEqual([self.say(n) for n in ("18", "21", "30", "101", "1200", "1201", "1984", "13425", "1200000",
                                                "1647413", "2700000", "60200001", "1000000000", "1000000000000")],
                         ["hemezortzi", "hogeita bat", "hogeita hamar", "ehun eta bat", "mila eta berrehun",
                          "mila berrehun eta bat", "mila bederatziehun eta laurogeita lau",
                          "hamahiru mila laurehun eta hogeita bost", "milioi bat eta berrehun mila",
                          "milioi bat seiehun eta berrogeita zazpi mila laurehun eta hamahiru",
                          "bi milioi eta zazpiehun mila", "hirurogei milioi berrehun mila eta bat", "mila milioi",
                          "bilioi bat"])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("0", "1", "5", "21", "25", "101", "1001", "1000000")],
                         ["zerogarren", "lehen", "bosgarren", "hogeita batgarren", "hogeita bosgarren",
                          "ehun eta batgarren", "mila eta batgarren", "milioigarren"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/3", "1/21", "1/1000000", "2/3", "3/2", "7/60", "13/47")],
                         ["heren bat", "hogeita baten bat", "milioiren bat", "bi heren", "hiru erdi",
                          "zazpi hirurogeiren", "hamahiru zati berrogeita zazpi"])

    def test_decimals_and_negatives(self):
        self.assertEqual([self.say(n) for n in ("0.27", "-15")], ["zero koma hogeita zazpi", "minus hamabost"])


class TestDanish(unittest.TestCase):
    """CLDR RBNF da, sproget.dk and Den Danske Ordbog."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "da", **kw)[0].text

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("21", "55", "99", "100", "101", "1001", "2000000")],
                         ["enogtyve", "femoghalvtreds", "nioghalvfems", "hundrede", "hundrede og en", "tusind og en",
                          "to millioner"])
        self.assertEqual(self.say("1", gender="neuter"), "et")

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("2", "20", "21", "100", "101", "1000000")],
                         ["anden", "tyvende", "enogtyvende", "hundrede", "hundrede og første", "millionte"])
        self.assertEqual([s.text for s in spell("40", "da", form=SpokenForm.ORDINAL)], ["fyrrende", "fyrretyvende"])
        self.assertEqual(self.say("2", form=SpokenForm.ORDINAL, gender="neuter"), "andet")

    def test_og_before_a_final_cardinal_group_below_100_after_a_scale(self):
        # Dansk Sprognævn SV00017853 gives "en million og en"; andlo confirmed the same boundary on #726.
        self.assertEqual([self.say(n) for n in ("1000001", "2000024", "1000000005", "1000000000001")],
                         ["en million og en", "to millioner og fireogtyve", "en milliard og fem", "en billion og en"])
        self.assertEqual(self.say("1000001", gender="neuter"), "en million og et")

    def test_og_before_a_final_ordinal_group_below_100_after_a_scale(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1000001", "2000024", "1000000005")],
                         ["en million og første", "to millioner og fireogtyvende", "en milliard og femte"])
        self.assertEqual([s.text for s in spell("2000040", "da", form=SpokenForm.ORDINAL)],
                         ["to millioner og fyrrende", "to millioner og fyrretyvende"])

    def test_a_scale_remainder_of_100_or_more_keeps_the_existing_join(self):
        self.assertEqual([self.say(n) for n in ("1000100", "1000101", "1001000", "1001001")],
                         ["en million hundrede", "en million hundrede og en", "en million tusind", "en million tusind og en"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1000100", "1000101")],
                         ["en million hundrede", "en million hundrede og første"])

    def test_fractions_take_the_ordinal_and_del(self):
        self.assertEqual([self.say(f) for f in ("2/3", "3/4", "1/27", "1/100", "1/2")],
                         ["to tredjedele", "tre fjerdedele", "en syvogtyvendedel", "en hundrededel", "en halv"])

    def test_the_count_of_million_is_common_and_of_tusind_neuter(self):
        # CLDR da %spellout-cardinal-neuter "2000000: ←%spellout-cardinal-common← millioner";
        # %spellout-ordinal-common "2000: ←%spellout-numbering← tusind", numbering = neuter
        self.assertEqual(self.say("201000000", gender="neuter"), "to hundrede og en millioner")
        self.assertEqual(self.say("501000", form=SpokenForm.ORDINAL), "fem hundrede og et tusinde")
        self.assertEqual(self.say("501000"), "fem hundrede og et tusind")


class TestNorwegianNynorsk(unittest.TestCase):
    """CLDR RBNF nn, Nynorskordboka and Språkrådet, «Tredjedel, tredel, fjerdedel, firedel og så vidare»."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "nn", **kw)[0].text

    def test_an_ordinal_keeps_the_count_of_one_after_a_larger_scale_word(self):
        # #1001: 3 x 10^9 + 10^6, and 3 x 10^15 for «tre milliardar millionte»; 10^6 alone has no count
        for value, first, accent in (
                ("3001000000", "tre milliardar ein millionte", "tre milliardar éin millionte"),
                ("1001000000", "ein milliard ein millionte", "éin milliard éin millionte"),
                ("3000001000000", "tre billionar ein millionte", "tre billionar éin millionte"),
                ("1001001000000", "ein billion ein milliard ein millionte", "éin billion éin milliard éin millionte")):
            with self.subTest(value):
                self.assertEqual([x.text for x in spell(value, "nn", form=SpokenForm.ORDINAL)], [first, accent])
                self.assertEqual([(m.text, m.value) for m in tag_numbers(first, "nn")], [(first, value)])
        self.assertEqual([self.say(str(10 ** e), form=SpokenForm.ORDINAL) for e in (6, 9)], ["millionte", "milliardte"])

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("1", "21", "101", "1001", "1000000", "2000000")],
                         ["ein", "tjueein", "hundre og ein", "tusen og ein", "ein million", "to millionar"])
        self.assertEqual([self.say("1", gender=g) for g in ("masculine", "feminine", "neuter")], ["ein", "ei", "eitt"])

    def test_the_one_has_no_accent_in_the_first_spelling(self):
        # Språkrådet «Aksentteikn»: "Aksentteikna kan sløyfast i alle ord så nær som i namn."; "Det var éi jente der."
        for kw in ({}, {"gender": "masculine"}):
            self.assertEqual([s.text for s in spell("1", "nn", **kw)], ["ein", "éin"])
            self.assertEqual([s.text for s in spell("21", "nn", **kw)], ["tjueein"])
        self.assertEqual([s.text for s in spell("1", "nn", gender="feminine")], ["ei", "éi"])
        self.assertEqual([s.text for s in spell("1", "nn", gender="neuter")], ["eitt"])
        self.assertEqual([s.text for s in spell("1000000000000", "nn")], ["ein billion", "éin billion"])
        self.assertEqual([s.text for s in spell("1001000000", "nn")], ["ein milliard ein million", "éin milliard éin million"])
        self.assertEqual([s.text for s in spell("1000001", "nn", form=SpokenForm.ORDINAL)],
                         ["ein million første", "éin million første"])
        for text in ("ein billion", "éin billion", "ein million første"):
            self.assertEqual(len(tag_numbers(text, "nn")), 1)

    def test_the_ordinal_of_1100_reads_back(self):
        text = spell("1100", "nn", form=SpokenForm.ORDINAL)[0].text
        self.assertEqual([(m.value, m.kind) for m in tag_numbers(text, "nn")], [("1100", Kind.ORDINAL)])

    def test_the_article_ein_stays_an_article_for_the_reader(self):
        [mention] = tag_numbers("ein bil", "nn")
        self.assertEqual((mention.value, mention.confidence, {r.value for r in mention.reasons}), ("1", 0.3, {"article"}))

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "13", "20", "21", "30", "100", "1000000")],
                         ["første", "trettande", "tjuande", "tjueførste", "trettiande", "hundrede", "millionte"])

    def test_ordinals_zero_and_thousand_follow_nynorskordboka(self):
        # Nynorskordboka articles 53264 «nulte» and 82574 «tusende»; it has no «nullte» and no «tusande»
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("0", "1000", "2000", "21000")],
                         ["nulte", "tusende", "to tusende", "tjueein tusende"])

    def test_the_reader_keeps_the_old_zero_and_thousand_ordinals(self):
        for text, value in (("nullte", "0"), ("nulte", "0"), ("tusande", "1000"), ("tusende", "1000")):
            self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "nn")], [(text, value)])

    def test_fractions_take_the_cardinal(self):
        self.assertEqual([self.say(f) for f in ("1/3", "2/3", "8/13")], ["ein tredel", "to tredelar", "åtte trettendelar"])

    def test_the_count_of_tusen_is_the_plain_count(self):
        # CLDR nn %spellout-cardinal-neuter differs only in "1: eitt;", so 21 x 1000 counts with "tjueein"
        self.assertEqual([self.say(n) for n in ("21000", "101000")], ["tjueein tusen", "hundre og ein tusen"])

    def test_part_words_in_both_spellings(self):
        """Språkrådet, «Tredjedel, tredel, fjerdedel, firedel og så vidare»: tredel og tredjedel are equal forms. Nynorskordboka, «nulte» (article 53264): rekkjetal til null."""
        got = lambda v: [s.text for s in spell(v, "nn")]
        self.assertEqual(got("1/3"), ["ein tredel", "ein tredjedel"])
        self.assertEqual(got("3/4"), ["tre firedelar", "tre fjerdedelar"])
        self.assertEqual(got("1/10"), ["ein tidel", "ein tiandedel"])
        self.assertEqual(got("1/7")[1], "ein sjuandedel")
        self.assertEqual(got("1/8")[1], "ein åttandedel")
        self.assertEqual(got("1/11")[1], "ein ellevtedel")
        self.assertEqual(got("7/12")[1], "sju tolvtedelar")
        self.assertEqual(got("1/1000000"), ["ein milliondel", "ein milliontedel"])
        self.assertEqual(got("1/13"), ["ein trettendel"])

    def test_every_part_word_reads_back(self):
        for d in list(range(2, 31)) + [10**k for k in range(1, 12)]:
            for n in (1, 2, 3, 7, 13, 99, 600):
                for s in spell(f"{n}/{d}", "nn"):
                    found = tag_numbers(s.text, "nn")
                    self.assertEqual([(m.char_span, Fraction(m.value)) for m in found],
                                     [((0, len(s.text)), Fraction(n, d))], s.text)

    def test_mixed_half_and_ordinal_zero(self):
        self.assertEqual([s.text for s in spell("5/2", "nn")], ["to og ein halv"])
        self.assertEqual(self.say("0", form=SpokenForm.ORDINAL), "nulte")
        self.assertEqual([(m.value, m.kind) for m in tag_numbers("nulte", "nn")], [("0", Kind.ORDINAL)])


class TestBengali(unittest.TestCase):
    """en.wiktionary «Appendix:Bengali numerals» (oldid 95460450) and Thompson, Bengali (2012), Appendix II."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "bn", **kw)[0].text

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("0", "5", "21", "99", "1000", "100000", "10000000")],
                         ["শূন্য", "পাঁচ", "একুশ", "নিরানব্বই", "এক হাজার", "এক লাখ", "এক কোটি"])

    def test_the_indian_scale_counts_up_to_99_before_lakh_and_above_before_koti(self):
        self.assertEqual([self.say(n) for n in ("1500000", "1000000000", "10000000000")],
                         ["পনেরো লাখ", "একশো কোটি", "এক হাজার কোটি"])

    def test_the_hundreds(self):
        # CLDR RBNF bn "100: <<শো[ >>];"
        self.assertEqual([self.say(n) for n in ("200", "999")], ["দুশো", "নয়শো নিরানব্বই"])

    def test_every_spelling_of_the_hundred_and_of_twenty(self):
        # CLDR RBNF bn "100: <<শো[ >>];" and Adhunik Bangla Abhidhan "চারশো ... চারশত'র কথ্য": the one word only;
        # en.wiktionary row 20 "বিশ (biś), কুড়ি (kuṛi)"
        def every(value):
            return [s.text for s in spell(value, "bn")]
        self.assertEqual(every("300"), ["তিনশো"])
        self.assertEqual(every("337"), ["তিনশো সাঁইত্রিশ"])
        self.assertEqual(every("20"), ["বিশ", "কুড়ি"])

    def test_the_reader_reads_the_one_word_hundred_before_a_rest(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers("একশ এক", "bn")], [("একশ এক", "101")])

    def test_lakkho_comes_after_lakh(self):
        # CLDR RBNF bn "100000: << লাখ[ >>];": লাখ first; en.wiktionary row 100,000 "লক্ষ (lokkho)" and Samsad
        # p. 921 "লক্ষ 2 ... one hundred thousand, lakh" after it
        def every(value):
            return [(s.text, s.reason) for s in spell(value, "bn")]
        variant = SpellingReason.VARIANT_SPELLING
        self.assertEqual(every("100000"), [("এক লাখ", SpellingReason.STANDARD), ("এক লক্ষ", variant)])
        self.assertEqual(every("250000"), [("দুই লাখ পঞ্চাশ হাজার", SpellingReason.STANDARD),
                                           ("দুই লক্ষ পঞ্চাশ হাজার", variant)])
        self.assertEqual(every("1500000"), [("পনেরো লাখ", SpellingReason.STANDARD), ("পনেরো লক্ষ", variant)])
        self.assertEqual(every("12300000"), [("এক কোটি তেইশ লাখ", SpellingReason.STANDARD),
                                             ("এক কোটি তেইশ লক্ষ", variant)])
        self.assertEqual(every("-300000"), [("ঋণ তিন লাখ", SpellingReason.STANDARD), ("ঋণ তিন লক্ষ", variant)])

    def test_the_first_spelling_follows_both_dictionaries(self):
        # Samsad p. 460 "তিপ্পান্ন ... fifty-three", p. 379 "ছাপ্পান্ন ... fifty-six", p. 106 "আটাশ, আঠাশ ... twenty-eight";
        # Adhunik Bangla Abhidhan p. 603, p. 487, p. 136 (page images)
        def first(value):
            return spell(value, "bn")[0].text
        self.assertEqual([first(n) for n in ("28", "53", "56")], ["আটাশ", "তিপ্পান্ন", "ছাপ্পান্ন"])
        self.assertEqual(first("153"), "একশো তিপ্পান্ন")
        self.assertEqual(first("53000"), "তিপ্পান্ন হাজার")
        self.assertEqual(first("56000"), "ছাপ্পান্ন হাজার")
        self.assertEqual(first("2800000"), "আটাশ লাখ")
        # Akademi Banan Abhidhan (2005) headword দুশো (pdf225 page image), Banan Bidhi rule 31.5 p. 562 (page image)
        self.assertEqual([first(n) for n in ("200", "1200", "250", "200200")],
                         ["দুশো", "এক হাজার দুশো", "দুশো পঞ্চাশ", "দুই লাখ দুশো"])

    def test_the_later_spelling_uses_every_sourced_variant_together(self):
        # Samsad p. 174 "ঊন", p. 159 "উন ... alt. spell. of ঊন", p. 925 "লাখ ... coll. var. of লক্ষ", p. 373 "চৌদ্দ",
        # p. 371 "চোদ্দো ... coll. variants of চৌদ্দ", p. 106 "আটাশ, আঠাশ"
        def every(value):
            return [s.text for s in spell(value, "bn")]
        self.assertEqual(every("14"), ["চোদ্দো", "চৌদ্দ"])
        self.assertEqual(every("19"), ["উনিশ", "ঊনিশ"])
        self.assertEqual(every("28"), ["আটাশ", "আঠাশ"])
        self.assertEqual(every("29"), ["উনত্রিশ", "ঊনত্রিশ"])
        self.assertEqual(every("53"), ["তিপ্পান্ন", "তিপান্ন"])
        self.assertEqual(every("56"), ["ছাপ্পান্ন", "ছাপান্ন"])
        self.assertEqual(every("89"), ["উননব্বই", "ঊননব্বই"])
        self.assertEqual(every("100000"), ["এক লাখ", "এক লক্ষ"])
        self.assertEqual(every("1428000"), ["চোদ্দো লাখ আটাশ হাজার", "চোদ্দো লক্ষ আটাশ হাজার",
                                            "চৌদ্দ লক্ষ আঠাশ হাজার"])
        self.assertEqual(every("200"), ["দুশো", "দুইশো"])
        self.assertEqual(every("1250"), ["এক হাজার দুশো পঞ্চাশ", "এক হাজার দুইশো পঞ্চাশ"])
        # Akademi Banan Abhidhan (2005) headword দেড়শো (pdf227 page image): 150 only
        self.assertEqual(every("150"), ["একশো পঞ্চাশ", "দেড়শো"])
        self.assertEqual(every("1150"), ["এক হাজার একশো পঞ্চাশ", "এক হাজার দেড়শো"])
        self.assertEqual(every("151"), ["একশো একান্ন"])
        self.assertEqual(every("5300"), ["পাঁচ হাজার তিনশো"])
        self.assertEqual(every("153"), ["একশো তিপ্পান্ন", "একশো তিপান্ন"])

    def test_the_ordinal_is_the_first_cardinal_with_tom(self):
        # CLDR RBNF bn %spellout-ordinal "11: =%spellout-cardinal=তম;"; Akademi Banan Abhidhan (2005) headword দুশো
        for value in ("200", "228", "253", "1200", "5200000"):
            with self.subTest(value=value):
                self.assertEqual(self.say(value, form=SpokenForm.ORDINAL), self.say(value) + "তম")
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("200", "228", "253", "1200")],
                         ["দুশোতম", "দুশো আটাশতম", "দুশো তিপ্পান্নতম", "এক হাজার দুশোতম"])
        for text, value in (("দুইশোতম", "200"), ("দুইশো আটাশতম", "228")):
            self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "bn")], [(text, value)])

    def test_the_later_set_keeps_bish_where_the_cardinal_has_it(self):
        self.assertEqual([s.text for s in spell("443378920359", "bn")][3],
                         "চুয়াল্লিশ হাজার তিনশো সাঁইত্রিশ কোটি ঊননব্বই লক্ষ বিশ হাজার তিনশো ঊনষাট")

    def test_the_reader_reads_every_later_spelling(self):
        for value in (14, 19, 28, 150, 200, 1150, 250, 29, 39, 49, 53, 56, 59, 69, 79, 89, 153, 53000, 1428000, 5628000):
            for s in spell(str(value), "bn"):
                with self.subTest(text=s.text):
                    self.assertEqual([(m.text, m.value) for m in tag_numbers(s.text, "bn")], [(s.text, str(value))])
        for text, value in (("তিপ্পান্ন", "53"), ("ছাপ্পান্ন", "56"), ("আটাশ", "28"), ("এক লক্ষ", "100000"),
                            ("ঊনত্রিশ", "29"), ("চৌদ্দ", "14"), ("দুশো", "200"), ("দেড়শো", "150")):
            self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "bn")], [(text, value)])

    def test_a_number_below_one_lakh_has_no_lakkho_spelling(self):
        self.assertEqual([s.text for s in spell("1000", "bn")], ["এক হাজার"])
        self.assertEqual([s.text for s in spell("99999", "bn")],
                         ["নিরানব্বই হাজার নয়শো নিরানব্বই"])

    def test_the_reader_reads_every_cardinal_spelling_back(self):
        values = [100000, 250000, 1500000, 12300000, 302833465, 100020, 99999999999, 120, 1000]
        values += random.Random(5).sample(range(10 ** 5, 10 ** 12), 200)
        failures = []
        for value in values:
            spellings = [s.text for s in spell(str(value), "bn")]
            # below 10^12 the count of কোটি is below one লাখ, so লাখ is in the words when its two digits are not 00
            lakh = value // 10 ** 5 % 100 != 0
            lakkho = spellings[0].replace("লাখ", "লক্ষ") if lakh else None
            # the kuri spelling of 20 keeps লাখ; every other added spelling writes লক্ষ and never লাখ
            added = [text for text in spellings[1:] if "কুড়ি" not in text]
            if ("লাখ" in spellings[0]) != lakh or lakh and (spellings[1] != lakkho or any(
                    "লক্ষ" not in text or "লাখ" in text for text in added)) or not lakh and any(
                    "লক্ষ" in text or "লাখ" in text for text in spellings):
                failures.append((value, spellings))
            for text in spellings:
                found = [(m.text, m.value, m.kind) for m in tag_numbers(text, "bn")]
                if found != [(text, str(value), Kind.CARDINAL)]:
                    failures.append((value, text, found))
        self.assertEqual(failures[:5], [])

    def test_ordinals_from_one_to_ten(self):
        self.assertEqual([self.say(str(n), form=SpokenForm.ORDINAL) for n in range(1, 11)],
                         ["প্রথম", "দ্বিতীয়", "তৃতীয়", "চতুর্থ", "পঞ্চম", "ষষ্ঠ", "সপ্তম", "অষ্টম", "নবম", "দশম"])

    def test_fractions(self):
        # Adhunik Bangla Abhidhan "তিন ভাগের এক ভাগ", "তিন-চতুর্থাংশ", "আধা"; Thompson 9.3.1 "x parts y parts"
        values = ("1/2", "1/3", "2/3", "3/4", "1/8", "6/10", "51/100", "12/25")
        self.assertEqual([self.say(v) for v in values],
                         ["আধা", "এক-তৃতীয়াংশ", "দুই-তৃতীয়াংশ", "তিন-চতুর্থাংশ", "আট ভাগের এক ভাগ",
                          "দশ ভাগের ছয় ভাগ", "একশো ভাগের একান্ন ভাগ", "পঁচিশ ভাগের বারো ভাগ"])

    def test_the_reader_reads_every_fraction_spelling_back(self):
        failures = []
        for bottom in range(2, 101):
            for top in range(1, bottom):
                for spelling in spell(f"{top}/{bottom}", "bn"):
                    found = [(m.text, Fraction(m.value), m.kind.value) for m in tag_numbers(spelling.text, "bn")]
                    if found != [(spelling.text, Fraction(top, bottom), "fraction")]:
                        failures.append((top, bottom, spelling.text, found))
        self.assertEqual(failures[:5], [])

    def test_decimals_read_each_digit_after_doshomik(self):
        # CLDR RBNF bn x.x: "<< দশমিক >>": 337 then 9 and 7; 20 then 3 and 8; 0 then 5
        self.assertEqual([self.say(n) for n in ("337.97", "20.38", "0.5")],
                         ["তিনশো সাঁইত্রিশ দশমিক নয় সাত", "বিশ দশমিক তিন আট", "শূন্য দশমিক পাঁচ"])

    def test_negatives_take_rin(self):
        # CLDR RBNF bn -x: "ঋণ >>"
        self.assertEqual(self.say("-3"), "ঋণ তিন")

    def test_ordinals_past_ten_add_tomo_to_the_cardinal(self):
        # CLDR RBNF bn %spellout-ordinal "11: =%spellout-cardinal=তম;" and "100: <<শো[ >>];"
        values = ("11", "26", "58", "100", "101", "158", "1000", "100000")
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in values],
                         ["এগারোতম", "ছাব্বিশতম", "আটান্নতম", "একশোতম", "একশো একতম", "একশো আটান্নতম",
                          "এক হাজারতম", "এক লাখতম"])

    def test_the_reader_reads_ordinals_and_decimals_back(self):
        rng = random.Random(366)
        ordinals = [*range(1, 101), 1000, *(rng.randint(101, 10 ** 9) for _ in range(500))]
        decimals = [f"{rng.randint(0, 99999)}.{rng.randint(1, 999):03d}".rstrip("0") for _ in range(500)]
        failures = []
        for value, form, kind in ([(str(n), SpokenForm.ORDINAL, "ordinal") for n in ordinals]
                                  + [(d, SpokenForm.CARDINAL, "decimal") for d in decimals]):
            words = self.say(value, form=form)
            found = [(m.text, m.value, m.kind.value) for m in tag_numbers(words, "bn")]
            if found != [(words, value, kind)]:
                failures.append((value, words, found))
        self.assertEqual(failures[:5], [])

    def test_the_reader_reads_a_sample_of_cardinals_back(self):
        rng = random.Random(366)
        failures = []
        for number in [rng.randint(0, 10 ** 9) for _ in range(2000)]:
            words = self.say(str(number))
            found = [(m.text, m.value) for m in tag_numbers(words, "bn")]
            if found != [(words, str(number))]:
                failures.append((number, words, found))
        self.assertEqual(failures[:5], [])


class TestNorwegianBokmal(unittest.TestCase):
    """CLDR RBNF no, Bokmålsordboka and Språkrådet, «Tall, tid og dato»."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "nb", **kw)[0].text

    def test_issue_652_the_numeral_one_with_and_with_no_accent(self):
        # Språkrådet, «Aksentteikn»: the accent tells the numeral "én" from the article "en", and it can be left out
        self.assertEqual([s.text for s in spell("1", "nb")], ["en", "én"])
        self.assertEqual([s.text for s in spell("1000000", "nb")], ["en million", "én million"])
        self.assertEqual([s.text for s in spell("1000000", "nb", form=SpokenForm.ORDINAL)], ["en millionte", "én millionte"])
        self.assertEqual([s.text for s in spell("1", "nb", gender="neuter")], ["ett"])
        self.assertEqual([s.text for s in spell("2000000", "nb")], ["to millioner"])
        for text in ("én", "en million", "én million", "en millionte"):
            self.assertEqual(len(tag_numbers(text, "nb")), 1)

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("21", "101", "121", "1001", "1100", "2000000", "2000000001")],
                         ["tjueen", "hundre og en", "hundre og tjueen", "tusen og en", "tusen hundre", "to millioner",
                          "to milliarder en"])
        self.assertEqual([self.say("1", gender=g) for g in ("masculine", "feminine", "neuter")], ["en", "ei", "ett"])
        self.assertEqual([[self.say(n, gender=g) for n in ("21", "101", "1001")] for g in ("feminine", "neuter")],
                         [["tjueen", "hundre og ei", "tusen og ei"], ["tjueen", "hundre og ett", "tusen og ett"]])
        self.assertEqual(self.say("1000000"), "en million")

    def test_a_ten_and_one_has_no_gender(self):
        # grammatikk.no: "Altså heter 21 tjueen (ikke tjueett), 31 blir trettien (ikke trettiett)"
        for gender in ("masculine", "feminine", "neuter", None):
            kw = {"gender": gender} if gender else {}
            self.assertEqual([self.say(n, **kw) for n in ("21", "31", "41", "91")],
                             ["tjueen", "trettien", "førtien", "nittien"], gender)
        self.assertEqual([self.say("1", gender=g) for g in ("masculine", "feminine", "neuter")], ["en", "ei", "ett"])

    def test_the_reader_keeps_tjueett(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers("tjueett", "nb")], [("tjueett", "21")])
        self.assertEqual([(m.text, m.value) for m in tag_numbers("trettiett", "nb")], [("trettiett", "31")])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("2", "13", "20", "21", "100", "1000", "2000001")],
                         ["andre", "trettende", "tjuende", "tjueførste", "hundrede", "tusende", "to millioner første"])

    def test_fractions_take_the_cardinal(self):
        self.assertEqual([self.say(f) for f in ("1/3", "2/3", "8/13", "9/34", "1/2")],
                         ["en tredel", "to tredeler", "åtte trettendeler", "ni trettifiredeler", "en halv"])

    def test_the_count_of_tusen_is_neuter(self):
        # CLDR no %spellout-cardinal-reale "2000: ←%spellout-cardinal-neuter← tusen"; the count of tusen is neuter
        self.assertEqual([self.say(n) for n in ("21000", "101000", "2000")], ["tjueett tusen", "hundre og ett tusen", "to tusen"])
        self.assertEqual(self.say("21000", gender="feminine"), "tjueett tusen")

    def test_part_words_in_both_spellings(self):
        """Språkrådet, «Tall, tid og dato»: en tredel eller en tredjedel; to og en halv side. Bokmålsordboka, «nulte» (article 41245): ordenstall til $, with no «nullte» entry."""
        got = lambda v: [s.text for s in spell(v, "nb")]
        self.assertEqual(got("1/3"), ["en tredel", "en tredjedel"])
        self.assertEqual(got("3/4"), ["tre firedeler", "tre fjerdedeler"])
        self.assertEqual(got("1/10"), ["en tidel", "en tiendedel"])
        self.assertEqual(got("1/7")[1], "en sjuendedel")
        self.assertEqual(got("1/8")[1], "en åttendedel")
        self.assertEqual(got("1/11")[1], "en ellevtedel")
        self.assertEqual(got("7/12")[1], "sju tolvtedeler")
        self.assertEqual(got("1/1000000"), ["en milliondel", "en milliontedel"])
        self.assertEqual(got("1/13"), ["en trettendel"])

    def test_every_part_word_reads_back(self):
        for d in list(range(2, 31)) + [10**k for k in range(1, 12)]:
            for n in (1, 2, 3, 7, 13, 99, 600):
                for s in spell(f"{n}/{d}", "nb"):
                    found = tag_numbers(s.text, "nb")
                    self.assertEqual([(m.char_span, Fraction(m.value)) for m in found],
                                     [((0, len(s.text)), Fraction(n, d))], s.text)

    def test_mixed_half_and_ordinal_zero(self):
        self.assertEqual([s.text for s in spell("5/2", "nb")], ["to og en halv"])
        self.assertEqual(self.say("0", form=SpokenForm.ORDINAL), "nulte")
        self.assertEqual([(m.value, m.kind) for m in tag_numbers("nulte", "nb")], [("0", Kind.ORDINAL)])


class TestPolish(unittest.TestCase):
    """G. Jagodziński, «Tworzenie i składnia liczebników»; zpe.gov.pl, «Odmiana liczebnika»."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "pl", **kw)[0].text

    def test_the_scale_word_agrees_with_its_count(self):
        self.assertEqual([self.say(n) for n in ("1523", "2000", "5000", "12000000", "31000000000", "101000")],
                         ["tysiąc pięćset dwadzieścia trzy", "dwa tysiące", "pięć tysięcy", "dwanaście milionów",
                          "trzydzieści jeden miliardów", "sto jeden tysięcy"])

    def test_one_inside_a_number_does_not_change_and_two_takes_the_gender(self):
        self.assertEqual([self.say("21", gender="feminine"), self.say("1002", gender="feminine"), self.say("1", gender="neuter")],
                         ["dwadzieścia jeden", "tysiąc dwie", "jedno"])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("21", "63", "101", "1016", "2150", "3459", "2000", "2100", "1500000", "1800", "1801")],
                         ["dwudziesty pierwszy", "sześćdziesiąty trzeci", "sto pierwszy", "tysiąc szesnasty",
                          "dwa tysiące sto pięćdziesiąty", "trzy tysiące czterysta pięćdziesiąty dziewiąty", "dwutysięczny",
                          "dwa tysiące setny", "milion pięćsettysięczny", "tysiąc osiemsetny", "tysiąc osiemset pierwszy"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/3", "2/3", "3/4", "1/4")],
                         ["jedna trzecia", "dwie trzecie", "trzy czwarte", "jedna czwarta"])

    def test_every_spelling_reads_back(self):
        for value in ("22", "1999", "25000", "2000001", "99000"):
            for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
                text = self.say(value, form=form)
                with self.subTest(text=text):
                    self.assertEqual([m.value for m in tag_numbers(text, "pl")], [value])


class TestCzech(unittest.TestCase):
    """Internetová jazyková příručka (ÚJČ AV ČR), «Členění čísel, víceslovné číslovkové výrazy»."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "cs", **kw)[0].text

    def test_a_plain_count_of_hundreds_before_a_plural_part_word_is_the_numerator(self):
        for text, value in (("tři sta tisícin", "0.3"), ("nula celá tři sta tisícin", "0.3"),
                            ("čtyři sta tisícin", "0.4")):
            self.assertEqual([m.value for m in tag_numbers(text, "cs")], [value], text)

    def test_decimals_over_ten_thousandths_read_back(self):
        for value, places in (("0.0001", 4), ("0.00001", 5), ("0.00003", 5), ("0.0123", 4), ("0.0000001", 7)):
            words = self.say(value, places=places)
            mention, = tag_numbers(words, "cs")
            self.assertEqual((Fraction(mention.value), mention.char_span), (Fraction(value), (0, len(words))), words)

    def test_each_word_apart(self):
        self.assertEqual([self.say(n) for n in ("21", "54", "900", "2168", "2231", "1300783")],
                         ["dvacet jedna", "padesát čtyři", "devět set", "dva tisíce sto šedesát osm",
                          "dva tisíce dvě stě třicet jedna", "jeden milion tři sta tisíc sedm set osmdesát tři"])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("25", "150", "478", "1956")],
                         ["dvacátý pátý", "stý padesátý", "čtyřstý sedmdesátý osmý", "tisící devítistý padesátý šestý"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("5/100", "1/10", "2/10", "5/10")],
                         ["pět setin", "jedna desetina", "dvě desetiny", "pět desetin"])

    def test_every_spelling_reads_back(self):
        for value in ("22", "1999", "25000", "2000001", "5/3"):
            for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
                if "/" in value and form is SpokenForm.ORDINAL:
                    continue
                text = self.say(value, form=form)
                with self.subTest(text=text):
                    self.assertEqual([m.value for m in tag_numbers(text, "cs")], [value])


class TestSwedish(unittest.TestCase):
    """Språkrådet, Myndigheternas skrivregler, 8th ed., §12.1.2: "tvåtusenfemhundratrettiofem kronor", "omkring tusen
    deltagare"; CLDR RBNF sv."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "sv", **kw)[0].text

    def test_an_ordinal_keeps_the_count_of_one_after_a_larger_scale_word(self):
        # #1001: 3 x 10^9 + 10^6, and 3 x 10^15 for «tre miljarder miljonte»; 10^6 alone has no count
        for value, words in (("3001000000", "tre miljarder en miljonte"), ("1001000000", "en miljard en miljonte"),
                             ("3001000000000000", "tre biljarder en biljonte"),
                             ("3001000000000000000000", "tre triljarder en triljonte"),
                             ("1001001000000", "en biljon en miljard en miljonte"),
                             ("3001000005", "tre miljarder en miljon femte")):
            for gender in (None, "masculine"):
                with self.subTest(value, gender=gender):
                    self.assertEqual(self.say(value, form=SpokenForm.ORDINAL, gender=gender), words)
            self.assertEqual([(m.text, m.value) for m in tag_numbers(words, "sv")], [(words, value)])
        self.assertEqual([self.say(str(10 ** e), form=SpokenForm.ORDINAL) for e in (6, 9)], ["miljonte", "miljardte"])

    def test_one_word_below_a_million(self):
        self.assertEqual([self.say(n) for n in ("100", "1000", "101", "1100", "2535", "21000", "2000001")],
                         ["hundra", "tusen", "etthundraett", "ettusenetthundra", "tvåtusenfemhundratrettiofem",
                          "tjugoettusen", "två miljoner ett"])
        self.assertEqual([self.say("21", gender=g) for g in ("masculine", "feminine", "neuter")],
                         ["tjugoen", "tjugoen", "tjugoett"])
        self.assertEqual(self.say("21000000"), "tjugoen miljoner")

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("2", "20", "21", "100", "101", "1100", "1000000",
                                                                         "2000001")],
                         ["andra", "tjugonde", "tjugoförsta", "hundrade", "etthundraförsta", "ettusenetthundrade",
                          "miljonte", "två miljoner första"])
        self.assertEqual(self.say("1", form=SpokenForm.ORDINAL, gender="masculine"), "förste")

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/2", "1/3", "3/4", "1/8", "1/13", "1/100")],
                         ["en halv", "en tredjedel", "tre fjärdedelar", "en åttondel", "en trettondel", "en hundradel"])
class TestKabyle(unittest.TestCase):
    """fr.wiktionary «Modèle:cardinaux/kab», languagesandnumbers.com and en.wikipedia «Kabyle grammar»."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "kab", **kw)[0].text

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("1", "2", "3", "21", "22", "24", "2000", "20000")],
                         ["yiwen", "sin", "tlata", "waḥed u ɛecrin", "tnayn u ɛecrin", "ṛebɛa u ɛecrin", "alfin",
                          "ɛecrin-alaf"])
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "2", "21")], ["yiwet", "snat", "waḥed u ɛecrin"])

    def test_native_defaults(self):
        # Mokraoui (2026), native answers on numtag PR #379
        # (Papers/Languages/Berber/Kabyle/athmanemokraoui_2026_kabyle_number_answers.md).
        expected = {"400": "ṛebɛ-mya", "900": "tesɛ-mya", "80": "tmanyin", "13": "telṭac", "90": "tesɛin",
                    "3000": "telt-alaf", "10000": "ɛecṛ-alaf", "21000": "waḥed u ɛecrin n alef",
                    "100000": "myat-alef", "200000": "mitin n alef", "300000": "telt-myat-alef",
                    "900000000": "tesɛ-myat melyun", "2000000": "sin n imelyunen", "102": "mya u tnayn",
                    "1/3": "afkraḍ", "1/4": "afkuẓ", "2/3": "sin ifekṛad"}
        self.assertEqual({n: self.say(n) for n in expected}, expected)

    def test_native_equal_forms_are_variants(self):
        variants = {n: [s.text for s in spell(n, "kab") if s.rank > 0] for n in ("2000000", "102", "900000000")}
        self.assertIn("sin imelyan", variants["2000000"])
        self.assertIn("mya d sin", variants["102"])
        self.assertIn("tesɛ-mya imelyan", variants["900000000"])
        self.assertIn("tesɛ-mya imelyunen", variants["900000000"])

    def test_dallet_and_wiktionary_forms_are_variants(self):
        # Dallet (1982) pp. 528, 446: meyya, miṭin; fr.wiktionary: ṛebɛa-mya, juǧ alaf.
        spellings = {n: [(s.text, s.reason.value) for s in spell(n, "kab")] for n in ("100", "200", "400", "2000")}
        self.assertEqual(spellings, {"100": [("mya", "standard"), ("meyya", "variant_spelling")],
                                     "200": [("mitin", "standard"), ("miṭin", "variant_spelling")],
                                     "400": [("ṛebɛ-mya", "standard"), ("ṛebɛa-mya", "variant_spelling")],
                                     "2000": [("alfin", "standard"), ("juǧ alaf", "variant_spelling")]})

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "2", "3")],
                         ["amezwaru", "wis sin", "wis tlata"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL, gender="feminine") for n in ("1", "3")],
                         ["tamezwarut", "tis tlata"])

    def test_the_half(self):
        self.assertEqual([self.say(f) for f in ("1/2", "3/2")], ["azgen", "yiwen d wezgen"])

    def test_no_decimal_and_no_minus_word(self):
        for value in ("1.5", "-3", "-1/2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                spell(value, "kab")


class TestDutch(unittest.TestCase):
    """Taaladvies.net, «Aaneenschrijven van telwoorden (algemeen)»."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "nl", **kw)[0].text

    def test_an_ordinal_keeps_the_count_of_one_after_a_larger_scale_word(self):
        # #724; Taaladvies: the ordinal is the cardinal with an ending, "één miljard één miljoen"; e-ANS 7.2.1: 10^6 is "miljoenste"
        for value, words in (("1001000000", "één miljard één miljoenste"), ("2001000000", "twee miljard één miljoenste"),
                             ("1000001000000", "één biljoen één miljoenste")):
            with self.subTest(value):
                self.assertEqual(self.say(value, form=SpokenForm.ORDINAL), words)
                self.assertEqual([(m.text, m.value) for m in tag_numbers(words, "nl")], [(words, value)])
        self.assertEqual(self.say("1000000", form=SpokenForm.ORDINAL), "miljoenste")

    def test_one_word_up_to_duizend_then_a_space(self):
        self.assertEqual([self.say(n) for n in ("21", "43", "101", "6028", "271850", "3000000", "5200000000")],
                         ["eenentwintig", "drieënveertig", "honderdeen", "zesduizend achtentwintig",
                          "tweehonderdeenenzeventigduizend achthonderdvijftig", "drie miljoen",
                          "vijf miljard tweehonderd miljoen"])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "3", "20", "100", "102", "135", "3220", "4000000", "4400000")],
                         ["eerste", "derde", "twintigste", "honderdste", "honderdtweede", "honderdvijfendertigste",
                          "drieduizend tweehonderdtwintigste", "vier miljoenste", "vier miljoen vierhonderdduizendste"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("2/3", "4/13", "47/10000", "15/827000")],
                         ["twee derde", "vier dertiende", "zevenenveertig tienduizendste",
                          "vijftien achthonderdzevenentwintigduizendste"])


    def test_a_one_of_its_own_is_stressed(self):
        """Taaladvies.net, «Eén / een van de»: "uitspraaktekens op een als men een precies aantal bedoelt"."""
        self.assertEqual([[x.text for x in spell(n, "nl")] for n in ("1", "1000000", "1001", "101", "21")],
                         [["één", "een"], ["één miljoen", "een miljoen"], ["duizend één", "duizend een"],
                          ["honderdeen"], ["eenentwintig"]])
        self.assertEqual([spell(n, "nl", form=SpokenForm.ORDINAL)[0].text for n in ("1000000", "1000001")],
                         ["miljoenste", "één miljoen eerste"])


class TestGerman(unittest.TestCase):
    """Amtliches Regelwerk (2024), § 36(1.6) and § 56(6) E5."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "de", **kw)[0].text

    def test_a_year_from_1100_to_1999_counts_in_hundreds(self):
        # PONS «Jahreszahl»: "neunzehnhundertneunundneunzig", "neunzehnhundertachtundachtzig", "zweitausend(und)drei"
        year = {"form": SpokenForm.YEAR}
        self.assertEqual([self.say(n, **year) for n in ("1999", "1988", "1100", "2003", "2024")],
                         ["neunzehnhundertneunundneunzig", "neunzehnhundertachtundachtzig", "elfhundert",
                          "zweitausenddrei", "zweitausendvierundzwanzig"])
        self.assertEqual(self.say("1999"), "eintausendneunhundertneunundneunzig")

    def test_a_year_has_no_ein_before_hundert_and_tausend(self):
        year = {"form": SpokenForm.YEAR}
        self.assertEqual([self.say(n, **year) for n in ("100", "107", "199", "1000", "1040", "1099", "44", "800")],
                         ["hundert", "hundertsieben", "hundertneunundneunzig", "tausend", "tausendvierzig",
                          "tausendneunundneunzig", "vierundvierzig", "achthundert"])
        self.assertEqual(spell("1930", "de-CH", form=SpokenForm.YEAR)[0].text, "neunzehnhundertdreissig")

    def test_every_year_to_2100_reads_back(self):
        for n in range(2101):
            text = self.say(str(n), form=SpokenForm.YEAR)
            self.assertEqual([m.value for m in tag_numbers(text, "de")], [str(n)], text)
    def test_one_word_below_a_million_and_the_scale_words_apart(self):
        self.assertEqual([self.say(n) for n in ("1", "21", "101", "1989", "700", "1000000", "2000500000")],
                         ["eins", "einundzwanzig", "einhunderteins", "eintausendneunhundertneunundachtzig",
                          "siebenhundert", "eine Million", "zwei Milliarden fünfhunderttausend"])
        self.assertEqual([self.say("1", gender=g) for g in ("masculine", "feminine", "neuter")], ["ein", "eine", "ein"])

    def test_ordinals_are_one_word(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("17", "100", "500000", "2000000")],
                         ["siebzehnte", "einhundertste", "fünfhunderttausendste", "zweimillionste"])

    def test_fractions_are_capital_nouns(self):
        self.assertEqual([self.say(f) for f in ("1/3", "1/5", "9/10", "3/4", "5/100")],
                         ["ein Drittel", "ein Fünftel", "neun Zehntel", "drei Viertel", "fünf Hundertstel"])


    def test_case_and_gender(self):
        """Duden online, «hundertundein»: "hundertundeinen Krimi lesen"; «tausendundein»: "Tausendundeiner Nacht"."""
        self.assertEqual([spell(n, "de", case=c, gender=g)[0].text for n, c, g in
                          (("1", "dative", "feminine"), ("101", "accusative", "masculine"), ("1001", "dative", "feminine"),
                           ("1", "genitive", "neuter"), ("21", "dative", "masculine"))],
                         ["einer", "einhunderteinen", "eintausendeiner", "eines", "einundzwanzig"])
        self.assertEqual([(x.text, x.reason.value) for x in spell("3", "de", form=SpokenForm.ORDINAL, case="dative",
                                                                  gender="masculine")],
                         [("dritten", "standard"), ("drittem", "strong")])
        self.assertEqual(spell("20", "de", form=SpokenForm.ORDINAL, case="nominative", gender="neuter")[1].text,
                         "zwanzigstes")
        with self.assertRaises(ValueError):
            spell("3", "de", form=SpokenForm.ORDINAL, case="dative")


class TestSwissGerman(unittest.TestCase):
    """Amtliches Regelwerk (2024), § 25 E2, printed p. 48: "In der Schweiz und in Liechtenstein kann immer ss
    geschrieben werden: Straße – Strasse." Issue 612."""

    def say(self, value: str, lang="de-CH", **kw) -> list[str]:
        return [s.text for s in spell(value, lang, **kw)]

    def test_ss_where_de_writes_eszett(self):
        self.assertEqual([self.say(n)[0] for n in ("30", "31", "36", "130", "30000")],
                         ["dreissig", "einunddreissig", "sechsunddreissig", "einhundertdreissig", "dreissigtausend"])

    def test_ordinal_and_fraction(self):
        self.assertEqual(self.say("30", form=SpokenForm.ORDINAL)[0], "dreissigste")
        self.assertEqual(self.say("31", form=SpokenForm.ORDINAL)[0], "einunddreissigste")
        self.assertEqual(self.say("1/30")[0], "ein Dreissigstel")

    def test_de_keeps_eszett(self):
        self.assertEqual(self.say("30", "de")[0], "dreißig")
        self.assertEqual(self.say("30", "de", form=SpokenForm.ORDINAL)[0], "dreißigste")

    def test_the_reader_reads_both_spellings(self):
        for lang in ("de", "de-CH"):
            for text in ("dreissig", "dreißig"):
                with self.subTest(lang=lang, text=text):
                    self.assertEqual([m.value for m in tag_numbers(text, lang)], ["30"])

    def test_0_to_1000_read_back(self):
        for value in range(1001):
            for text in self.say(str(value)):
                with self.subTest(value=value, text=text):
                    self.assertEqual([m.value for m in tag_numbers(text, "de-CH")], [str(value)])

    def test_300_seeded_values_read_back_as_one_mention(self):
        values = random.Random(612).sample(range(1001, 10 ** 18), 300)
        for value in values:
            for text in self.say(str(value)):
                with self.subTest(value=value, text=text):
                    self.assertNotIn("ß", text)
                    self.assertEqual([m.value for m in tag_numbers(text, "de-CH")], [str(value)])


class TestLiechtensteinGerman(unittest.TestCase):
    """Amtliches Regelwerk (2024), § 25 E2, printed p. 48: "In der Schweiz und in Liechtenstein kann immer ss
    geschrieben werden." Liechtenstein writes as Switzerland does."""

    def say(self, value: str, lang="de-LI", **kw) -> list[str]:
        return [s.text for s in spell(value, lang, **kw)]

    def test_ss_where_de_writes_eszett(self):
        self.assertEqual([self.say(n)[0] for n in ("30", "31", "136")],
                         ["dreissig", "einunddreissig", "einhundertsechsunddreissig"])
        self.assertEqual(self.say("30", form=SpokenForm.ORDINAL)[0], "dreissigste")

    def test_0_to_200_equal_de_ch(self):
        for value in range(201):
            with self.subTest(value=value):
                self.assertEqual(self.say(str(value)), self.say(str(value), "de-CH"))

    def test_the_reader_reads_both_spellings(self):
        for text in ("dreissig", "dreißig"):
            with self.subTest(text=text):
                self.assertEqual([m.value for m in tag_numbers(text, "de-LI")], ["30"])

    def test_de_and_de_at_keep_eszett(self):
        for lang in ("de", "de-AT"):
            self.assertEqual(self.say("30", lang)[0], "dreißig")


class TestValencian(unittest.TestCase):
    """AVL, Diccionari normatiu valencià: the main form of each entry."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "ca-ES-valencia", **kw)[0].text

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("8", "17", "18", "19", "80", "28")],
                         ["huit", "dèsset", "díhuit", "dènou", "huitanta", "vint-i-huit"])
        self.assertEqual([self.say(n, gender="feminine") for n in ("2", "200")], ["dos", "dos-centes"])

    def test_ordinals_end_in_e_acute(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("5", "8", "17", "18", "19")],
                         ["cinqué", "huité", "desseté", "dihuité", "denové"])
        self.assertEqual(self.say("17", form=SpokenForm.ORDINAL, gender="feminine"), "dessetena")

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/5", "4/5", "2/3", "3/4")],
                         ["un quint", "quatre quints", "dos terços", "tres quarts"])

    def test_the_language_tag_reads_the_variety(self):
        self.assertEqual(spell("17", "ca_ES_valencia")[0].text, "dèsset")
        self.assertEqual(spell("17", "ca")[0].text, "disset")


class TestCatalan(unittest.TestCase):
    """IEC, GIEC §17.2 and OIEC §4.4.2.2."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "ca", **kw)[0].text

    def test_the_hyphen_joins_tens_and_units_and_units_and_hundreds_only(self):
        self.assertEqual([self.say(n) for n in ("22", "32", "102", "123", "200", "2000", "2100000")],
                         ["vint-i-dos", "trenta-dos", "cent dos", "cent vint-i-tres", "dos-cents", "dos mil",
                          "dos milions cent mil"])
        self.assertEqual([self.say(n, gender="feminine") for n in ("21", "200", "2000")],
                         ["vint-i-una", "dues-centes", "dues mil"])

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "4", "10", "22", "102", "125", "200", "2000")],
                         ["primer", "quart", "desè", "vint-i-dosè", "cent dosè", "cent vint-i-cinquè", "dos-centè",
                          "dos milè"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL, gender="feminine") for n in ("1", "5", "21")],
                         ["primera", "cinquena", "vint-i-unena"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/2", "1/3", "2/3", "1/4", "3/4", "2/5", "5/11")],
                         ["un mig", "un terç", "dos terços", "un quart", "tres quarts", "dos cinquens", "cinc onzens"])


class TestAragonese(unittest.TestCase):
    """Academia Aragonesa de la Lengua, Ortografía de l'aragonés, 7.4: "trenta y uno, ciento diez, cuaranta mil,
    mil cincocientos"; 3.4 "vintiun"; "M'han tocau 35 millons". The feminine forms are SILVER."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "an", **kw)[0].text

    def test_the_numbers_that_the_orthography_writes(self):
        self.assertEqual([self.say(n) for n in ("23", "19", "11", "31", "44", "110", "40000", "1500", "500")],
                         ["vintitrés", "decinueu", "once", "trenta y uno", "cuaranta y cuatro", "ciento diez",
                          "cuaranta mil", "mil cincocientos", "cincocientos"])
        self.assertEqual(self.say("35000000"), "trenta y cinco millons")
        self.assertEqual(self.say("14"), "catorce")  # AAL 7.4 "catorcecientos"

    def test_a_bare_one_is_uno_and_a_one_before_a_noun_is_un(self):
        self.assertEqual([self.say(n) for n in ("1", "21", "101", "1001")], ["uno", "vintiuno", "ciento uno", "mil uno"])
        self.assertEqual([self.say(n, gender="masculine") for n in ("1", "21", "31", "21000")],
                         ["un", "vintiun", "trenta y un", "vintiun mil"])

    def test_the_feminine(self):
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "21", "200", "201", "2000", "221000")],
                         ["una", "vintiuna", "docientas", "docientas una", "dos mil", "docientas vintiuna mil"])

    def test_the_long_scale(self):
        self.assertEqual([self.say(n) for n in ("1000000", "2000000", "1000000000", "1000000000000")],
                         ["un millón", "dos millons", "mil millons", "un billón"])

    def test_every_spelling_to_a_thousand_reads_back(self):
        for gender in (None, "masculine", "feminine"):
            for value in range(1001):
                with self.subTest(gender=gender, value=value):
                    text = self.say(str(value), gender=gender)
                    self.assertEqual([m.value for m in tag_numbers(text, "an")], [str(value)], text)


class TestOccitan(unittest.TestCase):
    """Carrera, "Elements bàsics de llengua occitana" (2010), §11 p. 12 (classical, general Languedocian): "0 zèro",
    "1 un, una", "2 dos, doas", "17 dètz-e-sèt", "18 dètz-e-uèch", "19 dètz-e-nòu", "1000 mila (o mil)", "Les centenes
    no tenen femení en occità: tres cents personas."; Lamuela p. 42 (Alpine): "21 vint-e-un", "2000 dui mila",
    "2000000 dui milions"; Wikigram rev. 7364 (Gascon): "duas cents devant un nom féminin", "Dus mila reste aussi
    invariable devant un nom féminin"; Omniglot, "Numbers in Occitan": "1 un", "6 sièis", "7 sèt", "8 uèch", "9 nòu",
    "21 vint e un", "30 trenta", "80 ochanta", "200 dos cents", "1 000 000 un milion", "1 000 000 000 un miliard".
    The rest after a hundred or after "mila" and "bilion" are SILVER."""

    def say(self, value: str, **kw) -> list[str]:
        return [s.text for s in spell(value, "oc", **kw)]

    def test_the_printed_table_from_zero_to_thirty(self):
        self.assertEqual([self.say(str(n))[0] for n in range(31)],
                         ["zèro", "un", "dos", "tres", "quatre", "cinc", "sièis", "sèt", "uèch", "nòu", "dètz",
                          "onze", "dotze", "tretze", "catòrze", "quinze", "setze", "dètz-e-sèt", "dètz-e-uèch",
                          "dètz-e-nòu", "vint", "vint e un", "vint e dos", "vint e tres", "vint e quatre",
                          "vint e cinc", "vint e sièis", "vint e sèt", "vint e uèch", "vint e nòu", "trenta"])

    def test_17_to_19_and_21_to_29_have_a_second_spelling(self):
        self.assertEqual([self.say(n) for n in ("17", "18", "19")],
                         [["dètz-e-sèt", "dètz e sèt"], ["dètz-e-uèch", "dètz e uèch"],
                          ["dètz-e-nòu", "dètz e nòu"]])
        self.assertEqual([self.say(n) for n in ("21", "29")],
                         [["vint e un", "vint-e-un"], ["vint e nòu", "vint-e-nòu"]])

    def test_the_tens_join_a_unit_with_no_joiner_from_thirty(self):
        self.assertEqual([self.say(n)[0] for n in ("31", "32", "58", "99")],
                         ["trenta un", "trenta dos", "cinquanta uèch", "nonanta nòu"])

    def test_the_masculine_and_the_feminine(self):
        self.assertEqual([self.say(n, gender="masculine") for n in ("1", "2", "21", "22", "32")],
                         [["un"], ["dos"], ["vint e un", "vint-e-un"], ["vint e dos", "vint-e-dos"], ["trenta dos"]])
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "2", "21", "22", "32")],
                         [["una"], ["doas"], ["vint e una", "vint-e-una"], ["vint e doas", "vint-e-doas"], ["trenta doas"]])
        self.assertEqual(self.say("1", gender="neuter"), ["un"])
        self.assertEqual(self.say("200", gender="feminine"), ["doas cents"])
        self.assertEqual(self.say("2000", gender="feminine"), ["dos mila", "dos mil"])
        self.assertEqual(self.say("22000", gender="feminine")[0], "vint e doas mila")

    def test_the_rest_after_a_hundred_or_a_scale_word_has_no_joiner(self):
        self.assertEqual([self.say(n)[0] for n in ("101", "234", "1001", "1234", "2000500")],
                         ["cent un", "dos cents trenta quatre", "mila un", "mila dos cents trenta quatre",
                          "dos milions cinc cents"])

    def test_the_long_scale(self):
        self.assertEqual([self.say(n)[0] for n in ("2000000", "2000000000", "1000000000000", "2000000000000")],
                         ["dos milions", "dos miliards", "un bilion", "dos bilions"])

    def test_the_maximum(self):
        group = "nòu cents nonanta nòu"
        self.assertEqual(self.say("9" * 18)[0],
                         f"{group} mila {group} bilions {group} miliards {group} milions {group} mila {group}")
        for past in ("1" + "0" * 18, "1" + "0" * 40):
            with self.assertRaises(ValueError):
                spell(past, "oc")

    def test_decimals_and_the_minus(self):
        self.assertEqual([self.say(n)[0] for n in ("1.5", "-5", "2.25")],
                         ["un virgula cinc", "mens cinc", "dos virgula vint e cinc"])

    def test_every_spelling_to_a_thousand_reads_back(self):
        for gender in (None, "masculine", "feminine"):
            for value in range(1001):
                for text in self.say(str(value), gender=gender):
                    with self.subTest(gender=gender, value=value, text=text):
                        self.assertEqual([m.value for m in tag_numbers(text, "oc")], [str(value)])

    def test_300_seeded_values_read_back_as_one_mention(self):
        values = random.Random(54).sample(range(1001, 10 ** 18), 300)
        for gender in (None, "feminine"):
            for value in values:
                for text in self.say(str(value), gender=gender):
                    with self.subTest(gender=gender, value=value, text=text):
                        self.assertEqual([m.value for m in tag_numbers(text, "oc")], [str(value)])

    def ordinals(self, value: str, **kw) -> list[str]:
        return self.say(value, form=SpokenForm.ORDINAL, **kw)

    def test_the_ordinals_that_the_principis_print(self):
        # Institut d'Estudis Aranesi, «Principis gramaticals de l'occitan» (2019), [36], p. 37: "primièr", "segond | dosen",
        # "tèrç | tresen", "quart | quatren", "quint | cinquen", "seisen", "seten", "oiten | ochen", "noven", "desen",
        # "onzen", "dotzen", "tretzen", "catorzen", "quinzen", "setzen", "dètz-e-seten", "dètz-e-oiten", "dètz-e-noven"
        # Carrera p. 12: "Els ordinals es formen, amb l'excepció de primièr i de segond, amb el sufix -en: tresen,
        # seten, centen"; [36] "nos pareis preferible de recomandar lo sufixe ordinal ... -en, -ena": so "segond" is first
        # for 2, the -en word is first for 3 to 5, and the printed other word is second
        self.assertEqual([self.ordinals(str(n)) for n in range(1, 20)],
                         [["primièr"], ["segond", "dosen"], ["tresen", "tèrç"], ["quatren", "quart"], ["cinquen", "quint"],
                          ["seisen"], ["seten"], ["oiten", "ochen"], ["noven"], ["desen"], ["onzen"], ["dotzen"],
                          ["tretzen"], ["catorzen"], ["quinzen"], ["setzen"], ["dètz-e-seten"], ["dètz-e-oiten"],
                          ["dètz-e-noven"]])
        # p. 37: "vinten, vint-e-unen, vint-e-dosen, etc.", "trenten, trenta unen, trenta dosen, etc.", "quaranten",
        # "cinquanten", "seissanten", "oitanten", "nonanten", "centen, cent-unen, etc.", "dos centen, etc.",
        # "milen, dos milen, etc.", "milionen"
        self.assertEqual([self.ordinals(n)[0] for n in ("20", "21", "22", "30", "31", "32", "40", "50", "60", "80", "90")],
                         ["vinten", "vint-e-unen", "vint-e-dosen", "trenten", "trenta unen", "trenta dosen", "quaranten",
                          "cinquanten", "seissanten", "oitanten", "nonanten"])
        self.assertEqual([self.ordinals(n)[0] for n in ("100", "101", "200", "1000", "2000", "1000000")],
                         ["centen", "cent-unen", "dos centen", "milen", "dos milen", "milionen"])

    def test_the_seventieth_follows_the_printed_collective(self):
        # SILVER: the list of p. 37 has no 70th; [37] prints the collective "setantena", "identics al femenin dels ordinals"
        self.assertEqual(self.ordinals("70"), ["setanten"])

    def test_the_feminine_ordinal_ends_in_ena(self):
        # [37], p. 37: "Los collectius son identics al femenin dels ordinals en -ena: cinquena, seisena, … centena"
        self.assertEqual([self.ordinals(n, gender="feminine")[0] for n in ("5", "6", "10", "15", "20", "40", "100")],
                         ["cinquena", "seisena", "desena", "quinzena", "vintena", "quarantena", "centena"])
        self.assertEqual(self.ordinals("21", gender="feminine"), ["vint-e-unena"])

    def test_each_ordinal_to_a_thousand_reads_back(self):
        for n in range(1, 1001):
            for gender in ("masculine", "feminine"):
                for text in self.ordinals(str(n), gender=gender):
                    with self.subTest(n=n, text=text):
                        self.assertEqual([(m.value, m.kind, m.text) for m in tag_numbers(text, "oc")],
                                         [(str(n), Kind.ORDINAL, text)])

    def test_the_ordinal_range(self):
        self.assertEqual(self.ordinals("999999999999999999")[0][-5:], "noven")
        for value in ("0", "1000000000000000000"):
            with self.assertRaises(ValueError):
                self.ordinals(value)

    def test_the_ordinals_past_the_list_put_en_on_the_scale_noun(self):
        # SILVER: the list stops at "milionen"; "miliarden" and "bilionen" follow it
        self.assertEqual([self.ordinals(n)[0] for n in ("1000000000", "1000000001", "2000000000", "2000000005", "1000000000000",
                                                       "5000000000000")],
                         ["miliarden", "un miliard unen", "dos miliarden", "dos miliards cinquen", "bilionen",
                          "cinc bilionen"])
        self.assertEqual(self.ordinals("2000000000", gender="feminine"), ["dos miliardena"])

    def test_a_negative_ordinal_is_mens_and_the_ordinal(self):
        # SILVER: no saved source prints a negative ordinal
        self.assertEqual(self.ordinals("-3"), ["mens tresen", "mens tèrç"])
        self.assertEqual(self.ordinals("-1000", gender="feminine"), ["mens milena"])

    def test_a_scale_ordinal_reads_back(self):
        for n in ("1100", "2100", "725100", "1000000000", "1000000001", "2000000005", "2123456789", "1000000000000",
                  "5000000000000", "-3", "-1000000000"):
            for gender in ("masculine", "feminine"):
                for text in self.ordinals(n, gender=gender):
                    with self.subTest(n=n, text=text):
                        self.assertEqual([(m.value, m.kind, m.char_span) for m in tag_numbers(text, "oc")],
                                         [(n, Kind.ORDINAL, (0, len(text)))])

    def test_the_fractions_that_the_principis_print(self):
        # [39], p. 38: "Conven de restablir los ordinals nòstres: mitat, tèrç, quart, cinquen, seisen, seten, etc., per
        # expremir 1,1/2, 1/3, 1/4, 1/5, 1/6, 1/7, etc."
        self.assertEqual([self.say(f"1/{n}")[0] for n in range(2, 8)],
                         ["mitat", "un tèrç", "un quart", "un cinquen", "un seisen", "un seten"])
        self.assertEqual([self.say(v)[0] for v in ("1/10", "1/12", "1/20", "1/100")],
                         ["un desen", "un dotzen", "un vinten", "un centen"])

    def test_each_fraction_reads_back(self):
        for bottom in (*range(3, 21), 30, 100, 1000):
            for top in ("1", "2"):
                text = self.say(f"{top}/{bottom}")[0]
                with self.subTest(text=text):
                    mentions = tag_numbers(text, "oc")
                    self.assertEqual([(m.kind, m.text) for m in mentions], [(Kind.FRACTION, text)])
                    self.assertEqual(Fraction(mentions[0].value), Fraction(int(top), bottom))

    def test_issue_647_a_fraction_past_twenty_reads_back(self):
        for value, text in (("3/21", "tres vint-e-unens"), ("3/101", "tres cent-unens"), ("3/45", "tres quaranta cinquens")):
            self.assertEqual(self.say(value)[0], text)
            self.assertEqual([(m.kind, Fraction(m.value)) for m in tag_numbers(text, "oc")],
                             [(Kind.FRACTION, Fraction(value))])

    def test_issue_647_a_count_of_dozens_is_no_fraction(self):
        # a feminine plural in -enas is the collective, and a Catalan collective is no ordinal
        self.assertNotIn(Kind.FRACTION, [m.kind for m in tag_numbers("tres dotzenas", "oc")])
        self.assertEqual([m.value for m in tag_numbers("Va portar dues dotzenes de roses.", "ca")], ["24"])
        self.assertEqual([(m.kind, m.value) for m in tag_numbers("tres vint-i-unens", "ca")], [(Kind.FRACTION, "1/7")])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/647")
    def test_issue_647_the_plural_half_reads_back(self):
        self.assertEqual(self.say("3/2")[0], "tres mièges")
        self.assertEqual([(m.kind, Fraction(m.value)) for m in tag_numbers("tres mièges", "oc")],
                         [(Kind.FRACTION, Fraction(3, 2))])

    def test_the_clock_quarter_is_a_homograph_as_in_catalan(self):
        """«quart» is the ordinal 4 and the quarter of an hour: one unsure mention, the same in each lexicon."""
        for text, lang in (("sièis oras mens lo quart", "oc"), ("les sis menys quart", "ca")):
            found = [(m.text, m.value, m.kind, m.confidence, numtag.Reason.HOMOGRAPH in m.reasons)
                     for m in tag_numbers(text, lang)]
            self.assertEqual(found[1], ("quart", "4", Kind.ORDINAL, 0.4, True), text)
            self.assertEqual(found[0][1:4], ("6", Kind.CARDINAL, 1.0), text)

    def test_issue_647_the_ordinal_1100_reads_back(self):
        text = spell("1100", "oc", form=SpokenForm.ORDINAL)[0].text
        self.assertEqual(text, "mila centen")
        self.assertEqual([(m.kind, m.value) for m in tag_numbers(text, "oc")], [(Kind.ORDINAL, "1100")])

    def test_issue_582_cent_after_a_lower_scale_word_stays_in_the_mention(self):
        """Issue 582: "dos miliards dos milions cent" is 2002000100."""
        text = self.say("2002000100")[0]
        self.assertEqual(text, "dos miliards dos milions cent")
        self.assertEqual([m.value for m in tag_numbers(text, "oc")], ["2002000100"])


class TestMirandese(unittest.TestCase):
    """Convenção Ortográfica da Língua Mirandesa (1999), "Numerais" (PDF page 55): "1 -Un, Ũa", "2 - Dous, Dues",
    "7 - Siête", "9 - Nuôbe", "21 - Bint'i un, Bint'i ũa", "28 - Bint' uito", "100 - Cien", "200 - Duziêntos",
    "400 - Quatro ciêntos", "500 - Cinco ciêntos / Quenhiêntos", "1 000 - Mil", "1 000 000 - Milhon". The forms
    "ciento i un" and "mil duzientos i trinta i quatro" come from a test that a native speaker reviewed. The
    scale words past "milhon" are SILVER. The block writes the spelling of the Adenda,
    with no circumflex on "ie" and "uo": M. B. Ferreira, "Resposta a uma recensão crítica", Revista de Filoloxía
    Asturiana 3-4 (2003), printed page 341: "foi criada uma Adenda que eliminava o acento circunflexo dos ditongos iê
    e uô". The hundreds in one word, and "i" after "mil", come from Amadeu Ferreira, "Ls numarales" (2008), I.1."""

    def say(self, value: str, **kw) -> list[str]:
        return [s.text for s in spell(value, "mwl", **kw)]

    def test_the_printed_table_from_zero_to_thirty(self):
        self.assertEqual([self.say(str(n))[0] for n in range(31)],
                         ["zero", "un", "dous", "trés", "quatro", "cinco", "seis", "siete", "uito", "nuobe", "dieç",
                          "onze", "doze", "treze", "catorze", "quinze", "dezasseis", "dezassiete", "dezuito",
                          "dezanuobe", "binte", "bint'i un", "bint'i dous", "bint'i trés", "bint'i quatro",
                          "bint'i cinco", "bint'i seis", "bint'i siete", "bint' uito", "bint'i nuobe", "trinta"])

    def test_the_printed_tens_and_hundreds(self):
        self.assertEqual([self.say(n)[0] for n in ("40", "50", "60", "70", "80", "90", "100")],
                         ["quarenta", "cinquenta", "sessenta", "setenta", "uitenta", "nobenta", "cien"])
        self.assertEqual([self.say(n)[0] for n in ("200", "300", "400", "500", "600", "700", "800", "900")],
                         ["duzientos", "trezientos", "quatro cientos", "cinco cientos", "seis cientos",
                          "siete cientos", "uito cientos", "nuobe cientos"])
        self.assertEqual([self.say(n) for n in ("1000", "1000000")], [["mil"], ["un milhon"]])

    def test_a_round_hundred_from_400_is_two_words_and_one_word_before_tens_or_units(self):
        """Convenção: "600 - Seis ciêntos"; Ferreira, I.1.ii: «seis cientos [600]», «seicientos i trinta i siete [637]»;
        I.1: «uitecientos / uito cientos»."""
        rows = {"400": ["quatro cientos", "quatrocientos"], "500": ["cinco cientos", "quenhientos"],
                "600": ["seis cientos", "seicientos"], "700": ["siete cientos", "sietecientos"],
                "800": ["uito cientos", "uitecientos"], "900": ["nuobe cientos", "nuobecientos"],
                "200": ["duzientos"], "300": ["trezientos"], "434": ["quatrocientos i trinta i quatro"],
                "637": ["seicientos i trinta i siete"], "828": ["uitecientos i bint' uito"],
                "2000500": ["dous milhones i cinco cientos", "dous milhones i quenhientos"]}
        self.assertEqual({n: self.say(n) for n in rows}, rows)
        self.assertEqual([self.say(n, gender="feminine") for n in ("300", "400", "800", "850")],
                         [["trezientas"], ["quatro cientas", "quatrocientas"], ["uito cientas", "uitecientas"],
                          ["uitecientas i cinquenta"]])

    def test_the_count_of_a_scale_word_takes_the_one_word(self):
        """Ferreira, I.1.iv: «dous milhones uitecientos mil i nobenta i siete»."""
        self.assertEqual([self.say(n) for n in ("800000", "600000000")], [["uitecientos mil"], ["seicientos milhones"]])

    def test_i_stands_between_mil_and_a_round_hundred(self):
        """Ferreira, I.1.iv: «mil duzientos i trinta i trés; quatro mil seicientos i binte dous. [Mas yá se diç: mil i
        duzientos, porque nun hai ounidades a seguir als cientos]»."""
        rows = {"1200": ["mil i duzientos"], "1233": ["mil duzientos i trinta i trés"],
                "4622": ["quatro mil seicientos i bint'i dous"], "1900": ["mil i nuobe cientos", "mil i nuobecientos"],
                "1892": ["mil uitecientos i nobenta i dous"], "1100": ["mil i cien"], "1101": ["mil ciento i un"],
                "3500": ["trés mil i cinco cientos", "trés mil i quenhientos"]}
        self.assertEqual({n: self.say(n) for n in rows}, rows)

    def test_no_i_stands_between_milhones_and_mil(self):
        """Ferreira, I.1.iv: «nun se usa antre ls milhones i ls miles: dous milhones uitecientos mil i nobenta i siete»."""
        self.assertEqual(self.say("2800097")[0], "dous milhones uitecientos mil i nobenta i siete")
        self.assertEqual(self.say("1000999"), ["un milhon i nuobecientos i nobenta i nuobe"])
        self.assertEqual(self.say("1001000"), ["un milhon mil"])
        self.assertEqual(self.say("2002000", gender="feminine"), ["dous milhones dues mil"])

    def test_the_masculine_and_the_feminine(self):
        self.assertEqual([self.say(n, gender="masculine") for n in ("1", "2", "21", "22")],
                         [["un"], ["dous"], ["bint'i un"], ["bint'i dous"]])
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "2", "21", "22")],
                         [["ũa", "ua"], ["dues"], ["bint'i ũa", "bint'i ua"], ["bint'i dues"]])
        self.assertEqual(self.say("1", gender="neuter"), ["un"])
        self.assertEqual(self.say("200", gender="feminine"), ["duzientas"])

    def test_the_feminine_hundreds_200_and_300_are_one_word(self):
        """Ferreira, I.2.ii: «duzientos/duzientas, trezientos/trezientas»."""
        rows = {"200": "duzientas", "300": "trezientas", "250": "duzientas i cinquenta", "312": "trezientas i doze"}
        self.assertEqual({n: self.say(n, gender="feminine")[0] for n in rows}, rows)
        for n, text in rows.items():
            with self.subTest(text=text):
                self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "mwl")], [(text, n)])
        for text, n in (("dues cientas", "200"), ("trés cientas", "300"), ("dues cientas i cinquenta", "250")):
            with self.subTest(text=text):
                self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "mwl")], [(text, n)])

    def test_the_adenda_spelling_has_no_circumflex(self):
        rows = {"9": "nuobe", "19": "dezanuobe", "29": "bint'i nuobe", "900": "nuobe cientos",
                "909": "nuobecientos i nuobe"}
        self.assertEqual({n: self.say(n)[0] for n in rows}, rows)
        self.assertEqual(self.say("900", gender="feminine"), ["nuobe cientas", "nuobecientas"])

    def test_the_1999_and_the_adenda_forms_both_read(self):
        for old, new, value in (("nuôbe", "nuobe", "9"), ("dezanuôbe", "dezanuobe", "19"),
                                ("bint'i nuôbe", "bint'i nuobe", "29"), ("siête", "siete", "7"),
                                ("duziêntos", "duzientos", "200"), ("quenhiêntos", "quenhientos", "500"),
                                ("nuôbe ciêntos", "nuobecientos", "900"), ("nuôbe ciêntas", "nuobecientas", "900"),
                                ("quatro ciêntos", "quatro cientos", "400"), ("quatro cientos", "quatrocientos", "400"),
                                ("seis cientos", "seicientos", "600"), ("siete cientos", "sietecientos", "700"),
                                ("uito cientos", "uitocientos", "800"), ("quatro cientas", "quatrocientas", "400"),
                                ("cinco cientos", "quenhientos", "500")):
            for text in (old, new):
                with self.subTest(text=text):
                    self.assertEqual([m.value for m in tag_numbers(f"a las {text} de la nuite", "mwl")], [value])
        self.assertEqual(tag_numbers("La casa nuoba i ls nuobos tiempos.", "mwl"), [])

    def test_the_joiner(self):
        self.assertEqual([self.say(n)[0] for n in ("34", "101", "234", "1001", "1234", "2000500")],
                         ["trinta i quatro", "ciento i un", "duzientos i trinta i quatro", "mil i un",
                          "mil duzientos i trinta i quatro", "dous milhones i cinco cientos"])

    def test_the_long_scale(self):
        self.assertEqual([self.say(n)[0] for n in ("2000000", "1000000000", "1000000000000", "2000000000000")],
                         ["dous milhones", "mil milhones", "un bilion", "dous biliones"])

    def test_the_maximum(self):
        group = "nuobecientos i nobenta i nuobe"
        self.assertEqual(self.say("9" * 18),
                         [f"{group} mil {group} biliones i {group} mil {group} milhones {group} mil {group}"])
        with self.assertRaises(ValueError):
            spell("1" + "0" * 18, "mwl")

    def test_decimals_and_the_minus(self):
        self.assertEqual([self.say(n)[0] for n in ("1.5", "-5", "2.25")], ["un bírgula cinco", "menos cinco", "dous bírgula bint'i cinco"])

    def test_every_spelling_to_a_thousand_reads_back(self):
        for gender in (None, "masculine", "feminine"):
            for value in range(1001):
                for text in self.say(str(value), gender=gender):
                    with self.subTest(gender=gender, value=value, text=text):
                        self.assertEqual([m.value for m in tag_numbers(text, "mwl")], [str(value)])

    def test_300_seeded_values_read_back_as_one_mention(self):
        values = random.Random(54).sample(range(1001, 10 ** 18), 300)
        for gender in (None, "feminine"):
            for value in values:
                for text in self.say(str(value), gender=gender):
                    with self.subTest(gender=gender, value=value, text=text):
                        self.assertEqual([m.value for m in tag_numbers(text, "mwl")], [str(value)])

    def test_the_ordinals_one_to_ten(self):
        """The rule sets ordinal-m, ordinal-m-alt and ordinal-f cite Ferreira, "Ls numarales" (2008), II.1, and
        Vasconcellos 1900, §190."""
        self.assertEqual([self.say(str(n), form="ordinal") for n in range(1, 11)],
                         [["purmeiro", "prumeiro"], ["segundo"], ["terceiro", "treceiro"], ["quarto"], ["quinto"],
                          ["sesto"], ["sétimo", "sétemo"], ["uitabo", "outabo"], ["nono", "nobeno"],
                          ["décimo", "dezeno"]])
        self.assertEqual([self.say(str(n), form="ordinal", gender="feminine")[0] for n in range(1, 11)],
                         ["purmeira", "segunda", "terceira", "quarta", "quinta", "sesta", "sétima", "uitaba", "nona",
                          "décima"])
        with self.assertRaises(ValueError):
            spell("11", "mwl", form="ordinal")

    def test_every_ordinal_spelling_reads_back(self):
        for gender in ("masculine", "feminine"):
            for value in range(1, 11):
                for text in self.say(str(value), form="ordinal", gender=gender):
                    with self.subTest(gender=gender, text=text):
                        self.assertEqual([(m.value, m.kind.value) for m in tag_numbers(text, "mwl")],
                                         [(str(value), "ordinal")])

    def test_the_fractions(self):
        """The fraction object cites Ferreira, "Ls numarales" (2008), IV, and mwl.wikipedia for "abos"."""
        rows = {"1/2": ["un meio", "meio"], "3/2": ["trés meios"], "2/3": ["dous tércios"],
                "1/4": ["un quarto", "ua quarta parte"], "3/4": ["trés quartos", "trés quartas partes"],
                "7/8": ["siete uitabos"], "9/10": ["nuobe décimos"], "3/11": ["trés onze abos"],
                "-1/2": ["menos un meio"]}
        self.assertEqual({f: self.say(f) for f in rows}, rows)

    def test_every_fraction_spelling_reads_back(self):
        for bottom in (*range(2, 13), 19, 100):
            for top in range(1, 3 * bottom):
                if top % bottom == 0:
                    continue
                for text in self.say(f"{top}/{bottom}"):
                    with self.subTest(text=text):
                        self.assertEqual([(m.text, Fraction(m.value), m.kind.value) for m in tag_numbers(text, "mwl")],
                                         [(text, Fraction(top, bottom), "fraction")])

    def test_the_reader_reads_the_ferreira_ordinals_and_parts(self):
        rows = [("onzeno", "11", "ordinal"), ("quarenteno", "40", "ordinal"), ("treceira", "3", "ordinal"),
                ("ua quarta parte", "0.25", "fraction"), ("dozena parte", "1/12", "fraction"),
                ("un quinto de l bolho", "0.2", "fraction")]
        self.assertEqual([[(m.value, m.kind.value) for m in tag_numbers(t, "mwl")] for t, _, _ in rows],
                         [[(v, k)] for _, v, k in rows])
        # Collectives, not ordinals: Ferreira V, "nobena [9]", "quinzena [15]", "bintena [20]".
        self.assertEqual([tag_numbers(t, "mwl") for t in ("nobena", "quinzena", "bintena")], [[], [], []])

    def test_the_part_noun_reads_the_feminine_collective_forms(self):
        """Ferreira IV prints "nobena parte" and "bintena parte"; V keeps the bare forms collective."""
        rows = [("nobena parte", Fraction(1, 9)), ("ua nobena parte", Fraction(1, 9)),
                ("bintena parte", Fraction(1, 20)), ("ua bintena parte", Fraction(1, 20))]
        self.assertEqual([[(m.text, Fraction(m.value), m.kind.value) for m in tag_numbers(t, "mwl")]
                          for t, _ in rows],
                         [[(t, value, "fraction")] for t, value in rows])
        self.assertEqual([tag_numbers(t, "mwl") for t in ("nobena", "bintena")], [[], []])


class TestTurkish(unittest.TestCase):
    """TDK, Yazım Kuralları, "Sayıların Yazılışı", rule 2: "Birden fazla kelimeden oluşan sayılar ayrı yazılır: iki yüz,
    üç yüz altmış beş, bin iki yüz elli bir vb."; rule 9: "15’inci, 56’ncı, XX’nci"; the Güncel Türkçe Sözlük headwords
    "bin" (no "bir"), "milyon", "birinci" to "altıncı", "onuncu", "yirminci". "bir milyon" and the ordinals that no
    headword prints are SILVER and follow CLDR RBNF tr."""

    def say(self, value: str, form=SpokenForm.CARDINAL) -> list[str]:
        return [s.text for s in spell(value, "tr", form=form)]

    def ordinal(self, value: str) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def test_the_headwords_from_zero_to_thirty(self):
        self.assertEqual([self.say(str(n))[0] for n in range(31)],
                         ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on", "on bir",
                          "on iki", "on üç", "on dört", "on beş", "on altı", "on yedi", "on sekiz", "on dokuz", "yirmi",
                          "yirmi bir", "yirmi iki", "yirmi üç", "yirmi dört", "yirmi beş", "yirmi altı", "yirmi yedi",
                          "yirmi sekiz", "yirmi dokuz", "otuz"])

    def test_the_tens_and_the_hundred(self):
        self.assertEqual([self.say(n)[0] for n in ("40", "50", "60", "70", "80", "90", "100")],
                         ["kırk", "elli", "altmış", "yetmiş", "seksen", "doksan", "yüz"])

    def test_numbers_of_many_words_are_written_apart(self):
        self.assertEqual([self.say(n)[0] for n in ("101", "200", "365", "1251", "123456")],
                         ["yüz bir", "iki yüz", "üç yüz altmış beş", "bin iki yüz elli bir",
                          "yüz yirmi üç bin dört yüz elli altı"])

    def test_a_thousand_takes_no_one(self):
        self.assertEqual([self.say(n)[0] for n in ("1000", "1001", "2000", "100000")],
                         ["bin", "bin bir", "iki bin", "yüz bin"])

    def test_the_scale_words_take_a_count(self):
        self.assertEqual([self.say(n)[0] for n in ("1000000", "2000000", "1000000000", "1000000000000")],
                         ["bir milyon", "iki milyon", "bir milyar", "bir trilyon"])

    def test_the_maximum(self):
        group = "dokuz yüz doksan dokuz"
        self.assertEqual(self.say("9" * 18),
                         [f"{group} katrilyon {group} trilyon {group} milyar {group} milyon {group} bin {group}"])
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(ValueError):
                spell("1" + "0" * 18, "tr", form=form)

    def test_the_ordinal_headwords(self):
        self.assertEqual([self.ordinal(str(n))[0] for n in range(1, 11)],
                         ["birinci", "ikinci", "üçüncü", "dördüncü", "beşinci", "altıncı", "yedinci", "sekizinci",
                          "dokuzuncu", "onuncu"])
        self.assertEqual(self.ordinal("20"), ["yirminci"])

    def test_the_ordinal_suffix_follows_the_last_word(self):
        self.assertEqual([self.ordinal(n)[0] for n in ("15", "56", "100", "123", "1000", "1251", "2000", "1000000")],
                         ["on beşinci", "elli altıncı", "yüzüncü", "yüz yirmi üçüncü", "bininci",
                          "bin iki yüz elli birinci", "iki bininci", "bir milyonuncu"])

    def test_the_four_way_harmony_of_the_tens(self):
        self.assertEqual([self.ordinal(n)[0] for n in ("30", "40", "50", "60", "70", "80", "90")],
                         ["otuzuncu", "kırkıncı", "ellinci", "altmışıncı", "yetmişinci", "sekseninci", "doksanıncı"])

    def test_decimals_and_the_minus(self):
        self.assertEqual([self.say(n)[0] for n in ("2.5", "-5", "1.05")],
                         ["iki virgül beş", "eksi beş", "bir virgül sıfır beş"])

    def test_a_zero_denominator_has_no_reading(self):
        with self.assertRaises(ValueError):
            spell("1/0", "tr")

    def test_every_spelling_to_a_thousand_reads_back(self):
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for value in range(1001):
                for text in self.say(str(value), form):
                    with self.subTest(form=form, value=value, text=text):
                        self.assertEqual([(m.value, m.kind) for m in tag_numbers(text, "tr")], [(str(value), kind)])

    def test_300_seeded_values_read_back_as_one_mention(self):
        values = random.Random(54).sample(range(1001, 10 ** 18), 300)
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for value in values:
                for text in self.say(str(value), form):
                    with self.subTest(form=form, value=value, text=text):
                        self.assertEqual([(m.value, m.kind) for m in tag_numbers(text, "tr")], [(str(value), kind)])


class TestAsturian(unittest.TestCase):
    """Academia de la Llingua Asturiana, Normes ortográfiques, 2.7.1: "un ~ unu (una)", "cien ~ cientu, doscientos -es",
    "ventiún, ventidós", "trenta y un, cuarenta y tres", "cientu un, cientu venti, mil doscientes, mil novecientos
    noventa y ocho", "dos mil, cinco mil, venti mil"; Gramática de la llingua asturiana, 3.ª ed., p. 128 "un millón, dos millones,
    un billón", p. 129 "ventiún homes, ventiún muyeres, trenta y un vaques", p. 241 "dos con siete, cuatro con cinco"."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "ast", **kw)[0].text

    def test_a_bare_one_has_a_second_spelling_unu(self):
        # Normes 2.7.1.1 "un ~ unu (una)"; no compound with "unu" is printed, so 21 and 31 have one spelling.
        self.assertEqual([s.text for s in spell("1", "ast")], ["un", "unu"])
        self.assertEqual([s.text for s in spell("1", "ast", gender="masculine")], ["un", "unu"])
        self.assertEqual([s.text for s in spell("1", "ast", gender="feminine")], ["una"])
        self.assertEqual([[s.text for s in spell(n, "ast")] for n in ("21", "31", "101")],
                         [["ventiún"], ["trenta y un"], ["cientu un"]])
        self.assertEqual([m.value for m in tag_numbers("unu", "ast")], ["1"])

    def test_the_numbers_that_the_normes_write(self):
        self.assertEqual([self.say(n) for n in ("21", "22", "23", "24", "25", "26", "27", "28", "29")],
                         ["ventiún", "ventidós", "ventitrés", "venticuatro", "venticinco", "ventiséis", "ventisiete",
                          "ventiocho", "ventinueve"])
        self.assertEqual([self.say(n) for n in ("31", "32", "43", "54", "65")],
                         ["trenta y un", "trenta y dos", "cuarenta y tres", "cincuenta y cuatro", "sesenta y cinco"])
        self.assertEqual([self.say(n) for n in ("101", "120", "1200", "1998", "2000", "5000", "20000")],
                         ["cientu un", "cientu venti", "mil doscientos", "mil novecientos noventa y ocho", "dos mil",
                          "cinco mil", "venti mil"])
        self.assertEqual([self.say(n) for n in ("100", "200", "300", "400", "500", "600", "700", "800", "900")],
                         ["cien", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos",
                          "setecientos", "ochocientos", "novecientos"])

    def test_the_teens_and_tens(self):
        self.assertEqual([self.say(str(n)) for n in range(10, 21)],
                         ["diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho",
                          "diecinueve", "venti"])
        self.assertEqual([self.say(n) for n in ("30", "40", "50", "60", "70", "80", "90")],
                         ["trenta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"])

    def test_the_feminine(self):
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "21", "31", "200", "201", "1200", "2000", "21000")],
                         ["una", "ventiún", "trenta y un", "doscientes", "doscientes un", "mil doscientes", "dos mil",
                          "ventiún mil"])
        self.assertEqual([self.say(n, gender="masculine") for n in ("1", "21", "31", "21000")],
                         ["un", "ventiún", "trenta y un", "ventiún mil"])
        self.assertEqual(self.say("2", gender="feminine"), "dos")
        self.assertEqual(self.say("0", gender="feminine"), "cero")

    def test_a_ten_or_hundred_plus_one_has_one_form_in_both_genders(self):
        # Gramática p. 129: "ventiún muyeres", "trenta y un vaques"; p. 128 "101 cientu un"
        for value, text in (("21", "ventiún"), ("31", "trenta y un"), ("41", "cuarenta y un"), ("101", "cientu un")):
            self.assertEqual([self.say(value, gender="feminine"), self.say(value)], [text, text])
        # Gramática p. 129: "doscientes cuarenta y un pesetes"
        self.assertEqual(self.say("241", gender="feminine"), "doscientes cuarenta y un")

    def test_the_long_scale(self):
        self.assertEqual([self.say(n) for n in ("1000000", "2000000", "1000000000", "1000000000000", "3000000000000")],
                         ["un millón", "dos millones", "mil millones", "un billón", "tres billones"])
        self.assertEqual(self.say("999999999999999999"),
                         "novecientos noventa y nueve mil novecientos noventa y nueve billones novecientos noventa y "
                         "nueve mil novecientos noventa y nueve millones novecientos noventa y nueve mil novecientos "
                         "noventa y nueve")

    def test_a_number_past_the_maximum_raises(self):
        with self.assertRaises(ValueError):
            self.say("1000000000000000000")

    def test_the_decimals_are_read_digit_by_digit(self):
        self.assertEqual([self.say(n) for n in ("1.5", "-5", "3.14")], ["un con cinco", "menos cinco", "tres con un cuatro"])

    def ordinals(self, value: str, **kw) -> list[str]:
        return [s.text for s in spell(value, "ast", form=SpokenForm.ORDINAL, **kw)]

    def test_the_ordinals_that_the_gramatica_prints(self):
        # Gramática p. 130: "1 primeru -a -o … 19 decimonovenu -a -o"; a second word after the comma is a variant
        self.assertEqual([self.ordinals(str(n)) for n in range(1, 20)],
                         [["primeru"], ["segundu"], ["terceru"], ["cuartu"], ["quintu"], ["sestu"], ["séptimu"],
                          ["octavu"], ["novenu", "nonu"], ["décimu", "decenu"], ["decimoprimeru", "oncenu"],
                          ["decimosegundu", "docenu"], ["decimoterceru", "trecenu"], ["decimocuartu", "catorcenu"],
                          ["decimoquintu", "quincenu"], ["decimosestu"], ["decimoséptimu"], ["decimoctavu"],
                          ["decimonovenu"]])
        # p. 130: "20 ventésimu -a -o, ventenu", "30 trentésimu, trentenu", "40 cuarentenu -a -o" … "90 noventenu -a -o"
        self.assertEqual([self.ordinals(n) for n in ("20", "30", "40", "50", "60", "70", "80", "90")],
                         [["ventésimu", "ventenu"], ["trentésimu", "trentenu"], ["cuarentenu"], ["cincuentenu"],
                          ["sesentenu"], ["setentenu"], ["ochentenu"], ["noventenu"]])
        # p. 131: "100 centésimu -a -o, centenu -a -o"
        self.assertEqual(self.ordinals("100"), ["centésimu", "centenu"])

    def test_a_compound_ordinal_is_two_words(self):
        # Gramática p. 130: "21 ventésimu primeru, ventenu primeru", "22 ventésimu segundu, ventenu segundu",
        # "23 ventésimu terceru, ventenu terceru"; p. 131: "minutu cuarentenu quintu"
        self.assertEqual([self.ordinals(n) for n in ("21", "22", "23")],
                         [["ventésimu primeru", "ventenu primeru"], ["ventésimu segundu", "ventenu segundu"],
                          ["ventésimu terceru", "ventenu terceru"]])
        self.assertEqual(self.ordinals("45"), ["cuarentenu quintu"])

    def test_the_feminine_and_the_neuter_ordinal(self):
        # Gramática p. 130: "-a -o" after each form; p. 131: "páxina centésima o centena"
        self.assertEqual([self.ordinals(n, gender="feminine")[0] for n in ("1", "2", "3", "10", "15", "20", "40", "100")],
                         ["primera", "segunda", "tercera", "décima", "decimoquinta", "ventésima", "cuarentena",
                          "centésima"])
        self.assertEqual([self.ordinals(n, gender="neuter")[0] for n in ("1", "3", "10", "40")],
                         ["primero", "tercero", "décimo", "cuarenteno"])
        self.assertEqual(self.ordinals("100", gender="feminine"), ["centésima", "centena"])

    def test_each_ordinal_reads_back(self):
        for n in range(1, 200):
            for gender in ("masculine", "feminine", "neuter"):
                for text in self.ordinals(str(n), gender=gender):
                    with self.subTest(n=n, text=text):
                        self.assertEqual([(m.value, m.kind, m.text) for m in tag_numbers(text, "ast")],
                                         [(str(n), Kind.ORDINAL, text)])

    def test_the_power_ordinals_that_the_gramatica_prints(self):
        # Gramática pp. 130-131: "1.000 milésimu -a -o", "2.000 dosmilésimu -a -o", "3.000 tresmilésimu -a -o",
        # "10.000 diezmilésimu -a -o", "20.000 ventimilésimu -a -o", "100.000 cienmilésimu -a -o",
        # "1.000.000 millonésimu -a -o", "2.000.000 dosmillonésimu -a -o", "3.000.000 tresmillonésimu -a -o"
        for n, stem in (("1000", "milésim"), ("2000", "dosmilésim"), ("3000", "tresmilésim"), ("10000", "diezmilésim"),
                        ("20000", "ventimilésim"), ("100000", "cienmilésim"), ("1000000", "millonésim"),
                        ("2000000", "dosmillonésim"), ("3000000", "tresmillonésim")):
            self.assertEqual([self.ordinals(n, gender=g) for g in ("masculine", "feminine", "neuter")],
                             [[stem + "u"], [stem + "a"], [stem + "o"]])

    def test_an_ordinal_from_200_adds_one_ordinal_for_each_part(self):
        # SILVER: the Gramática prints no ordinal of 200 or more except the powers; each part is an ordinal, as in
        # "21 ventésimu primeru"
        self.assertEqual([self.ordinals(n)[0] for n in ("200", "300", "500", "900", "201", "220")],
                         ["doscientésimu", "trescientésimu", "quinientésimu", "novecientésimu", "doscientésimu primeru",
                          "doscientésimu ventésimu"])
        self.assertEqual(self.ordinals("1234")[0], "milésimu doscientésimu trentésimu cuartu")
        self.assertEqual(self.ordinals("1234", gender="feminine")[0], "milésima doscientésima trentésima cuarta")
        self.assertEqual(self.ordinals("2001")[0], "dosmilésimu primeru")
        self.assertEqual(self.ordinals("4000")[0], "cuatro milésimu")
        self.assertEqual(self.ordinals("21000")[0], "ventiún milésimu")
        self.assertEqual(self.ordinals("1005000000")[0], "mil cinco millonésimu")
        self.assertEqual(self.ordinals("1000000000000")[0], "billonésimu")
        self.assertEqual(self.ordinals("1234567")[0],
                         "millonésimu doscientos trenta y cuatro milésimu quinientésimu sesentenu séptimu")

    def test_a_negative_ordinal_is_menos_and_the_ordinal(self):
        # SILVER: no saved source prints a negative ordinal
        self.assertEqual([self.ordinals(n)[0] for n in ("-1", "-21", "-1234")],
                         ["menos primeru", "menos ventésimu primeru", "menos milésimu doscientésimu trentésimu cuartu"])
        self.assertEqual(self.ordinals("-3", gender="feminine"), ["menos tercera"])

    def test_the_ordinal_of_0_has_no_form(self):
        with self.assertRaises(ValueError):
            self.ordinals("0")

    def test_a_composed_ordinal_reads_back(self):
        for n in ("200", "999", "1234", "2500", "4001", "10001", "21000", "101000", "1234567", "26226814743", "-5", "-1234"):
            for gender in ("masculine", "feminine", "neuter"):
                for text in self.ordinals(n, gender=gender):
                    with self.subTest(n=n, text=text):
                        self.assertEqual([(m.value, m.kind, m.char_span) for m in tag_numbers(text, "ast")],
                                         [(n, Kind.ORDINAL, (0, len(text)))])

    def test_the_fractions_that_the_gramatica_prints(self):
        # Gramática p. 135, the table of 5.2: "mediu o metá ~ metada 2", "terciu o tercera parte 3" … "décimu o décima
        # parte 10", "onceavu u onceava parte 11" … "ventidosavu 22", "trentavu 30", "cuarentavu 40", "centavu",
        # "milavu", "millonavu"; the table prints "cartorceavu" next to "catorceava parte"
        # p. 136: "Los fraccionarios de 3 n'adelantre úsense davezu precedíos del numberal un: un terciu, un cuartu,
        # un doceavu"
        self.assertEqual([self.say(f"1/{n}") for n in range(2, 23)],
                         ["mediu", "un terciu", "un cuartu", "un quintu", "un sestu", "un séptimu", "un octavu",
                          "un novenu", "un décimu", "un onceavu", "un doceavu", "un treceavu", "un catorceavu",
                          "un quinceavu", "un dieciseisavu", "un diecisieteavu", "un dieciochoavu", "un diecinueveavu",
                          "un ventiavu", "un ventiunavu", "un ventidosavu"])
        self.assertEqual([self.say(f"1/{n}") for n in ("30", "40", "100", "1000", "1000000")],
                         ["un trentavu", "un cuarentavu", "un centavu", "un milavu", "un millonavu"])

    def test_the_feminine_has_no_second_word_from_10_to_15(self):
        # "decena", "docena", "quincena" also name a group, so the reader does not read them as ordinals
        self.assertEqual([self.ordinals(str(n), gender="feminine") for n in (9, 10, 12, 15, 20)],
                         [["novena", "nona"], ["décima"], ["decimosegunda"], ["decimoquinta"], ["ventésima", "ventena"]])
        for text in ("una docena de güevos", "cada quincena", "dos docenes"):
            self.assertEqual([m.kind for m in tag_numbers(text, "ast") if m.kind is Kind.ORDINAL], [], text)

    def test_a_denominator_names_its_own_value(self):
        # SILVER words; each must name the denominator, not a number next to it
        self.assertEqual([self.say(f"1/{n}") for n in ("110", "210", "1010", "1100", "2100", "1000010", "2000100")],
                         ["un cientudiezavu", "un doscientosdiezavu", "un mildiezavu", "un milcentavu", "un dosmilcentavu",
                          "un millondiezavu", "un dosmilloncentavu"])

    def test_no_denominator_to_5000_raises_or_repeats(self):
        words = [self.say(f"1/{n}") for n in range(2, 5001)]
        self.assertEqual(len(set(words)), len(words))

    def test_the_plural_of_a_fraction(self):
        # Gramática p. 136: "dos quintos del premiu", "dos tercios", "tres doceavos"
        self.assertEqual([self.say(v) for v in ("2/5", "2/3", "3/12", "3/4")],
                         ["dos quintos", "dos tercios", "tres doceavos", "tres cuartos"])

    def test_each_printed_fraction_reads_back(self):
        for bottom in (*range(3, 23), 30, 40, 100, 1000, 1000000):
            for top in ("1", "2"):
                text = self.say(f"{top}/{bottom}")
                with self.subTest(text=text):
                    mentions = tag_numbers(text, "ast")
                    self.assertEqual([(m.kind, m.text) for m in mentions], [(Kind.FRACTION, text)])
                    self.assertEqual(Fraction(mentions[0].value), Fraction(int(top), bottom))
        self.assertEqual([(m.value, m.text) for m in tag_numbers("mediu", "ast")], [("0.5", "mediu")])

    def test_con_is_the_decimal_word(self):
        # Gramática p. 241: "dos con siete, cuatro con cinco"
        self.assertEqual(self.say("2.7"), "dos con siete")
        self.assertEqual(self.say("4.5"), "cuatro con cinco")
        self.assertEqual([(m.value, m.text) for m in tag_numbers("dos con siete", "ast")], [("2.7", "dos con siete")])
        self.assertEqual([(m.value, m.text) for m in tag_numbers("cuatro con cinco", "ast")], [("4.5", "cuatro con cinco")])
        self.assertEqual([m.value for m in tag_numbers("café con lleche", "ast")], [])
        self.assertEqual([m.value for m in tag_numbers("dexaron a Pedro con María", "ast")], [])

    def test_every_spelling_to_a_thousand_reads_back(self):
        for gender in (None, "masculine", "feminine"):
            for value in range(1001):
                with self.subTest(gender=gender, value=value):
                    text = self.say(str(value), gender=gender)
                    self.assertEqual([m.value for m in tag_numbers(text, "ast")], [str(value)], text)

    def test_seeded_values_up_to_the_maximum_read_back(self):
        rng = random.Random(54)
        values = [rng.randrange(10 ** rng.randrange(3, 18)) for _ in range(300)]
        for gender in (None, "feminine"):
            for value in values:
                with self.subTest(gender=gender, value=value):
                    text = self.say(str(value), gender=gender)
                    self.assertEqual([m.value for m in tag_numbers(text, "ast")], [str(value)], text)


class TestRomanian(unittest.TestCase):
    """DOOM 3 spellings, genders and ordinal headwords, as quoted by dexonline."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "ro", **kw)[0].text

    def test_cardinals(self):
        self.assertEqual([self.say(n) for n in ("14", "16", "21", "60", "101", "2000", "20000", "120000", "2000000")],
                         ["paisprezece", "șaisprezece", "douăzeci și unu", "șaizeci", "o sută unu", "două mii",
                          "douăzeci de mii", "o sută douăzeci de mii", "două milioane"])

    def test_the_last_word_agrees_with_the_gender(self):
        self.assertEqual([self.say(n, gender="feminine") for n in ("1", "12", "22", "1002")],
                         ["una", "douăsprezece", "douăzeci și două", "o mie două"])
        self.assertEqual(self.say("2", gender="neuter"), "două")

    def test_ordinals(self):
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in ("1", "2", "11", "21", "100", "1000", "2000")],
                         ["primul", "al doilea", "al unsprezecelea", "al douăzeci și unulea", "al o sutălea",
                          "al mielea", "al două miilea"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL, gender="feminine") for n in ("2", "11", "20", "100", "1000")],
                         ["a doua", "a unsprezecea", "a douăzecea", "a suta", "a mia"])

    def test_fractions(self):
        self.assertEqual([self.say(f) for f in ("1/2", "3/2", "2/3", "3/4", "7/100", "20/3", "3/25")],
                         ["o jumătate", "trei jumătăți", "două treimi", "trei sferturi", "șapte sutimi",
                          "douăzeci de treimi", "trei pe douăzeci și cinci"])

    def test_a_quarter_is_the_neuter_sfert_first(self):
        # dexonline "sfert": «a patra parte dintr-un întreg», «Si: pătrime»; "sfert" is neuter, plural "sferturi"
        for value, texts, read in (("1/4", ["un sfert", "o pătrime"], "0.25"),
                                   ("2/4", ["două sferturi", "două pătrimi"], "0.5"),
                                   ("3/4", ["trei sferturi", "trei pătrimi"], "0.75")):
            self.assertEqual([s.text for s in spell(value, "ro")], texts)
            for text in texts:
                self.assertEqual([m.value for m in tag_numbers(text, "ro")], [read])

    def test_the_ordinal_of_a_thousand_is_mielea_first(self):
        # DOOM 3: «mielea (al ~/al o ~) (referitor la o mie) num. m., f. a mia»; DEX '09: «MIILEA [Var.: mielea]»
        for gender, texts in {"masculine": ["al mielea", "al miilea"], "neuter": ["al mielea", "al miilea"],
                              "feminine": ["a mia"]}.items():
            self.assertEqual([s.text for s in spell("1000", "ro", form=SpokenForm.ORDINAL, gender=gender)], texts)
        for text in ("al miilea", "al mielea", "a mia"):
            self.assertEqual([(m.value, m.kind) for m in tag_numbers(text, "ro")], [("1000", Kind.ORDINAL)])


class TestArabic(unittest.TestCase):
    """Cardinals of Modern Standard Arabic, unvocalised, nominative. Wright, A Grammar of the Arabic Language I
    (3rd ed. 1896) §§318-327; Makkah Academy fatwa 23, which reports the Cairo Academy decision of 1963; CLDR RBNF ar for the scale words."""

    def say(self, value: str, gender: str = "masculine") -> str:
        return spell(value, "ar", gender=gender)[0].text

    def all(self, value: str, gender: str = "masculine") -> list[str]:
        return [s.text for s in spell(value, "ar", gender=gender)]

    def test_one_to_ten_agree_by_polarity(self):
        # Wright §318 p. 253 and §319: 3 to 10 take the feminine column with a masculine noun, and the reverse
        self.assertEqual([self.say(str(n)) for n in range(0, 11)],
                         "صفر واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة".split())
        self.assertEqual([self.say(str(n), "feminine") for n in range(0, 11)],
                         "صفر واحدة اثنتان ثلاث أربع خمس ست سبع ثمان تسع عشر".split())

    def test_eleven_to_nineteen(self):
        # Wright §322 p. 256, Masc. and Fem. columns; Rem. b: عشر with masculine nouns, عشرة with feminine
        self.assertEqual([self.say(str(n)) for n in (11, 12, 13, 14, 15, 16, 17, 18, 19)],
                         ["أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر", "ستة عشر", "سبعة عشر",
                          "ثمانية عشر", "تسعة عشر"])
        self.assertEqual([self.say(str(n), "feminine") for n in (11, 12, 13, 14, 15, 16, 17, 18, 19)],
                         ["إحدى عشرة", "اثنتا عشرة", "ثلاث عشرة", "أربع عشرة", "خمس عشرة", "ست عشرة", "سبع عشرة",
                          "ثماني عشرة", "تسع عشرة"])

    def test_tens_and_the_unit_before_the_ten(self):
        # Wright §323 p. 257 (عشرون ... تسعون) and §324: the unit, then the ten, joined by و
        self.assertEqual([self.say(str(n)) for n in (20, 30, 40, 50, 60, 70, 80, 90)],
                         "عشرون ثلاثون أربعون خمسون ستون سبعون ثمانون تسعون".split())
        self.assertEqual([self.say(n) for n in ("21", "22", "23", "99")],
                         ["واحد وعشرون", "اثنان وعشرون", "ثلاثة وعشرون", "تسعة وتسعون"])
        self.assertEqual([self.say(n, "feminine") for n in ("21", "22", "23", "99")],
                         ["واحدة وعشرون", "اثنتان وعشرون", "ثلاث وعشرون", "تسع وتسعون"])

    def test_the_cldr_masculine_unit_is_a_variant_for_a_feminine_noun(self):
        # CLDR %spellout-cardinal-feminine: "20: [>%spellout-numbering> و]عشرون;" with 1 "واحد" in %spellout-numbering
        self.assertEqual(self.all("21", "feminine"), ["واحدة وعشرون", "واحد وعشرون"])
        self.assertEqual(self.all("21"), ["واحد وعشرون"])

    def test_hundreds_are_written_apart_with_the_academy_spelling_first(self):
        # Makkah Academy fatwa 23 (the Cairo Academy decision of 1963): «فيكتب العدد (300) هكذا: ثلاث مئة»; Wright §325: 200 مائتان, 300 ثلاث مائة, 700 سبع مائة
        self.assertEqual([self.say(n) for n in ("100", "101", "111", "200", "300", "700", "999")],
                         ["مئة", "مئة وواحد", "مئة وأحد عشر", "مئتان", "ثلاث مئة", "سبع مئة", "تسع مئة وتسعة وتسعون"])
        self.assertEqual(self.say("101", "feminine"), "مئة وواحدة")

    def test_maia_is_a_variant_after_mia(self):
        # Wright §325 Rem. a: "For مائة we also find مئة"
        self.assertEqual(self.all("100"), ["مئة", "مائة"])
        self.assertEqual(self.all("200"), ["مئتان", "مائتان"])
        self.assertEqual(self.all("300"), ["ثلاث مئة", "ثلاث مائة", "ثلاثمئة", "ثلاثمائة"])
        self.assertEqual([s.reason.value for s in spell("100", "ar")], ["standard", "variant_spelling"])

    def test_thousands(self):
        # Wright §326 p. 259: ألف, ألفان, ثلاثة آلاف (آلاف with 3 to 10), أحد عشر ألفا; 100,000 مائة ألف, 200,000 مائتا ألف
        self.assertEqual([self.say(n) for n in ("1000", "2000", "3000", "4000", "10000", "11000", "12000", "13000")],
                         ["ألف", "ألفان", "ثلاثة آلاف", "أربعة آلاف", "عشرة آلاف", "أحد عشر ألف", "اثنا عشر ألف",
                          "ثلاثة عشر ألف"])
        self.assertEqual([self.say(n) for n in ("100000", "200000")], ["مئة ألف", "مئتا ألف"])
        self.assertEqual(self.say("21000"), "واحد وعشرون ألف")

    def test_groups_run_from_large_to_small_joined_by_wa(self):
        # Wright §327 (a): ثلاثة آلاف وسبع مائة وأحد وعشرون, 3721; Academy fatwa 1383: «ألفٌ وثلاثُمائةٍ وخمسون»
        self.assertEqual(self.say("3721"), "ثلاثة آلاف وسبع مئة وواحد وعشرون")
        self.assertEqual(self.say("1350"), "ألف وثلاث مئة وخمسون")

    def test_the_last_group_takes_the_gender_and_the_count_stays_masculine(self):
        self.assertEqual(self.say("1003", "feminine"), "ألف وثلاث")
        self.assertEqual(self.say("3003", "feminine"), "ثلاثة آلاف وثلاث")

    def test_millions_and_milliards(self):
        # CLDR RBNF ar: "1000000: مليون", "1000000000: مليار"
        self.assertEqual([self.say(n) for n in ("1000000", "1000000000", "11000000")], ["مليون", "مليار", "أحد عشر مليون"])
        # SILVER: the dual and plural follow Wright's ألفان and آلاف; CLDR keeps the singular ("2000000: <<  مليون")
        self.assertEqual(self.all("2000000"), ["مليونان", "اثنان مليون"])
        self.assertEqual(self.all("3000000"), ["ثلاثة ملايين", "ثلاثة مليون"])
        self.assertEqual(self.say("3000000000"), "ثلاثة مليارات")

    def test_negative(self):
        # CLDR RBNF ar: "-x: ناقص >>;"
        self.assertEqual(self.say("-5"), "ناقص خمسة")

    def test_trillions_and_quadrillions(self):
        # CLDR RBNF ar: "1000000000000: ترليون[ و>>];", "1000000000000000: كوادرليون[ و>>];"
        self.assertEqual([self.say(n) for n in ("1000000000000", "1000000000000000", "1000000000001")],
                         ["ترليون", "كوادرليون", "ترليون وواحد"])
        # SILVER: the dual and plural follow ملياران and مليارات; CLDR keeps the singular after a count
        self.assertEqual(self.all("2000000000000000"), ["كوادرليونان", "اثنان كوادرليون"])
        self.assertEqual(self.say("5000000000000000"), "خمسة كوادرليونات")
        self.assertEqual(self.say("12000000000000"), "اثنا عشر ترليون")
        self.assertEqual(self.say("2000000000000", "feminine"), "ترليونان")
        self.assertEqual(self.say("2000000000000000", "feminine"), "كوادرليونان")
        self.assertEqual([s.text for s in spell("2000000000000000", "ar", case="genitive")][0], "كوادرليونين")

    def test_the_words_of_cldr_stop_below_a_quintillion(self):
        # CLDR RBNF ar writes "1000000000000000000: =#,##0=;" from 10^18: the ordinals stop there, and the cardinals
        # count the trillions up to 10^24 - 1 (tests/test_writer_ar_options.py)
        nines = "تسع مئة وتسعة وتسعون"
        self.assertEqual(self.say("999999999999999999"), " و".join(
            f"{nines} {group}" for group in ("كوادرليون", "ترليون", "مليار", "مليون", "ألف")) + " و" + nines)
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000000000", "ar", form=SpokenForm.ORDINAL)
        self.assertEqual(capabilities("ar")["forms"]["cardinal"]["maximum"], "9" * 24)
        self.assertEqual(capabilities("ar")["forms"]["ordinal"]["maximum"], "9" * 18)

    def test_the_long_scale_stops_at_the_trillion(self):
        # in the long scale 10^12 is a billion, a word the lexicon has no entry for: the words stop at 10^12 - 1
        self.assertEqual([s.text for s in spell("999999999999", "ar", scale="long")][0],
                         " و".join(f"{nines} {g}" for nines, g in [("تسع مئة وتسعة وتسعون", "مليار"), ("تسع مئة وتسعة وتسعون", "مليون"),
                                                                    ("تسع مئة وتسعة وتسعون", "ألف")]) + " وتسع مئة وتسعة وتسعون")
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(OutOfRangeError):
                spell("1000000000000", "ar", form=form, scale="long")
        self.assertEqual(spell("1000000000000", "ar")[0].text, "ترليون")

    def frac(self, value: str) -> list[str]:
        return [s.text for s in spell(value, "ar")]

    def test_a_fraction_from_a_half_to_a_tenth_is_the_part_word(self):
        # Thatcher (1911) p. 228 §4: «نصف» ½, «ثلث» ⅓, «ربع» ¼, «سدس» ⅙, «ثمن» ⅛; «ثَلْثَانِ» ⅔, «ثَلَاثَةُ أَرْبَاعٍ» ¾,
        # «خمسة أسداس» in «4⁵/₆ = أربعة وخمسة أسداس»; Wright §336 p. 264: «نِصْف», pl. «أَنْصَاف»
        self.assertEqual([self.frac(f)[0] for f in ("1/2", "1/3", "1/4", "1/6", "2/3", "3/4", "5/6", "4/2")],
                         ["نصف", "ثلث", "ربع", "سدس", "ثلثان", "ثلاثة أرباع", "خمسة أسداس", "أربعة أنصاف"])
        # Thatcher's plurals of 5 to 10: «أخماس», «أسباع», «أتساع», «أعشار»
        self.assertEqual([self.frac(f)[0] for f in ("2/5", "3/5", "3/7", "7/9", "3/10")],
                         ["خمسان", "ثلاثة أخماس", "ثلاثة أسباع", "سبعة أتساع", "ثلاثة أعشار"])

    def test_one_part_of_3_to_10_is_the_singular_part_word(self):
        # Wright §336 p. 263: «The fractions, from a third up to a tenth, are expressed by words of the forms فُعْل، فُعُل»;
        # Thatcher p. 228 prints «ثلث», «ربع», «خمس», «سدس», «سبع», «ثمن», «تسع», «عشر»
        self.assertEqual([self.frac(f"1/{n}")[0] for n in range(3, 11)],
                         ["ثلث", "ربع", "خمس", "سدس", "سبع", "ثمن", "تسع", "عشر"])
        self.assertEqual([self.frac(f)[0] for f in ("3/5", "5/7", "7/8", "4/9", "3/10")],
                         ["ثلاثة أخماس", "خمسة أسباع", "سبعة أثمان", "أربعة أتساع", "ثلاثة أعشار"])

    def test_one_part_of_5_7_8_9_or_10_has_a_later_spelling_named_phrase(self):
        # The words of Wright's circumlocution (§336 p. 264), which no other number or noun is spelled like
        self.assertEqual([(s.text, sorted(s.names), s.reason.value) for s in spell("1/5", "ar")],
                         [("خمس", [], "standard"), ("جزء من خمسة", ["phrase"], "variant_spelling")])
        phrases = {"1/7": "جزء من سبعة", "1/8": "جزء من ثمانية", "1/9": "جزء من تسعة", "1/10": "جزء من عشرة"}
        for value, phrase in phrases.items():
            self.assertEqual([(s.text, s.rank) for s in spell(value, "ar", variant="phrase")], [(phrase, 1)])
            self.assertEqual([(m.text, m.kind) for m in tag_numbers(phrase, "ar")], [(phrase, Kind.FRACTION)])
        self.assertEqual([len(spell(f, "ar")) for f in ("1/3", "1/4", "1/6", "2/5")], [1, 1, 1, 1])

    def test_fuel_gives_the_bare_part_word(self):
        # docs/api.md: a number with no spelling of its own under a name gives the spellings of the call with no variant
        from numtag import capabilities
        self.assertEqual(capabilities("ar")["forms"]["cardinal"]["names"], ("alif", "fuel", "joined", "phrase", "yaa"))
        self.assertEqual(capabilities("ar")["forms"]["ordinal"]["names"], ())
        self.assertEqual([spell(f"1/{n}", "ar", variant="fuel")[0].text for n in (5, 7, 8, 9, 10)],
                         ["خمس", "سبع", "ثمن", "تسع", "عشر"])
        self.assertEqual([s.text for s in spell("3/5", "ar", variant="fuel")], ["ثلاثة أخماس"])
        self.assertEqual([s.text for s in spell("5", "ar", variant="fuel")], ["خمسة"])
        self.assertEqual([(s.text, s.rank) for s in spell("1/5", "ar", variant="fuel", first=True)], [("خمس", 0)])

    def test_the_bare_part_word_reads_as_the_cardinal_or_the_noun(self):
        # With no vowel marks «خمس» is also the cardinal before a feminine noun, and «ثمن» is the noun "price"
        self.assertEqual([[(m.value, m.kind) for m in tag_numbers(word, "ar")] for word in ("خمس", "سبع", "تسع", "عشر", "ثمن")],
                         [[("5", Kind.CARDINAL)], [("7", Kind.CARDINAL)], [("9", Kind.CARDINAL)], [("10", Kind.CARDINAL)], []])

    def test_a_part_over_ten_is_parts_of_the_denominator(self):
        # Wright §336 p. 264: «ثَلَاثَةُ أَجْزَاءٍ مِنْ عِشْرِينَ جُزْءًا» three parts out of twenty; the denominator
        # is in the genitive (§323 Rem. b: «عشرين»)
        self.assertEqual([self.frac(f)[0] for f in ("1/11", "2/11", "3/20", "7/30", "11/20", "1/1000000")],
                         ["جزء من أحد عشر", "جزءان من أحد عشر", "ثلاثة أجزاء من عشرين", "سبعة أجزاء من ثلاثين",
                          "أحد عشر جزء من عشرين", "جزء من مليون"])

    def test_a_count_of_11_or_more_stands_before_the_singular(self):
        # Wright §319: 3 to 10 take the plural noun; the singular after 11 is SILVER; a half takes the phrase
        self.assertEqual([self.frac(f)[0] for f in ("11/4", "13/6", "103/5", "11/2", "-1/2")],
                         ["أحد عشر ربع", "ثلاثة عشر سدس", "مئة وثلاثة أخماس", "أحد عشر جزء من اثنين", "ناقص نصف"])

    def test_the_joined_hundreds_come_after_the_apart_forms(self):
        # Makkah Academy fatwa 23 (the Cairo Academy decision of 1963) «ثلاث مئة بدلاً من ثلاث مائة، ومن ثلاثمائة»; SILVER for the joined مئة: the text2spoken
        # ar rows ar-041 «خمسمئة», ar-310, ar-358 «ثلاثمئة», ar-366 and ar-371 (Ryding 2005, pp. 348 and 350)
        self.assertEqual(self.all("500"), ["خمس مئة", "خمس مائة", "خمسمئة", "خمسمائة"])
        self.assertEqual(self.all("500", "feminine"), ["خمس مئة", "خمس مائة", "خمسمئة", "خمسمائة"])
        self.assertEqual([s.reason.value for s in spell("500", "ar")], ["standard"] + ["variant_spelling"] * 3)
        self.assertEqual([self.all(str(n))[2] for n in range(300, 1000, 100)],
                         ["ثلاثمئة", "أربعمئة", "خمسمئة", "ستمئة", "سبعمئة", "ثمانمئة", "تسعمئة"])
        self.assertEqual(self.all("1350")[2], "ألف وثلاثمئة وخمسون")
        self.assertEqual(self.all("300000")[2], "ثلاثمئة ألف")
        self.assertEqual(self.all("100"), ["مئة", "مائة"])

    def test_the_hundreds_variants_carry_their_names(self):
        # Texts typed from the four spellings of Makkah Academy fatwa 23 and Wright §325: apart مئة, apart مائة,
        # joined مئة, joined مائة; the one-word forms are "joined", the مائة forms "alif".
        for number, words in (("300", ("ثلاث", "ثلاث")), ("500", ("خمس", "خمس")), ("900", ("تسع", "تسع")),
                              ("1900", ("ألف وتسع", "ألف وتسع"))):
            unit = words[0]
            by_names = {tuple(sorted(s.names)): s.text for s in spell(number, "ar")}
            self.assertEqual(by_names, {(): f"{unit} مئة", ("alif",): f"{unit} مائة", ("joined",): f"{unit}مئة",
                                        ("alif", "joined"): f"{unit}مائة"}, number)
            self.assertEqual(spell(number, "ar")[0].names, frozenset())
        self.assertEqual([s.text for s in spell("900", "ar") if "joined" in s.names], ["تسعمئة", "تسعمائة"])
        self.assertEqual([s.text for s in spell("900", "ar", gender="feminine") if s.names == {"joined"}], ["تسعمئة"])
        self.assertEqual([s.text for s in spell("900", "ar", case="genitive") if s.names == {"joined", "alif"}],
                         ["تسعمائة"])
        self.assertEqual([(s.text, set(s.names)) for s in spell("200", "ar")], [("مئتان", set()), ("مائتان", {"alif"})])

    def test_a_spelling_with_names_equals_one_without(self):
        self.assertEqual(writer_module.Spelling("مئة", SpellingReason.STANDARD, 0),
                         writer_module.Spelling("مئة", SpellingReason.STANDARD, 0, frozenset({"joined"})))

    def test_a_language_with_no_named_variants_gives_empty_names(self):
        for lang in ("en", "pt-PT", "ru"):
            for number in ("0", "21", "900", "1000000"):
                self.assertEqual({s.names for s in spell(number, lang)}, {frozenset()}, (lang, number))

    def test_the_nominative_is_the_default(self):
        # Wright §308 (2), §322 Rem. c, §323 Rem. b: nominative اثنان, اثنا عشر, -ūna, مئتان, ألفان
        cases = {"2": "اثنان", "12": "اثنا عشر", "20": "عشرون", "21": "واحد وعشرون", "200": "مئتان", "2000": "ألفان",
                 "500": "خمس مئة"}
        for value, words in cases.items():
            with self.subTest(value=value):
                self.assertEqual(self.say(value), words)
                self.assertEqual(spell(value, "ar", case="nominative")[0].text, words)
        self.assertEqual([spell(v, "ar", gender="feminine", case="nominative")[0].text for v in ("2", "12")],
                         ["اثنتان", "اثنتا عشرة"])

    def test_the_genitive_and_the_accusative_are_the_oblique(self):
        # Wright §308 (2) pp. 234-235 (dual -ayni), §322 Rem. c p. 256 (اثني عشر), §323 Rem. b p. 257 (tens -īna);
        # SILVER: مئتين, ألفين and the unit 2 inside a compound
        masculine = {"2": "اثنين", "12": "اثني عشر", "20": "عشرين", "21": "واحد وعشرين", "22": "اثنين وعشرين",
                     "90": "تسعين", "200": "مئتين", "2000": "ألفين", "500": "خمس مئة", "13": "ثلاثة عشر",
                     "102": "مئة واثنين", "2222": "ألفين ومئتين واثنين وعشرين", "200000": "مئتي ألف",
                     "2000000": "مليونين"}
        feminine = {"2": "اثنتين", "12": "اثنتي عشرة", "20": "عشرين", "21": "واحدة وعشرين", "22": "اثنتين وعشرين",
                    "200": "مئتين", "2000": "ألفين"}
        for case in ("genitive", "accusative"):
            for value, words in masculine.items():
                with self.subTest(case=case, value=value):
                    self.assertEqual(spell(value, "ar", case=case)[0].text, words)
                    self.assertEqual(spell(value, "ar", gender="masculine", case=case)[0].text, words)
            for value, words in feminine.items():
                with self.subTest(case=case, gender="feminine", value=value):
                    self.assertEqual(spell(value, "ar", gender="feminine", case=case)[0].text, words)

    def test_the_oblique_offers_maia_and_the_joined_hundreds(self):
        self.assertEqual([s.text for s in spell("200", "ar", case="genitive")], ["مئتين", "مائتين"])
        self.assertEqual([s.text for s in spell("500", "ar", case="genitive")],
                         ["خمس مئة", "خمس مائة", "خمسمئة", "خمسمائة"])

    def test_the_reader_reads_every_spelling_back_in_every_case(self):
        failures = []
        for number in [*range(0, 1001), *range(2000, 3000)]:
            for case in ("nominative", "genitive", "accusative"):
                for gender in ("masculine", "feminine"):
                    for words in [s.text for s in spell(str(number), "ar", gender=gender, case=case)]:
                        found = [(m.text, m.value, m.kind) for m in tag_numbers(words, "ar")]
                        if found != [(words, str(number), Kind.CARDINAL)]:
                            failures.append((number, case, gender, words, found))
        self.assertEqual(failures[:3], [])

    def test_the_reader_reads_every_spelling_back(self):
        rng = random.Random(448)
        numbers = list(range(0, 1001)) + [rng.randint(1001, 10 ** 9) for _ in range(300)]
        failures = []
        for number in numbers:
            for gender in ("masculine", "feminine"):
                for words in self.all(str(number), gender):
                    found = [(m.text, m.value, m.kind) for m in tag_numbers(words, "ar")]
                    if found != [(words, str(number), Kind.CARDINAL)]:
                        failures.append((number, gender, words, found))
        self.assertEqual(failures[:3], [])

    def ordinals(self, value: str, gender: str = "masculine") -> list[str]:
        return [s.text for s in spell(value, "ar", form=SpokenForm.ORDINAL, gender=gender)]

    def test_ordinals_one_to_ten(self):
        # Wright §328 p. 260, Masc. and Fem. columns; the article form first (CLDR %spellout-ordinal, Wright's "الأول"),
        # then Wright's list as printed ("ثان" with tanwin)
        self.assertEqual([self.ordinals(str(n))[0] for n in range(1, 11)],
                         "الأول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر".split())
        self.assertEqual([self.ordinals(str(n))[1] for n in range(1, 11)],
                         "أول ثان ثالث رابع خامس سادس سابع ثامن تاسع عاشر".split())
        self.assertEqual([self.ordinals(str(n), "feminine")[0] for n in range(1, 11)],
                         "الأولى الثانية الثالثة الرابعة الخامسة السادسة السابعة الثامنة التاسعة العاشرة".split())
        self.assertEqual([self.ordinals(str(n), "feminine")[1] for n in range(1, 11)],
                         "أولى ثانية ثالثة رابعة خامسة سادسة سابعة ثامنة تاسعة عاشرة".split())

    def test_ordinals_eleven_to_nineteen(self):
        # Wright §329 p. 261: "حادي عشر", "ثاني عشر", "ثالث عشر" etc.; fem. "حادية عشرة" ...; the article stays on the unit
        self.assertEqual([self.ordinals(str(n)) for n in (11, 12, 13, 19)],
                         [["الحادي عشر", "حادي عشر"], ["الثاني عشر", "ثاني عشر"], ["الثالث عشر", "ثالث عشر"],
                          ["التاسع عشر", "تاسع عشر"]])
        self.assertEqual([self.ordinals(str(n), "feminine") for n in (11, 12, 13, 19)],
                         [["الحادية عشرة", "حادية عشرة"], ["الثانية عشرة", "ثانية عشرة"],
                          ["الثالثة عشرة", "ثالثة عشرة"], ["التاسعة عشرة", "تاسعة عشرة"]])

    def test_ordinal_tens_and_compounds(self):
        # Wright §330 pp. 261-262: tens as the cardinals, "حاد وعشرون" 21st, fem. "حادية وعشرون"; defined: both parts take the
        # article, "الحادي والعشرون", "الرابع والعشرون"
        self.assertEqual([self.ordinals(str(n)) for n in (20, 30, 90)], [["العشرون"], ["الثلاثون"], ["التسعون"]])
        self.assertEqual(self.ordinals("21"), ["الحادي والعشرون", "حاد وعشرون"])
        self.assertEqual(self.ordinals("21", "feminine"), ["الحادية والعشرون", "حادية وعشرون"])
        self.assertEqual(self.ordinals("24"), ["الرابع والعشرون", "رابع وعشرون"])
        self.assertEqual(self.ordinals("99", "feminine"), ["التاسعة والتسعون", "تاسعة وتسعون"])

    def test_every_ordinal_reads_back_as_one_ordinal_mention(self):
        for gender in ("masculine", "feminine"):
            for n in range(1, 100):
                for text in self.ordinals(str(n), gender):
                    mentions = tag_numbers(text, "ar")
                    # Wright §330: the ordinal tens are "identical in form with the cardinals", so a bare ten reads cardinal
                    kind = Kind.CARDINAL if n >= 20 and n % 10 == 0 else Kind.ORDINAL
                    self.assertEqual([(m.text, m.value, m.kind) for m in mentions], [(text, str(n), kind)], (gender, n))

    def test_ordinals_in_the_oblique(self):
        # Wright §330 p. 262 prints the accusative "الحادي والعشرين" (the twenty-first); §323 Rem. b p. 257: the tens end
        # in -īna in the oblique. SILVER: 30 to 90 and the feminine. Units and teens do not change.
        for case in ("genitive", "accusative"):
            for gender, expected in (
                ("masculine", {"1": ["الأول", "أول"], "2": ["الثاني", "ثان"], "11": ["الحادي عشر", "حادي عشر"],
                               "20": ["العشرين"], "21": ["الحادي والعشرين", "حاد وعشرين"], "30": ["الثلاثين"],
                               "99": ["التاسع والتسعين", "تاسع وتسعين"]}),
                ("feminine", {"1": ["الأولى", "أولى"], "11": ["الحادية عشرة", "حادية عشرة"], "20": ["العشرين"],
                              "21": ["الحادية والعشرين", "حادية وعشرين"], "24": ["الرابعة والعشرين", "رابعة وعشرين"],
                              "99": ["التاسعة والتسعين", "تاسعة وتسعين"]})):
                for value, words in expected.items():
                    with self.subTest(case=case, gender=gender, value=value):
                        self.assertEqual([s.text for s in spell(value, "ar", form=SpokenForm.ORDINAL, gender=gender, case=case)], words)
        self.assertEqual(self.ordinals("21"), ["الحادي والعشرون", "حاد وعشرون"])
        self.assertEqual(self.ordinals("100"), ["المئة", "مئة"])
        self.assertEqual([s.text for s in spell("200", "ar", form=SpokenForm.ORDINAL, case="genitive")][0], "المئتين")
        self.assertEqual([s.text for s in spell("2000", "ar", form=SpokenForm.ORDINAL, case="genitive")][0], "الألفين")

    def test_every_oblique_ordinal_reads_back_as_one_ordinal_mention(self):
        for case in ("genitive", "accusative"):
            for gender in ("masculine", "feminine"):
                for n in range(1, 100):
                    for s in spell(str(n), "ar", form=SpokenForm.ORDINAL, gender=gender, case=case):
                        mentions = tag_numbers(s.text, "ar")
                        # Wright §330: the ordinal tens are "identical in form with the cardinals", so a bare ten reads cardinal
                        kind = Kind.CARDINAL if n >= 20 and n % 10 == 0 else Kind.ORDINAL
                        self.assertEqual([(m.text, m.value, m.kind) for m in mentions], [(s.text, str(n), kind)], (case, gender, n))

    def test_ordinals_above_99_keep_the_group_words_and_end_in_the_ordinal(self):
        # Makkah Academy fatwa 2091: "الصفحة المئة والثالثة والعشرون" (feminine noun), the hundred and the thousand keep the
        # cardinal form with the article; the commentator's alternative "الثالثة والعشرون بعد المئة" is not written
        self.assertEqual(spell("123", "ar", form=SpokenForm.ORDINAL, gender="feminine")[0].text, "المئة والثالثة والعشرون")
        self.assertEqual(self.ordinals("123"), ["المئة والثالث والعشرون", "مئة وثالث وعشرون"])
        self.assertEqual([self.ordinals(n)[0] for n in ("101", "111", "1000", "1001", "2000", "1000000")],
                         ["المئة والأول", "المئة والحادي عشر", "الألف", "الألف والأول", "الألفان", "المليون"])
        # Wright §330: both parts of a defined compound take the article
        self.assertEqual(self.ordinals("1123")[0], "الألف والمئة والثالث والعشرون")
        self.assertEqual([s.text for s in spell("1000000000000000", "ar", form=SpokenForm.ORDINAL)][0], "الكوادرليون")
        self.assertEqual([s.text for s in spell("123", "ar", form=SpokenForm.ORDINAL, case="accusative")][0], "المئة والثالث والعشرين")

    def test_every_ordinal_above_99_that_ends_in_an_ordinal_reads_back_as_one_ordinal_mention(self):
        for gender in ("masculine", "feminine"):
            for case in ("nominative", "genitive"):
                for n in (101, 102, 111, 119, 121, 123, 199, 301, 1001, 1011, 1101, 1123, 5021, 100099, 1000005, 2000000000000023):
                    for s in spell(str(n), "ar", form=SpokenForm.ORDINAL, gender=gender, case=case):
                        mentions = tag_numbers(s.text, "ar")
                        self.assertEqual([(m.text, m.value, m.kind) for m in mentions], [(s.text, str(n), Kind.ORDINAL)], (case, gender, n))

    def test_ordinal_limits(self):
        with self.assertRaises(OutOfRangeError):
            spell("1000000000000000000", "ar", form=SpokenForm.ORDINAL)
        for value in ("0", "-5", "2.5"):
            with self.assertRaises(ValueError, msg=value):
                spell(value, "ar", form=SpokenForm.ORDINAL)


class TestPortugueseScales(unittest.TestCase):
    """pt-BR counts in the short scale (Priberam, "bilião", sense 2: "[Brasil] Mil milhões"), pt-PT in the long."""

    def test_the_short_scale_reads_brazilian_words(self):
        self.assertEqual(spell("1000000000", "pt-BR")[0].text, "um bilhão")
        self.assertEqual(spell("16", "pt-BR")[0].text, "dezesseis")
        self.assertEqual(spell("1000000000", "pt-PT")[0].text, "mil milhões")
        self.assertEqual(spell("1000000000", "pt-PT", scale="short")[0].text, "um bilião")

    def test_a_cardinal_past_the_scale_words_raises_and_reads_the_exponent_on_request(self):
        # the -illions run with no gap to rank 20, "vigintilhão", 10^63 in the short scale
        self.assertEqual(spell("1" + "0" * 68, "pt-BR")[0].text, "cem mil vigintilhões")
        with self.assertRaisesRegex(ValueError, "pt-BR: the lexicon writes no number above"):
            spell("1" + "0" * 100, "pt-BR")
        self.assertEqual(spell("1" + "0" * 100, "pt-BR", scientific=True)[0].text, "um vezes dez elevado a cem")
        self.assertEqual(spell("1" + "0" * 100, "pt-PT")[0].text, "dez mil sedeciliões")

    def test_an_ordinal_past_the_scale_words_raises(self):
        self.assertEqual(spell("1" + "0" * 30, "pt-BR", form="ordinal")[0].text, "nonilionésimo")
        with self.assertRaises(ValueError):
            spell("1" + "0" * 69, "pt-BR", form="ordinal")

    # https://github.com/TigreGotico/numtag/issues/738: the pt minus-word rule that blocks "a menos" drops the sign
    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#738: «chegou a menos dez graus» loses the minus word")
    def test_a_menos_dez_is_minus_ten(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers("chegou a menos dez graus", "pt-BR")],
                         [("menos dez", "-10")])


class TestExtends(unittest.TestCase):
    def test_a_null_writer_drops_the_writer_of_the_base(self):
        variants = Variants(self)
        variants.write("variant", {"format_version": lexicon_module.FORMAT_VERSION, "extends": "id", "writer": None})
        with self.assertRaises(UnsupportedLanguageError):
            spell("2", "variant")

    def test_a_null_writer_with_no_base_is_refused(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"] = None
        variants.write("id", data)
        with self.assertRaisesRegex(ValueError, "null writer"):
            spell("2", "id")

    def test_a_lexicon_with_no_writer_inherits_the_writer_of_its_base(self):
        variants = Variants(self)
        variants.write("variant", {"format_version": lexicon_module.FORMAT_VERSION, "extends": "id"})
        self.assertEqual(spell("21", "variant")[0].text, "dua puluh satu")
        self.assertEqual(writer_module.writer_block("variant"), _file("id")["writer"])

    def test_the_first_spelling_reads_the_file_and_its_base_once(self):
        variants = Variants(self)
        variants.write("variant", {"format_version": lexicon_module.FORMAT_VERSION, "extends": "id"})
        with mock.patch.object(lexicon_module, "_read", wraps=lexicon_module._read) as read:
            spell("21", "variant")
        self.assertEqual([call.args for call in read.call_args_list], [("variant",), ("id",)])

    def test_a_case_that_only_another_lexicon_has_is_an_unsupported_form(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"]["forms"]["cardinal"]["case"] = {"testive": data["writer"]["forms"]["cardinal"]["variants"]}
        variants.write("variant", data)
        self.assertEqual(spell("2", "variant", case="testive")[0].text, "dua")
        with self.assertRaises(writer_module.UnsupportedFormError):
            spell("2", "en", case="testive")

    def test_a_writer_of_the_file_replaces_the_writer_of_its_base(self):
        variants = Variants(self)
        variants.write("variant", {"format_version": lexicon_module.FORMAT_VERSION, "extends": "id", "writer": _file("ms")["writer"]})
        self.assertEqual(spell("0", "variant")[0].text, "sifar")


def _writer_only(**changes) -> dict:
    """A writer-only lexicon with the writer block and the scale and digit marks of id."""
    data = {"format_version": lexicon_module.FORMAT_VERSION,
            "settings": {key: _file("id")["settings"][key] for key in ("scale", "decimal_mark", "group_mark")},
            "writer": _file("id")["writer"]}
    return {**data, **changes}


class TestWriterOnly(unittest.TestCase):
    """A lexicon with no words list writes numbers and reads none."""

    def test_a_writer_only_lexicon_spells_as_its_writer_block_says(self):
        Variants(self).write("variant", _writer_only())
        self.assertEqual(spell("21", "variant")[0].text, "dua puluh satu")
        self.assertEqual(spell("-3", "variant")[0].text, "minus tiga")

    def test_it_reads_nothing_and_says_so(self):
        Variants(self).write("variant", _writer_only())
        for call in (lambda: tag_numbers("dua puluh satu", "variant"), lambda: numtag.numbers_to_digits("dua", "variant"),
                     lambda: numtag.tag_vague_quantities("dua", "variant"), lambda: load("variant")):
            with self.assertRaisesRegex(UnsupportedLanguageError, "no reader for language 'variant'"):
                call()

    def test_its_capabilities_say_that_it_writes_and_does_not_read(self):
        Variants(self).write("variant", _writer_only())
        table = capabilities("variant")
        self.assertEqual((table["reader"], table["writer"]), (False, True))
        self.assertEqual((capabilities("id")["reader"], capabilities("id")["writer"]), (True, True))
        self.assertEqual(table["forms"], capabilities("id")["forms"])

    def test_another_key_or_setting_is_refused_by_name(self):
        space = _file("id")["settings"]["space_groups"]
        for data, message in (
                (_writer_only(entries=[]), r"variant: unknown key 'entries' in a writer-only lexicon"),
                (_writer_only(inflection={}), r"variant: unknown key 'inflection' in a writer-only lexicon"),
                (_writer_only(settings={**_writer_only()["settings"], "space_groups": space}),
                 r"variant: unknown key 'space_groups' in the settings of a writer-only lexicon"),
                (_writer_only(settings={"scale": _file("id")["settings"]["scale"]}),
                 r"variant: a writer-only lexicon needs the settings 'decimal_mark', 'group_mark'"),
                ({key: value for key, value in _writer_only().items() if key != "writer"},
                 r"variant: a lexicon with no 'words' is a writer-only lexicon and needs a writer block"),
                (_writer_only(writer=None), r"variant: a lexicon with no 'words' is a writer-only lexicon and needs a writer block")):
            variants = Variants(self)
            variants.write("variant", data)
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                spell("2", "variant")

    def test_a_lexicon_does_not_extend_a_writer_only_lexicon(self):
        variants = Variants(self)
        variants.write("base", _writer_only())
        variants.write("variant", {"format_version": lexicon_module.FORMAT_VERSION, "extends": "base"})
        with self.assertRaisesRegex(ValueError, "variant: the base 'base' is a writer-only lexicon"):
            spell("2", "variant")


class TestLoader(unittest.TestCase):
    def refused(self, data: dict, message: str) -> None:
        variants = Variants(self)
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, message):
            writer_module._writer("variant")

    def test_an_unknown_decimal_read_is_refused_at_load(self):
        data = _file("ru")
        data["writer"]["decimal"]["variant_read"] = ["words"]
        self.refused(data, "variant: the decimal read 'words' is not 'digits', 'number' or 'fraction'")

    def test_a_fraction_decimal_needs_a_lexicon_that_has_it(self):
        with self.assertRaisesRegex(writer_module.UnsupportedFormError, "en: no fraction reading of decimals"):
            spell("1.5", "en", decimals="fraction")

    def test_a_fraction_decimal_with_no_cases_is_refused_by_name(self):
        data = _file("ru")
        del data["writer"]["decimal"]["by_case"]
        self.refused(data, "variant: the decimal read 'fraction' needs 'by_case'")

    def test_an_unknown_key_of_the_block_is_refused_by_name(self):
        data = _tiny([{"value": "0", "text": "nol;"}])
        data["writer"]["bogus"] = 1
        self.refused(data, "variant: unknown key 'bogus' in the writer block")
        data = _tiny([{"value": "0", "text": "nol;", "bogus": 1}])
        self.refused(data, "variant: unknown key 'bogus' in a rule of 'cardinal'")

    def test_a_form_that_names_an_unknown_rule_set_is_refused(self):
        data = _tiny([{"value": "0", "text": "nol;"}])
        data["writer"]["forms"]["cardinal"]["variants"][0]["ruleset"] = "none"
        self.refused(data, "form 'cardinal' names the unknown rule set 'none'")

    def test_a_rule_value_that_is_no_whole_number_is_refused_at_once(self):
        for value in ("x.x", "Inf", "NaN", "010", "1,5", "", "-1", "x"):
            with self.subTest(value=value):
                self.refused(_tiny([{"value": "0", "text": "nol;"}, {"value": value, "text": "x;"}]),
                             "is not '-x' or a whole number with no leading zero")

    def test_a_rule_text_that_the_interpreter_does_not_read_is_refused(self):
        for text in ("$(ordinal,one{a}other{b})$;", "$(cardinal,one{a})$;", "=#,##0=;", "<<a;", "←x←;"):
            with self.subTest(text=text):
                self.refused(_tiny([{"value": "0", "text": text}]), "unsupported rule text")

    def test_a_rule_that_calls_an_unknown_rule_set_is_refused(self):
        self.refused(_tiny([{"value": "0", "text": "=%none=;"}]), "calls the unknown rule set 'none'")


class TestInterpreter(unittest.TestCase):
    def read(self, rules: list[dict], number: str, **forms) -> str:
        variants = Variants(self)
        variants.write("variant", _tiny(rules, **forms))
        return writer_module._writer("variant").render("cardinal", number)

    RULES = [{"value": "0", "text": "zero;"}, {"value": "1", "text": "one;"}, {"value": "2", "text": "two;"},
             {"value": "10", "text": "ten[ →→];"}, {"value": "20", "text": "←← tens[ →→];"},
             {"value": "100", "text": "←← hundred[ →→];", "radix": 10}]

    def test_the_largest_base_below_the_number_gives_the_rule(self):
        self.assertEqual([self.read(self.RULES, n) for n in ("0", "2", "10", "11", "20", "21", "100", "221")],
                         ["zero", "two", "ten", "ten one", "two tens", "two tens one", "one hundred",
                          "two hundred two tens one"])

    def test_an_optional_part_stays_out_when_the_remainder_is_zero(self):
        self.assertEqual(self.read(self.RULES, "30"), "two tens")

    def test_a_choice_reads_its_first_part_with_a_remainder_and_its_second_without(self):
        rules = self.RULES + [{"value": "1000", "text": "[←← thousand →→|←← thousandth];"}]
        self.assertEqual([self.read(rules, n) for n in ("2000", "2001")], ["two thousandth", "two thousand one"])

    def test_a_denominator_stays_singular_after_a_count_in_the_category_one(self):
        """With a ``plural`` list, 21 is in "one", so 21/3 keeps "third"; 2/3 takes "thirds"."""
        rules = [{"value": "1", "text": "one;"}, {"value": "2", "text": "two;"}, {"value": "3", "text": "three;"},
                 {"value": "20", "text": "twenty[-→→];"}]
        data = _tiny(rules)
        data["writer"]["rulesets"]["ord"] = {"source": "test", "rules": [{"value": "3", "text": "third;"}]}
        data["writer"]["plural"] = [{"category": "one", "mod10": [1], "not_mod100": [11]}]
        data["writer"]["fraction"] = {"mixed": False, "limit": 10, "single": "one {denominator}", "plural": "s",
                                      "named": {}, "denominator": "{cardinal}", "ruleset": "ord",
                                      "numerator": "cardinal", "source": "test"}
        variants = Variants(self)
        variants.write("variant", data)
        writer = writer_module._writer("variant")
        self.assertEqual([writer_module._fraction(writer, "cardinal", f, None) for f in ("21/3", "2/3", "1/3")],
                         ["twenty-one third", "two thirds", "one third"])

    def test_a_plural_word_agrees_with_the_quotient(self):
        """CLDR ru: one ends in 1 but not 11, few ends in 2 to 4 but not 12 to 14."""
        rules = [{"value": "0", "text": "n;"}, {"value": "1000",
                  "text": "←← $(cardinal,one{тысяча}few{тысячи}other{тысяч})$;"}]
        plural = [{"category": "one", "mod10": [1], "not_mod100": [11]},
                  {"category": "few", "mod10": [2, 3, 4], "not_mod100": [12, 13, 14]}]
        variants = Variants(self)
        data = _tiny(rules)
        data["writer"]["plural"] = plural
        variants.write("variant", data)
        writer = writer_module._writer("variant")
        self.assertEqual([writer.render("cardinal", n).split()[-1] for n in ("1000", "2000", "5000", "11000", "21000", "12000", "22000")],
                         ["тысяча", "тысячи", "тысяч", "тысяч", "тысяча", "тысяч", "тысячи"])

    def test_a_plural_entry_with_equals_holds_one_number(self):
        """``equals`` is the exact number: 1 is "one", and 21, 101 and 11 are "other"."""
        rules = [{"value": "0", "text": "n;"}, {"value": "1000",
                  "text": "←← $(cardinal,one{a}other{b})$;"}]
        variants = Variants(self)
        data = _tiny(rules)
        data["writer"]["plural"] = [{"category": "one", "equals": [1]}]
        variants.write("variant", data)
        writer = writer_module._writer("variant")
        self.assertEqual([writer.render("cardinal", n).split()[-1] for n in ("1000", "2000", "11000", "21000", "101000")],
                         ["a", "b", "b", "b", "b"])

    def test_a_radix_that_is_no_power_of_ten_sets_the_divisor(self):
        rules = [{"value": "0", "text": "zero;"}, {"value": "3", "text": "three;"}, {"value": "4", "text": "four;"},
                 {"value": "8", "text": "eight;"}, {"value": "80", "text": "←← score[ →→];", "radix": 20}]
        self.assertEqual(self.read(rules, "83"), "four score three")

    def test_a_soft_hyphen_goes_and_spaces_collapse(self):
        rules = [{"value": "0", "text": "a­b  c;"}]
        self.assertEqual(self.read(rules, "0"), "ab c")

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="the apostrophe that opens a rule text stays in the words "
                       "https://github.com/TigreGotico/numtag/issues/293")
    def test_an_apostrophe_that_opens_a_rule_text_is_no_part_of_the_words(self):
        # ICU rule text format: a leading apostrophe keeps the space after it and is not output.
        self.assertEqual(self.read([{"value": "0", "text": "' nol;"}], "0").split(), ["nol"])

    def test_a_rule_set_with_no_rule_for_a_number_raises(self):
        rules = [{"value": "5", "text": "five;"}]
        with self.assertRaisesRegex(ValueError, "no rule for 3"):
            self.read(rules, "3")


class TestSpell(unittest.TestCase):
    def test_a_spelling_has_text_reason_and_rank(self):
        (spelling,) = spell("21", "id")
        self.assertEqual((spelling.text, spelling.reason, spelling.rank),
                         ("dua puluh satu", SpellingReason.STANDARD, 0))

    def test_a_language_with_no_writer_raises_unsupported_language(self):
        data = _file("mt")
        del data["writer"]
        Variants(self).write("mt", data)
        with self.assertRaises(UnsupportedLanguageError):
            spell("1", "mt")
        with self.assertRaises(UnsupportedLanguageError):
            spell("1", "xx")

    def test_a_tag_reads_the_writer_of_its_lexicon(self):
        self.assertEqual(spell("8", "ms")[0].text, "lapan")
        self.assertEqual(spell("8", "ms-MY")[0].text, "lapan")
        self.assertEqual(spell("8", "id_ID")[0].text, "delapan")

    def test_two_variants_with_the_same_words_give_one_spelling(self):
        variants = Variants(self)
        data = _tiny([{"value": "0", "text": "nol;"}])
        data["writer"]["forms"]["cardinal"]["variants"] = [{"ruleset": "cardinal", "reason": "standard"},
                                                           {"ruleset": "cardinal", "reason": "variant_spelling"}]
        variants.write("variant", data)
        self.assertEqual([(s.text, s.reason, s.rank) for s in spell("0", "variant")],
                         [("nol", SpellingReason.STANDARD, 0)])

    def test_issue_652_malay_offers_the_cldr_zero_and_minus(self):
        # CLDR RBNF ms, %spellout-cardinal: "-x: negatif →→;", "0: kosong;"
        self.assertEqual([s.text for s in spell("0", "ms")], ["sifar", "kosong"])
        self.assertEqual([s.text for s in spell("-5", "ms")], ["minus lima", "negatif lima"])
        self.assertEqual([s.text for s in spell("5", "ms")], ["lima"])
        self.assertEqual([m.value for m in tag_numbers("negatif lima", "ms")], ["-5"])

    def test_the_sign_of_zero_is_no_minus_word(self):
        self.assertEqual(spell("-0", "id")[0].text, "nol")
        self.assertEqual(spell("-0", "ms")[0].text, "sifar")
        self.assertEqual(spell("-0.0", "id")[0].text, "nol")

    def test_dir_lists_every_public_name(self):
        self.assertLessEqual(set(numtag.__all__), set(dir(numtag)))

    def test_a_value_that_is_no_digit_string_raises(self):
        for value in ("", "x", "1e3", "١٢", "--5", "5.", ".5", "-", "1 2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                spell(value, "id")

    def test_a_fraction_with_a_term_that_is_no_whole_number_raises_value_error(self):
        for value in ("٣/٤", "1/ 2", "1.5/2", "1/2.5", "1/2/3", "a/b", "/2", "--1/2", "1/", "/", "1/-"):
            with self.subTest(value=value), self.assertRaises(ValueError) as caught:
                spell(value, "id")
            self.assertNotIn("denominator is zero", str(caught.exception))
        self.assertEqual(spell("-1/2", "id")[0].text, spell("1/-2", "id")[0].text)

    def test_the_forms(self):
        self.assertEqual(spell("1999", "id", form=SpokenForm.YEAR)[0].text, spell("1999", "id")[0].text)
        self.assertEqual(spell("-3", "id", form=SpokenForm.DIGITS)[0].text, "minus tiga")
        self.assertEqual(spell("30.5", "id", form=SpokenForm.DIGITS)[0].text, "tiga nol koma lima")

    def test_the_digit_form_reads_every_written_zero(self):
        for lang, value, text in (
                ("en", "031", "zero three one"), ("en", "007", "zero zero seven"), ("en", "0", "zero"),
                ("en", "00", "zero zero"), ("en", "000123", "zero zero zero one two three"),
                ("en", "301", "three zero one"), ("en", "-07", "minus zero seven"),
                ("en", "0.50", "zero point five zero"), ("en", "1.50", "one point five zero"),
                ("en", "1.00", "one point zero zero"), ("en", "00.5", "zero zero point five"),
                ("en", 7, "seven"), ("en", 1.0, "one"), ("en", Decimal("1.50"), "one point five"),
                ("sl", "031", "nič tri ena"), ("pt-PT", "031", "zero três um"), ("de", "031", "null drei eins"),
                ("fr", "075", "zéro sept cinq")):
            with self.subTest(lang=lang, value=value):
                self.assertEqual(spell(value, lang, form=SpokenForm.DIGITS)[0].text, text)

    def test_the_digit_form_refuses_what_it_cannot_read(self):
        for value in ("+351912", "٠٣١", "०३१", "", "5.", ".5"):
            with self.subTest(value=value), self.assertRaises(numtag.InvalidNumberError):
                spell(value, "en", form=SpokenForm.DIGITS)

    def test_the_other_forms_read_the_number_and_not_its_zeros(self):
        self.assertEqual(spell("031", "en")[0].text, "thirty-one")
        self.assertEqual(spell("031", "en", form=SpokenForm.ORDINAL)[0].text, "thirty-first")
        self.assertEqual(spell("3.00", "en")[0].text, "three")

    def test_a_number_past_the_scale_words_raises_and_reads_the_exponent_on_request(self):
        self.assertEqual(spell("1000000000000000", "id")[0].text, "seribu triliun")
        with self.assertRaisesRegex(ValueError, "id: the lexicon writes no number above 999999999999999999"):
            spell("1" + "0" * 30, "id")
        self.assertEqual(spell("1" + "0" * 30, "id", scientific=True)[0].text, "satu kali sepuluh pangkat tiga puluh")

    def test_decimals_round_half_away_from_zero_at_places(self):
        self.assertEqual([spell("2.675", "id", places=p)[0].text for p in (0, 1, 2, 3)],
                         ["tiga", "dua koma tujuh", "dua koma enam delapan", "dua koma enam tujuh lima"])
        self.assertEqual(spell("0.4", "id", places=0)[0].text, "nol")
        self.assertEqual(spell("-0.4", "id", places=0)[0].text, "nol")
        self.assertEqual(spell("0.0004", "id", places=2)[0].text, "nol koma nol nol nol empat")

    def test_gender_and_scale_change_nothing_where_a_lexicon_lists_no_reading(self):
        self.assertEqual(spell("2", "id", gender="feminine", scale="long"), spell("2", "id"))

    def test_scale_selects_the_form_of_that_scale_and_the_setting_is_the_default(self):
        variants = Variants(self)
        data = _tiny([{"value": "0", "text": "short;"}])
        data["writer"]["rulesets"]["long"] = {"source": "test", "rules": [{"value": "0", "text": "long;"}]}
        data["writer"]["forms"]["cardinal"]["scale"] = {
            "long": {"variants": [{"ruleset": "long", "reason": "standard"}]}}
        data["settings"]["scale"] = {"value": "long", "source": "test"}
        variants.write("id", data)
        self.assertEqual([spell("2", "id", scale=s)[0].text for s in (None, "long", "short")],
                         ["long", "long", "short"])

    def test_a_scale_form_that_names_another_scale_is_refused(self):
        variants = Variants(self)
        data = _tiny([{"value": "0", "text": "nol;"}])
        data["writer"]["forms"]["cardinal"]["scale"] = {"metric": {"variants": []}}
        variants.write("id", data)
        with self.assertRaisesRegex(ValueError, "scale 'metric'"):
            spell("2", "id")

    def test_decimals_read_as_one_number_where_the_lexicon_or_the_call_says_so(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"]["decimal"]["read"] = "number"
        variants.write("id", data)
        self.assertEqual(spell("2.25", "id")[0].text, "dua koma dua puluh lima")
        self.assertEqual(spell("0.05", "id")[0].text, "nol koma nol lima")
        self.assertEqual(spell("2.25", "id", decimals="digits")[0].text, "dua koma dua lima")

    def test_an_ordinal_above_the_maximum_of_the_form_raises(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"]["forms"]["ordinal"]["maximum"] = "999"
        variants.write("id", data)
        self.assertEqual(spell("999", "id", form=SpokenForm.ORDINAL)[0].text, "kesembilan ratus sembilan puluh sembilan")
        with self.assertRaisesRegex(ValueError, "above 999"):
            spell("1000", "id", form=SpokenForm.ORDINAL)

    def test_decimals_as_one_number_keep_the_written_trailing_zeros(self):
        self.assertEqual([spell(v, "pt-PT", decimals="number", places=2)[0].text for v in ("1.80", "12.50", "100.10")],
                         ["um vírgula oitenta", "doze vírgula cinquenta", "cem vírgula dez"])
        self.assertEqual(spell("1.80", "pt-PT", decimals="digits")[0].text, "um vírgula oito zero")
        self.assertEqual([spell(v, "pt-PT", decimals="number", places=2)[0].text for v in ("5.0", "1.00", "0.00")],
                         ["cinco", "um", "zero"])

    def test_a_decimals_value_other_than_digits_or_number_raises(self):
        with self.assertRaisesRegex(ValueError, "'bogus'"):
            spell("2.5", "pt-PT", decimals="bogus")

    def test_a_counted_fraction_over_one_raises(self):
        for value in ("3/1", "1/1", "-2/1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                spell(value, "pt-PT")

    def test_a_negative_ordinal_reads_with_the_minus_rule_of_its_rule_set(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"]["rulesets"]["spellout-ordinal"]["rules"].append({"value": "-x", "text": "minus →→;"})
        variants.write("id", data)
        self.assertEqual(spell("-2", "id", form=SpokenForm.ORDINAL)[0].text, "minus kedua")
        with self.assertRaises(ValueError):
            spell("-2.5", "id", form=SpokenForm.ORDINAL)

    def test_a_fraction_with_no_mixed_number_counts_its_denominator(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"]["fraction"] = {"mixed": False, "limit": 10, "named": {"2": "half"}, "plural": "s",
                                      "denominator": "{cardinal} parts", "single": "{denominator}", "source": "test"}
        variants.write("id", data)
        self.assertEqual([spell(v, "id")[0].text for v in ("1/2", "3/2", "3/20", "3/21", "1/1000")],
                         ["satu half", "tiga halfs", "tiga dua puluh parts", "tiga dua puluh satu parts", "satu keseribu"])

    def test_the_fraction_of_a_zero_denominator_raises(self):
        with self.assertRaisesRegex(ValueError, "^denominator is zero: 1/0$"):
            spell("1/0", "id")


class TestFraction(unittest.TestCase):
    def test_a_decimal_is_a_fraction_in_lowest_terms(self):
        self.assertEqual([writer_module.as_fraction(v) for v in ("0.75", "-0.5", "5.5", "0.125", "7", "-3")],
                         ["3/4", "-1/2", "11/2", "1/8", "7", "-3"])


class TestNamedDenominator(unittest.TestCase):
    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="a named denominator drops the numerator also where it is more than 1 "
                       "https://github.com/TigreGotico/numtag/issues/294")
    def test_a_named_denominator_keeps_a_numerator_other_than_one(self):
        variants = Variants(self)
        data = _file("id")
        data["writer"]["fraction"]["named"]["4"] = "seperempat"
        variants.write("variant", data)
        # 3/4 is three of the four parts and 7/4 is 1 + 3/4, the way id.wikipedia "Pecahan" writes 3 3/4.
        self.assertEqual([spell(value, "variant")[0].text for value in ("1/4", "3/4", "7/4")],
                         ["seperempat", "tiga perempat", "satu tiga perempat"])


class TestZeroFraction(unittest.TestCase):
    def test_a_fraction_of_a_zero_numerator_has_no_minus_word(self):
        def written(value, lang):
            try:
                return spell(value, lang)[0].text
            except writer_module.UnsupportedFormError:
                if lang not in ("he", "fy") or value not in ("0/3", "-0/3"):
                    raise
                return None  # he writes no fraction with the count 0 (#787); fy writes none either

        self.assertEqual([written("-0/3", lang) for lang in FRACTION_WRITERS], [written("0/3", lang) for lang in FRACTION_WRITERS])


class TestMention(unittest.TestCase):
    def test_a_fraction_mention_speaks_as_a_fraction_also_when_its_value_is_a_decimal(self):
        for text, spoken in (("setengah", "setengah"), ("tiga perempat", "tiga perempat"), ("sepertiga", "sepertiga")):
            mention = tag_numbers(text, "id")[0]
            with self.subTest(text=text):
                self.assertEqual(mention.kind, Kind.FRACTION)
                self.assertEqual(mention.spoken()[0].text, spoken)

    def test_a_mention_names_the_lexicon_that_read_it(self):
        self.assertEqual(tag_numbers("dua", "id-ID")[0].lang, "id")
        self.assertEqual(tag_numbers("duas", "pt")[0].lang, "pt-PT")

    def test_a_roman_numeral_names_its_lexicon_and_speaks(self):
        for text, tag, lexicon, spoken in (("Louis XIV", "en-GB", "en", "fourteenth"),
                                           ("capítulo XIV", "pt", "pt-PT", "décimo quarto")):
            mention, = tag_numbers(text, tag)
            with self.subTest(text=text):
                self.assertEqual((mention.text, mention.value, mention.lang), ("XIV", "14", lexicon))
                self.assertEqual(mention.spoken()[0].text, spoken)

    def test_the_language_is_out_of_equality_and_repr(self):
        mention = tag_numbers("dua", "id")[0]
        self.assertEqual(mention, numtag.NumberMention(mention.char_span, "dua", "2", Kind.CARDINAL, mention.form))
        self.assertNotIn("lang", repr(mention))

    def test_a_mention_speaks_its_value(self):
        self.assertEqual(tag_numbers("21 orang", "id")[0].spoken()[0].text, "dua puluh satu")
        self.assertEqual(tag_numbers("ke-3", "id")[0].spoken()[0].text, "ketiga")
        self.assertEqual(tag_numbers("1/3", "id")[0].spoken()[0].text, "sepertiga")

    def test_a_mention_with_no_language_needs_one(self):
        mention = numtag.NumberMention((0, 1), "2", "2", Kind.CARDINAL, numtag.Form.DIGITS)
        with self.assertRaisesRegex(ValueError, "pass lang"):
            mention.spoken()
        self.assertEqual(mention.spoken("ms")[0].text, "dua")


class TestRussian(unittest.TestCase):
    """CLDR RBNF ru for cardinals; Rosental (1985), § 45 for ordinals and fractions."""

    def say(self, value: str, **kw) -> str:
        return spell(value, "ru", **kw)[0].text

    def test_a_fraction_of_decimals_keeps_the_zeros_as_written_and_places_adds_none(self):
        fraction = {"decimals": "fraction"}
        for value, places, words in (
                ("2.50", 2, "две целых пятьдесят сотых"), ("3.10", 2, "три целых десять сотых"),
                ("1.500", 3, "одна целая пятьсот тысячных"), ("2.5", 2, "две целых пять десятых"),
                ("2.50", None, "две целых пятьдесят сотых"), ("2.5", None, "две целых пять десятых"),
                ("1.500", None, "одна целая пятьсот тысячных"), ("2.504", 2, "две целых пятьдесят сотых"),
                ("2.5", 3, "две целых пять десятых"), ("0.5", 3, "ноль целых пять десятых"),
                ("1.5", 5, "одна целая пять десятых")):
            self.assertEqual(self.say(value, places=places, **fraction), words, (value, places))

    def test_a_fraction_of_decimals_with_trailing_zeros_in_every_case(self):
        cases = {"nominative": "две целых пятьдесят сотых", "genitive": "двух целых пятидесяти сотых",
                 "dative": "двум целым пятидесяти сотым", "accusative": "две целых пятьдесят сотых",
                 "instrumental": "двумя целыми пятьюдесятью сотыми", "prepositional": "двух целых пятидесяти сотых"}
        for case, words in cases.items():
            self.assertEqual(self.say("2.50", decimals="fraction", places=2, case=case, gender="masculine"), words, case)
        self.assertEqual(self.say("1.500", decimals="fraction", places=3, case="instrumental", gender="masculine"),
                         "одной целой пятьюстами тысячными")

    def test_idiomatic_fractions_follow_the_printed_forms(self):
        """Gramota.ru, questions 237066 and 229776: «две трети», «две третьих»; Русская грамматика (1980), § 1377:
        «полтора (один с половиной)»."""
        def all_of(value):
            return [s.text for s in spell(value, "ru")]
        self.assertEqual(all_of("2/3"), ["две трети", "две третьих"])
        self.assertEqual(all_of("3/4"), ["три четвёртых"])
        self.assertEqual(all_of("1/2"), ["одна вторая", "половина"])
        self.assertEqual(all_of("1/3"), ["одна третья", "треть"])
        self.assertEqual(all_of("1/4"), ["одна четвёртая", "четверть"])
        self.assertEqual(all_of("3/2"), ["полтора", "один с половиной", "полторы", "три вторых"])
        self.assertEqual(all_of("5/2"), ["пять вторых", "два с половиной"])
        self.assertEqual(all_of("41/2"), ["сорок одна вторая", "двадцать с половиной"])

    def test_a_fraction_with_a_compound_denominator_or_a_tens_numerator_reads_back(self):
        """CLDR RBNF ru, %%fractions-feminine: \"$(cardinal,one{десятая}other{десятых})$\"; the part word agrees with
        the last word of the count. The ordinal 13 is «тринадцатый», so «десять третьих» and «сто десять вторых»
        are no ordinals."""
        for text, value in (("двадцать одна вторая", "21/2"), ("сто двадцать одна вторая", "121/2"),
                            ("десять третьих", "10/3"), ("десять вторых", "10/2"),
                            ("сто десять вторых", "110/2"), ("три двадцать первых", "3/21"),
                            ("одна двадцать первая", "1/21"), ("четыреста пятьдесят одна двадцать первая", "451/21"),
                            ("три двадцать вторых", "3/22"), ("пять десятых", "5/10"), ("три тысячных", "3/1000"),
                            ("две тысячных", "2/1000")):
            mention, = tag_numbers(text, "ru")
            self.assertEqual((Fraction(mention.value), mention.char_span), (Fraction(value), (0, len(text))), text)
        for value in ("3/21", "10/2", "21/2", "451/21", "110/2"):
            for spelling in spell(value, "ru"):
                mention, = tag_numbers(spelling.text, "ru")
                self.assertEqual(Fraction(mention.value), Fraction(value), spelling.text)

    def test_an_improper_fraction_that_reads_as_an_ordinal_is_written_as_a_mixed_number(self):
        """Д. Э. Розенталь (1985), § 45, п. 3: \"три целых и шесть седьмых\"; Гр-80 § 1383: \"по три (и по три) с половиной\".
        \"двадцать третьих\" is the 23rd, so 20/3 is six and two thirds."""
        for value, text in (("20/3", "шесть целых и две трети"), ("250/3", "восемьдесят три целых и одна третья"),
                            ("100/22", "четыре целых и двенадцать двадцать вторых"),
                            ("130/6", "двадцать одна целая и четыре шестых"), ("30/4", "семь с половиной"),
                            ("20/2", "десять"), ("120/2", "шестьдесят")):
            self.assertEqual([s.text for s in spell(value, "ru")], [text], value)
        self.assertEqual(self.say("7/3"), "семь третьих")
        self.assertEqual(self.say("10/2"), "десять вторых")
        self.assertEqual(self.say("5/10"), "пять десятых")
        for value in ("20/3", "100/22", "20/2", "250/3", "120/2", "30/4"):
            mention, = tag_numbers(self.say(value), "ru")
            self.assertEqual(Fraction(mention.value), Fraction(value), value)

    def test_plural_ordinals_that_the_count_composes_stay_ordinals(self):
        for text, value in (("в тысяча девятьсот девяностых", "1990"), ("в девяностых годах", "90"),
                            ("в девяностых.", "90"), ("девяностых", "90"), ("в двухтысячных", "2000"),
                            ("в конце тысяча восьмисотых", "1800"), ("о двадцать пятых", "25"),
                            ("двадцать вторых.", "22"), ("двадцать вторых", "22"), ("двадцать третьих выборов", "23"),
                            ("сто двадцать вторых", "122"), ("сто третьих", "103"), ("двадцать третьего мая", "23")):
            mention, = tag_numbers(text, "ru")
            self.assertEqual((mention.kind, mention.value), (Kind.ORDINAL, value), text)
        for text, values in (("с девяностых по двухтысячные", ["90", "2000"]),
                             ("среди первых двадцати пятых", ["1", "25"])):
            self.assertEqual([(m.kind, m.value) for m in tag_numbers(text, "ru")], [(Kind.ORDINAL, v) for v in values])

    def test_elliptic_plural_ordinals_read_back(self):
        for number in range(1, 2101):
            for case in ("genitive", "prepositional"):
                for spelling in spell(str(number), "ru", form=SpokenForm.ORDINAL, gender="plural", case=case):
                    for text in (spelling.text, f"{spelling.text} годах"):
                        mention, = tag_numbers(text, "ru")
                        self.assertEqual((mention.kind, mention.value), (Kind.ORDINAL, str(number)), text)

    def test_every_idiomatic_fraction_reads_back(self):
        for value in ("1/2", "1/3", "1/4", "2/3", "3/2", "5/2", "9/2"):
            for spelling in spell(value, "ru"):
                mention, = tag_numbers(spelling.text, "ru")
                self.assertEqual((Fraction(mention.value), mention.char_span), (Fraction(value), (0, len(spelling.text))),
                                 spelling.text)

    def test_ordinals_reach_ten_to_the_eighteen_minus_one(self):
        """Д. Э. Розенталь (1985), § 45, п. 4: an ordinal is written like the compound cardinal."""
        ordinal = SpokenForm.ORDINAL
        self.assertEqual([self.say("1000000000000000", form=ordinal, gender=g) for g in ("masculine", "feminine", "neuter")],
                         ["квадриллионный", "квадриллионная", "квадриллионное"])
        self.assertEqual(self.say("1000000000000000", form=ordinal, case="genitive", gender="masculine"),
                         "квадриллионного")
        self.assertEqual(self.say("2000000000000000", form=ordinal), "двухквадриллионный")
        self.assertEqual(self.say("1000000000000001", form=ordinal), "квадриллион первый")
        nines = self.say("999999999999999999", form=ordinal)
        self.assertTrue(nines.startswith("девятьсот девяносто девять квадриллионов девятьсот девяносто девять "
                                         "триллионов"), nines)
        self.assertTrue(nines.endswith("девятьсот девяносто девятый"), nines)
        with self.assertRaises(OutOfRangeError):
            self.say("1000000000000000000", form=ordinal)

    def test_a_decimal_fraction_with_a_compound_denominator_reads_back(self):
        """Википедия, «Десятичная дробь»: the denominator is an ordinal, "десятая, сотая, тысячная, десятитысячная"."""
        for value, words in (("0.0001", "ноль целых одна десятитысячная"),
                             ("0.00015", "ноль целых пятнадцать стотысячных"),
                             ("0.0000001", "ноль целых одна десятимиллионная"),
                             ("0.00000001", "ноль целых одна стомиллионная"),
                             ("0.000000000001", "ноль целых одна триллионная"),
                             ("0.000000000000001", "ноль целых одна квадриллионная"),
                             ("0.00000000000000001", "ноль целых одна стоквадриллионная")):
            self.assertEqual(self.say(value, places=len(value) - 2), words, value)
            mention, = tag_numbers(words, "ru")
            self.assertEqual(mention.char_span, (0, len(words)), value)
            self.assertEqual(Fraction(mention.value), Fraction(value), value)

    @pytest.mark.xfail(strict=True, raises=AssertionError,
                       reason="#848: a thousands word in the numerator of a decimal fraction reads as a second number")
    def test_a_decimal_with_a_thousands_word_in_the_numerator_reads_back(self):
        for value, places in (("3.8685", 4), ("3.03802", 5), ("3.881169", 6), ("0.99999", 5)):
            words = self.say(value, places=places)
            self.assertEqual([Fraction(m.value) for m in tag_numbers(words, "ru")], [Fraction(value)], words)

    @pytest.mark.xfail(strict=True, raises=AssertionError,
                       reason="#849: a decimal in the dative or the instrumental reads back as a cardinal and a fraction")
    def test_a_decimal_in_the_dative_and_the_instrumental_reads_back(self):
        for value in ("0.1", "2.5"):
            for case in ("dative", "instrumental"):
                words = self.say(value, case=case, gender="masculine")
                self.assertEqual([Fraction(m.value) for m in tag_numbers(words, "ru")], [Fraction(value)], words)

    def test_a_decimal_past_seventeen_places_reads_digit_by_digit(self):
        words = self.say("0.000000000000000000000007")
        self.assertEqual(words, "ноль запятая " + "ноль " * 23 + "семь")
        self.assertEqual(Fraction(tag_numbers(words, "ru")[0].value), Fraction("0.000000000000000000000007"))

    def test_cardinals_agree_with_the_scale_noun(self):
        self.assertEqual([self.say(n) for n in ("21", "2000", "5000", "21000", "2000000", "5000000")],
                         ["двадцать один", "две тысячи", "пять тысяч", "двадцать одна тысяча", "два миллиона",
                          "пять миллионов"])
        self.assertEqual([self.say("1", gender=g) for g in ("masculine", "feminine", "neuter")], ["один", "одна", "одно"])
        self.assertEqual(self.say("21000", case="genitive", gender="masculine"), "двадцати одной тысячи")

    def test_the_yo_spelling_comes_first_and_the_e_spelling_second(self):
        """Русская грамматика (1980), § 1374: "тр - ёх четыр - ёх", "тр - ём четыр - ём"."""
        def both(value, **kw):
            return [(s.text, s.reason.value) for s in spell(value, "ru", **kw)]
        self.assertEqual(both("3", case="genitive", gender="masculine"),
                         [("трёх", "standard"), ("трех", "variant_spelling")])
        self.assertEqual(both("400", case="dative", gender="masculine"),
                         [("четырёмстам", "standard"), ("четыремстам", "variant_spelling")])
        self.assertEqual(both("4", form=SpokenForm.ORDINAL),
                         [("четвёртый", "standard"), ("четвертый", "variant_spelling")])
        self.assertEqual(both("300", form=SpokenForm.ORDINAL),
                         [("трёхсотый", "standard"), ("трехсотый", "variant_spelling")])
        self.assertEqual([m.value for m in tag_numbers("трёмстам четырёмстам", "ru")], ["300", "400"])

    def test_ordinals_from_rosental(self):
        """§ 45, п. 4 and 5: "три тысячи пятнадцатый", "двадцатипятитысячный", "стосорокашестимиллионный"."""
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL) for n in
                          ("3015", "25000", "146000000", "31000000000", "200", "201", "1000", "2000")],
                         ["три тысячи пятнадцатый", "двадцатипятитысячный", "стосорокашестимиллионный",
                          "тридцатиодномиллиардный", "двухсотый", "двести первый", "тысячный", "двухтысячный"])
        self.assertEqual(self.say("3", form=SpokenForm.ORDINAL, case="genitive", gender="feminine"), "третьей")
        self.assertEqual(self.say("2000", form=SpokenForm.ORDINAL, case="prepositional", gender="neuter"),
                         "двухтысячном")

    def test_fractions(self):
        """§ 45, п. 3: "две пятых"; -ая after a count in one ("двадцать одна сотая")."""
        self.assertEqual([self.say(f) for f in ("2/5", "1/2", "5/8", "21/100", "3/1000")],
                         ["две пятых", "одна вторая", "пять восьмых", "двадцать одна сотая", "три тысячных"])

    def test_a_scale_word_with_the_count_one_is_bare(self):
        """Русская грамматика (1980), § 1378: "Р. тысячи двухсот восьмидесяти семи"; Розенталь (1985), § 164, п. 2:
        "в тысячу пятьсот тонн". CLDR "одна тысяча" is the variant; inside a number the count one stays."""
        def all_of(value, **kw):
            return [(s.text, s.reason.value) for s in spell(value, "ru", **kw)]
        self.assertEqual(all_of("1000"), [("тысяча", "standard"), ("одна тысяча", "variant_spelling")])
        self.assertEqual([self.say(n) for n in ("1000000", "1000000000", "1001000")],
                         ["миллион", "миллиард", "миллион одна тысяча"])
        self.assertEqual(self.say("1234", case="genitive", gender="masculine"), "тысячи двухсот тридцати четырёх")
        self.assertEqual(self.say("1000", case="accusative", gender="feminine"), "тысячу")
        self.assertEqual(self.say("1000000", case="instrumental", gender="masculine"), "миллионом")

    def test_every_word_of_a_compound_takes_the_prepositional(self):
        """Русская грамматика (1980), § 1378: "Пр. о тысяче о двухстах о восьмидесяти семи"."""
        self.assertEqual([self.say(n, case="prepositional", gender="masculine") for n in ("20", "21", "34", "134", "1234")],
                         ["двадцати", "двадцати одном", "тридцати четырёх", "ста тридцати четырёх",
                          "тысяче двухстах тридцати четырёх"])

    def test_a_decimal_reads_as_whole_units_and_a_fraction(self):
        """CLDR RBNF ru x.x: "←← $(cardinal,one{целая}other{целых})$ ]→%%fractions-feminine→"; Русская грамматика
        (1980): "одна целая шесть десятых, три целых и двадцать пять сотых". "запятая" is the variant."""
        def all_of(value, **kw):
            return [(s.text, s.reason.value) for s in spell(value, "ru", **kw)]
        self.assertEqual(all_of("99.9"), [("девяносто девять целых девять десятых", "standard"),
                                          ("девяносто девять запятая девять", "variant_spelling")])
        self.assertEqual([self.say(v) for v in ("1.6", "3.25", "21.1", "0.05", "-2.5")],
                         ["одна целая шесть десятых", "три целых двадцать пять сотых", "двадцать одна целая одна десятая",
                          "ноль целых пять сотых", "минус две целых пять десятых"])
        self.assertEqual(self.say("1.5", decimals="digits"), "один запятая пять")
        cases = ("nominative", "genitive", "dative", "accusative", "instrumental", "prepositional")
        self.assertEqual([self.say("2.5", case=c, gender="masculine") for c in cases],
                         ["две целых пять десятых", "двух целых пяти десятых", "двум целым пяти десятым",
                          "две целых пять десятых", "двумя целыми пятью десятыми", "двух целых пяти десятых"])
        self.assertEqual([self.say("1.1", case=c, gender="masculine") for c in cases],
                         ["одна целая одна десятая", "одной целой одной десятой", "одной целой одной десятой",
                          "одну целую одну десятую", "одной целой одной десятой", "одной целой одной десятой"])
        self.assertEqual([m.value for m in tag_numbers("одна целая шесть десятых", "ru")], ["1.6"])

    def test_the_plural_ordinal_has_six_cases(self):
        """Розенталь (1985), § 45, п. 3: "две пятых"; the plural has no gender."""
        self.assertEqual([self.say("5", form=SpokenForm.ORDINAL, gender="plural", case=c) for c in
                          ("nominative", "genitive", "dative", "accusative", "instrumental", "prepositional")],
                         ["пятые", "пятых", "пятым", "пятые", "пятыми", "пятых"])
        self.assertEqual([self.say(n, form=SpokenForm.ORDINAL, gender="plural", case=c) for n, c in
                          (("10", "genitive"), ("3", "instrumental"), ("2", "dative"), ("1000", "genitive"))],
                         ["десятых", "третьими", "вторым", "тысячных"])
        self.assertEqual(f'{self.say("2", gender="feminine", case="instrumental")} '
                         f'{self.say("5", form=SpokenForm.ORDINAL, gender="plural", case="instrumental")}', "двумя пятыми")

    SCALES = ("квинтиллион", "секстиллион", "септиллион", "октиллион", "нониллион", "дециллион", "ундециллион",
              "дуодециллион")
    CASES = ("nominative", "genitive", "dative", "accusative", "instrumental", "prepositional")

    def test_the_short_scale_words_from_10_18_to_10_39_in_six_cases(self):
        """ru.wiktionary declension tables (type 1a): a masculine inanimate noun, 10^(3 x rank + 3); the accusative
        is the nominative."""
        endings = dict(zip(self.CASES, ("", "а", "у", "", "ом", "е")))
        for rank, word in enumerate(self.SCALES, 5):
            value = "1" + "0" * (3 * rank + 3)
            for case in self.CASES:
                with self.subTest(word=word, case=case):
                    self.assertEqual(self.say(value, case=case, gender="masculine"), word + endings[case])

    def test_a_count_before_a_short_scale_word_takes_the_plural_of_the_count(self):
        """Wiktionary plural: Р. мн. ч. "-ов"; the count 2 takes the genitive singular, 5 the genitive plural."""
        self.assertEqual([self.say(n + "0" * (3 * rank + 3)) for n, rank in
                          (("2", 5), ("5", 6), ("21", 7), ("3", 8), ("25", 9), ("100", 10), ("2", 11), ("5", 12))],
                         ["два квинтиллиона", "пять секстиллионов", "двадцать один септиллион", "три октиллиона",
                          "двадцать пять нониллионов", "сто дециллионов", "два ундециллиона", "пять дуодециллионов"])
        self.assertEqual(self.say("5" + "0" * 21, case="instrumental", gender="masculine"), "пятью секстиллионами")

    def test_a_number_below_10_42_reads_as_words_and_above_it_raises(self):
        self.assertEqual(self.say("1" + "0" * 38 + "5"), "дуодециллион пять")
        with self.assertRaisesRegex(ValueError, "ru: the lexicon writes no number above"):
            self.say("1" + "0" * 42)
        self.assertEqual(spell("1" + "0" * 42, "ru", scientific=True)[0].text, "один умножить на десять в степени сорок два")


if __name__ == "__main__":
    unittest.main()


class TestChinese(unittest.TestCase):
    def _texts(self, value, form=SpokenForm.CARDINAL):
        return [(s.text, s.reason.value) for s in spell(value, "zh", form=form)]

    def test_zero_marks(self):
        # CLDR 47 zh.xml %%cardinal2..5 "1: 零=%spellout-numbering=;"; English Wikipedia, Chinese
        # numerals: "Usually 零 is preferred"; CLDR %spellout-ordinal with %%number2 "1: 〇=" is the variant
        for value, cardinal in (("205", "二百零五"), ("1005", "一千零五"), ("10005", "一万零五"),
                                ("100000005", "一亿零五")):
            self.assertEqual(self._texts(value)[0], (cardinal, "standard"))
            self.assertEqual(self._texts(value, SpokenForm.ORDINAL),
                             [("第" + cardinal, "standard"), ("第" + cardinal.replace("零", "〇"), "variant_spelling")])

    def test_abbreviated_last_place(self):
        # AllSet Chinese Grammar Wiki: 150 "is often read as 一百五"; after 千 and 万 SILVER
        cases = {"150": "一百五", "110": "一百一", "15000": "一万五"}
        for value, short in cases.items():
            texts = self._texts(value)
            self.assertEqual(texts[-1], (short, "variant_spelling"))
            self.assertEqual([m.value for m in tag_numbers(short, "zh")], [value])
        # CLDR 47 zh.xml %spellout-cardinal-alternate2 "2: 两;"
        self.assertEqual(self._texts("2500"), [("二千五百", "standard"), ("两千五百", "variant_spelling"),
                                               ("二千五", "variant_spelling"), ("两千五", "variant_spelling")])
        self.assertEqual(self._texts("25000"), [("二万五千", "standard"), ("两万五千", "variant_spelling"),
                                                ("二万五", "variant_spelling"), ("两万五", "variant_spelling")])
        for value in ("2500", "25000", "250", "2", "200000000"):
            for text, _ in self._texts(value):
                self.assertEqual([m.value for m in tag_numbers(text, "zh")], [value], text)
        for value in ("1050", "50", "15", "150000", "1500000000", "105"):
            self.assertEqual(len(self._texts(value)), 1, value)
        self.assertEqual(self._texts("150", SpokenForm.ORDINAL), [("第一百五十", "standard")])

    def test_abbreviated_keeps_standard_last_digit(self):
        # issue #496: a final 两 reads as the unit 两 (tael); speakers shorten 两千两百 to 两千二
        self.assertEqual(self._texts("2200"), [("二千二百", "standard"), ("两千两百", "variant_spelling"),
                                               ("二千二", "variant_spelling"), ("两千二", "variant_spelling")])
        self.assertEqual([t for t, _ in self._texts("22000")], ["二万二千", "两万两千", "二万二", "两万二"])
        for value in ("2200", "22000", "220000000"):
            for text, _ in self._texts(value):
                self.assertFalse(text.endswith("两"), text)
                self.assertEqual([m.value for m in tag_numbers(text, "zh")], [value], text)
        self.assertEqual([s.text for s in spell("150", "ja")], ["百五十"])


class CitedVariants(unittest.TestCase):
    """Variants that numtag-benchmark rows cite; the standard spelling stays first."""

    def _spelled(self, value, lang, form=SpokenForm.CARDINAL, gender=None):
        return [(s.text, s.reason.value) for s in spell(value, lang, form=form, gender=gender)]

    def test_french_second_is_a_variant_of_two_only(self):
        # TLFi, SECOND: second and deuxième interchange, but second is never used in compound ordinals
        self.assertEqual(self._spelled("2", "fr", SpokenForm.ORDINAL),
                         [("deuxième", "standard"), ("second", "variant_spelling")])
        self.assertEqual(self._spelled("2", "fr", SpokenForm.ORDINAL, "feminine"),
                         [("deuxième", "standard"), ("seconde", "variant_spelling")])
        self.assertEqual(self._spelled("22", "fr", SpokenForm.ORDINAL), [("vingt-deuxième", "standard")])
        self.assertEqual(self._spelled("102", "fr", SpokenForm.ORDINAL),
                         [("cent deuxième", "standard"), ("cent-deuxième", "variant_spelling")])

    def test_hindi_sanskrit_ordinals_are_variants_of_seven_values(self):
        # Guru 1927 §180 (ई): प्रथम (पहला), द्वितीय (दूसरा), तृतीय (तीसरा), चतुर्थ (चौथा), पंचम (पाँचवाँ), षष्ठ (छठा), दशम (दसवाँ)
        for value, native, sanskrit in (("1", "पहला", "प्रथम"), ("2", "दूसरा", "द्वितीय"), ("3", "तीसरा", "तृतीय"),
                                        ("4", "चौथा", "चतुर्थ"), ("5", "पाँचवाँ", "पंचम"), ("6", "छठा", "षष्ठ"),
                                        ("10", "दसवाँ", "दशम")):
            expected = [(native, "standard"), (sanskrit, "variant_spelling")]
            self.assertEqual(self._spelled(value, "hi", SpokenForm.ORDINAL), expected)
            self.assertEqual(self._spelled(value, "hi", SpokenForm.ORDINAL, "masculine"), expected)
            self.assertEqual([m.value for m in tag_numbers(sanskrit, "hi")], [value], sanskrit)
        self.assertEqual(self._spelled("2", "hi", SpokenForm.ORDINAL, "feminine"), [("दूसरी", "standard")])
        self.assertEqual(self._spelled("7", "hi", SpokenForm.ORDINAL), [("सातवाँ", "standard")])
        self.assertEqual(self._spelled("12", "hi", SpokenForm.ORDINAL), [("बारहवाँ", "standard")])
        self.assertEqual(self._spelled("22", "hi", SpokenForm.ORDINAL), [("बाईसवाँ", "standard")])
        self.assertEqual(self._spelled("102", "hi", SpokenForm.ORDINAL), [("एक सौ दोवाँ", "standard")])

    def test_dutch_years_read_as_hundreds(self):
        # Taaladvies: 1914 "negentienhonderdveertien", 1993 "negentienhonderddrieënnegentig"
        self.assertEqual(self._spelled("1914", "nl"), [("duizend negenhonderdveertien", "standard"),
                                                       ("negentienhonderdveertien", "variant_spelling")])
        self.assertEqual(self._spelled("1993", "nl")[-1], ("negentienhonderddrieënnegentig", "variant_spelling"))
        self.assertEqual(self._spelled("2020", "nl"), [("tweeduizend twintig", "standard")])
        self.assertEqual(self._spelled("1099", "nl"), [("duizend negenennegentig", "standard")])
        for text, value in (("negentienhonderdveertien", "1914"), ("negentienhonderddrieënnegentig", "1993")):
            self.assertEqual([m.value for m in tag_numbers(text, "nl")], [value], text)

    def test_dutch_ordinals_of_1100_to_1999_read_as_hundreds(self):
        # Taaladvies, «Aaneenschrijven van telwoorden»: "1700 zeventienhonderd"; e-ANS 7.1.1.1.2: years to 2000 are
        # multiples of a hundred ("negentienhonderddrie"); benchmark rows nl:28, 82, 90, 156, 173, 185, 224, 246, 255
        for value, hundreds in (("1196", "elfhonderdzesennegentigste"), ("1953", "negentienhonderddrieënvijftigste"),
                                ("1204", "twaalfhonderdvierde"), ("1362", "dertienhonderdtweeënzestigste"),
                                ("1599", "vijftienhonderdnegenennegentigste"), ("1100", "elfhonderdste")):
            spelled = self._spelled(value, "nl", SpokenForm.ORDINAL)
            self.assertEqual(spelled[0][1], "standard")
            self.assertIn((hundreds, "variant_spelling"), spelled)
            self.assertEqual([m.value for m in tag_numbers(hundreds, "nl")], [value], hundreds)
        self.assertEqual(self._spelled("1196", "nl", SpokenForm.ORDINAL)[0],
                         ("duizend honderdzesennegentigste", "standard"))
        self.assertEqual(self._spelled("2020", "nl", SpokenForm.ORDINAL), [("tweeduizend twintigste", "standard")])

    def test_portuguese_brazil_900_has_nongentesimo(self):
        # Cunha & Cintra, table of ordinals, 900 row: "novecentos", "nongentésimo"; ABL 1943: "nongentésimo"
        for gender, ending in (("masculine", "o"), ("feminine", "a")):
            spelled = [t for t, _ in self._spelled("940", "pt-BR", SpokenForm.ORDINAL, gender)]
            self.assertEqual(spelled[0], f"noningentésim{ending} quadragésim{ending}")
            self.assertIn(f"nongentésim{ending} quadragésim{ending}", spelled)
        self.assertIn("nongentésima quinquagésima quinta", [t for t, _ in self._spelled("955", "pt-BR", SpokenForm.ORDINAL, "feminine")])
        self.assertEqual([m.value for m in tag_numbers("nongentésima quadragésima", "pt-BR")], ["940"])

    def test_portuguese_brazil_14_has_catorze(self):
        # Cunha & Cintra: "No Brasil quatorze alterna com catorze, que é a forma normal portuguesa."
        self.assertEqual(self._spelled("14", "pt-BR"), [("quatorze", "standard"), ("catorze", "variant_spelling")])
        self.assertIn("duzentos e trinta e nove vírgula catorze", [t for t, _ in self._spelled("239.14", "pt-BR")])
        self.assertEqual(self._spelled("239.14", "pt-BR")[0][0], "duzentos e trinta e nove vírgula quatorze")
        self.assertIn("catorze mil e catorze", [t for t, _ in self._spelled("14014", "pt-BR")])
        self.assertEqual([m.value for m in tag_numbers("duzentos e trinta e nove vírgula catorze", "pt-BR")], ["239.14"])

    def test_italian_ordinal_108_elides_cento(self):
        # Crusca 1077: "108: centootto, meno bene centotto"; the ordinal of the cardinal, SILVER (benchmark row it:169)
        for gender, ending in (("masculine", "o"), ("feminine", "a")):
            self.assertEqual(self._spelled("108", "it", SpokenForm.ORDINAL, gender),
                             [(f"centoottesim{ending}", "standard"), (f"centottesim{ending}", "variant_spelling")])
        self.assertEqual([m.value for m in tag_numbers("centottesima", "it")], ["108"])
        self.assertEqual(self._spelled("101", "it", SpokenForm.ORDINAL, "feminine"), [("centunesima", "standard")])


@pytest.mark.parametrize("name", WRITERS)
def test_first_is_the_first_spelling(name):
    rng = random.Random(5)
    top = min(10**12, int(writer_module._writer(name).spec(SpokenForm.CARDINAL, None).get("maximum", 10**12)))
    for value in ["0", "7", "21", "100", str(min(1001, top)), *(str(rng.randint(0, top)) for _ in range(40))]:
        assert spell(value, name, first=True) == spell(value, name)[:1]


def test_a_lowered_int_string_limit_falls_back_to_the_digit_loop():
    from numtag import digits
    a, b = "7" * 1000, "3" * 700
    expected = divmod(int(a), int(b))
    limit = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(640)
    try:
        quotient, remainder = digits.divide_whole(a, b)
        assert spell("0." + "5" * 1000, "en")
    finally:
        sys.set_int_max_str_digits(limit)
    assert (quotient, remainder) == (str(expected[0]), str(expected[1]))


@pytest.mark.parametrize("value, text", [("500", "خمسمئة"), ("45", "خمسة وأربعون"), ("120", "مئة وعشرون")])
def test_variant_prefers_a_named_spelling(value, text):
    assert spell(value, "ar", variant="joined", first=True)[0].text == text
    assert spell(value, "ar", variant="joined")[0].text == text


def test_variant_unknown_name_raises():
    with pytest.raises(numtag.UnsupportedFormError) as caught:
        spell("5", "ar", variant="spaced")
    assert caught.value.missing == "form"
    assert "['alif', 'joined', 'yaa']" in str(caught.value)


class TestLevantine(unittest.TestCase):
    """Levantine Arabic (apc). The values are typed by hand from English Wikipedia, Levantine Arabic grammar
    (revision 1368977674), the numerals table, and from the table of ovos-number-parser AR_LECT_FORMS that quotes it.
    The count before a million follows Haddad & Albright 1927, p. 20 §6 and pp. 20-21 §7. A number that no source gives
    takes the oblique word of ar."""

    def say(self, value, lang="apc", **kw) -> list[str]:
        return [s.text for s in spell(str(value), lang, **kw)]

    def test_0_to_20(self):
        # 9 follows the transliteration tisʕa of the cell; the Arabic of the cell is تسع
        words = ("صفر واحد تنين تلاتة أربعة خمسة ستة سبعة تمانية تسعة عشرة حدعش تنعش تلتعش أربعتعش خمستعش ستعش سبعتعش "
                 "تمنتعش تسعتعش عشرين").split()
        self.assertEqual([self.say(n)[0] for n in range(21)], words)

    def test_the_tens(self):
        tens = "عشرين تلاتين أربعين خمسين ستين سبعين تمانين تسعين".split()
        self.assertEqual([self.say(n)[0] for n in range(20, 100, 10)], tens)

    def test_hundreds_and_thousands(self):
        self.assertEqual(
            {n: self.say(n)[0] for n in (100, 200, 300, 400, 900, 1000, 2000, 3000, 10000, 100000)},
            {100: "مية", 200: "ميتين", 300: "تلتمية", 400: "أربعمية", 900: "تسعمية", 1000: "ألف", 2000: "ألفين",
             3000: "تلتة آلاف", 10000: "عشرة آلاف", 100000: "مية ألف"})

    def test_the_unit_comes_before_the_ten_and_the_hundred_before_the_rest(self):
        self.assertEqual([self.say(n)[0] for n in (21, 101, 102, 103, 86, 1930)],
                         ["واحد وعشرين", "مية وواحد", "مية وتنين", "مية وتلاتة", "ستة وتمانين", "ألف وتسعمية وتلاتين"])

    def test_the_count_before_a_thousand_takes_the_ending_of_the_teens(self):
        self.assertEqual([self.say(n)[0] for n in (11000, 13000)], ["حدعشر ألف", "تلتعشر ألف"])

    def test_the_count_before_a_million_is_the_form_before_a_noun(self):
        self.assertEqual([self.say(n)[0] for n in (3000000, 8000000, 11000000, 13000000)],
                         ["تلت ملايين", "تمن ملايين", "حدعشر مليون", "تلتعشر مليون"])

    def test_a_negative_number_and_a_gender_read(self):
        self.assertEqual(self.say(-5)[0], "ناقص خمسة")
        # "Numbers larger than 3 do not have gender"
        self.assertEqual(self.say(5, gender="feminine")[0], "خمسة")
        self.assertEqual(self.say(2, gender="feminine")[0], "تنتين")

    def test_the_tags_that_read_this_lexicon(self):
        for tag in ("apc", "apc-SY", "apc-PS", "ajp"):
            self.assertEqual(numtag.revision(tag), numtag.revision("apc"), tag)
        self.assertNotEqual(numtag.revision("ar-SY"), numtag.revision("apc"))
        self.assertEqual(self.say(12, "apc-SY"), ["تنعش", "تنعشر"])

    def test_every_spelling_reads_back(self):
        for value in list(range(2200)) + [2341, 3000, 10000, 11000, 21000, 100000, 3500000, 8000000, 11000000, 13000000,
                                          999999999, 3000000000, 13000000000]:
            for text in self.say(value) + self.say(value, gender="feminine") + self.say(value, case="nominative"):
                with self.subTest(text=text):
                    mentions = tag_numbers(text, "apc")
                    self.assertEqual([(m.text, m.value) for m in mentions], [(text, str(value))])


class TestAzerbaijani(unittest.TestCase):
    """Azerbaijani (az). The values are typed by hand from az.wikipedia "Say (qrammatika)" (the 23 simple numbers, "altmış",
    "yüz iyirmi beşinci", the ordinal rule -ıncı) and the Wiktionary headwords, whose Cardinal and Ordinal lines print
    "yüz", "min" and the ordinals. CLDR RBNF az wrongly gave 60 "atmış" and 100 "bir yüz"."""

    def say(self, value, form=SpokenForm.CARDINAL) -> list[str]:
        return [s.text for s in spell(str(value), "az", form=form)]

    def ordinal(self, value) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def test_0_to_20(self):
        words = ["sıfır", "bir", "iki", "üç", "dörd", "beş", "altı", "yeddi", "səkkiz", "doqquz", "on", "on bir", "on iki",
                 "on üç", "on dörd", "on beş", "on altı", "on yeddi", "on səkkiz", "on doqquz", "iyirmi"]
        self.assertEqual([self.say(n)[0] for n in range(21)], words)

    def test_the_tens_keep_the_written_altmis(self):
        self.assertEqual([self.say(n)[0] for n in range(20, 100, 10)],
                         ["iyirmi", "otuz", "qırx", "əlli", "altmış", "yetmiş", "səksən", "doxsan"])
        self.assertEqual(self.say(60), ["altmış"])

    def test_a_hundred_and_a_thousand_take_no_bir(self):
        self.assertEqual([self.say(n)[0] for n in (100, 200, 1000, 2000, 100000)],
                         ["yüz", "iki yüz", "min", "iki min", "yüz min"])

    def test_numbers_of_many_words_are_written_apart(self):
        self.assertEqual([self.say(n)[0] for n in (21, 33, 110, 125, 1930, 2500)],
                         ["iyirmi bir", "otuz üç", "yüz on", "yüz iyirmi beş", "min doqquz yüz otuz", "iki min beş yüz"])

    def test_the_scale_words_take_a_count(self):
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 6, 10 ** 9)], ["bir milyon", "iki milyon", "bir milyard"])
        self.assertEqual(self.say("999999999999"),
                         ["doqquz yüz doxsan doqquz milyard doqquz yüz doxsan doqquz milyon doqquz yüz doxsan doqquz min "
                          "doqquz yüz doxsan doqquz"])

    def test_trilyon_and_katrilyon_take_a_count(self):
        """Wikibooks \"Cardinal numbers\" 1000+ prints trilyon (10^12) and katrilyon (10^15); az.wikipedia \"Trilyon\":
        \"Min milyarda bərabər ədəd\"; the languagesandnumbers page prints \"bir trilyon\"."""
        self.assertEqual([self.say(n)[0] for n in (10 ** 12, 2 * 10 ** 12, 10 ** 15, 3 * 10 ** 15)],
                         ["bir trilyon", "iki trilyon", "bir katrilyon", "üç katrilyon"])
        self.assertEqual(self.say("9694130896505"),
                         ["doqquz trilyon altı yüz doxsan dörd milyard yüz otuz milyon səkkiz yüz doxsan altı min beş yüz beş"])
        self.assertEqual(self.say("1000000000001"), ["bir trilyon bir"])
        self.assertEqual(self.say("999999999999999999"),
                         ["doqquz yüz doxsan doqquz katrilyon doqquz yüz doxsan doqquz trilyon doqquz yüz doxsan doqquz milyard "
                          "doqquz yüz doxsan doqquz milyon doqquz yüz doxsan doqquz min doqquz yüz doxsan doqquz"])

    def test_the_ordinal_goes_on_the_scale_word(self):
        self.assertEqual([self.ordinal(n)[0] for n in (10 ** 12, 2 * 10 ** 12, 10 ** 15, 10 ** 12 + 60)],
                         ["bir trilyonuncu", "iki trilyonuncu", "bir katrilyonuncu", "bir trilyon altmışıncı"])

    def test_the_writer_stops_below_10_18(self):
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(ValueError):
                spell("1000000000000000000", "az", form=form)

    def test_the_ordinals_of_the_headwords(self):
        self.assertEqual([self.ordinal(n)[0] for n in range(1, 11)],
                         ["birinci", "ikinci", "üçüncü", "dördüncü", "beşinci", "altıncı", "yeddinci", "səkkizinci",
                          "doqquzuncu", "onuncu"])

    def test_the_ordinal_suffix_has_four_vowels_and_loses_its_first_after_a_vowel(self):
        self.assertEqual([self.ordinal(n)[0] for n in (20, 30, 40, 50, 60, 70, 80, 90, 100, 1000)],
                         ["iyirminci", "otuzuncu", "qırxıncı", "əllinci", "altmışıncı", "yetmişinci",
                          "səksəninci", "doxsanıncı", "yüzüncü", "mininci"])

    def test_the_ordinal_suffix_goes_on_the_last_word(self):
        self.assertEqual([self.ordinal(n)[0] for n in (12, 32, 125, 1930)],
                         ["on ikinci", "otuz ikinci", "yüz iyirmi beşinci", "min doqquz yüz otuzuncu"])

    def test_negative_decimal_and_fraction(self):
        self.assertEqual([self.say(n)[0] for n in ("-5", "2.5", "3/5", "1/2")],
                         ["mənfi beş", "iki tam beş", "beşdə üç", "yarım"])
        self.assertEqual(self.say("1/2"), ["yarım", "ikidə bir"])

    def test_every_spelling_reads_back(self):
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            values = list(range(2200)) + [10 ** 5, 123456, 10 ** 6, 3500000, 10 ** 9, 21 * 10 ** 6, 999999999999, 10 ** 12, 9694130896505, 10 ** 15, 999999999999999999]
            for value in values:
                for text in self.say(value, form):
                    with self.subTest(form=form, value=value, text=text):
                        self.assertEqual([(m.text, m.value, m.kind) for m in tag_numbers(text, "az")],
                                         [(text, str(value), kind)])


class TestSlovenian(unittest.TestCase):
    """Slovenian (sl). The values are typed by hand from the sl.wikipedia number articles «N (število)» (\"21 (ênaindvájset)\",
    \"42 (dváinštírideset)\", \"101 (stó êna)\"), Fran (SSKJ², Slovenski pravopis: \"dvésto\", \"stópŕvi\", \"dvéstoti\", \"tísoči -a -e\",
    \"milijárdti\", \"dve ~i; tri ~e\", \"milijarda petsto tisoč\") and the Wiktionary Slovene sections of ena, dva, dve and trije.
    CLDR RBNF sl wrongly joins the accusative unit \"enega\" to the ten."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "sl", form=form, **options)]

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    def test_0_to_20(self):
        words = ["nič", "ena", "dva", "tri", "štiri", "pet", "šest", "sedem", "osem", "devet", "deset", "enajst", "dvanajst",
                 "trinajst", "štirinajst", "petnajst", "šestnajst", "sedemnajst", "osemnajst", "devetnajst", "dvajset"]
        self.assertEqual([self.say(n)[0] for n in range(21)], words)

    def test_the_unit_and_the_ten_are_one_word_with_in(self):
        self.assertEqual([self.say(n)[0] for n in (21, 22, 23, 24, 25, 31, 42, 43, 51, 99)],
                         ["enaindvajset", "dvaindvajset", "triindvajset", "štiriindvajset", "petindvajset", "enaintrideset",
                          "dvainštirideset", "triinštirideset", "enainpetdeset", "devetindevetdeset"])

    def test_the_hundreds_are_one_word_and_the_rest_stands_apart(self):
        self.assertEqual([self.say(n)[0] for n in (100, 101, 111, 121, 200, 210, 300, 500, 600, 700, 800, 900)],
                         ["sto", "sto ena", "sto enajst", "sto enaindvajset", "dvesto", "dvesto deset", "tristo", "petsto",
                          "šeststo", "sedemsto", "osemsto", "devetsto"])

    def test_a_thousand_takes_no_ending_and_1000_no_count(self):
        self.assertEqual([self.say(n)[0] for n in (1000, 1001, 2000, 3000, 10000, 21000)],
                         ["tisoč", "tisoč ena", "dva tisoč", "tri tisoč", "deset tisoč", "enaindvajset tisoč"])

    def test_a_scale_word_takes_the_plural_category_of_its_count(self):
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 6, 5 * 10 ** 6, 21 * 10 ** 6, 2 * 10 ** 9, 3 * 10 ** 9,
                                                   5 * 10 ** 9, 10 ** 12)],
                         ["milijon", "dva milijona", "pet milijonov", "enaindvajset milijonov", "dve milijardi",
                          "tri milijarde", "pet milijard", "bilijon"])
        self.assertEqual(self.say(10 ** 9 + 500000), ["milijarda petsto tisoč"])

    def test_the_gender_changes_1_to_4(self):
        self.assertEqual([self.say(n, gender="masculine")[0] for n in range(1, 5)], ["en", "dva", "trije", "štirje"])
        self.assertEqual([self.say(n, gender="feminine")[0] for n in range(1, 5)], ["ena", "dve", "tri", "štiri"])
        self.assertEqual([self.say(n, gender="neuter")[0] for n in range(1, 5)], ["eno", "dve", "tri", "štiri"])
        self.assertEqual([self.say(n, gender="feminine")[0] for n in (21, 102)], ["enaindvajset", "sto dve"])

    def test_the_ordinal_stems(self):
        self.assertEqual([self.ordinal(n)[0] for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 20)],
                         ["ničti", "prvi", "drugi", "tretji", "četrti", "peti", "šesti", "sedmi", "osmi", "deveti",
                          "dvanajsti", "dvajseti"])

    def test_the_ordinal_ends_the_word_of_the_ten_and_the_hundred(self):
        self.assertEqual([self.ordinal(n)[0] for n in (21, 100, 101, 200, 300, 500, 600)],
                         ["enaindvajseti", "stoti", "stoprvi", "dvestoti", "tristoti", "petstoti", "šeststoti"])

    def test_the_ordinal_of_a_scale_word(self):
        self.assertEqual([self.ordinal(n)[0] for n in (1000, 10 ** 6, 10 ** 9, 10 ** 12)],
                         ["tisoči", "milijonti", "milijardti", "bilijonti"])

    def test_the_ordinal_has_the_endings_of_the_gender(self):
        self.assertEqual([self.ordinal(n, gender="feminine")[0] for n in (1, 3, 4, 21)],
                         ["prva", "tretja", "četrta", "enaindvajseta"])
        self.assertEqual([self.ordinal(n, gender="neuter")[0] for n in (1, 3, 4, 1000)],
                         ["prvo", "tretje", "četrto", "tisoče"])

    def test_negative_decimal_and_fraction(self):
        self.assertEqual([self.say(n)[0] for n in ("-5", "1.05", "3/4", "1/2")],
                         ["minus pet", "ena cela pet stotink", "tri četrtine", "ena polovica"])

    def test_a_denominator_without_a_word_is_not_written(self):
        with self.assertRaises(UnsupportedLanguageError):
            spell("1/101", "sl")

    def test_a_number_above_the_last_scale_word_is_refused(self):
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(ValueError):
                spell("1000000000000000000", "sl", form=form)

    def test_every_spelling_reads_back(self):
        values = list(range(1001)) + [10 ** 5, 123456, 10 ** 6, 3500000, 10 ** 9, 21 * 10 ** 6, 999999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 17), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for gender in (None, "masculine", "feminine", "neuter"):
                for value in values:
                    for text in self.say(value, form, gender=gender):
                        if [(m.text, m.value, m.kind) for m in tag_numbers(text, "sl")] != [(text, str(value), kind)]:
                            failures.append((form.value, gender, value, text))
        self.assertEqual(failures[:5], [])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#742: a digit reading takes «cela» after every whole part")
    def test_the_whole_word_of_a_digit_reading_takes_the_plural_category(self):
        self.assertEqual(spell("3.5", "sl", decimals="digits")[0].text, "tri cele pet")


class TestUkrainian(unittest.TestCase):
    """Ukrainian (uk). The values are typed by hand from the Wiktionary Ukrainian sections of один, третій, тисяча and
    мільйон, uk.wikipedia «Числівник» and the forms of CLDR RBNF uk (\"двохсотий\", \"двотисячний\", \"одна тисяча\"). The
    apostrophe is U+02BC, as in CLDR."""

    def test_decimals_over_thousandths_read_back(self):
        for value, places, words in (("0.0001", 6, "нуль цілих одна десятитисячна"),
                                     ("0.00001", 5, "нуль цілих одна стотисячна"),
                                     ("0.0123", 4, "нуль цілих сто двадцять три десятитисячних")):
            self.assertEqual(self.say(value, places=places)[0], words)
            mention, = tag_numbers(words, "uk")
            self.assertEqual((Fraction(mention.value), mention.char_span), (Fraction(value), (0, len(words))), words)

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "uk", form=form, **options)]

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    def test_0_to_20(self):
        words = ["нуль", "один", "два", "три", "чотири", "пʼять", "шість", "сім", "вісім", "девʼять", "десять", "одинадцять",
                 "дванадцять", "тринадцять", "чотирнадцять", "пʼятнадцять", "шістнадцять", "сімнадцять", "вісімнадцять",
                 "девʼятнадцять", "двадцять"]
        self.assertEqual([self.say(n)[0] for n in range(21)], words)

    def test_the_tens_and_the_units_are_separate_words(self):
        self.assertEqual([self.say(n)[0] for n in (21, 22, 30, 40, 50, 90, 99)],
                         ["двадцять один", "двадцять два", "тридцять", "сорок", "пʼятдесят", "девʼяносто",
                          "девʼяносто девʼять"])

    def test_the_hundreds(self):
        self.assertEqual([self.say(n)[0] for n in (100, 101, 200, 300, 400, 500, 900, 999)],
                         ["сто", "сто один", "двісті", "триста", "чотириста", "пʼятсот", "девʼятсот",
                          "девʼятсот девʼяносто девʼять"])

    def test_the_thousand_takes_the_plural_category_of_its_count(self):
        self.assertEqual([self.say(n)[0] for n in (1000, 1001, 2000, 4000, 5000, 11000, 12000, 21000, 22000, 100000)],
                         ["одна тисяча", "одна тисяча один", "дві тисячі", "чотири тисячі", "пʼять тисяч",
                          "одинадцять тисяч", "дванадцять тисяч", "двадцять одна тисяча", "двадцять дві тисячі",
                          "сто тисяч"])

    def test_a_scale_word_takes_the_plural_category_of_its_count(self):
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 6, 5 * 10 ** 6, 21 * 10 ** 6, 10 ** 9, 3 * 10 ** 9,
                                                   5 * 10 ** 9, 10 ** 12, 10 ** 15)],
                         ["один мільйон", "два мільйони", "пʼять мільйонів", "двадцять один мільйон", "один мільярд",
                          "три мільярди", "пʼять мільярдів", "один трильйон", "один квадрильйон"])

    def test_the_scale_is_short(self):
        # Кравчук, Янченко, «Математика 5» (2022), p. 31: «1 000 000 000 000 — один трильйон;»,
        # «1 000 000 000 000 000 — один квадрильйон;»
        self.assertEqual([self.say(10 ** 12)[0], self.say(10 ** 15)[0]], ["один трильйон", "один квадрильйон"])

    def test_the_gender_changes_1_and_2(self):
        self.assertEqual([self.say(n, gender="masculine")[0] for n in range(1, 5)], ["один", "два", "три", "чотири"])
        self.assertEqual([self.say(n, gender="feminine")[0] for n in range(1, 5)], ["одна", "дві", "три", "чотири"])
        self.assertEqual([self.say(n, gender="neuter")[0] for n in range(1, 5)], ["одне", "два", "три", "чотири"])
        self.assertEqual([self.say(n, gender="feminine")[0] for n in (21, 22, 2000)],
                         ["двадцять одна", "двадцять дві", "дві тисячі"])

    def test_the_ordinal_stems(self):
        self.assertEqual([self.ordinal(n)[0] for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 20, 40, 90)],
                         ["нульовий", "перший", "другий", "третій", "четвертий", "пʼятий", "шостий", "сьомий", "восьмий",
                          "девʼятий", "десятий", "дванадцятий", "двадцятий", "сороковий", "девʼяностий"])

    def test_only_the_last_word_of_an_ordinal_is_ordinal(self):
        self.assertEqual([self.ordinal(n)[0] for n in (21, 101, 1001, 2023)],
                         ["двадцять перший", "сто перший", "тисяча перший", "дві тисячі двадцять третій"])

    def test_a_round_ordinal_is_one_word(self):
        self.assertEqual([self.ordinal(n)[0] for n in (100, 200, 300, 400, 500, 600, 1000, 2000, 5000, 100000, 10 ** 6, 10 ** 9)],
                         ["сотий", "двохсотий", "трьохсотий", "чотирьохсотий", "пʼятисотий", "шестисотий", "тисячний",
                          "двотисячний", "пʼятитисячний", "стотисячний", "мільйонний", "мільярдний"])

    def test_the_ordinal_has_the_endings_of_the_gender(self):
        self.assertEqual([self.ordinal(n, gender="feminine")[0] for n in (1, 3, 90, 200)],
                         ["перша", "третя", "девʼяноста", "двохсота"])
        self.assertEqual([self.ordinal(n, gender="neuter")[0] for n in (1, 3, 40, 1000)],
                         ["перше", "третє", "сорокове", "тисячне"])

    def test_negative_decimal_and_fraction(self):
        self.assertEqual([self.say(n)[0] for n in ("-5", "1.05", "2.5", "3/4", "1/2", "2/3")],
                         ["мінус пʼять", "одна ціла пʼять сотих", "дві цілих пʼять десятих", "три четвертих",
                          "одна друга", "дві третіх"])

    def test_a_number_above_the_last_scale_word_is_refused(self):
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(ValueError):
                spell("1000000000000000000", "uk", form=form)

    def test_every_spelling_reads_back(self):
        values = list(range(1001)) + [10 ** 5, 123456, 10 ** 6, 3500000, 10 ** 9, 21 * 10 ** 6, 999999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 17), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for gender in (None, "masculine", "feminine", "neuter"):
                for value in values:
                    for text in self.say(value, form, gender=gender):
                        if form is SpokenForm.ORDINAL and gender == "feminine" and text.endswith("девʼяноста"):
                            continue  # the feminine ordinal of 90 is also the genitive of the cardinal: see the next test
                        if [(m.text, m.value, m.kind) for m in tag_numbers(text, "uk")] != [(text, str(value), kind)]:
                            failures.append((form.value, gender, value, text))
        self.assertEqual(failures[:5], [])

    def test_the_feminine_ordinal_of_90_reads_as_the_cardinal_it_is_a_homograph_of(self):
        self.assertEqual(self.ordinal(90, gender="feminine"), ["девʼяноста"])
        self.assertEqual([(m.text, m.value, m.kind) for m in tag_numbers("девʼяноста", "uk")],
                         [("девʼяноста", "90", Kind.CARDINAL)])


class TestBulgarian(unittest.TestCase):
    """Bulgarian (bg). The values are typed by hand from the saved pages in Papers/Languages/Slavic/Bulgarian/: the ИБЕ
    БАН «Числителни имена» answers (шестнайсет, шейсет, четиресети, двайсети, трийсет и шести, осемдесет и една хиляди
    триста и два), bg.wikipedia «Числително име» (тридесет и три, хиляда сто тридесет и три, пет осми) and the
    Wiktionary entries of един, два, двеста, четиристотин, хиляда and милион."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "bg", form=form, **options)]

    def test_the_whole_part_of_a_decimal_with_no_gender_agrees_with_tsyalo(self):
        # CLDR bg.xml, %spellout-cardinal-neuter «x.x: << цяло и >>;»; P. Kancheva, «Числително име», 2016:
        # «1.25 - едно цяло и двадесет и пет», «2.365 - две цяло и триста шестдесет и пет»
        self.assertEqual([self.say(n)[0] for n in ("2.25", "-1.5")],
                         ["две цяло и двайсет и пет", "минус едно цяло и пет"])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#745: the whole part of a decimal takes the gender of the call")
    def test_the_whole_part_of_a_masculine_decimal_agrees_with_tsyalo(self):
        self.assertEqual(self.say("2.25", gender="masculine")[0], "две цяло и двайсет и пет")

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#746: a bare scale ordinal reads as an ordinal")
    def test_a_bare_scale_ordinal_is_an_adjective(self):
        self.assertEqual(tag_numbers("София е милионен град с милионна армия", "bg"), [])

    def test_ten_thirds_reads_back(self):
        self.assertEqual([m.value for m in tag_numbers("десет трети", "bg")], ["10/3"])

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    def test_the_short_doublet_comes_first_and_the_long_one_is_a_variant(self):
        # ИБЕ: «Официалният правописен речник препоръчва употребата на по-кратката форма: шестнайсет.»
        self.assertEqual(self.say(16), ["шестнайсет", "шестнадесет"])
        self.assertEqual(self.say(60), ["шейсет", "шестдесет"])
        self.assertEqual(self.say(40), ["четиресет", "четиридесет"])
        self.assertEqual(self.say(11), ["единайсет", "единадесет"])

    def test_0_to_10(self):
        self.assertEqual([self.say(n)[0] for n in range(11)],
                         ["нула", "едно", "две", "три", "четири", "пет", "шест", "седем", "осем", "девет", "десет"])

    def test_the_joiner_stands_before_the_last_element(self):
        # bg.wikipedia: «тридесет и три, сто тридесет и три, хиляда сто тридесет и три»
        self.assertEqual([self.say(n)[1] for n in (33, 133, 1133)],
                         ["тридесет и три", "сто тридесет и три", "хиляда сто тридесет и три"])
        self.assertEqual([self.say(n)[0] for n in (33, 133, 1133)],
                         ["трийсет и три", "сто трийсет и три", "хиляда сто трийсет и три"])

    def test_the_count_of_a_thousand_is_feminine(self):
        # ИБЕ: «осемдесет и една хиляди триста и два лева»
        self.assertEqual(self.say(81302, gender="masculine")[0], "осемдесет и една хиляди триста и два")
        self.assertEqual([self.say(n)[0] for n in (1000, 2000, 3000)], ["хиляда", "две хиляди", "три хиляди"])

    def test_the_hundreds(self):
        # Wiktionary: «две́ста», «че́тиристотин»
        self.assertEqual([self.say(n)[0] for n in (100, 200, 400)], ["сто", "двеста", "четиристотин"])

    def test_a_million_takes_the_count_form_after_a_count_above_one(self):
        # Wiktionary, «милион»: count form «милио́на»
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 6)], ["един милион", "два милиона"])

    def test_the_gender_changes_1_and_2(self):
        # Wiktionary: «еди́н • (edín) m (feminine една́, neuter едно́)», «два • (dva) (feminine/neuter две)»
        self.assertEqual([self.say(n, gender=g)[0] for g in ("masculine", "feminine", "neuter") for n in (1, 2)],
                         ["един", "два", "една", "две", "едно", "две"])

    def test_a_number_with_no_noun_is_neuter(self):
        # bg.wikipedia, «Число в българския език»: «Две и две прави четири», «Осем минус едно е равно на седем»;
        # CLDR bg.xml, %spellout-numbering «0: =%spellout-cardinal-neuter=;», from which 102 is inferred;
        # ИБЕ БАН, «Не една и две грешки»: «двайсет и едно» is «просто названието на числото»;
        # P. Kancheva, «Числително име», 2016: «1001 хиляда и едно»
        self.assertEqual([self.say(n)[0] for n in (1, 2, 21, 102, 1001)],
                         ["едно", "две", "двайсет и едно", "сто и две", "хиляда и едно"])

    def test_the_long_spelling_of_a_number_with_no_noun_is_neuter(self):
        self.assertEqual([self.say(n) for n in (21, 121)],
                         [["двайсет и едно", "двадесет и едно"], ["сто двайсет и едно", "сто двадесет и едно"]])

    def test_the_count_of_a_scale_word_keeps_the_gender_of_that_word(self):
        # CLDR bg.xml, %spellout-cardinal-neuter: «2000: <%spellout-cardinal-feminine< хиляди»,
        # «1000000: <%spellout-cardinal-masculine< милион(а)»
        self.assertEqual([self.say(n)[0] for n in (2000, 21000, 10 ** 6, 2 * 10 ** 6, 10 ** 9)],
                         ["две хиляди", "двайсет и една хиляди", "един милион", "два милиона", "един милиард"])

    def test_the_ordinals(self):
        # ИБЕ: «1. (първи), 2. (втори), 3. (трети), 4. (четвърти), 5. (пети), 20. (двайсети), 36. (трийсет и шести)»
        self.assertEqual([self.ordinal(n)[0] for n in (1, 2, 3, 4, 5, 20, 36)],
                         ["първи", "втори", "трети", "четвърти", "пети", "двайсети", "трийсет и шести"])
        # ИБЕ: «Правилната форма на числителното е четиресети»
        self.assertEqual(self.ordinal(40), ["четиресети"])

    def test_the_round_ordinals(self):
        # Wiktionary: «двусто́тен», «четиристо́тен», «хи́ляден», «милио́нен»
        self.assertEqual([self.ordinal(n)[0] for n in (200, 400, 1000, 10 ** 6)],
                         ["двустотен", "четиристотен", "хиляден", "милионен"])

    def test_the_fractions(self):
        # bg.wikipedia: «5/8, чете се пет осми»; Wiktionary: «една́ вто́ра», «една́ хи́лядна»
        self.assertEqual([self.say(f)[0] for f in ("5/8", "1/2", "1/1000")], ["пет осми", "една втора", "една хилядна"])

    def test_the_parts_from_11_to_99(self):
        # SILVER: no saved text prints these parts; they follow «пет осми» in the short doublet
        self.assertEqual([self.say(f)[0] for f in ("1/11", "3/11", "7/20", "1/90")],
                         ["една единайсета", "три единайсети", "седем двайсети", "една деветдесета"])
        self.assertEqual([m.value for m in tag_numbers("една единайсета и три единайсети", "bg")], ["1/11", "3/11"])

    def test_the_long_doublet_of_a_part_is_a_variant(self):
        # ИБЕ: «Формите шестнайсет и шестнадесет са дублетни, т.е. и двата варианта са правилни.»
        self.assertEqual(self.say("1/11"), ["една единайсета", "една единадесета"])
        self.assertEqual(self.say("7/20"), ["седем двайсети", "седем двадесети"])
        self.assertEqual([Fraction(m.value) for m in tag_numbers("една единадесета и три тридесети", "bg")],
                         [Fraction(1, 11), Fraction(3, 30)])

    def test_a_count_of_zero_reads_back(self):
        self.assertEqual([m.value for m in tag_numbers("нула двайсети", "bg")], ["0"])
        self.assertEqual([m.value for m in tag_numbers("нула трети", "bg")], ["0"])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#756: a count of 1001 before a part does not read")
    def test_a_count_of_1001_reads_back(self):
        self.assertEqual([m.value for m in tag_numbers("хиляда и една трийсети", "bg")], ["1001/30"])

    def test_an_ordinal_from_11_to_99_stays_an_ordinal(self):
        for text, value in (("единайсета глава", "11"), ("единайсети век", "11"), ("в двайсети век", "20"),
                            ("единадесета глава", "11"), ("тридесета годишнина", "30")):
            self.assertEqual([(m.value, m.kind.name) for m in tag_numbers(text, "bg")], [(value, "ORDINAL")])

    def test_a_denominator_with_no_word_is_refused(self):
        for fraction in ("1/21", "3/45", "3/2", "1/200"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "bg")

    def test_the_minus_word(self):
        self.assertEqual(self.say(-5)[0], "минус пет")

    def test_every_spelling_reads_back(self):
        values = list(range(1001)) + [10 ** 5, 123456, 10 ** 6, 3500000, 10 ** 9, 21 * 10 ** 6, 999999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 17), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for gender in (None, "masculine", "feminine", "neuter"):
                for value in values:
                    if form is SpokenForm.ORDINAL and value == 0:
                        continue  # the ordinal form starts at 1
                    for text in self.say(value, form, gender=gender):
                        if [(m.text, m.value, m.kind) for m in tag_numbers(text, "bg")] != [(text, str(value), kind)]:
                            failures.append((form.value, gender, value, text))
        self.assertEqual(failures[:5], [])


class TestCroatian(unittest.TestCase):
    """Croatian (hr). The values are typed by hand from the saved pages in Papers/Languages/Slavic/Serbo-Croatian/: the
    Školski rječnik hrvatskoga jezika (dvadeset jedan, dvjesto jedan, tisuću, tisuću jedan, dvije tisuće, pet tisuća, dva
    milijuna, pet milijuna, dvije milijarde, nulti, tisućiti, šeststoti), the Hrvatski jezični portal (dvije, šeststo,
    stoti, dvjestoti, milijunti, polovina, trećina, stotinka) and hr.wikipedia «Brojevi (vrsta riječi)» (sto pedeset
    drugi, petsto sedamdeset sedmi)."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "hr", form=form, **options)]

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#747: «dva cijela i pedeset» reads as two cardinals")
    def test_a_decimal_with_the_whole_word_reads_back(self):
        # HJP, «cio»: «[ jedno cijelo i dvadeset ; dva cijela i pedeset ]»
        self.assertEqual([float(m.value) for m in tag_numbers("dva cijela i pedeset", "hr")], [2.5])

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers(self.say("0/5")[0], "hr")], [("nula petina", "0")])

    def test_a_count_that_ends_in_one_takes_the_noun_tisuca(self):
        # Matas Ivanković (2020) p. 860: «imenica tisuća (u dvije tisuće), broj tisuću (u tisuću kuna)»: «tisuću» is the
        # bare numeral for 1000 only, so the count's «jedna» agrees with the noun «tisuća» (SILVER: no source prints 21000)
        self.assertEqual([self.say(n)[0] for n in (1000, 21000, 31000, 101000, 2000, 21001)],
                         ["tisuću", "dvadeset jedna tisuća", "trideset jedna tisuća", "sto jedna tisuća", "dvije tisuće",
                          "dvadeset jedna tisuća jedan"])
        self.assertEqual(self.say(21000)[1], "dvadeset i jedna tisuća")
        self.assertEqual([m.value for m in tag_numbers("dvadeset jedna tisuća", "hr")], ["21000"])

    def test_a_scientific_number_has_the_exponent_as_an_ordinal_before_potencija(self):
        # HJP «milijun»: «broj 10 na šestu potenciju»; «milijarda»: «broj 10 na devetu potenciju». SILVER: «puta», «minus»
        self.assertEqual([self.say(n, scientific=True)[0] for n in (40, 1000000, 1500000000, "0.00012", -2500000)],
                         ["četiri puta deset na prvu potenciju", "jedan puta deset na šestu potenciju",
                          "jedan zarez pet puta deset na devetu potenciju",
                          "jedan zarez dva puta deset na minus četvrtu potenciju",
                          "minus dva zarez pet puta deset na šestu potenciju"])
        self.assertEqual([self.say(10 ** n, scientific=True)[0] for n in (15, 17)],
                         ["jedan puta deset na petnaestu potenciju", "jedan puta deset na sedamnaestu potenciju"])

    def test_the_variant_kratko_is_the_cardinal_exponent(self):
        # SILVER: no saved text prints it; ovos-number-parser numbers_hr.py writes it
        self.assertEqual([(s.text, s.rank, sorted(s.names)) for s in spell("40", "hr", scientific=True)],
                         [("četiri puta deset na prvu potenciju", 0, []), ("četiri puta deset na jedan", 1, ["kratko"])])
        self.assertEqual([self.say(n, scientific=True, variant="kratko")[0] for n in ("0.00012", 1000000000000000)],
                         ["jedan zarez dva puta deset na minus četiri", "jedan puta deset na petnaest"])
        # the contract: listed by capabilities, and a call with no such spelling gives the spellings with no variant
        self.assertEqual(capabilities("hr")["forms"]["cardinal"]["names"], ("kratko", "sesto"))
        self.assertEqual(self.say(40, variant="kratko"), ["četrdeset"])

    def test_the_unit_follows_the_ten_with_no_joiner(self):
        # ŠR, «dvadeset»: «za jedan manji od broja dvadeset jedan»; «dvjesto»: «dvjesto jedan»
        self.assertEqual(self.say(21), ["dvadeset jedan", "dvadeset i jedan"])
        self.assertEqual(self.say(201)[0], "dvjesto jedan")

    def test_0_to_10(self):
        self.assertEqual([self.say(n)[0] for n in range(11)],
                         ["nula", "jedan", "dva", "tri", "četiri", "pet", "šest", "sedam", "osam", "devet", "deset"])

    def test_the_hundreds(self):
        # ŠR: «dvjȅsto glav. br.», «sin. dvjesta zast.»; HJP: «šȇststo br. (glavni)»; hr.wikipedia: «900 – devetsto»
        self.assertEqual([self.say(n)[0] for n in (200, 300, 500, 600, 900)],
                         ["dvjesto", "tristo", "petsto", "šeststo", "devetsto"])

    def test_the_thousands(self):
        # ŠR: «tȉsuću glav. br. broj koji se obilježuje s 1000», «tisuću jedan», «dvije tisuće kuna ; pet tisuća uzvanika»
        self.assertEqual([self.say(n)[0] for n in (1000, 1001, 2000, 5000)],
                         ["tisuću", "tisuću jedan", "dvije tisuće", "pet tisuća"])

    def test_the_scale_words_agree_with_the_count(self):
        # ŠR: «dva milijuna kuna ; pet milijuna uzvanika», «dvije milijarde kuna»
        self.assertEqual([self.say(n)[0] for n in (2 * 10 ** 6, 5 * 10 ** 6, 2 * 10 ** 9)],
                         ["dva milijuna", "pet milijuna", "dvije milijarde"])

    def test_the_gender_changes_1_and_2(self):
        # HJP: «dvȉje ž br.»; CLDR hr: «1: jedna;», «1: jedno;»
        self.assertEqual([self.say(n, gender=g)[0] for g in ("masculine", "feminine", "neuter") for n in (1, 2)],
                         ["jedan", "dva", "jedna", "dvije", "jedno", "dva"])

    def test_the_ordinals(self):
        # hr.wikipedia: «sto pedeset drugi, petsto sedamdeset sedmi»; ŠR: «nȕltī», «tȉsućitī», «šȅststotī»;
        # HJP: «stȏtī», «dvjȅstōtī», «milìjūntī»
        self.assertEqual([self.ordinal(n)[0] for n in (152, 577, 0, 1000, 600, 100, 200, 10 ** 6)],
                         ["sto pedeset drugi", "petsto sedamdeset sedmi", "nulti", "tisućiti", "šeststoti", "stoti",
                          "dvjestoti", "milijunti"])

    def test_the_ordinal_genders(self):
        # ŠR, «nulti»: «ž. n ȕ ltā , s. n ȕ ltō»; HJP, «drugi»: «( drȕgā ž , drȕgo sr )»
        self.assertEqual(self.ordinal(0, gender="feminine") + self.ordinal(0, gender="neuter"), ["nulta", "nulto"])
        self.assertEqual(self.ordinal(2, gender="feminine") + self.ordinal(2, gender="neuter"), ["druga", "drugo"])

    def test_the_fractions(self):
        # HJP: «polòvina», «trećìna», «stòtīnka»; ŠR, «tisućiti»
        self.assertEqual([self.say(f)[0] for f in ("1/2", "1/3", "1/100")],
                         ["jedna polovina", "jedna trećina", "jedna stotinka"])

    def test_a_denominator_with_no_word_is_refused(self):
        for fraction in ("1/21", "1/31", "1/101", "1/200", "1/1001", "1/1000001"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "hr")

    def test_the_denominators_from_11_to_20_and_the_tens_end_in_ina(self):
        # Matas Ivanković (2020) pp. 863-864: «Nazivnici razlomaka tvore se od osnova rednih brojeva i sufiksa -ina
        # (četvrtina, petina, dvadesetina, tisućina)»; HJP «jedanaestina»: «jedanaesti dio jednog cijelog»
        self.assertEqual([self.say(f"1/{d}")[0] for d in (11, 12, 13, 14, 15, 16, 17, 18, 19, 20)],
                         ["jedna jedanaestina", "jedna dvanaestina", "jedna trinaestina", "jedna četrnaestina",
                          "jedna petnaestina", "jedna šesnaestina", "jedna sedamnaestina", "jedna osamnaestina",
                          "jedna devetnaestina", "jedna dvadesetina"])
        self.assertEqual([self.say(f"1/{d}")[0] for d in (30, 40, 50, 60, 70, 80, 90)],
                         ["jedna tridesetina", "jedna četrdesetina", "jedna pedesetina", "jedna šezdesetina",
                          "jedna sedamdesetina", "jedna osamdesetina", "jedna devedesetina"])
        self.assertEqual([self.say(f)[0] for f in ("2/11", "5/12", "3/20")],
                         ["dvije jedanaestine", "pet dvanaestina", "tri dvadesetine"])

    def test_the_millionth_part_is_milijuntina(self):
        # SILVER: HJP has only «milijuntinka» («milijuniti dio sekunde»); «milijuntina» follows the -ina rule
        self.assertEqual([self.say(f)[0] for f in ("1/1000000", "2/1000000", "5/1000000")],
                         ["jedna milijuntina", "dvije milijuntine", "pet milijuntina"])

    def test_every_part_word_reads_back(self):
        for d in (*range(2, 21), *range(30, 100, 10), 100, 1000, 10 ** 6):
            for top in (1, 2, 3, 5, 11, 21, 99, 999):
                if top >= d:
                    continue
                for text in self.say(f"{top}/{d}"):
                    with self.subTest(text=text):
                        mentions = tag_numbers(text, "hr")
                        self.assertEqual([(m.text, m.kind, Fraction(m.value)) for m in mentions],
                                         [(text, Kind.FRACTION, Fraction(top, d))])

    def test_issue_885_a_numerator_of_1000_or_more_reads_back(self):
        text = self.say("5000/9")[0]
        self.assertEqual([(m.text, m.kind, Fraction(m.value)) for m in tag_numbers(text, "hr")],
                         [(text, Kind.FRACTION, Fraction(5000, 9))])

    def test_600_is_seststo_first_and_the_variant_sesto_follows(self):
        # HJP «šesto: v. šeststo»; ŠR «šȇsto glav. br. … sin. šeststo»
        got = lambda n, **kw: [(s.text, sorted(s.names)) for s in spell(str(n), "hr", **kw)]
        self.assertEqual(got(600), [("šeststo", []), ("šesto", ["sesto"])])
        self.assertEqual(got(1600)[0], ("tisuću šeststo", []))
        self.assertEqual(got(1600)[1], ("tisuću šesto", ["sesto"]))
        self.assertEqual(got(612, gender="feminine")[1], ("šesto dvanaest", ["sesto"]))
        self.assertEqual([s.text for s in spell("600", "hr", variant="sesto")], ["šesto"])
        self.assertEqual([m.value for m in tag_numbers("šesto jedan", "hr")], ["601"])

    def test_1000_stays_tisucu_and_the_ordinal_of_2000_is_written(self):
        # ŠR «tȉsuću glav. br.»; SILVER: neither ŠR nor Matas Ivanković has an entry for the ordinal of 2000
        self.assertEqual(self.say(1000), ["tisuću"])
        self.assertEqual(self.ordinal(2000), ["dvije tisućiti"])

    def test_the_minus_word(self):
        # ŠR, «minus»: «Izmjereno je ~ pet Celzijevih stupnjeva.»
        self.assertEqual(self.say(-5)[0], "minus pet")

    def test_every_spelling_reads_back(self):
        values = list(range(1001)) + [10 ** 5, 123456, 10 ** 6, 3500000, 10 ** 9, 21 * 10 ** 6, 999999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 17), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for gender in (None, "masculine", "feminine", "neuter"):
                for value in values:
                    for text in self.say(value, form, gender=gender):
                        if value == 600 and text == "šesto" and form is SpokenForm.CARDINAL:
                            continue  # #888: the bare variant «šesto» reads as the neuter ordinal 6
                        if [(m.text, m.value, m.kind) for m in tag_numbers(text, "hr")] != [(text, str(value), kind)]:
                            failures.append((form.value, gender, value, text))
        self.assertEqual(failures[:5], [])


class TestSlovak(unittest.TestCase):
    """Slovak (sk). The values are typed by hand from the saved pages in Papers/Languages/Slavic/: the Pravidlá
    slovenského pravopisu, 2000 (dvadsaťsedem, stojeden, sedemstodvadsať, tisícpäť, sedemtisícdesať, tritisíc,
    dvadsaťsedemtisíc, stoosemdesiatdvatisíc, sedemtisíc dvesto osemdesiattri, štyri milióny, päť miliónov, tri miliardy,
    stodvadsiaty štvrtý, stoprvý, dvetisícdruhý, jedna tretina, dve pätiny) and the Morfológia slovenského jazyka, 1966
    (jeden milión, dva milióny, desať miliónov, prvý … desiaty, dvadsiaty, stý, tisíci, nultý, miliónty, miliardtý,
    dve šestiny, päť šestín, the pattern cudzí of tisíci) and Šrámeková, Kultúra slova 57(5), 2023 (dvojstý, dvestý,
    dvojtisíci, dvetisíci, trojstý, štvorstý, trojtisíci, štvortisíci)."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "sk", form=form, **options)]

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#757: the ordinal «tisíca» before a noun reads as the cardinal 1000")
    def test_the_feminine_ordinal_of_1000_before_a_noun(self):
        # Morfológia slovenského jazyka (1966), p. 333: «tretia, siedma, ôsma ... tisíca čiastka». Alone, «tisíca» is
        # the genitive of «tisíc»
        self.assertEqual([(m.text, m.value, m.kind) for m in tag_numbers("tisíca čiastka", "sk")],
                         [("tisíca", "1000", Kind.ORDINAL)])

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers(self.say("0/5")[0], "sk")], [("nula pätín", "0")])

    def test_a_number_below_a_million_is_one_word(self):
        # PSP: «pätnásť, dvadsaťsedem, stojeden, sedemstodvadsať, tisícpäť, sedemtisícdesať»
        self.assertEqual([self.say(n)[0] for n in (15, 27, 101, 720, 1005, 7010)],
                         ["pätnásť", "dvadsaťsedem", "stojeden", "sedemstodvadsať", "tisícpäť", "sedemtisícdesať"])

    def test_the_variant_separates_the_groups(self):
        # PSP: «7 283 – sedemtisíc dvesto osemdesiattri, 15 348 848 – pätnásť miliónov tristoštyridsaťosemtisíc osemsto
        # štyridsaťosem»
        self.assertEqual(self.say(7283), ["sedemtisícdvestoosemdesiattri", "sedemtisíc dvesto osemdesiattri"])
        self.assertEqual(self.say(15348848)[1], "pätnásť miliónov tristoštyridsaťosemtisíc osemsto štyridsaťosem")

    def test_0_to_10(self):
        self.assertEqual([self.say(n)[0] for n in range(11)],
                         ["nula", "jeden", "dva", "tri", "štyri", "päť", "šesť", "sedem", "osem", "deväť", "desať"])

    def test_the_hundreds_and_thousands(self):
        # PSP: «dvesto, sedemsto, tritisíc, dvadsaťsedemtisíc, stoosemdesiatdvatisíc», «tisícpäť», «dvetisícdruhý»
        self.assertEqual([self.say(n)[0] for n in (200, 700, 1000, 2000, 3000, 27000, 182000)],
                         ["dvesto", "sedemsto", "tisíc", "dvetisíc", "tritisíc", "dvadsaťsedemtisíc",
                          "stoosemdesiatdvatisíc"])

    def test_the_scale_words_agree_with_the_count(self):
        # MSJ p. 329: «jeden milión, dva/tri/štyri milióny», «desať miliónov»; PSP: «štyri milióny, päť miliónov, tri
        # miliardy, sedem biliónov»
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 6, 4 * 10 ** 6, 5 * 10 ** 6, 10 ** 7, 3 * 10 ** 9,
                                                    7 * 10 ** 12)],
                         ["jeden milión", "dva milióny", "štyri milióny", "päť miliónov", "desať miliónov",
                          "tri miliardy", "sedem biliónov"])

    def test_the_gender_changes_1_and_2(self):
        # CLDR sk: «1: jedna;», «2: dve;», «1: jedno;», «2: dve;»
        self.assertEqual([self.say(n, gender=g)[0] for g in ("masculine", "feminine", "neuter") for n in (1, 2)],
                         ["jeden", "dva", "jedna", "dve", "jedno", "dve"])

    def test_the_ordinals(self):
        # MSJ p. 342: «prvý, druhý, tretí, štvrtý», «piaty, šiesty, siedmy, ôsmy, deviaty, desiaty, dvadsiaty», «stý»,
        # «1000. — tisíci», «nultý, miliónty, miliardtý»
        self.assertEqual([self.ordinal(n)[0] for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20)],
                         ["prvý", "druhý", "tretí", "štvrtý", "piaty", "šiesty", "siedmy", "ôsmy", "deviaty", "desiaty",
                          "dvadsiaty"])
        self.assertEqual([self.ordinal(n)[0] for n in (0, 100, 1000, 10 ** 6, 10 ** 9)],
                         ["nultý", "stý", "tisíci", "miliónty", "miliardtý"])

    def test_the_codified_ordinal_of_200_and_2000_comes_first(self):
        # Šrámeková 2023, p. 269: «dvojstý (kodifikované) – dvestý (nekodifikované)», «dvojtisíci (kodifikované) –
        # dvetisíci (nekodifikované)»; p. 270: «dvojstý, dvojstého»
        self.assertEqual(self.ordinal(200), ["dvojstý", "dvestý"])
        self.assertEqual(self.ordinal(2000), ["dvojtisíci", "dvetisíci"])

    def test_the_ordinals_of_300_400_3000_and_4000_follow_ondrus(self):
        # Šrámeková 2023, p. 270, on Ondrus 1969: «trojstý, štvorstý, dvojtisíci, trojtisíci, štvortisíci»;
        # p. 282: «trojstý – *tristý, štvorstý – *štyristý, trojtisíci – *tritisíci»
        self.assertEqual([self.ordinal(n) for n in (300, 400, 3000, 4000)],
                         [["trojstý", "tristý"], ["štvorstý", "štyristý"], ["trojtisíci", "tritisíci"],
                          ["štvortisíci", "štyritisíci"]])

    def test_the_compound_ordinals(self):
        # PSP: «stodvadsiaty štvrtý účastník», «stoprvý, dvetisícdruhý»
        self.assertEqual([self.ordinal(n)[0] for n in (124, 101, 2002)],
                         ["stodvadsiaty štvrtý", "stoprvý", "dvetisícdruhý"])

    def test_the_ordinal_genders(self):
        # MSJ p. 342: «príponou -ý, -á, -é»; CLDR sk: «3: tretia;», «3: tretie;»
        self.assertEqual(self.ordinal(1, gender="feminine") + self.ordinal(1, gender="neuter"), ["prvá", "prvé"])
        self.assertEqual(self.ordinal(3, gender="feminine") + self.ordinal(3, gender="neuter"), ["tretia", "tretie"])
        # MSJ p. 342: «(pri číslovke tisíci príponou -i, -a, -e)»; p. 226: «rýdzi — … — rýdza — rýdzu — rýdze»
        self.assertEqual(self.ordinal(1000, gender="feminine") + self.ordinal(1000, gender="neuter"), ["tisíca", "tisíce"])

    def test_the_fractions(self):
        # PSP p. 66: «1/3 , 2/5 (jedna tretina, dve pätiny)»; MSJ p. 316: «dve šestiny a tri šestiny je päť šestín»
        self.assertEqual([self.say(f)[0] for f in ("1/3", "2/5", "2/6", "5/6")],
                         ["jedna tretina", "dve pätiny", "dve šestiny", "päť šestín"])

    def test_a_denominator_with_no_word_is_refused(self):
        for fraction in ("1/11", "1/20", "1/200", "2/2", "5/2"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "sk")

    def test_the_minus_word(self):
        # CLDR sk: «-x: mínus >>;»
        self.assertEqual(self.say(-5)[0], "mínus päť")

    def test_every_spelling_reads_back(self):
        values = list(range(1001)) + [10 ** 5, 123456, 10 ** 6, 3500000, 10 ** 9, 21 * 10 ** 6, 999999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 17), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for gender in (None, "masculine", "feminine", "neuter"):
                for value in values:
                    for text in self.say(value, form, gender=gender):
                        read = ("dvojtisíca", "dvojtisíce", "trojtisíca", "trojtisíce", "štvortisíca", "štvortisíce")
                        if text.endswith(("tisíca", "tisíce")) and not text.endswith(read) and kind == Kind.ORDINAL:
                            continue  # #757, the xfail above
                        if [(m.text, m.value, m.kind) for m in tag_numbers(text, "sk")] != [(text, str(value), kind)]:
                            failures.append((form.value, gender, value, text))
        self.assertEqual(failures[:5], [])


class TestHungarian(unittest.TestCase):
    """Hungarian (hu). The values are typed by hand from A magyar helyesírás szabályai, 12th ed., 2015 (AkH), saved in
    Papers/Languages/Uralic/Hungarian/; the online edition prints the point number and no page. Point 291:
    tizennégy, nyolcszázkilencvenhat, ezerhétszázhetvenkettő, ötvenháromezer, hatvankétmillió,
    nyolcszázkilencvenhatodik, hatmilliomodik, kétezer-egy, háromezer-tizenhat, negyvenhétezer-ötszázhatvanhárom,
    hétmillió-négyszázkilencvenezer-ötszázharminc, négyezer-hatszázötödik, kétezertizennégy (a year). Point 293: egy negyed, két harmad,
    harmincnyolc egész egy tized. English Wiktionary, Hungarian entries «második» (tizenkettedik, huszonkettedik,
    ezerkettedik, mínusz kettedik), «fél» (half, 1/2), «század» (1/100)."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "hu", form=form, **options)]

    def ordinal(self, value) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers(self.say("0/5")[0], "hu")], [("nulla ötöd", "0")])

    def test_the_ordinal_of_0_reads_back(self):
        self.assertEqual([(m.text, m.value, m.kind) for m in tag_numbers("nulladik", "hu")], [("nulladik", "0", Kind.ORDINAL)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#237: a hyphen inside a part word splits it")
    def test_a_part_word_with_a_hyphen_reads_back(self):
        # the writer refuses 1/4605 until the reader reads «négyezer-hatszázötöd»; AkH 291: «négyezer-hatszázötödik»
        self.assertEqual([(m.text, m.value) for m in tag_numbers("egy négyezer-hatszázötöd", "hu")],
                         [("egy négyezer-hatszázötöd", "1/4605")])

    def test_a_count_of_1000_or_more_before_a_part_word_reads_back(self):
        self.assertEqual([(m.text, m.value) for m in tag_numbers(self.say("1001/3")[0], "hu")],
                         [("ezeregy harmad", "1001/3")])

    def test_the_decimals_as_one_number_read_back(self):
        text = self.say("1234.568", decimals="number")[0]
        self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "hu")], [(text, "1234.568")])

    def test_up_to_2000_a_number_is_one_word(self):
        # AkH 291: «tizennégy, nyolcszázkilencvenhat, ezerhétszázhetvenkettő»
        self.assertEqual([self.say(n)[0] for n in (14, 896, 1772)],
                         ["tizennégy", "nyolcszázkilencvenhat", "ezerhétszázhetvenkettő"])

    def test_round_thousands_and_millions_are_one_word(self):
        # AkH 291: «ötvenháromezer, hatvankétmillió»
        self.assertEqual([self.say(n)[0] for n in (53000, 62000000)], ["ötvenháromezer", "hatvankétmillió"])

    def test_above_2000_a_hyphen_separates_the_groups(self):
        # AkH 291: «kétezer-egy háromezer-tizenhat negyvenhétezer-ötszázhatvanhárom
        # hétmillió-négyszázkilencvenezer-ötszázharminc»
        self.assertEqual([self.say(n)[0] for n in (2001, 3016, 47563, 7490530)],
                         ["kétezer-egy", "háromezer-tizenhat", "negyvenhétezer-ötszázhatvanhárom",
                          "hétmillió-négyszázkilencvenezer-ötszázharminc"])

    def test_a_year_above_2000_is_one_word(self):
        # AkH 291: «Kétezren felül (kivéve az évszámokat)», «de: kétezertizennégy májusában»
        year = {"form": SpokenForm.YEAR}
        self.assertEqual([self.say(n, **year) for n in (2014, 2026, 1999, 2000)],
                         [["kétezertizennégy"], ["kétezerhuszonhat"], ["ezerkilencszázkilencvenkilenc"], ["kétezer"]])
        self.assertEqual(self.say(2026), ["kétezer-huszonhat"])

    def test_every_year_to_9999_reads_back(self):
        failures = []
        for value in range(1, 10000):
            for text in self.say(value, SpokenForm.YEAR):
                if [(m.text, m.value) for m in tag_numbers(text, "hu")] != [(text, str(value))]:
                    failures.append((value, text))
        self.assertEqual(failures[:5], [])
        # «kétezres» (of the 2000s) is an adjective, not a year
        self.assertEqual(tag_numbers("a kétezres évek", "hu"), [])
        self.assertEqual([(m.text, m.value) for m in tag_numbers("kétezertizennégy májusában", "hu")],
                         [("kétezertizennégy", "2014")])

    def test_két_is_only_a_count(self):
        # Singer 1882, p. 29, footnote: «Kettő if standing by itself, and két if followed by a substantive»
        self.assertEqual([self.say(n) for n in (2, 22)], [["kettő"], ["huszonkettő"]])
        # AkH 293: «két harmad»
        self.assertEqual([self.say(v)[0] for v in ("2/3", "22.2")], ["két harmad", "huszonkét egész két tized"])
        self.assertEqual(self.say("2.25", decimals="digits"), ["két egész kettő öt"])
        self.assertEqual(self.say("2.002", decimals="digits"), ["két egész nulla nulla kettő"])
        self.assertEqual(self.say("22.2", decimals="digits"), ["huszonkét egész kettő"])

    def test_the_ordinals(self):
        # AkH 291: «nyolcszázkilencvenhatodik, hatmilliomodik», «négyezer-hatszázötödik»
        self.assertEqual([self.ordinal(n)[0] for n in (896, 6000000, 4605)],
                         ["nyolcszázkilencvenhatodik", "hatmilliomodik", "négyezer-hatszázötödik"])

    def test_kettedik_in_compounds_and_negatives(self):
        # Wiktionary «második»: «tizenkettedik, huszonkettedik, ezerkettedik», «mínusz kettedik»
        self.assertEqual([self.ordinal(n)[0] for n in (2, 12, 22, 1002, -2)],
                         ["második", "tizenkettedik", "huszonkettedik", "ezerkettedik", "mínusz kettedik"])

    def test_the_fractions(self):
        # AkH 293: «egy negyed, két harmad»; Wiktionary «fél»: «half (1/2)»; «század»: «one hundredth (1/100)»
        self.assertEqual([self.say(f)[0] for f in ("1/4", "2/3", "1/2", "1/100")],
                         ["egy negyed", "két harmad", "fél", "egy század"])

    def test_the_odd_halves(self):
        # Wiktionary «másfél»: "one and a half"; Beszéd és szöveg 2024: «összesen kettő és fél», «négy és fél órát»
        self.assertEqual([self.say(f)[0] for f in ("3/2", "5/2", "7/2", "9/2", "199/2", "-3/2", "-5/2")],
                         ["másfél", "kettő és fél", "három és fél", "négy és fél", "kilencvenkilenc és fél",
                          "mínusz másfél", "mínusz kettő és fél"])
        self.assertIn("kettő és fél", self.say("2.5"))
        self.assertIn("másfél", self.say("1.5"))

    def test_the_odd_halves_of_a_large_whole(self):
        # SILVER: the pattern «négy és fél» (Beszéd és szöveg 2024) with a whole part of any size; typed by hand
        self.assertEqual([self.say(f)[0] for f in (
            "201/2", "1001/2", "1000000000001/2", "-201/2", "-1001/2", "-1000000000001/2", "2000001/2", "999999999999999999/2")],
            ["száz és fél", "ötszáz és fél", "ötszázmilliárd és fél", "mínusz száz és fél", "mínusz ötszáz és fél",
             "mínusz ötszázmilliárd és fél", "egymillió és fél",
             "négyszázkilencvenkilencbilliárd-kilencszázkilencvenkilencbillió-kilencszázkilencvenkilencmilliárd-"
             "kilencszázkilencvenkilencmillió-kilencszázkilencvenkilencezer-kilencszázkilencvenkilenc és fél"])

    def test_the_odd_halves_of_a_large_whole_read_back(self):
        for fraction, value in (("201/2", "100.5"), ("1001/2", "500.5"), ("1000000000001/2", "500000000000.5"),
                                ("-201/2", "-100.5"), ("-1000000000001/2", "-500000000000.5"),
                                ("999999999999999999/2", "499999999999999999.5")):
            self.assertEqual([m.value for m in tag_numbers(self.say(fraction)[0], "hu")], [value])

    def test_the_odd_halves_read_back(self):
        for fraction, value in (("3/2", "1.5"), ("5/2", "2.5"), ("7/2", "3.5"), ("199/2", "99.5"), ("-5/2", "-2.5")):
            self.assertEqual([m.value for m in tag_numbers(self.say(fraction)[0], "hu")], [value])
        for text, value in (("két és fél", "2.5"), ("másfél", "1.5"), ("három és fél", "3.5")):
            self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "hu")], [(text, value)])

    def test_a_denominator_with_no_word_is_refused(self):
        # «fél» is the only part word of 2; a hyphen group inside a part word does not read back (#237)
        for fraction in ("2/2", "4/2", "202/2", "1/4605", "1/1001000000", "1/1500000"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "hu")

    def test_the_ordinal_of_0(self):
        # Wiktionary, Module:number list/data/hu, numbers[0]: ordinal = "nulladik"
        self.assertEqual(self.ordinal(0), ["nulladik"])
        self.assertEqual(self.ordinal(10), ["tizedik"])

    def test_the_ordinals_of_the_scale_words(self):
        # Wiktionary, Module:number list/data/hu: ordinal = "milliárdodik" (10^9), "billiomodik" (10^12),
        # "billiárdodik" (10^15); the count stands before the scale word, as in AkH 291 «hatmilliomodik»
        self.assertEqual([self.ordinal(n)[0] for n in (10 ** 9, 10 ** 12, 10 ** 15, 2 * 10 ** 9, 6 * 10 ** 12, 10 ** 10)],
                         ["egymilliárdodik", "egybilliomodik", "egybilliárdodik", "kétmilliárdodik", "hatbilliomodik",
                          "tízmilliárdodik"])

    def test_an_ordinal_with_a_rest_after_a_scale_word_takes_a_hyphen(self):
        # AkH 291: «hétmillió-négyszázkilencvenezer-ötszázharminc», «négyezer-hatszázötödik» (SILVER above 10^9)
        self.assertEqual([self.ordinal(n)[0] for n in (10 ** 9 + 1, 10 ** 9 + 10 ** 6, 3 * 10 ** 9 + 5)],
                         ["egymilliárd-egyedik", "egymilliárd-egymilliomodik", "hárommilliárd-ötödik"])
        self.assertEqual(self.ordinal(999999999999999999)[0], "kilencszázkilencvenkilencbilliárd-"
                         "kilencszázkilencvenkilencbillió-kilencszázkilencvenkilencmilliárd-kilencszázkilencvenkilencmillió-"
                         "kilencszázkilencvenkilencezer-kilencszázkilencvenkilencedik")

    def test_the_part_words_above_10(self):
        # Wiktionary, Module:number list/data/hu, fractional: 11 «tizenegyed», 12 «tizenketted», 20 «huszad»,
        # 21 «huszonegyed», 30 «harmincad», 90 «kilencvened», 200 «kétszázad», 2000 «kétezred»;
        # AkH 12 point 27: «huszad»
        self.assertEqual([self.say(f)[0] for f in ("1/11", "1/12", "1/20", "1/21", "1/30", "1/90", "1/200", "1/2000")],
                         ["egy tizenegyed", "egy tizenketted", "egy huszad", "egy huszonegyed", "egy harmincad",
                          "egy kilencvened", "egy kétszázad", "egy kétezred"])
        self.assertEqual(self.say("2/11"), ["két tizenegyed"])

    def test_the_part_words_of_the_scale_words(self):
        # Wiktionary, Module:number list/data/hu, fractional: 10000 «tízezred», 100000 «százezred», 10^6 «milliomod»,
        # 10^9 «milliárdod», 10^12 «billiomod», 10^15 «billiárdod»
        self.assertEqual([self.say(f)[0] for f in ("1/10000", "1/100000", "1/1000000", "1/1000000000", "1/1000000000000",
                                                     "1/1000000000000000")],
                         ["egy tízezred", "egy százezred", "egy milliomod", "egy milliárdod", "egy billiomod",
                          "egy billiárdod"])

    def test_a_part_word_of_a_compound_denominator(self):
        # SILVER: the ordinal with no -ik; AkH 291 «nyolcszázkilencvenhatodik»
        self.assertEqual([self.say(f)[0] for f in ("1/101", "1/231", "1/1001", "3/896")],
                         ["egy százegyed", "egy kétszázharmincegyed", "egy ezeregyed", "három nyolcszázkilencvenhatod"])

    def test_the_decimals_over_a_large_power_of_ten(self):
        # AkH 274: «egy egész huszonhárom század»; Module fractional: 10000 «tízezred», 100000 «százezred»
        self.assertEqual(self.say("0.00001")[0], "nulla egész egy százezred")
        self.assertEqual(self.say("3.0001", places=4)[0], "három egész egy tízezred")
        self.assertEqual(self.say("0.000001")[0], "nulla egész egy milliomod")

    def test_the_decimal(self):
        # AkH 293: «harmincnyolc egész egy tized»
        self.assertEqual(self.say("38.1")[0], "harmincnyolc egész egy tized")
        # AkH 274: «38,6 (= harmincnyolc egész hat tized); 1,23 (= egy egész huszonhárom század)»
        self.assertEqual([self.say(v)[0] for v in ("38.6", "1.23")], ["harmincnyolc egész hat tized", "egy egész huszonhárom század"])

    def test_every_spelling_reads_back(self):
        values = list(range(1, 1001)) + [2001, 10 ** 5, 123456, 10 ** 6, 1001500, 3500000, 21 * 10 ** 6, 999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 9), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for value in values:
                for text in self.say(value, form):
                    if [(m.text, m.value, m.kind) for m in tag_numbers(text, "hu")] != [(text, str(value), kind)]:
                        failures.append((form.value, value, text))
        big = random.Random(7).sample(range(10 ** 9, 10 ** 18), 100)
        for value in big:
            for text in self.say(value):
                if [(m.text, m.value) for m in tag_numbers(text, "hu")] != [(text, str(value))]:
                    failures.append(("cardinal", value, text))
        self.assertEqual(failures[:5], [])

    def test_the_big_ordinals_and_the_part_words_read_back(self):
        failures = []
        ordinals = [0, *(m * 10 ** e for e in (9, 10, 11, 12, 13, 14, 15, 16, 17) for m in (1, 2, 5)), 10 ** 9 + 1,
                    10 ** 12 + 10 ** 6, 999999999999999999]
        for value in ordinals:
            for text in self.ordinal(value):
                if [(m.text, m.value, m.kind) for m in tag_numbers(text, "hu")] != [(text, str(value), Kind.ORDINAL)]:
                    failures.append(("ordinal", value, text))
        for denominator in [*range(3, 260), 999, 1000, 1001, 1999, 2000, 3000, 10000, 20000, 100000, 10 ** 6, 3 * 10 ** 7,
                            10 ** 9, 10 ** 12, 10 ** 15]:
            for numerator in (1, 3):
                value = f"{numerator}/{denominator}"
                for text in self.say(value):
                    if [(m.text, Fraction(m.value)) for m in tag_numbers(text, "hu")] != [(text, Fraction(value))]:
                        failures.append((value, text))
        for value in ("0.00001", "0.000001", "0.0000001", "3.0001", "2.00001"):
            for text in self.say(value, places=7)[:1]:
                if [(m.text, Fraction(m.value)) for m in tag_numbers(text, "hu")] != [(text, Fraction(value))]:
                    failures.append((value, text))
        self.assertEqual(failures[:5], [])

    def test_a_denominator_word_reads_in_a_sentence(self):
        # Module fractional: «harmincad», «tizenegyed»; no 1/1 reading of the name «Egyed»
        self.assertEqual([(m.text, m.value) for m in tag_numbers("Egy harmincad része elveszett.", "hu")],
                         [("Egy harmincad", "1/30")])
        self.assertEqual([(m.text, m.value) for m in tag_numbers("Három tizenegyed rész.", "hu")], [("Három tizenegyed", "3/11")])
        self.assertEqual(tag_numbers("Egyed Péter megérkezett.", "hu"), [])
        self.assertEqual([(m.text, m.value) for m in tag_numbers("egy huszonegyed", "hu")], [("egy huszonegyed", "1/21")])

    def test_the_noun_egyed_is_no_part_word(self):
        # «egyed» (individual) and «ketted» read only inside «huszonegyed», «huszonketted»: the spans and scores of
        # the reader before the part-word stems
        for text, span, value, score in (("A populációban két egyed maradt.", "két", "2", 1.0),
                                         ("Egy egyed sem maradt életben.", "Egy", "1", 0.3)):
            self.assertEqual([(m.text, m.value, m.confidence) for m in tag_numbers(text, "hu")], [(span, value, score)])


class TestFinnish(unittest.TestCase):
    """Finnish (fi). The values are typed by hand from Kotus, Kielitoimiston ohjepankki, saved in
    Papers/Languages/Uralic/Finnish/; the web pages print the section heading and no page. «Luvut ja numerot:
    peruslukujen taivuttaminen», Tiesitkö?: kaksikymmentäkuusi, viisisataaviisi. «Luvut ja numerot: pitkät luvut ääneen
    luettaessa», Koko ohje: kaksikymmentäyhdeksäntuhatta sataviisikymmentäkolme(en), kolmetuhatta
    neljäsataa(kuudessakymmenessä), kolmastuhannes neljässadas, kolmeatuhattakuutta. «Luvut ja numerot: järjestysluvut»:
    toinen, neljäskymmeneskuudes, sadaskolmaskymmeneskolmas, neljäs, kolmastoista, yhdestoista, ensimmäinen,
    kahdeskymmenesensimmäinen ~ kahdeskymmenesyhdes, kolmaskymmenestoinen ~ kolmaskymmeneskahdes. «Luvut ja numerot:
    murtoluvut», Ohje lyhyesti: puoli, kolme neljäsosaa. «Luvut ja numerot: desimaaliluvut», Koko ohje: 18,4:ään
    [kahdeksaantoista pilkku neljään]. English Wikipedia, «Finnish numerals»: kolmekymmentäkaksi miljoonaa
    viisisataakolmekymmentäneljätuhatta seitsemänsataaviisikymmentäkuusi and its ordinal."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "fi", form=form, **options)]

    def ordinal(self, value) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def read(self, text) -> list[tuple]:
        return [(m.text, m.value) for m in tag_numbers(text, "fi")]

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual(self.read(self.say("0/5")[0]), [("nolla viidesosaa", "0")])

    def test_below_a_thousand_a_number_is_one_word(self):
        # Kotus, peruslukujen taivuttaminen, Tiesitkö?: «kaksikymmentäkuusi (26) viisisataaviisi (505)»
        self.assertEqual([self.say(n) for n in (26, 505)], [["kaksikymmentäkuusi"], ["viisisataaviisi"]])

    def test_a_space_follows_the_thousands(self):
        # Kotus, pitkät luvut: «kaksikymmentäyhdeksäntuhatta sataviisikymmentäkolmeen», «kolmetuhatta neljäsataa…»;
        # «3 006:ta [kolmeatuhattakuutta]» writes one word, the variant
        self.assertEqual(self.say(29153)[0], "kaksikymmentäyhdeksäntuhatta sataviisikymmentäkolme")
        self.assertEqual(self.say(3400)[0], "kolmetuhatta neljäsataa")
        self.assertEqual(self.say(3006), ["kolmetuhatta kuusi", "kolmetuhattakuusi"])
        # the sources conflict for a rest of one word: Kotus prints 3006 solid, the spaced «tuhat yksi» rests on the
        # Wiktionary module alone (make_first_decade); the space stays first, as on dev
        self.assertEqual(self.say(1001), ["tuhat yksi", "tuhatyksi"])

    def test_millions_are_separate_words(self):
        # Wikipedia, «Finnish numerals»: «kolme-kymmentä-kaksi miljoonaa viisi-sataa-kolme-kymmentä-neljä-tuhatta
        # seitsemän-sataa-viisi-kymmentä-kuusi» (no dashes); Kotus: «yli viisi miljoonaa»
        self.assertEqual(self.say(32534756)[0], "kolmekymmentäkaksi miljoonaa viisisataakolmekymmentäneljätuhatta "
                                                "seitsemänsataaviisikymmentäkuusi")
        self.assertEqual(self.say(5000000), ["viisi miljoonaa"])

    def test_the_ordinals(self):
        # Kotus, järjestysluvut: «2. [toinen]», «46. [neljäskymmeneskuudes]», «133. [sadaskolmaskymmeneskolmas]»,
        # «4:s [neljäs]», «13:s [kolmastoista]», «11:s. [yhdestoista]», «1:nen [ensimmäinen]»
        self.assertEqual([self.ordinal(n)[0] for n in (2, 46, 133, 4, 13, 11, 1)],
                         ["toinen", "neljäskymmeneskuudes", "sadaskolmaskymmeneskolmas", "neljäs", "kolmastoista",
                          "yhdestoista", "ensimmäinen"])
        # Kotus, pitkät luvut: «3 400. [kolmastuhannes neljässadas]»
        self.assertEqual(self.ordinal(3400)[0], "kolmastuhannes neljässadas")

    def test_yhdes_and_kahdes_are_variants(self):
        # Kotus, järjestysluvut: «kahdeskymmenesyhdes, kolmaskymmeneskahdes, mutta tavallisempia ovat kuitenkin
        # vaihtoehdot kahdeskymmenesensimmäinen, kolmaskymmenestoinen»
        self.assertEqual(self.ordinal(21), ["kahdeskymmenesensimmäinen", "kahdeskymmenesyhdes"])
        self.assertEqual(self.ordinal(32), ["kolmaskymmenestoinen", "kolmaskymmeneskahdes"])

    def test_a_long_ordinal(self):
        # Wikipedia, «Finnish numerals»: «kolmas-kymmenes-kahdes miljoonas viides-sadas-kolmas-kymmenes-neljäs-tuhannes
        # seitsemäs-sadas-viides-kymmenes-kuudes» (no dashes)
        self.assertEqual(self.ordinal(32534756)[0], "kolmaskymmeneskahdes miljoonas viidessadaskolmaskymmenesneljästuhannes "
                                                    "seitsemässadasviideskymmeneskuudes")

    def test_the_fractions(self):
        # Kotus, murtoluvut: «Murtoluku ½ luetaan tavallisesti sanana puoli», «kolme neljännestä ~ kolme neljäsosaa»
        self.assertEqual([self.say(f)[0] for f in ("1/2", "3/4")], ["puoli", "kolme neljäsosaa"])

    def test_a_denominator_with_no_word_is_refused(self):
        # no saved text prints a part word for these; an even n/2 is a whole number
        for fraction in ("1/21", "1/22", "1/31", "1/92", "1/101", "1/200", "1/10000", "1/1000000000000", "2/2", "4/2"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "fi")

    def test_the_odd_halves(self):
        # Kotus, numeroina vai kirjoitettuina sanoina: «kaksi ja puoli senttimetriä»; Kotus, peruslukujen taivuttaminen:
        # «puolitoista»; the whole part of n/2 is (n - 1) / 2
        self.assertEqual(self.say("3/2"), ["puolitoista", "yksi ja puoli"])
        self.assertEqual([self.say(f) for f in ("5/2", "7/2", "-5/2", "41/2", "2001/2")],
                         [["kaksi ja puoli"], ["kolme ja puoli"], ["miinus kaksi ja puoli"], ["kaksikymmentä ja puoli"],
                          ["tuhat ja puoli"]])
        self.assertEqual(self.say("-3/2"), ["miinus puolitoista"])

    def test_part_words_of_eleven_to_nineteen(self):
        # Wiktionary: «yhdestoistaosa» ("one of eleven equal parts"), «kahdestoistaosa», «kuudestoistaosa»; a count above 1
        # takes the partitive: Kotus, murtoluvut, «kolme neljäsosaa»
        self.assertEqual([self.say(f)[0] for f in ("1/11", "2/11", "1/12", "7/12", "1/13", "4/15", "5/16", "9/19")],
                         ["yksi yhdestoistaosa", "kaksi yhdestoistaosaa", "yksi kahdestoistaosa",
                          "seitsemän kahdestoistaosaa", "yksi kolmastoistaosa", "neljä viidestoistaosaa",
                          "viisi kuudestoistaosaa", "yhdeksän yhdeksästoistaosaa"])

    def test_part_words_from_twenty_on_are_the_ordinal_and_osa(self):
        # Kotus, järjestysluvut: «46. [neljäskymmeneskuudes]»; the part word is the ordinal and «osa» (Kotus, murtoluvut)
        self.assertEqual([self.say(f)[0] for f in ("1/20", "1/23", "3/24", "1/25", "7/30", "1/99", "1/1000000",
                                                   "3/1000000000")],
                         ["yksi kahdeskymmenesosa", "yksi kahdeskymmeneskolmasosa", "kolme kahdeskymmenesneljäsosaa",
                          "yksi kahdeskymmenesviidesosa", "seitsemän kolmaskymmenesosaa",
                          "yksi yhdeksäskymmenesyhdeksäsosa", "yksi miljoonasosa", "kolme miljardisosaa"])

    def test_the_scale_word_of_one_stands_alone_first(self):
        # Kotus, numeroina vai kirjoitettuina sanoina: «Toimeentulotukea saavia on jo yli miljoona.»; CLDR RBNF fi writes
        # «yksi miljoona», the variant
        self.assertEqual(self.say(1000000), ["miljoona", "yksi miljoona"])
        self.assertEqual(self.say(1000000000), ["miljardi", "yksi miljardi"])
        self.assertEqual(self.say(1001000), ["miljoona tuhat", "yksi miljoona tuhat"])
        self.assertEqual(self.say(3000000), ["kolme miljoonaa"])

    def test_the_count_of_a_scale_ordinal(self):
        # Wikipedia, «Finnish numerals»: «kolmas-kymmenes-kahdes miljoonas»; Wiktionary, Module:number list/data/fi: the
        # multiplier 2 is «kahdes» and 21 has «ensimmäinen» first (Kotus, järjestysluvut: «tavallisempia ovat kuitenkin
        # vaihtoehdot kahdeskymmenesensimmäinen, kolmaskymmenestoinen»), the variant of the count
        self.assertEqual(self.ordinal(2000), ["kahdestuhannes"])
        self.assertEqual(self.ordinal(12000), ["kahdestoistatuhannes"])
        self.assertEqual(self.ordinal(21000), ["kahdeskymmenesyhdestuhannes", "kahdeskymmenesensimmäinentuhannes"])
        self.assertEqual(self.ordinal(22000000), ["kahdeskymmeneskahdes miljoonas", "kahdeskymmenestoinen miljoonas"])
        self.assertEqual(self.ordinal(101000)[0], "sadasyhdestuhannes")

    def test_a_decimal_has_no_ordinal(self):
        # 1e-10 is no digit string; its digit string 0.0000000001 is no whole number, so the writer refuses it
        with self.assertRaises(writer_module.UnsupportedFormError):
            spell("0.0000000001", "fi", form=SpokenForm.ORDINAL)
        with self.assertRaises(numtag.InvalidNumberError):
            spell("1e-10", "fi", form=SpokenForm.ORDINAL)
        self.assertEqual(self.ordinal(0), ["nollas"])

    def test_a_fraction_with_a_count_of_a_thousand_reads_back(self):
        self.assertEqual(self.read(self.say("1001/3")[0]), [("tuhat yksi kolmasosaa", "1001/3")])

    def test_the_decimal(self):
        # Kotus, desimaaliluvut: «18,4:ään. [kahdeksaantoista pilkku neljään]», in the nominative
        self.assertEqual(self.say("18.4"), ["kahdeksantoista pilkku neljä"])

    def test_the_minus_word(self):
        # CLDR RBNF fi, %spellout-cardinal «-x: miinus >>;»
        self.assertEqual(self.say(-7), ["miinus seitsemän"])

    def test_number_words_in_sentences(self):
        self.assertEqual(self.read("Hänellä on kaksi miljoonaa euroa ja kolmetuhatta neljäsataa kirjaa."),
                         [("kaksi miljoonaa", "2000000"), ("kolmetuhatta neljäsataa", "3400")])
        self.assertEqual(self.read("Hän tuli maaliin neljäskymmeneskuudes."), [("neljäskymmeneskuudes", "46")])
        self.assertEqual(self.read("Kolme neljäsosaa jäsenistä äänesti."), [("Kolme neljäsosaa", "0.75")])
        self.assertEqual(self.read("Kannatus laski kahdeksantoista pilkku neljä prosenttiin."),
                         [("kahdeksantoista pilkku neljä", "18.4")])

    def test_homographs_get_the_low_score(self):
        # «toinen» is also «other» and «puoli» also «side»: docs/confidence-and-homographs.md gives such a word 0.4
        for sentence, word in (("Joku toinen voi tehdä sen.", "toinen"), ("Se on hyvä puoli asiassa.", "puoli")):
            self.assertEqual([(m.text, m.confidence) for m in tag_numbers(sentence, "fi")], [(word, 0.4)])
        self.assertEqual([m.confidence for m in tag_numbers("kaksi miljoonaa ja neljäskymmeneskuudes", "fi")], [1.0, 1.0])

    def test_every_spelling_reads_back(self):
        values = list(range(0, 1001)) + [2001, 3006, 10 ** 5, 123456, 10 ** 6, 1001500, 3500000, 21 * 10 ** 6, 999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 9), 300)
        failures = []
        for form, kind in ((SpokenForm.CARDINAL, Kind.CARDINAL), (SpokenForm.ORDINAL, Kind.ORDINAL)):
            for value in values:
                for text in self.say(value, form):
                    if [(m.text, m.value, m.kind) for m in tag_numbers(text, "fi")] != [(text, str(value), kind)]:
                        failures.append((form.value, value, text))
        for value in random.Random(7).sample(range(10 ** 9, 10 ** 18), 100):
            for text in self.say(value):
                if self.read(text) != [(text, str(value))]:
                    failures.append(("cardinal", value, text))
        for top in range(1, 30):
            for bottom in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 23, 24, 25, 30, 99, 100, 1000,
                           10 ** 6, 10 ** 9):
                if bottom != 2 or top % 2:
                    text = self.say(f"{top}/{bottom}")[0]
                    if [str(Fraction(m.value)) for m in tag_numbers(text, "fi")] != [str(Fraction(top, bottom))]:
                        failures.append(("fraction", f"{top}/{bottom}", text))
        for value in ("0.5", "3.05", "-2.25", "12.345"):
            for text in self.say(value):
                if self.read(text) != [(text, value)]:
                    failures.append(("decimal", value, text))
        self.assertEqual(failures[:5], [])


class TestEstonian(unittest.TestCase):
    """Estonian (et). The values are typed by hand from the saved EKI texts in Papers/Languages/Uralic/Estonian/.
    Eesti keele käsiraamat (EKK) 2020, O 43, p. 103: kakskümmend viis, kakssada, viissada kakskümmend üks tuhat
    nelisada üheksakümmend kaks, kuus miljonit, kaks miljardit kaheksasada kolmkümmend seitse tuhat, tuhande
    üheksasaja viiekümne üheksas. ÕS 2018: sada kaks, tuhat kakssada, kolmsada üksteist, kolmesaja kümnes, kaks
    kolmandikku. Rehemaa, Arvukirjutus 2020: kahekümne viies, kolmekümnes, kolmeteistkümnes, üks tuhat ükssada
    viiskümmend, kaks viiendikku. EKI teatmik, Arvsõnade käänamine: viie tuhande kolmesaja kaheksakümne neljas, kahe
    tuhande kahekümne neljas."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "et", form=form, **options)]

    def ordinal(self, value) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def read(self, text) -> list[tuple]:
        return [(m.text, m.value) for m in tag_numbers(text, "et")]

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#815: «kahekümne kolmandikku» reads as 20/3")
    def test_a_part_word_of_several_words_reads_back(self):
        # ÕS 2018, «kolmandik»: «Seitseteist kahekümne kolmandikku»
        self.assertEqual(self.read("Seitseteist kahekümne kolmandikku"), [("Seitseteist kahekümne kolmandikku", "17/23")])

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual(self.read(self.say("0/3")[0]), [("null kolmandikku", "0")])

    def test_the_ordinal_of_the_scale_words(self):
        # EKK O 43, p. 103: «kolm miljonit kolmemiljones ~ kolme miljones»; Wiktionary «miljon»: «Ordinal : miljones»,
        # «miljard»: «Ordinal : miljardes»; Teatmik: «miljones : miljonendast, miljardes : miljardendale»
        self.assertEqual([self.ordinal(n)[0] for n in (10 ** 6, 3 * 10 ** 6, 10 ** 9, 10 ** 12)],
                         ["miljones", "kolme miljones", "miljardes", "triljones"])
        self.assertEqual(self.ordinal(3 * 10 ** 6), ["kolme miljones", "kolmemiljones"])
        self.assertEqual(self.ordinal(1234567), ["miljoni kahesaja kolmekümne nelja tuhande viiesaja kuuekümne seitsmes"])
        self.assertEqual(self.ordinal(10 ** 15)[0], "kvadriljones")
        self.assertEqual(self.ordinal(10 ** 18 - 1)[0], "üheksasaja üheksakümne üheksa kvadriljoni üheksasaja üheksakümne "
                         "üheksa triljoni üheksasaja üheksakümne üheksa miljardi üheksasaja üheksakümne üheksa miljoni "
                         "üheksasaja üheksakümne üheksa tuhande üheksasaja üheksakümne üheksas")

    def test_the_ordinal_stops_at_the_cardinal_maximum(self):
        with self.assertRaises(writer_module.OutOfRangeError):
            spell(str(10 ** 18), "et", form=SpokenForm.ORDINAL)

    def test_the_ordinal_of_zero(self):
        # Wiktionary «null», Estonian numbers box: «Ordinal : nullis»; «nullis» is the inessive of «null» too, so the
        # reader reads it as 0
        self.assertEqual(self.ordinal(0), ["nullis"])
        self.assertEqual(self.read("nullis"), [("nullis", "0")])

    def test_the_ordinal_of_a_round_thousand_has_a_joined_spelling(self):
        # EKK O 43, p. 103: «kaks tuhat kahetuhandes ~ kahe tuhandes»
        self.assertEqual([self.ordinal(n) for n in (2000, 5000, 9000)],
                         [["kahe tuhandes", "kahetuhandes"], ["viie tuhandes", "viietuhandes"],
                          ["üheksa tuhandes", "üheksatuhandes"]])
        self.assertEqual(self.ordinal(2002), ["kahe tuhande teine"])
        self.assertEqual(self.ordinal(20000), ["kahekümne tuhandes"])

    def test_a_million_has_a_bare_spelling(self):
        # Arvukirjutus p. 11: «miljon ehk 10^6»; p. 43: «ühe miljoni»; CLDR RBNF et: «1000000: << miljon[ >>];»
        self.assertEqual(self.say(10 ** 6), ["üks miljon", "miljon"])
        self.assertEqual(self.say(10 ** 9), ["üks miljard", "miljard"])
        self.assertEqual(self.say(2 * 10 ** 6), ["kaks miljonit"])
        self.assertEqual(self.say(1001000), ["üks miljon tuhat", "üks miljon üks tuhat", "miljon tuhat"])

    def test_the_count_stays_apart_after_kymmend_and_sada(self):
        # EKK O 43: «nelikümmend kolm, viis tuhat, kuus miljonit», «kakssada, üheksasada»; ÕS: «Kakskümmend üks»
        self.assertEqual([self.say(n)[0] for n in (21, 43, 5000, 6000000, 200, 900)],
                         ["kakskümmend üks", "nelikümmend kolm", "viis tuhat", "kuus miljonit", "kakssada",
                          "üheksasada"])

    def test_the_teens_are_one_word(self):
        # EKK O 43: «kolmteist, seitseteistkümmend»; ÕS «üksteist»: «Kolmsada üksteist»; Arvukirjutus: «kuusteist»
        self.assertEqual([self.say(n)[0] for n in (13, 16, 311)], ["kolmteist", "kuusteist", "kolmsada üksteist"])

    def test_a_long_number(self):
        # EKK O 43: «viissada kakskümmend üks tuhat nelisada üheksakümmend kaks», «kaks miljardit kaheksasada
        # kolmkümmend seitse tuhat»
        self.assertEqual(self.say(521492)[0], "viissada kakskümmend üks tuhat nelisada üheksakümmend kaks")
        self.assertEqual(self.say(2000837000)[0], "kaks miljardit kaheksasada kolmkümmend seitse tuhat")

    def test_one_hundred_and_one_thousand(self):
        # ÕS «sada»: «Sada kaks»; ÕS «tuhat»: «Tuhat kakssada v 1200», «Sada tuhat v 100 000»; Arvukirjutus, p. 43:
        # «tuhat ~ üks tuhat ükssada viiskümmend eurot»
        self.assertEqual([self.say(n)[0] for n in (102, 1200, 100000)], ["sada kaks", "tuhat kakssada", "sada tuhat"])
        self.assertEqual(self.say(1150), ["tuhat sada viiskümmend", "üks tuhat ükssada viiskümmend"])
        self.assertEqual(self.say(1000), ["tuhat", "üks tuhat"])

    def test_the_scale_words_take_the_partitive_after_a_count(self):
        # CLDR RBNF et: «1000000: << miljon[ >>];», «2000000: << miljonit[ >>];»
        self.assertEqual([self.say(n)[0] for n in (1000000, 2000000, 2000000000, 10 ** 12)],
                         ["üks miljon", "kaks miljonit", "kaks miljardit", "üks triljon"])
        self.assertEqual(self.say(10 ** 15)[0], "üks kvadriljon")

    def test_the_large_scale_words_of_the_short_scale(self):
        # EKI ühendsõnastik 2026, «triljon»: «Arv 10 12 on eesti keeles triljon»; EKSS 2009, «biljard»: «10 15 Soomes,
        # Saksamaal ja Suurbritannias; Eestis kvadriljon»
        self.assertEqual(self.say(10 ** 12), ["üks triljon", "triljon"])
        self.assertEqual(self.say(2500000000000)[0], "kaks triljonit viissada miljardit")
        self.assertEqual(self.say(3 * 10 ** 15)[0], "kolm kvadriljonit")
        self.assertEqual(self.say("1/1000000000000")[0], "üks triljondik")
        for value in (10 ** 9, 10 ** 12, 2 * 10 ** 12, 10 ** 15, 10 ** 18 - 1):
            self.assertEqual(self.say(value, scale="short"), self.say(value))
            for text in self.say(value):
                self.assertNotIn("biljon", text)
                self.assertEqual(self.read(text), [(text, str(value))])

    def test_the_long_scale_writes_biljon(self):
        # EKI ühendsõnastik 2026, «biljon», sense 2: «vananenud (Inglismaal ja Mandri-Euroopas:) miljon miljonit (10 12 )»
        long = {value: self.say(value, scale="long")[0] for value in (10 ** 9, 10 ** 12, 2 * 10 ** 12, 10 ** 15)}
        self.assertEqual(list(long.values()), ["üks miljard", "üks biljon", "kaks biljonit", "tuhat biljonit"])
        self.assertEqual(self.say(10 ** 12, SpokenForm.ORDINAL, scale="long")[0], "biljones")
        for value, text in long.items():
            self.assertEqual([(m.text, m.value) for m in tag_numbers(text, "et", scale="long")], [(text, str(value))])

    def test_the_ordinals(self):
        # Arvukirjutus, p. 20: «kahekümne viies», «kolmekümnes», «kolmeteistkümnes»; EKK O 43: «tuhande üheksasaja
        # viiekümne üheksas»; ÕS «kümnes»: «Kolmesaja kümnes»; ÕS «sajas»: «kahe+sajas»; Teatmik: «teine, viiekümnes»
        self.assertEqual([self.ordinal(n)[0] for n in (25, 30, 13, 1959, 310, 200, 2, 50)],
                         ["kahekümne viies", "kolmekümnes", "kolmeteistkümnes", "tuhande üheksasaja viiekümne üheksas",
                          "kolmesaja kümnes", "kahesajas", "teine", "viiekümnes"])

    def test_the_ordinals_of_the_thousands(self):
        # Teatmik, Tabel 3: «viie tuhande kolmesaja kaheksakümne neljas»; «kahe tuhande kahekümne neljas»; EKK O 43:
        # «kahe tuhandes»
        self.assertEqual([self.ordinal(n)[0] for n in (5384, 2024, 2000)],
                         ["viie tuhande kolmesaja kaheksakümne neljas", "kahe tuhande kahekümne neljas",
                          "kahe tuhandes"])

    def test_the_fractions(self):
        # Arvukirjutus, p. 45: «üks kolmandik»; ÕS «kolmandik»: «kaks kolmandikku»; ÕS «veerand»: «veerand ... neljandik»
        self.assertEqual([self.say(f)[0] for f in ("1/3", "2/3", "3/4", "1/2")],
                         ["üks kolmandik", "kaks kolmandikku", "kolm neljandikku", "pool"])
        self.assertEqual(self.say("3/4")[1], "kolm veerandit")

    def test_the_part_words_from_five_on(self):
        # Arvukirjutus p. 45: «kaks viiendikku, viis kaheteistkümnendikku»; ÕS «üksteist»: «Üheksa üheteistkümnendikku»;
        # ÕS «kümnes»: «üks kümnendik»; ÕS «sajas»: «üks sajandik»; ÕS «sada»: «Sada tuhandikku»; EKK p. 103:
        # «kolmemiljondik ~ kolme miljondik»; Wiktionary «viis»: «Fractional : viiendik»
        self.assertEqual([self.say(f)[0] for f in ("1/5", "2/5", "5/12", "9/11", "1/10", "1/100", "7/1000", "1/1000000")],
                         ["üks viiendik", "kaks viiendikku", "viis kaheteistkümnendikku", "üheksa üheteistkümnendikku",
                          "üks kümnendik", "üks sajandik", "seitse tuhandikku", "üks miljondik"])

    def test_a_part_word_of_a_round_count_is_one_word(self):
        # EKK p. 103: «kahetuhandik ~ kahe tuhandik», «kolmemiljondik ~ kolme miljondik»; SILVER: «kahekümnendik»
        self.assertEqual([self.say(f)[0] for f in ("3/20", "1/300", "7/2000", "1/3000000")],
                         ["kolm kahekümnendikku", "üks kolmesajandik", "seitse kahetuhandikku", "üks kolmemiljondik"])

    def test_a_denominator_with_no_word_is_refused(self):
        # no saved text has a part word for a denominator that ends in 1 or 2, and the reader reads no part word of
        # several words (#815)
        for fraction in ("2/2", "1/21", "1/22", "1/101", "3/25", "1/1001", "1/2000000000000", "1/1234"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "et")

    def test_the_part_words_read_back(self):
        # Arvukirjutus p. 45: «kaks viiendikku, viis kaheteistkümnendikku»; EKK p. 103: «kolmemiljondik»;
        # Wiktionary «kümme»: «Fractional : kümnendik»; EKK p. 103: «kolme miljones»
        self.assertEqual(self.read("Nt üks kolmandik, kaks viiendikku, viis kaheteistkümnendikku."),
                         [("üks kolmandik", "1/3"), ("kaks viiendikku", "0.4"), ("viis kaheteistkümnendikku", "5/12")])
        self.assertEqual(self.read("kümnendik"), [("kümnendik", "0.1")])
        self.assertEqual(self.read("seitse kolmemiljondikku"), [("seitse kolmemiljondikku", "7/3000000")])
        self.assertEqual([(m.text, m.value, m.kind) for m in tag_numbers("kolme miljones", "et")],
                         [("kolme miljones", "3000000", Kind.ORDINAL)])

    def test_the_odd_halves(self):
        # ÕS «pool»: «Kolm ja pool aastat»; EKK p. 423: «murdarv poolteist, nt Ta ostis poolteist kilo banaane»;
        # Wiktionary «poolteist»: «one and a half (1.5)»
        self.assertEqual(self.say("3/2"), ["poolteist", "üks ja pool"])
        self.assertEqual([self.say(f)[0] for f in ("5/2", "7/2", "9/2", "201/2", "-5/2")],
                         ["kaks ja pool", "kolm ja pool", "neli ja pool", "sada ja pool", "miinus kaks ja pool"])
        self.assertEqual(self.say("2000000000001/2")[0], "üks triljon ja pool")
        self.assertEqual(self.say("2.5"), ["kaks koma viis", "kaks ja pool"])
        self.assertEqual(self.say("1.5"), ["üks koma viis", "poolteist"])

    def test_the_decimal_and_the_minus(self):
        # CLDR RBNF et: «x.x: << koma >>;», «-x: miinus >>;»
        self.assertEqual(self.say("2.25"), ["kaks koma kaks viis"])
        self.assertEqual(self.say(-5), ["miinus viis"])

    def test_number_words_in_sentences(self):
        self.assertEqual(self.read("Tal on kaks miljonit eurot ja kakskümmend üks raamatut."),
                         [("kaks miljonit", "2000000"), ("kakskümmend üks", "21")])
        self.assertEqual(self.read("Iga kahekümne viies noor tuli."), [("kahekümne viies", "25")])
        self.assertEqual(self.read("Ta ostis kolm neljandikku kilo."), [("kolm neljandikku", "0.75")])

    def test_homographs_get_the_low_score(self):
        # «teine» is also «other» and «pool» also «side»: docs/confidence-and-homographs.md gives such a word 0.4
        for sentence, word in (("Joku teine voi seda teha.", "teine"), ("See on hea pool asjas.", "pool")):
            self.assertEqual([(m.text, m.confidence) for m in tag_numbers(sentence, "et")], [(word, 0.4)])
        self.assertEqual([m.confidence for m in tag_numbers("kaks miljonit ja kahekümne viies", "et")], [1.0, 1.0])

    def test_every_spelling_reads_back(self):
        values = list(range(0, 1101)) + [2001, 3006, 10 ** 5, 123456, 10 ** 6, 1001500, 3500000, 21 * 10 ** 6, 999999999]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 9), 300)
        failures = []
        for value in values:
            for text in self.say(value):
                if [(m.text, m.value, m.kind) for m in tag_numbers(text, "et")] != [(text, str(value), Kind.CARDINAL)]:
                    failures.append(("cardinal", value, text))
        for value in list(range(1, 1101)) + random.Random(7).sample(range(1101, 10 ** 6), 300) + [999999]:
            for text in self.ordinal(value):
                if [(m.text, m.value, m.kind) for m in tag_numbers(text, "et")] != [(text, str(value), Kind.ORDINAL)]:
                    failures.append(("ordinal", value, text))
        for value in random.Random(7).sample(range(10 ** 9, 10 ** 18), 100):
            for text in self.say(value):
                if self.read(text) != [(text, str(value))]:
                    failures.append(("cardinal", value, text))
        round_ordinals = [k * 10 ** e for e in (6, 9, 12, 15) for k in (1, 2, 3, 9, 10, 99, 999)]
        round_ordinals += random.Random(9).sample(range(10 ** 6, 10 ** 18), 200)
        for value in round_ordinals + [10 ** 18 - 1]:
            for text in self.ordinal(value):
                if [(m.text, m.value, m.kind) for m in tag_numbers(text, "et")] != [(text, str(value), Kind.ORDINAL)]:
                    failures.append(("ordinal", value, text))
        denominators = [3, 4, 5, 9, 10, 11, 12, 19, 20, 30, 90, 100, 200, 900, 1000, 2000, 9000, 10 ** 6, 2 * 10 ** 6,
                        9 * 10 ** 6, 10 ** 9, 5 * 10 ** 9, 10 ** 12]
        for top in list(range(1, 30)) + [101]:
            for bottom in denominators:
                for text in self.say(f"{top}/{bottom}"):
                    if [str(Fraction(m.value)) for m in tag_numbers(text, "et")] != [str(Fraction(top, bottom))]:
                        failures.append(("fraction", f"{top}/{bottom}", text))
        for top in (3, 5, 7, 9, 101, 2001, 2 * 10 ** 12 + 1, 10 ** 17 + 1):
            for text in self.say(f"{top}/2"):
                if [str(Fraction(m.value)) for m in tag_numbers(text, "et")] != [str(Fraction(top, 2))]:
                    failures.append(("half", f"{top}/2", text))
        for value in ("0.5", "1.5", "2.5", "3.05", "-2.25", "12.345"):
            for text in self.say(value):
                if self.read(text) != [(text, value)]:
                    failures.append(("decimal", value, text))
        self.assertEqual(failures[:5], [])


class TestPersian(unittest.TestCase):
    """Persian (fa). The values are typed by hand from the saved texts in Papers/Languages/Iranian/Persian/.
    Farhangestan, Dastur-e khatt-e farsi, rule 10, p. 65-66: بیست و یک, …, هزار و دویست و شصت و سه, بیست و سوم, سی و یکمین,
    سه چهارم, دوپنجم. Mace, Persian Grammar, p. 169-174: hezar o devist o si o panj, panzdahom, do sal o nim.
    CLDR RBNF fa: صد و بیست و سه, یک میلیون, دو هزار میلیارد, منفی پنج, سه ممیز پنج."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "fa", form=form, **options)]

    def ordinal(self, value) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def read(self, text) -> list[tuple]:
        return [(m.text, m.value) for m in tag_numbers(text, "fa")]

    def test_the_ordinal_of_a_round_thousand_reads_back(self):
        # Academy p. 66: «دوهزار و ششصدمین» (-مین after a count of thousands); «دو هزارم» is the fraction 2/1000
        for text, value in (("دو هزارمین", 2000), ("سه هزارمین", 3000), ("پنج هزارمین", 5000)):
            self.assertEqual([(m.text, Fraction(m.value), m.kind) for m in tag_numbers(text, "fa")],
                             [(text, Fraction(value), Kind.ORDINAL)])
        self.assertEqual([(m.text, Fraction(m.value), m.kind) for m in tag_numbers("دو هزارم", "fa")],
                         [("دو هزارم", Fraction(2, 1000), Kind.FRACTION)])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#777: «هزار هزار میلیارد» reads as two numbers")
    def test_a_count_of_thousands_before_the_scale_word_reads_back(self):
        # CLDR RBNF fa: «1000000000000: << هزار میلیارد[ و >>];»
        self.assertEqual(self.read("هزار هزار میلیارد"), [("هزار هزار میلیارد", "1000000000000000")])

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual(self.read(self.say("0/3")[0]), [("صفر سوم", "0")])

    def test_the_ordinal_avvalin_reads_back(self):
        # English Wiktionary, entry «اولین»: adjective «first»
        self.assertEqual(self.read("اولین"), [("اولین", "1")])

    def test_the_half_space_spelling_reads_back(self):
        # Farhangestan, rule 10, p. 65: «یک‌میلیون»; Virastaran: «بیست‌ویکم»
        self.assertEqual(self.read("یک‌میلیون"), [("یک‌میلیون", "1000000")])

    def test_the_ordinal_of_a_round_thousand_takes_the_min_ending(self):
        # Academy p. 66: «دوهزار و ششصدمین» (-مین after a count of thousands); «دو هزارم» is the fraction 2/1000
        self.assertEqual([self.ordinal(n)[0] for n in (2000, 100000, 2000000, 5 * 10 ** 9, 3 * 10 ** 12)],
                         ["دو هزارمین", "صد هزارمین", "دو میلیونم", "پنج میلیاردم", "سه هزار میلیاردم"])
        self.assertEqual(self.ordinal(1000000), ["میلیونم", "میلیونمین"])
        self.assertEqual(self.ordinal(2001), ["دو هزار و یکم", "دو هزار و یکمین"])
        self.assertEqual(self.read("دو هزارمین"), [("دو هزارمین", "2000")])
        self.assertEqual(self.read("دو میلیونم"), [("دو میلیونم", "2000000")])

    def test_the_ordinal_of_zero(self):
        # Persian Wikipedia «صفر»: «اصلی صفر ترتیبی صفرمین»
        self.assertEqual(self.ordinal(0), ["صفرمین", "صفرم"])
        self.assertEqual(self.read("صفرمین"), [("صفرمین", "0")])

    def test_a_trillion_is_a_variant_of_a_thousand_milliards(self):
        # CLDR: «هزار میلیارد»; Persian Wikipedia «عدد»: «(۱ تریلیون = ۱۰ ۱۲ = ۱٬۰۰۰٬۰۰۰٬۰۰۰٬۰۰۰)»
        self.assertEqual(self.say(10 ** 12), ["یک هزار میلیارد", "یک تریلیون"])
        self.assertEqual(self.say(2 * 10 ** 12 + 5), ["دو هزار میلیارد و پنج", "دو تریلیون و پنج"])

    def test_the_part_word_decimal_is_a_variant_that_reads_back(self):
        # CLDR: «x.x: << ممیز >>»; Gama: «پنج و هفتاد و چهار صدم» for 5.74; Faradars: «دو و سی‌وپنج صدم»; Mace p. 174: «do sal o nim»
        self.assertEqual(self.say("5.74"), ["پنج ممیز هفت چهار", "پنج و هفتاد و چهار صدم"])
        self.assertEqual(self.say("3.14"), ["سه ممیز یک چهار", "سه و چهارده صدم"])
        self.assertEqual(self.say("0.001"), ["صفر ممیز صفر صفر یک", "یک هزارم"])
        self.assertEqual(self.say("0.5"), ["صفر ممیز پنج", "پنج دهم", "نیم"])
        self.assertEqual(self.say("1234.5")[-1], "هزار و دویست و سی و چهار و نیم")

    def test_the_part_word_decimal_is_left_out_where_it_would_not_read_back(self):
        # «بیست و پنج دهم» is 25/10: the whole part 20 and the numerator 5 join, as 100 and 5, 200 and 1
        self.assertEqual(self.say("20.5"), ["بیست ممیز پنج", "بیست و نیم"])
        self.assertEqual(self.say("100.05"), ["صد ممیز صفر پنج", "یکصد ممیز صفر پنج"])
        self.assertEqual(self.say("200.1"), ["دویست ممیز یک"])
        self.assertEqual(self.say("1100.99"), ["هزار و صد ممیز نه نه", "یک هزار و یکصد ممیز نه نه"])
        self.assertEqual(self.say("21.5"), ["بیست و یک ممیز پنج", "بیست و یک و پنج دهم", "بیست و یک و نیم"])
        # four decimals and more have no part word that reads back: «دو میلیونم» is an ordinal
        self.assertEqual(self.say("0.000002", places=6), ["صفر ممیز صفر صفر صفر صفر صفر دو"])
        with self.assertRaises(writer_module.UnsupportedFormError):
            spell("20.5", "fa", decimals="fraction")
        # `places` pads no decimals, so 0.5 reads as written; «میلیون و نیم» is 1.5 million
        self.assertEqual(self.say("0.5", places=3), ["صفر ممیز پنج", "پنج دهم"])
        self.assertEqual(self.say("0.100"), ["صفر ممیز یک صفر صفر"])
        self.assertEqual(self.say("1000000.1", places=3), ["یک میلیون ممیز یک", "یک میلیون و یک دهم"])
        self.assertEqual(self.say("1000000.5")[-1], "یک میلیون و پنج دهم")
        self.assertEqual(self.say("0.011", places=1), ["صفر ممیز صفر یک", "یک صدم"])

    def test_the_scientific_form(self):
        # Persian Wikipedia «نماد علمی»: «آ ضربدر ۱۰ به توان ب»; 1.5 x 10^6
        self.assertEqual(self.say(1500000, scientific=True)[0], "یک ممیز پنج ضربدر ده به توان شش")

    def test_the_quadrillion_names_ten_to_the_fifteenth(self):
        # Persian Wikipedia «پتا»: «۱۰^۱۵ که این عدد کادریلیون نام دارد»; the count follows «یک میلیون», «دو میلیون»
        self.assertEqual(self.say(10 ** 15), ["یک کادریلیون"])
        self.assertEqual(self.say(2 * 10 ** 15 + 5), ["دو کادریلیون و پنج"])
        self.assertEqual(self.say(999 * 10 ** 15), ["نهصد و نود و نه کادریلیون"])
        self.assertEqual(self.say(10 ** 15 + 10 ** 12), ["یک کادریلیون و یک هزار میلیارد", "یک کادریلیون و یک تریلیون"])
        self.assertEqual(self.read("یک کادریلیون"), [("یک کادریلیون", "1000000000000000")])
        self.assertEqual(self.read("دو کادریلیون و پنج"), [("دو کادریلیون و پنج", "2000000000000005")])

    def test_the_cardinal_to_ten_to_the_eighteenth_minus_one(self):
        # 999 quadrillion, 999 thousand milliards, 999 milliards, 999 million, 999 thousand and 999
        words = ["نهصد و نود و نه کادریلیون", "نهصد و نود و نه {} ", "نهصد و نود و نه میلیارد", "نهصد و نود و نه میلیون",
                 "نهصد و نود و نه هزار", "نهصد و نود و نه"]
        first = " و ".join(w.format("هزار میلیارد").strip() for w in words)
        second = " و ".join(w.format("تریلیون").strip() for w in words)
        self.assertEqual(self.say(10 ** 18 - 1), [first, second])
        self.assertEqual(self.read(first), [(first, "999999999999999999")])

    def test_the_ordinal_to_ten_to_the_eighteenth_minus_one(self):
        # «میلیونم» (en.wiktionary «میلیونم»), and the ending after the last part
        self.assertEqual(self.ordinal(10 ** 15), ["کادریلیونم", "کادریلیونمین"])
        self.assertEqual(self.ordinal(3 * 10 ** 15), ["سه کادریلیونم", "سه کادریلیونمین"])
        self.assertEqual(self.ordinal(10 ** 15 + 7), ["یک کادریلیون و هفتم", "یک کادریلیون و هفتمین"])
        self.assertEqual(self.ordinal(10 ** 15 + 10 ** 12), ["یک کادریلیون و یک هزار میلیاردم", "یک کادریلیون و یک هزار میلیاردمین"])
        self.assertEqual(self.read("کادریلیونم"), [("کادریلیونم", "1000000000000000")])
        self.assertEqual(self.read("دو کادریلیونمین"), [("دو کادریلیونمین", "2000000000000000")])
        self.assertEqual(tag_numbers("کادریلیونم", "fa")[0].kind, Kind.ORDINAL)

    def test_no_words_name_ten_to_the_eighteenth(self):
        # CLDR RBNF fa has the rule «1000000000000000000: =#,##0=;» and no word rule from there
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(writer_module.OutOfRangeError):
                spell(str(10 ** 18), "fa", form=form)

    def test_the_trilliard_is_no_spelling_of_ten_to_the_fifteenth(self):
        # Persian Wikipedia «تریلیارد»: «یک میلیون بیلیارد یعنی ۱۰ به توان ۲۱»
        self.assertNotIn("تریلیارد", " ".join(self.say(10 ** 15) + self.ordinal(10 ** 15)))
        self.assertEqual(self.read("تریلیارد"), [])

    def test_the_quadrillion_in_the_long_scale_is_ten_to_the_twenty_fourth(self):
        # the table of Persian Wikipedia «نام اعداد بزرگ»: the row of 10^24 names «کادریلیون» in the long scale
        self.assertEqual([m.value for m in tag_numbers("یک کادریلیون", "fa", scale="long")], ["1" + "0" * 24])

    def test_the_parts_are_joined_with_va(self):
        # Academy p. 65: «بیست و یک، نود و پنج، … هزار و دویست و شصت و سه»; Mace p. 171: hezar o devist o si o panj
        self.assertEqual([self.say(n)[0] for n in (21, 95, 1263, 1235)],
                         ["بیست و یک", "نود و پنج", "هزار و دویست و شصت و سه", "هزار و دویست و سی و پنج"])

    def test_the_hundreds_and_the_teens(self):
        # Mace p. 170: devist, pansad; CLDR: «300: سیصد», «600: ششصد»; Wiktionary: شانزده, هفده, هجده
        self.assertEqual([self.say(n)[0] for n in (200, 300, 500, 600, 900, 15, 16, 17, 18, 19)],
                         ["دویست", "سیصد", "پانصد", "ششصد", "نهصد", "پانزده", "شانزده", "هفده", "هجده", "نوزده"])

    def test_the_variant_counts_the_one(self):
        # Academy p. 65: «یکصد و پنجاه و نه»; CLDR: «1000: << هزار[ و >>];»; Mace p. 171: «hezar» alone
        self.assertEqual(self.say(159), ["صد و پنجاه و نه", "یکصد و پنجاه و نه"])
        self.assertEqual(self.say(1000), ["هزار", "یک هزار"])

    def test_the_scale_words_have_a_count(self):
        # CLDR: «1000000: << میلیون[ و >>];», «1000000000000: << هزار میلیارد[ و >>];»
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 9, 2 * 10 ** 12, 10 ** 12 + 1)],
                         ["یک میلیون", "دو میلیارد", "دو هزار میلیارد", "یک هزار میلیارد و یک"])

    def test_the_ordinals(self):
        # Academy p. 66: «بیست و سوم، سی و یکمین»; Mace p. 172: panzdahom, «bist o yekom»; Academy p. 59: «سی‌ام»
        self.assertEqual([self.ordinal(n)[0] for n in (23, 15, 21, 30, 2, 3, 1999)],
                         ["بیست و سوم", "پانزدهم", "بیست و یکم", "سی‌ام", "دوم", "سوم",
                          "هزار و نهصد و نود و نهم"])
        self.assertEqual(self.ordinal(31), ["سی و یکم", "سی و یکمین"])

    def test_the_first_is_avval_and_yekom_inside_a_number(self):
        # Wiktionary «یکم»: «اول ... is the standard word for "first"», «Compound numbers, however, are always formed with یکم»
        self.assertEqual(self.ordinal(1), ["اول", "یکم", "یکمین"])

    def test_the_fractions(self):
        # Academy p. 66: «یک‌چهارم، دوپنجم، چهارششم، هفت‌دهم»; Mace p. 174: «do sal o nim»
        self.assertEqual([self.say(f)[0] for f in ("1/4", "2/5", "4/6", "7/10", "3/4", "1/2", "3/2")],
                         ["یک چهارم", "دو پنجم", "چهار ششم", "هفت دهم", "سه چهارم", "نیم", "یک و نیم"])

    def test_a_denominator_with_no_word_is_refused(self):
        for fraction in ("1/11", "3/20", "1/1"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "fa")

    def test_the_decimal_and_the_minus(self):
        # CLDR: «x.x: << ممیز >>;», «-x: منفی >>;»
        self.assertEqual(self.say("3.5"), ["سه ممیز پنج", "سه و پنج دهم", "سه و نیم"])
        self.assertEqual(self.say(-5), ["منفی پنج"])

    def test_number_words_in_sentences(self):
        self.assertEqual(self.read("بیست و یک کتاب و یک میلیون تومان"),
                         [("بیست و یک", "21"), ("یک میلیون", "1000000")])
        self.assertEqual(self.read("روز سی‌ام"), [("سی‌ام", "30")])

    def test_every_spelling_reads_back(self):
        values = list(range(0, 1301)) + [2000, 3006, 10 ** 5, 123456, 10 ** 6, 1001500, 10 ** 9, 10 ** 12, 10 ** 15 - 1,
                                         10 ** 15, 10 ** 15 + 1, 2 * 10 ** 15, 10 ** 17, 999 * 10 ** 15, 10 ** 18 - 1]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 12), 300)
        values += random.Random(8).sample(range(10 ** 12, 10 ** 15), 100)
        values += random.Random(9).sample(range(10 ** 15, 10 ** 18), 200)
        failures = []
        for value in values:
            for text in self.say(value):
                if [(m.text, m.value, m.kind) for m in tag_numbers(text, "fa")] != [(text, str(value), Kind.CARDINAL)]:
                    failures.append(("cardinal", value, text))
        for value in [*range(0, 2000), 2000, 5000, 12000, 10 ** 5, 10 ** 6, 2 * 10 ** 6, 10 ** 9, 10 ** 12, 3 * 10 ** 12, 10 ** 15 - 1,
                      10 ** 15, 10 ** 15 + 1, 3 * 10 ** 15, 999 * 10 ** 15, 10 ** 18 - 1, *random.Random(10).sample(range(10 ** 15, 10 ** 18), 100)]:
            for text in self.ordinal(value):
                if [(m.text, m.value, m.kind) for m in tag_numbers(text, "fa")] != [(text, str(value), Kind.ORDINAL)]:
                    failures.append(("ordinal", value, text))
        for top in range(1, 30):
            for bottom in (2, 3, 4, 5, 6, 7, 8, 9, 10, 100, 1000):
                for text in self.say(f"{top}/{bottom}"):
                    if [str(Fraction(m.value)) for m in tag_numbers(text, "fa")] != [str(Fraction(top, bottom))]:
                        failures.append(("fraction", f"{top}/{bottom}", text))
        values = ["0.5", "3.05", "-2.25", "12.345", "3.14", "0.001"]
        for whole in (0, 1, 5, 9, 10, 11, 19, 20, 21, 30, 90, 99, 100, 101, 110, 120, 200, 900, 999, 1000, 1001, 1100, 2000,
                      100000, 1100000, 1000000, 5000000, 1000000000, 10 ** 12):
            values += [f"{whole}.{decimals}" for decimals in ("1", "5", "9", "05", "25", "99", "001", "005", "125", "999",
                                                            "100", "500", "010")]
        # the value that the writer shows may be rounded to `places`; half up and half even both count as right
        for value in values:
            for places in (None, 1, 2, 3, 4, 6):
                for sign in ("", "-") if "-" not in value else ("",):
                    number = sign + value
                    exact = Fraction(number)
                    shown = {exact}
                    if places:
                        shown = set()
                        fraction_digits = number.partition(".")[2]
                        zeros = len(fraction_digits) - len(fraction_digits.lstrip("0"))
                        for mode in (ROUND_HALF_UP, ROUND_HALF_EVEN):
                            rounded = Decimal(number).quantize(Decimal(1).scaleb(-places), mode)
                            if not rounded and exact:  # under half a place the first digit that is not 0 is kept
                                rounded = Decimal(number).quantize(Decimal(1).scaleb(-zeros - 1), mode)
                            shown.add(Fraction(rounded))
                    for text in (self.say(number, places=places) if places else self.say(number)):
                        found = tag_numbers(text, "fa")
                        if len(found) != 1 or found[0].char_span != (0, len(text)) or Fraction(found[0].value) not in shown:
                            failures.append(("decimal", number, places, text))
        self.assertEqual(failures[:5], [])


class TestHebrew(unittest.TestCase):
    """Hebrew (he). The values are typed by hand from the saved texts in Papers/Languages/Semitic/Hebrew/.
    Hebrew Wikipedia «שמות מספרים»: «אחת, שתיים, שלוש, ארבע» (the count with no noun is feminine), «שלושת אלפים, ארבעת אלפים, עשרת אלפים»,
    «אחד עשר אלף, עשרים אלף», «שני רבעים, שלושה רבעים, שני שלישים», «שלוש חמישיות», «שלושה וחצי». Meir, EHLL 2013: «חמישים ושלוש»,
    5,653 «חמשת אלפים שש מאות חמישים ושלוש». English Wiktionary «מאה»: «מאה ועשרים». CLDR RBNF he: «אחת עשרה», «מאתיים», «אלפיים»,
    «שני מיליון», «מיליארד», «ביליון», «מינוס חמש», «שלוש נקודה חמש», ordinals «ראשון» to «עשירי»."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "he", form=form, **options)]

    def masculine(self, value) -> list[str]:
        return self.say(value, gender="masculine")

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    def read(self, text) -> list[tuple]:
        return [(m.text, m.value) for m in tag_numbers(text, "he")]

    def test_the_masculine_ordinal_second_after_its_noun(self):
        # CLDR RBNF he: «2: שני;». Alone, «שני» is also the count of «שני ספרים»
        self.assertEqual([(m.text, m.value, m.kind) for m in tag_numbers("היום השני", "he")], [("השני", "2", Kind.ORDINAL)])

    def test_the_plural_of_a_ninth_reads_back(self):
        # Hebrew Wikipedia: «כאשר המכנה מעל 4, יבוא המונה והמכנה בנקבה כמו חמישית, שלוש חמישיות»; the entry «תשיעית» is a part word
        self.assertEqual([(m.text, Fraction(m.value)) for m in tag_numbers("שלוש תשיעיות", "he")], [("שלוש תשיעיות", Fraction(1, 3))])

    def test_the_plural_of_a_thousandth_reads_back(self):
        self.assertEqual([(m.text, Fraction(m.value)) for m in tag_numbers("שלוש אלפיות", "he")], [("שלוש אלפיות", Fraction(3, 1000))])

    def test_a_fraction_with_chelek_reads_back(self):
        # Hebrew Wikipedia: «שְתֵּים עֶשְׂרֵה חלקי שֵׁשׁ עֶשְׂרֵה»
        self.assertEqual([(m.text, Fraction(m.value)) for m in tag_numbers("שתים עשרה חלקי שש עשרה", "he")],
                         [("שתים עשרה חלקי שש עשרה", Fraction(3, 4))])

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual(self.read("אפס חמישיות"), [("אפס חמישיות", "0")])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="#788: decimals read as a number with hundreds read as two numbers")
    def test_decimals_read_as_a_number_with_hundreds_read_back(self):
        # CLDR RBNF he: «x.x: << נקודה >>;»
        self.assertEqual(self.read("שלוש נקודה חמש מאות שישים ושמונה"), [("שלוש נקודה חמש מאות שישים ושמונה", "3.568")])

    def test_the_masculine_ordinal_second_is_refused(self):
        with self.assertRaises(writer_module.UnsupportedFormError):
            spell("2", "he", form=SpokenForm.ORDINAL)

    def test_an_ordinal_above_ten_is_the_cardinal_with_the_article(self):
        # Hebrew Wikipedia: «מ־11 ומעלה, חוזרים להשתמש במספר היסודי ביידוע», «שם המספר בזכר ומיודע = החמישה עשר»,
        # «הַמֵּאָה הָעֶשְׂרִים וְאַחַת»; English Wikipedia: «For ordinal numbers greater than 10, cardinal numbers are used instead»
        self.assertEqual(self.ordinal(15), ["החמישה עשר", "חמישה עשר"])
        self.assertEqual(self.ordinal(11), ["האחד עשר", "אחד עשר"])
        self.assertEqual(self.ordinal(21, gender="feminine"), ["העשרים ואחת", "עשרים ואחת"])
        self.assertEqual(self.ordinal(100), ["המאה", "מאה"])
        self.assertEqual(self.ordinal(10 ** 18 - 1)[0], "התשע מאות תשעים ותשעה קוודריליון " + " ".join(
            ["תשע מאות תשעים ותשעה טריליון", "תשע מאות תשעים ותשעה מיליארד", "תשע מאות תשעים ותשעה מיליון",
             "תשע מאות תשעים ותשעה אלף", "תשע מאות תשעים ותשעה"]))

    def test_a_number_above_the_maximum_is_out_of_range(self):
        for form in (SpokenForm.CARDINAL, SpokenForm.ORDINAL):
            with self.assertRaises(writer_module.OutOfRangeError):
                spell(str(10 ** 18), "he", form=form)

    def test_the_quadrillion_and_the_trillion(self):
        # Hebrew Wikipedia «שמות מספרים»: the Israeli system has «מיליארד» for 10^9, «טריליון» 10^12, «קוודריליון» 10^15; since February 2013
        # the Academy does not use «ביליון». 10^15 - 1 is 999 999 999 999 999
        self.assertEqual(self.say(10 ** 12), ["טריליון"])
        self.assertEqual(self.say(10 ** 15), ["קוודריליון"])
        self.assertEqual(self.say(3 * 10 ** 15 + 1, gender="masculine"), ["שלושה קוודריליון ואחד"])
        self.assertEqual(self.say(10 ** 15 - 1)[0], "תשע מאות תשעים ותשעה טריליון תשע מאות תשעים ותשעה מיליארד "
                         "תשע מאות תשעים ותשעה מיליון תשע מאות תשעים ותשעה אלף תשע מאות תשעים ותשע")
        self.assertEqual([(m.text, m.value) for m in tag_numbers("שני קוודריליון", "he")], [("שני קוודריליון", "2000000000000000")])

    def test_the_plural_of_a_ninth(self):
        # Hebrew Wikipedia «שבר עשרוני»: «אינסוף תשיעיות»; «שלוש חמישיות» for the count of a fraction over 5 or more
        self.assertEqual(self.say("2/9"), ["שתי תשיעיות"])
        self.assertEqual(self.say("3/9"), ["שלוש תשיעיות"])
        self.assertEqual(self.say("8/9"), ["שמונה תשיעיות"])
        self.assertEqual(self.say("2/6"), ["שתי שישיות"])
        self.assertEqual(self.say("3/7"), ["שלוש שביעיות"])

    def test_a_number_over_one_with_a_rest_is_a_mixed_number(self):
        # 11/3 = 3 + 2/3; 10/9 = 1 + 1/9; 11/4 = 2 + 3/4; 7/5 = 1 + 2/5; 4/3 = 1 + 1/3; the whole is feminine, masculine for gender="masculine"
        self.assertEqual(self.say("11/3"), ["שלוש ושני שלישים"])
        self.assertEqual(self.say("11/3", gender="masculine"), ["שלושה ושני שלישים"])
        self.assertEqual(self.say("10/9"), ["אחת ותשיעית"])
        self.assertEqual(self.say("11/4"), ["שתיים ושלושה רבעים"])
        self.assertEqual(self.say("7/5"), ["אחת ושתי חמישיות"])
        self.assertEqual(self.say("4/3"), ["אחת ושליש", "ארבעה שלישים"])
        self.assertEqual(self.say("5/4"), ["אחת ורבע", "חמישה רבעים"])
        self.assertEqual(self.say("6/3"), ["שישה שלישים"])
        self.assertEqual(self.read("שלוש ושני שלישים"), [("שלוש ושני שלישים", "11/3")])

    def test_a_rest_of_two_parts_or_more_after_a_round_whole_is_the_count_of_parts(self):
        # «עשרים ושני שלישים» reads 22/3, so 62/3 = 20 + 2/3 is written as the count of 62 parts
        self.assertEqual(self.read("עשרים ושני שלישים"), [("עשרים ושני שלישים", "22/3")])
        self.assertEqual(self.say("62/3"), ["שישים ושניים שלישים"])
        self.assertEqual(self.say("83/4"), ["שמונים ושלושה רבעים"])
        self.assertEqual(self.say("102/5"), ["מאה ושתיים חמישיות"])
        self.assertEqual(self.say("41/2"), ["עשרים וחצי"])
        self.assertEqual(self.say("61/3"), ["עשרים ושליש"])

    def test_a_rest_blocked_after_a_round_whole_reads_as_the_count_of_parts(self):
        # 32/3 = 10 + 2/3: «עשר ושני שלישים» is no spelling that reads back, so the count of 32 parts is written; thirds and quarters are masculine
        for value, text in (("32/3", "שלושים ושניים שלישים"), ("62/3", "שישים ושניים שלישים"), ("42/4", "ארבעים ושניים רבעים"),
                            ("43/4", "ארבעים ושלושה רבעים"), ("332/3", "שלוש מאות שלושים ושניים שלישים"),
                            ("442/4", "ארבע מאות ארבעים ושניים רבעים"), ("443/4", "ארבע מאות ארבעים ושלושה רבעים")):
            for gender in ("feminine", "masculine"):
                self.assertEqual(self.say(value, gender=gender), [text])
            self.assertEqual([(m.text, Fraction(m.value)) for m in tag_numbers(text, "he")], [(text, Fraction(*map(int, value.split("/"))))])

    def test_the_count_of_parts_over_thirds_and_quarters_is_masculine(self):
        self.assertEqual(self.say("7/4"), ["אחת ושלושה רבעים", "שבעה רבעים"])
        self.assertEqual(self.say("11/3", gender="masculine"), ["שלושה ושני שלישים"])

    def test_every_fraction_to_600_over_2_to_30_reads_back_or_is_refused_for_no_part_word(self):
        refused = []
        for gender in ("feminine", "masculine"):
            for bottom in range(2, 31):
                for top in range(1, 601):
                    try:
                        texts = self.say(f"{top}/{bottom}", gender=gender)
                    except ValueError:
                        refused.append((gender, top, bottom))
                        continue
                    self.assertTrue(any([(m.text, Fraction(m.value)) for m in tag_numbers(t, "he")] == [(t, Fraction(top, bottom))] for t in texts),
                                    (gender, top, bottom, texts))
        # a whole number of halves has no part word; every other value is written
        self.assertEqual({(top, bottom) for _, top, bottom in refused}, {(top, 2) for top in range(2, 601, 2)})

    def test_a_half_with_a_whole_of_a_thousand_or_more_is_refused(self):
        # 10001/2 = 5000.5: the reader reads «חמשת אלפים וחצי» as 5500, so the writer has no words for it
        self.assertEqual(self.read("חמשת אלפים וחצי"), [("חמשת אלפים וחצי", "5500")])
        for value in ("2001/2", "10001/2", "2000000000001/2"):
            for gender in ("feminine", "masculine"):
                with self.assertRaises(writer_module.UnsupportedFormError):
                    spell(value, "he", gender=gender)

    def test_every_half_follows_the_call_gender(self):
        # the count with no noun is feminine («שלוש וחצי»); gender="masculine" gives «שלושה וחצי», the form of «שלושה חדרים וחצי»
        self.assertEqual(self.say("7/2"), ["שלוש וחצי"])
        self.assertEqual(self.say("7/2", gender="masculine"), ["שלושה וחצי"])
        self.assertEqual(self.say("21/2"), ["עשר וחצי"])
        self.assertEqual(self.say("21/2", gender="masculine"), ["עשרה וחצי"])
        self.assertEqual(self.say("3/2", gender="masculine"), ["אחד וחצי"])

    def test_a_fraction_over_two_reads_as_the_quotient(self):
        # 1 000 000 / 2 = 500 000
        self.assertEqual(self.read("מיליון חלקי שניים"), [("מיליון חלקי שניים", "500000")])

    def test_an_odd_half_above_twenty_one_is_the_whole_and_a_half(self):
        # Hebrew Wikipedia: «שלושה חדרים וחצי»; 23/2 = 11 + 1/2, 201/2 = 100 + 1/2
        self.assertEqual(self.say("23/2"), ["אחת עשרה וחצי"])
        self.assertEqual(self.say("23/2", gender="masculine"), ["אחד עשר וחצי"])
        self.assertEqual(self.say("201/2"), ["מאה וחצי"])
        self.assertEqual(self.say("-23/2"), ["מינוס אחת עשרה וחצי"])
        with self.assertRaises(writer_module.UnsupportedFormError):
            spell("2001/2", "he")  # «אלף וחצי» is 1500

    def test_a_fraction_over_ten_is_the_numerator_chelek_the_denominator(self):
        # Hebrew Wikipedia: «כאשר המכנה מעל 10, יבואו המונה והמכנה בנקבה»: «שתים עשרה חלקי שש עשרה»
        self.assertEqual(self.say("1/11"), ["אחת חלקי אחת עשרה"])
        self.assertEqual(self.say("5/11"), ["חמש חלקי אחת עשרה"])
        self.assertEqual(self.say("13/20"), ["שלוש עשרה חלקי עשרים"])
        self.assertEqual(self.say("7/1000"), ["שבע חלקי אלף"])
        self.assertEqual(self.say("1/1000"), ["אחת אלפית"])

    def test_the_count_with_no_noun_is_feminine(self):
        # Hebrew Wikipedia: «אחת, שתיים, שלוש, ארבע»; CLDR: «שלושה» is the masculine count
        self.assertEqual([self.say(n)[0] for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)],
                         ["אפס", "אחת", "שתיים", "שלוש", "ארבע", "חמש", "שש", "שבע", "שמונה", "תשע", "עשר"])
        self.assertEqual([self.masculine(n)[0] for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)],
                         ["אחד", "שניים", "שלושה", "ארבעה", "חמישה", "שישה", "שבעה", "שמונה", "תשעה", "עשרה"])

    def test_the_vav_goes_before_the_last_part(self):
        # Meir: «5,653 … חמישים ושלוש»; English Wiktionary «מאה»: «מאה ועשרים»; the variant is CLDR «מאה עשרים»
        self.assertEqual(self.say(21), ["עשרים ואחת"])
        self.assertEqual(self.say(120), ["מאה ועשרים", "מאה עשרים"])
        self.assertEqual(self.say(5653), ["חמשת אלפים שש מאות חמישים ושלוש"])
        self.assertEqual(self.masculine(21), ["עשרים ואחד"])

    def test_the_teens(self):
        # Hebrew Wikipedia: «אחת עשרה, שתים עשרה, שלוש עשרה»; Meir: «שנים עשר, שלושה עשר»; CLDR: «12: שניים עשר;»
        self.assertEqual([self.say(n)[0] for n in (11, 12, 13, 19)], ["אחת עשרה", "שתים עשרה", "שלוש עשרה", "תשע עשרה"])
        self.assertEqual(self.masculine(12), ["שנים עשר", "שניים עשר"])
        self.assertEqual(self.masculine(13), ["שלושה עשר"])

    def test_the_hundreds_and_the_thousands(self):
        # CLDR: «200: מאתיים», «300: … מאות», «2000: אלפיים»; Hebrew Wikipedia: «שלושת אלפים, ארבעת אלפים, עשרת אלפים», «אחד עשר אלף, עשרים אלף»
        self.assertEqual([self.say(n)[0] for n in (100, 200, 300, 900, 1000, 2000, 3000, 4000, 10000, 11000, 20000)],
                         ["מאה", "מאתיים", "שלוש מאות", "תשע מאות", "אלף", "אלפיים", "שלושת אלפים", "ארבעת אלפים", "עשרת אלפים",
                          "אחד עשר אלף", "עשרים אלף"])
        self.assertEqual(self.say(1100), ["אלף ומאה", "אלף מאה"])

    def test_the_scale_words(self):
        # CLDR: «2000000: שני מיליון», «1000000000: מיליארד»; Hebrew Wikipedia: the Israeli 10^12 is «טריליון»
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 2 * 10 ** 6, 10 ** 9, 10 ** 12, 10 ** 6 + 1)],
                         ["מיליון", "שני מיליון", "מיליארד", "טריליון", "מיליון ואחת"])

    def test_the_ordinals(self):
        # CLDR: «1: ראשון; 3: שלישי; 10: עשירי; 1: ראשונה; 3: שלישית; 2: שניה;»; English Wikipedia: the feminine 2 is «שנייה»
        self.assertEqual([self.ordinal(n)[0] for n in (1, 3, 4, 5, 6, 7, 8, 9, 10)],
                         ["ראשון", "שלישי", "רביעי", "חמישי", "שישי", "שביעי", "שמיני", "תשיעי", "עשירי"])
        self.assertEqual([self.ordinal(n, gender="feminine")[0] for n in (1, 2, 3, 10)], ["ראשונה", "שנייה", "שלישית", "עשירית"])
        self.assertEqual(self.ordinal(2, gender="feminine"), ["שנייה", "שניה"])

    def test_the_fractions(self):
        # Hebrew Wikipedia: «רבע, שני רבעים, שלושה רבעים, שני שלישים», «שלוש חמישיות», «שלושה וחצי»
        self.assertEqual([self.say(f)[0] for f in ("1/2", "1/3", "1/4", "2/3", "3/4", "3/5", "7/2", "3/2", "2/5", "1/5", "7/10", "3/100")],
                         ["חצי", "שליש", "רבע", "שני שלישים", "שלושה רבעים", "שלוש חמישיות", "שלוש וחצי", "אחת וחצי", "שתי חמישיות",
                          "אחת חמישית", "שבע עשיריות", "שלוש מאיות"])

    def test_a_fraction_with_no_part_word_is_refused(self):
        for fraction in ("0/5", "4/2", "1/1", "2001/2", "10001/2"):
            with self.assertRaises(writer_module.UnsupportedFormError):
                spell(fraction, "he")

    def test_the_decimal_and_the_minus(self):
        # CLDR: «x.x: << נקודה >>;», «-x: מינוס >>;»
        self.assertEqual(self.say("3.14"), ["שלוש נקודה אחת ארבע"])
        self.assertEqual(self.say("0.5"), ["אפס נקודה חמש", "חצי"])
        self.assertEqual(self.say(-5), ["מינוס חמש"])
        self.assertEqual(self.say(-5, gender="masculine"), ["מינוס חמישה"])

    def test_number_words_in_sentences(self):
        self.assertEqual(self.read("עשרים ואחת ילדים ושלושה רבעים"), [("עשרים ואחת", "21"), ("שלושה רבעים", "0.75")])
        self.assertEqual(self.read("מקום שלישי"), [("שלישי", "3")])

    def test_every_spelling_reads_back(self):
        values = list(range(0, 1301)) + [2000, 3006, 10 ** 5, 123456, 10 ** 6, 1001500, 10 ** 9, 10 ** 12, 10 ** 15, 10 ** 18 - 1]
        values += random.Random(7).sample(range(10 ** 3, 10 ** 12), 300)
        values += random.Random(8).sample(range(10 ** 12, 10 ** 15), 100)
        values += random.Random(9).sample(range(10 ** 15, 10 ** 18), 2000)
        failures = []
        for gender in ("feminine", "masculine"):
            for value in values:
                for text in self.say(value, gender=gender):
                    if [(m.text, m.value, m.kind) for m in tag_numbers(text, "he")] != [(text, str(value), Kind.CARDINAL)]:
                        failures.append(("cardinal", gender, value, text))
        for gender in ("feminine", "masculine"):
            for value in [*range(1, 1001), *random.Random(10).sample(range(10 ** 3, 10 ** 18), 300)]:
                if gender == "masculine" and value == 2:
                    continue
                # Hebrew Wikipedia: from 11 on the ordinal is the cardinal, so the reader reads a cardinal
                kind = Kind.ORDINAL if value <= 10 else Kind.CARDINAL
                for text in self.ordinal(value, gender=gender):
                    if [(m.text, m.value, m.kind) for m in tag_numbers(text, "he")] != [(text, str(value), kind)]:
                        failures.append(("ordinal", gender, value, text))
        for gender in ("feminine", "masculine"):
            for top in range(1, 91):
                for bottom in (*range(2, 31), 100, 1000, 1001):
                    try:
                        texts = self.say(f"{top}/{bottom}", gender=gender)
                    except ValueError:
                        continue
                    for text in texts:
                        if [str(Fraction(m.value)) for m in tag_numbers(text, "he")] != [str(Fraction(top, bottom))]:
                            failures.append(("fraction", gender, f"{top}/{bottom}", text))
            for top in [*range(1, 4002, 2), *(2 * 10 ** k + 1 for k in range(4, 13)), *random.Random(3).sample(range(1, 2 * 10 ** 12, 2), 300)]:
                try:
                    texts = self.say(f"{top}/2", gender=gender)
                except ValueError:
                    continue
                for text in texts:
                    if [(m.text, str(Fraction(m.value))) for m in tag_numbers(text, "he")] != [(text, str(Fraction(top, 2)))]:
                        failures.append(("half", gender, f"{top}/2", text))
        for value in ("0.5", "3.05", "-2.25", "12.345"):
            for text in self.say(value):
                if self.read(text) != [(text, value)]:
                    failures.append(("decimal", value, text))
        self.assertEqual(failures[:5], [])


class TestFrisian(unittest.TestCase):
    """West Frisian (fy). The values are typed by hand from the Taalportaal pages in Papers/Languages/Germanic/Frisian/.
    «Cardinal numbers», Table 2: «ien», «tolve», «alve», «trettjin», «tritich», «tweintich», «ienentweintich», «twaentweintich»,
    «hûndert», «tûzen», «miljoen», «miljard»; the text: «fiifentweintich», «trijehûndert», «seistûzen», «fjouwer miljoen»,
    «biljoen», «hûndertienentachtich», «sech(s)tjin», «sech(s)tich», «trije-en-sech(s)tich». «Ordinal numbers», Table 1:
    «earste», «twadde», «tredde», «fjirde», «fiifde (also fyfte)», «sechde (also sechste)», «alfde», «tolfde», «hûndert-ste»,
    «tûzen-ste», «hûndert-fjirtich-ste». «Fractions»: «ien sânde», «trije fjirde», «in heal», «in kwart», «twa komma sân»,
    «fjouwerentritich komma ien acht ien», «fjouwerentritich komma hûndertienentachtich»."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "fy", form=form, **options)]

    def ordinal(self, value) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL)

    def read(self, text) -> list[tuple]:
        return [(m.text, m.value, m.kind.name) for m in tag_numbers(text, "fy")]

    def test_the_printed_sixty_without_s_reads_back(self):
        # Taalportaal «Cardinal numbers», Table 2: "60 sechtich"
        self.assertEqual(self.read("sechtich"), [("sechtich", "60", "CARDINAL")])

    def test_the_printed_fifth_reads_back(self):
        # Taalportaal «Ordinal numbers»: "fiifde fifth (also fyfte and fyfste )"
        self.assertEqual(self.read("fiifde"), [("fiifde", "5", "ORDINAL")])

    def test_a_fraction_above_a_tenth_reads_back(self):
        # Taalportaal «Fractions»: a definite cardinal and a definite ordinal, "ien sânde one seventh 1/7"
        self.assertEqual(self.read("ien alfde"), [("ien alfde", "1/11", "FRACTION")])

    def test_the_ordinal_of_a_million_reads_back(self):
        # Taalportaal «Ordinal numbers», Table 1: "1.000.000 miljoen-ste"
        self.assertEqual(self.read("miljoenste"), [("miljoenste", "1000000", "ORDINAL")])

    def test_the_conjunction_after_a_hundred_reads_back(self):
        # Taalportaal «Ordinal numbers»: "hûndert en earste one hundred first"
        self.assertEqual(self.read("hûndert en earste"), [("hûndert en earste", "101", "ORDINAL")])

    def test_a_round_numerator_before_a_part_word_reads_back(self):
        # Taalportaal «Fractions»: a definite cardinal and a definite ordinal, no limit on the cardinal
        self.assertEqual(self.read("tweintich tredde"), [("tweintich tredde", "20/3", "FRACTION")])

    def test_a_part_word_after_nul_reads_back(self):
        # Taalportaal «Fractions»: a definite cardinal and a definite ordinal; 0/5 is whole, so the kind is cardinal
        self.assertEqual(self.read("nul fyfte"), [("nul fyfte", "0", "CARDINAL")])

    def test_decimals_read_as_one_number_of_200_or_more_read_back(self):
        # Taalportaal «Fractions»: the decimals as one number, "fjouwerentritich komma hûndertienentachtich (= 34.181)"
        self.assertEqual(self.read("ien komma twahûndertien"), [("ien komma twahûndertien", "1.201", "DECIMAL")])

    def test_the_units_and_teens(self):
        self.assertEqual([self.say(n)[0] for n in range(20)],
                         "nul ien twa trije fjouwer fiif seis sân acht njoggen tsien alve tolve trettjin fjirtjin "
                         "fyftjin sechstjin santjin achttjin njoggentjin".split())

    def test_the_tens(self):
        self.assertEqual([self.say(n)[0] for n in range(20, 100, 10)],
                         "tweintich tritich fjirtich fyftich sechstich santich tachtich njoggentich".split())

    def test_a_unit_stands_before_en_and_the_ten(self):
        # Table 2: «ienentweintich», «twaentweintich»; the text: «fiifentweintich», «ienentritich», «fjouwerentritich»
        for value, words in ((21, "ienentweintich"), (22, "twaentweintich"), (25, "fiifentweintich"), (31, "ienentritich"),
                             (34, "fjouwerentritich"), (63, "trijeensechstich")):
            self.assertEqual(self.say(value), [words], value)

    def test_a_hundred_has_no_count_alone_and_joins_its_count_and_its_rest(self):
        # «Hûndert … can be used without a preceding numeral»; «trijehûndert»; «hûndertienentachtich»; «trijehûnderttrije-en-sechtich»
        self.assertEqual([self.say(n)[0] for n in (100, 200, 300, 400, 181, 363)],
                         ["hûndert", "twahûndert", "trijehûndert", "fjouwerhûndert", "hûndertienentachtich",
                          "trijehûnderttrijeensechstich"])

    def test_a_thousand_has_no_count_alone_and_a_space_before_its_rest(self):
        # «tûzen», «seistûzen», «tûzen fjouwerhûndert ienentweintich»
        self.assertEqual([self.say(n)[0] for n in (1000, 6000, 1421)],
                         ["tûzen", "seistûzen", "tûzen fjouwerhûndertienentweintich"])

    def test_a_million_and_a_milliard_stand_apart_with_a_count(self):
        # «fjouwer miljoen / miljard boeken»; «fjouwerentritich-miljoen»; «biljoen ten to the power twelve»
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 4 * 10 ** 6, 34 * 10 ** 6, 10 ** 9, 10 ** 12)],
                         ["ien miljoen", "fjouwer miljoen", "fjouwerentritich miljoen", "ien miljard", "ien biljoen"])

    def test_a_biljard_is_a_quadrillion_and_the_cardinal_ends_below_a_trillion_of_the_long_scale(self):
        # fy.wikipedia «SI-foarheaksel»: "biljard 1 000 000 000 000 000", "triljoen 1 000 000 000 000 000 000"
        self.assertEqual(self.say(10 ** 15), ["ien biljard"])
        self.assertEqual(self.say(2 * 10 ** 15 + 1), ["twa biljard ien"])
        self.assertEqual(self.say("999999999999999999")[0].split()[:2], ["njoggenhûndertnjoggenennjoggentich", "biljard"])
        with pytest.raises(ValueError):
            self.say(10 ** 18)

    def test_the_ordinals_of_the_scale_words(self):
        # Taalportaal «Ordinal numbers», Table 1: "1.000.000 miljoen-ste", "1.000.000.000 miljard-ste"; fy.wikipedia «SI-foarheaksel»: «biljoenste», «biljardste»
        self.assertEqual([self.ordinal(n)[0] for n in (10 ** 6, 10 ** 9, 10 ** 12, 10 ** 15)], ["miljoenste", "miljardste", "biljoenste", "biljardste"])
        self.assertEqual([self.ordinal(n)[0] for n in (2 * 10 ** 6, 10 ** 6 + 1, 5 * 10 ** 15 + 3)], ["twa miljoenste", "ien miljoen earste", "fiif biljard tredde"])
        self.assertEqual(self.read("twa miljoenste"), [("twa miljoenste", "2000000", "ORDINAL")])
        # the count of 1 stays before a smaller scale word: «ien miljard miljoenste» reads 10^15
        self.assertEqual(self.ordinal(1001000000), ["ien miljard ien miljoenste"])
        self.assertEqual(self.read("ien miljard ien miljoenste"), [("ien miljard ien miljoenste", "1001000000", "ORDINAL")])
        with pytest.raises(ValueError):
            self.ordinal(10 ** 18)

    def test_the_ordinal_of_zero_is_nulde(self):
        # Taalportaal «Ordinal numbers», Table 1: "0 nul-de"
        self.assertEqual(self.ordinal(0), ["nulde"])
        self.assertEqual(self.read("nulde"), [("nulde", "0", "ORDINAL")])

    def test_an_odd_half_is_the_whole_en_in_heal_and_one_and_a_half_is_oardel(self):
        # Taalportaal «Fractions»: "twa en in heal two and a half", "fiif en in heal"; "oardel/oardeheal otherhalf one and a half"
        self.assertEqual(self.say("5/2"), ["twa en in heal"])
        self.assertEqual(self.say("11/2"), ["fiif en in heal"])
        self.assertEqual(self.say("101/2"), ["fyftich en in heal"])
        self.assertEqual(self.say("3/2"), ["oardel", "oardeheal", "ien en in heal"])
        self.assertEqual(self.read("oardel"), [("oardel", "1.5", "FRACTION")])
        self.assertEqual(self.read("twa en in heal"), [("twa en in heal", "2.5", "FRACTION")])

    def test_a_half_after_a_whole_that_ends_in_six_zeros_is_refused(self):
        # the reader reads «ien miljoen en in heal» as 1500000
        self.assertEqual(self.read("ien miljoen en in heal"), [("ien miljoen en in heal", "1500000", "CARDINAL")])
        for value in ("2000001/2", "10000000001/2"):
            with pytest.raises(writer_module.UnsupportedFormError):
                self.say(value)
        self.assertEqual(self.say("2001/2"), ["tûzen en in heal"])
        self.assertEqual(self.say("3000001/2"), ["ien miljoen fiifhûnderttûzen en in heal"])

    def test_a_part_word_is_the_ordinal_of_a_denominator_from_3_to_99(self):
        # Taalportaal «Fractions»: a definite cardinal and a definite ordinal; fy.wikipedia «Arrival (film)»: "ien tolfde part"
        self.assertEqual([self.say(v)[0] for v in ("1/11", "7/12", "3/20", "1/21", "5/22", "19/99", "1/100", "1/1000")],
                         ["ien alfde", "sân tolfde", "trije tweintichste", "ien ienentweintichste", "fiif twaentweintichste",
                          "njoggentjin njoggenennjoggentichste", "ien hûndertste", "ien tûzenste"])
        for value in ("2/100", "1/101", "2/1000"):
            with pytest.raises(writer_module.UnsupportedFormError):
                self.say(value)

    def test_the_ordinals_below_20(self):
        # Table 1 and the text
        self.assertEqual([self.ordinal(n)[0] for n in range(1, 13)],
                         "earste twadde tredde fjirde fyfte sechste sânde achtste njoggende tsiende alfde tolfde".split())

    def test_the_ordinals_above_19_take_ste(self):
        self.assertEqual([self.ordinal(n)[0] for n in (20, 30, 40, 50, 60, 70, 80, 90, 100, 140, 1000)],
                         "tweintichste tritichste fjirtichste fyftichste sechstichste santichste tachtichste "
                         "njoggentichste hûndertste hûndertfjirtichste tûzenste".split())

    def test_the_ordinal_takes_the_ending_on_the_last_word_only(self):
        # «hûndert-fjirtich-ste 140th vs. *hûnderste-fjirtich»; «ienentwintich-ste» (the writer spells «tweintich»)
        self.assertEqual([self.ordinal(n)[0] for n in (21, 101, 14)], ["ienentweintichste", "hûndertearste", "fjirtjinde"])

    def test_a_fraction_is_a_cardinal_and_an_ordinal(self):
        # «ien sânde», «trije fjirde»; the cardinal has no limit
        self.assertEqual([self.say(v)[0] for v in ("1/7", "3/4", "2/3", "3/8", "9/8")],
                         ["ien sânde", "trije fjirde", "twa tredde", "trije achtste", "njoggen achtste"])

    def test_a_half_and_a_quarter_have_their_special_forms(self):
        # «heal half» and «in kwart a quarter»; «twa en in heal»
        self.assertEqual([self.say("1/2")[0], self.say("1/4")[0]], ["in heal", "in kwart"])

    def test_a_decimal_reads_each_digit_after_komma(self):
        # «twa komma sân», «fjouwerentritich komma ien acht ien»
        self.assertEqual([self.say("2.7")[0], self.say("34.181")[0]],
                         ["twa komma sân", "fjouwerentritich komma ien acht ien"])

    def test_the_decimals_read_as_one_number_when_the_call_asks(self):
        # «fjouwerentritich komma hûndertienentachtich»
        self.assertEqual(self.say("34.181", decimals="number"), ["fjouwerentritich komma hûndertienentachtich"])

    def test_a_negative_number_has_min(self):
        # SILVER: no saved text prints a negative number
        self.assertEqual(self.say("-5"), ["min fiif"])

    def test_what_the_reader_does_not_read_is_refused(self):
        for call in (lambda: self.say("4/2"), lambda: self.say("2/100"), lambda: self.say("1/101"), lambda: self.say("20/3"), lambda: self.say("0/5"),
                     lambda: self.ordinal(-1), lambda: self.say(10 ** 18), lambda: self.ordinal(10 ** 18)):
            with pytest.raises(ValueError):
                call()

    def test_every_spelling_reads_back(self):
        failures = []
        rng = random.Random(5)
        for number in [*range(1000), *range(1000, 100000, 997), 10 ** 6, 4 * 10 ** 6, 10 ** 9, 10 ** 12, 10 ** 15 - 1]:
            text = self.say(number)[0]
            if self.read(text) != [(text, str(number), "CARDINAL")]:
                failures.append(("cardinal", number, text))
            if number:
                negative = self.say(-number)[0]
                if self.read(negative) != [(negative, str(-number), "CARDINAL")]:
                    failures.append(("negative", number, negative))
        scales = [a * 10 ** k for k in range(3, 18) for a in (1, 2, 5, 11, 100, 999)]
        random_numbers = [rng.randrange(1, 10 ** rng.randrange(3, 19)) for _ in range(1500)]
        for number in [*range(0, 1000), *range(1000, 999999, 991), 999999, *scales, *random_numbers, *(n + 1 for n in scales)]:
            if number >= 10 ** 18:
                continue
            for form, kind in ((SpokenForm.CARDINAL, "CARDINAL"), (SpokenForm.ORDINAL, "ORDINAL")):
                for text in self.say(number, form):
                    if self.read(text) != [(text, str(number), kind)]:
                        failures.append((kind, number, text))
        for top in range(1, 20):
            for bottom in range(3, 100):
                value = Fraction(top, bottom)
                texts = self.say(f"{top}/{bottom}")
                for text in texts:
                    found = tag_numbers(text, "fy")
                    if len(found) != 1 or found[0].text != text or Fraction(found[0].value) != value:
                        failures.append(("fraction", f"{top}/{bottom}", text))
        for top in [*range(1, 4000, 2), *(2 * a * 10 ** k + 1 for k in range(3, 17) for a in (1, 5, 11)), *(2 * n + 1 for n in random_numbers if n < 10 ** 17)]:
            try:
                texts = self.say(f"{top}/2")
            except ValueError:
                continue
            for text in texts:
                found = tag_numbers(text, "fy")
                if [(m.text, Fraction(m.value)) for m in found] != [(text, Fraction(top, 2))]:
                    failures.append(("half", f"{top}/2", text))
        for value in ("0.5", "3.14", "2.05", "1.5", "0.007", "34.181", "-3.5"):
            text = self.say(value)[0]
            found = tag_numbers(text, "fy")
            if len(found) != 1 or found[0].text != text or Fraction(found[0].value) != Fraction(value):
                failures.append(("decimal", value, text))
        self.assertEqual(failures[:5], [])


class TestGreek(unittest.TestCase):
    """Greek (el). The values are typed by hand from Triantafyllidis, Λεξικό της κοινής νεοελληνικής (ενενήντα, χιλιάδα,
    εκατό and εκατόν, ένας μία ένα, τρεις, τέσσερις, δεκατρείς, χίλιοι, διακοσιοστός το ένα διακοσιοστό, εννιακοσιοστός),
    from English Wiktionary Appendix:Greek numerals (χίλια ένα, δύο χιλιάδες, εκατό χιλιάδες, εκατόν ένα, εικοστός
    πρώτος, δισχιλιοστός, τρισεκατομμύριο) and from CLDR RBNF el (the ordinals, μείον, κόμμα)."""

    def say(self, value, form=SpokenForm.CARDINAL, **options) -> list[str]:
        return [s.text for s in spell(str(value), "el", form=form, **options)]

    def ordinal(self, value, **options) -> list[str]:
        return self.say(value, SpokenForm.ORDINAL, **options)

    def test_a_count_before_a_compound_part_word_reads_back(self):
        self.assertEqual([(m.text, Fraction(m.value)) for m in tag_numbers("δύο δέκατα τρίτα", "el")],
                         [("δύο δέκατα τρίτα", Fraction(2, 13))])

    def test_a_fraction_with_the_count_zero_reads_back(self):
        self.assertEqual([m.text for m in tag_numbers(self.say("0/5")[0], "el")], ["μηδέν πέμπτα"])

    def test_0_to_20(self):
        self.assertEqual([self.say(n)[0] for n in range(21)],
                         ["μηδέν", "ένα", "δύο", "τρία", "τέσσερα", "πέντε", "έξι", "επτά", "οκτώ", "εννέα", "δέκα",
                          "έντεκα", "δώδεκα", "δεκατρία", "δεκατέσσερα", "δεκαπέντε", "δεκαέξι", "δεκαεπτά", "δεκαοκτώ",
                          "δεκαεννέα", "είκοσι"])

    def test_the_tens_and_hundreds(self):
        # Triantafyllidis: «ενενήντα»; «εκατόν δέκα / εκατόν ένα» for 101 to 199, «εκατό» alone
        self.assertEqual([self.say(n)[0] for n in (21, 90, 100, 101, 110, 200, 900, 999)],
                         ["είκοσι ένα", "ενενήντα", "εκατό", "εκατόν ένα", "εκατόν δέκα", "διακόσια", "εννιακόσια",
                          "εννιακόσια ενενήντα εννέα"])

    def test_the_thousands(self):
        # Wiktionary: «χίλια», «χίλια ένα», «δύο χιλιάδες», «εκατό χιλιάδες»; Triantafyllidis: «τρεις χιλιάδες»
        self.assertEqual([self.say(n)[0] for n in (1000, 1001, 2000, 3000, 21000, 100000, 200000)],
                         ["χίλια", "χίλια ένα", "δύο χιλιάδες", "τρεις χιλιάδες", "είκοσι μία χιλιάδες", "εκατό χιλιάδες",
                          "διακόσιες χιλιάδες"])

    def test_the_scale_words(self):
        # Wiktionary: «εκατομμύριο», «δισεκατομμύριο», «τρισεκατομμύριο»
        self.assertEqual([self.say(n)[0] for n in (10 ** 6, 3 * 10 ** 6, 10 ** 9, 10 ** 12, 5 * 10 ** 12, 10 ** 15)],
                         ["ένα εκατομμύριο", "τρία εκατομμύρια", "ένα δισεκατομμύριο", "ένα τρισεκατομμύριο",
                          "πέντε τρισεκατομμύρια", "χίλια τρισεκατομμύρια"])

    def test_the_genders(self):
        # Triantafyllidis: «ένας μία ένα», «τρεις», «τέσσερις», «δεκατρείς», «χίλιοι -ες -α»
        self.assertEqual([self.say(1, gender=g)[0] for g in ("masculine", "feminine", "neuter")], ["ένας", "μία", "ένα"])
        self.assertEqual([self.say(3, gender=g)[0] for g in ("masculine", "feminine", "neuter")], ["τρεις", "τρεις", "τρία"])
        self.assertEqual([self.say(4, gender=g)[0] for g in ("masculine", "feminine")], ["τέσσερις", "τέσσερις"])
        self.assertEqual([self.say(13, gender=g)[0] for g in ("masculine", "neuter")], ["δεκατρείς", "δεκατρία"])
        self.assertEqual([self.say(1000, gender=g)[0] for g in ("masculine", "feminine", "neuter")], ["χίλιοι", "χίλιες", "χίλια"])
        self.assertEqual([self.say(200, gender=g)[0] for g in ("masculine", "feminine", "neuter")],
                         ["διακόσιοι", "διακόσιες", "διακόσια"])

    def test_the_negative_and_the_decimal(self):
        # CLDR: "-x: μείον →→", "x.x: ←← κόμμα →→"
        self.assertEqual(self.say("-5")[0], "μείον πέντε")
        self.assertEqual(self.say("1.25")[0], "ένα κόμμα δύο πέντε")

    def test_the_scientific_form(self):
        self.assertEqual(self.say("1500000000", scientific=True)[0], "ένα κόμμα πέντε επί δέκα στη δύναμη του εννέα")

    def test_the_ordinals(self):
        # CLDR and Triantafyllidis: «πρώτος … δωδέκατος», «δέκατος τρίτος»; Wiktionary: «εικοστός πρώτος»
        self.assertEqual([self.ordinal(n)[0] for n in (0, 1, 2, 3, 8, 10, 11, 12, 13, 21, 90)],
                         ["μηδενικός", "πρώτος", "δεύτερος", "τρίτος", "όγδοος", "δέκατος", "ενδέκατος", "δωδέκατος",
                          "δέκατος τρίτος", "εικοστός πρώτος", "ενενηκοστός"])
        self.assertEqual([self.ordinal(n)[0] for n in (100, 200, 900, 1000, 2000, 2024)],
                         ["εκατοστός", "διακοσιοστός", "εννιακοσιοστός", "χιλιοστός", "δισχιλιοστός",
                          "δισχιλιοστός εικοστός τέταρτος"])

    def test_the_scale_ordinals(self):
        # Wiktionary: «εκατομμυριοστός», «δισεκατομμυριοστός», «τρισεκατομμυριοστός»
        self.assertEqual([self.ordinal(n)[0] for n in (10 ** 6, 10 ** 9, 10 ** 12)],
                         ["εκατομμυριοστός", "δισεκατομμυριοστός", "τρισεκατομμυριοστός"])
        self.assertEqual([self.ordinal(10 ** 6, gender=g)[0] for g in ("feminine", "neuter")],
                         ["εκατομμυριοστή", "εκατομμυριοστό"])

    def test_a_counted_scale_ordinal(self):
        # SILVER: the count stands before the scale word, as in CLDR («←%spellout-cardinal-neuter← εκατομμυριοστός»)
        self.assertEqual([self.ordinal(n)[0] for n in (2 * 10 ** 6, 10 ** 6 + 1, 11000)],
                         ["δύο εκατομμυριοστός", "εκατομμυριοστός πρώτος", "έντεκα χιλιοστός"])
        self.assertEqual(self.ordinal(8672641)[0],
                         "οκτώ εκατομμυριοστός εξακόσια εβδομήντα δύο χιλιοστός εξακοσιοστός τεσσαρακοστός πρώτος")

    def test_the_ordinal_genders(self):
        self.assertEqual([self.ordinal(n, gender="feminine")[0] for n in (0, 1, 8, 21)],
                         ["μηδενική", "πρώτη", "όγδοη", "εικοστή πρώτη"])
        self.assertEqual([self.ordinal(n, gender="neuter")[0] for n in (0, 1, 8, 600, 400)],
                         ["μηδενικό", "πρώτο", "όγδοο", "εξακοσιοστό", "τετρακοσιοστό"])

    def test_the_fractions(self):
        # Triantafyllidis: «το ένα διακοσιοστό», «τα ογδόντα χιλιοστά»
        self.assertEqual([self.say(v)[0] for v in ("1/2", "3/2", "1/3", "2/3", "3/20", "1/200", "80/1000")],
                         ["μισό", "τρία μισά", "ένα τρίτο", "δύο τρίτα", "τρία εικοστά", "ένα διακοσιοστό",
                          "ογδόντα χιλιοστά"])

    def test_a_number_up_to_999999999999999999_reads_back(self):
        failures = []
        for number in [*range(0, 1200), 99999, 100000, 1000000, 999999999999999999, *(10 ** k + d for k in range(3, 18) for d in (0, 1))]:
            for gender in ("masculine", "feminine", "neuter"):
                text = self.say(number, gender=gender)[0]
                found = [(m.text, m.value, m.kind) for m in tag_numbers(text, "el")]
                if found != [(text, str(number), Kind.CARDINAL)]:
                    failures.append((gender, number, text))
        self.assertEqual(failures[:5], [])

    def test_an_ordinal_up_to_999999999999999999_reads_back(self):
        failures = []
        random.seed(7)
        numbers = [*range(0, 10000), 10 ** 18 - 1, *(10 ** k + d for k in range(4, 18) for d in (-1, 0, 1)),
                   *(x * 10 ** k for k in range(3, 18) for x in (1, 2, 11, 100, 999, 1000, 2003)),
                   *(random.randrange(10 ** (k - 1), 10 ** k) for k in range(5, 19) for _ in range(150))]
        for number in numbers:
            if number >= 10 ** 18:
                continue
            for gender in ("masculine", "feminine", "neuter"):
                text = self.ordinal(number, gender=gender)[0]
                found = [(m.text, m.value, m.kind) for m in tag_numbers(text, "el")]
                if found != [(text, str(number), Kind.ORDINAL)]:
                    failures.append((gender, number, text))
        self.assertEqual(failures[:5], [])

    def test_a_fraction_with_a_one_word_part_reads_back(self):
        failures = []
        for bottom in (*range(2, 13), 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 1000):
            for top in (1, 2, 3, 7, 13, 99, 600):
                text = self.say(f"{top}/{bottom}")[0]
                found = [(m.text, Fraction(m.value)) for m in tag_numbers(text, "el")]
                if found != [(text, Fraction(top, bottom))]:
                    failures.append((f"{top}/{bottom}", text, found))
        self.assertEqual(failures[:5], [])


@pytest.mark.parametrize("value, text", [("2.5", "tři"), ("4.4", "čtyři")])
def test_a_fraction_reading_with_negative_places_is_the_rounded_whole(value, text):
    # 2.5 rounds half away from zero to 3, and 4.4 to 4
    assert spell(value, "cs", decimals="fraction", places=-1)[0].text == text
