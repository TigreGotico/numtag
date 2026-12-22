"""Write the writer block of hu (Hungarian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_hu.py [hu] [--check]

A number up to 2000 is one word: ezerhétszázhetvenkettő. Above 2000 a hyphen separates the groups of three digits
when the number goes on after a thousand or a million: kétezer-egy, hétmillió-négyszázkilencvenezer-ötszázharminc;
a round thousand or million stays one word: ötvenháromezer, hatvankétmillió (AkH 291). The count of «száz», «ezer»
and the scale words is the counter form «két»; a number ends in «kettő». An ordinal ends in -adik, -edik, -odik, or
-ödik, and «első» and «második» stand alone only. A fraction is the counter cardinal and the part word, the ordinal
with no -ik, which does not change after the count: egy negyed, két harmad (AkH 293), egy tizenegyed. A decimal reads as a fraction of a power of ten after
«egész»: harmincnyolc egész egy tized (AkH 293). A year above 2000 is one word: kétezertizennégy (AkH 291).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/hu.json"
PAPERS = "Papers/Languages/Uralic/Hungarian/"
CLDR = "CLDR RBNF hu (common/rbnf/hu.xml, unicode-org/cldr c0b65ae; scripts/cldr/hu.xml)"
AKH = ("A magyar helyesírás szabályai, 12th ed., MTA, 2015 (AkH), point {}; the online edition "
       "(helyesiras.mta.hu/helyesiras/default/akh12, " + PAPERS + "akh12_magyar_helyesiras_szabalyai.html) prints "
       "the point number and no page")
WIKT = ("English Wiktionary, entry «{}», Hungarian section (knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/"
        "sources/wikt-hu-{}.wikitext{})")
SINGER = ("Singer, Simplified Grammar of the Hungarian Language, 1882, p. {} (" + PAPERS
          + "singer_1882_simplified_grammar_hungarian.pdf)")
MODULE = ("English Wiktionary, Module:number list/data/hu (" + PAPERS + "wiktionary_module_number_list_data_hu.lua)")
SINGER_SPELLING = "Singer's 1882 spelling is not cited for a form; the modern spelling is that of AkH"
WIKT_PAPERS = "English Wiktionary, entry «{}», Hungarian section (" + PAPERS + "wiktionary_hu_{}.txt)"

ONE_WORD = (AKH.format(291) + ", a): \"Ha a tő- és sorszámneveket betűvel írjuk, kétezerig minden szám nevét egybeírjuk; "
            "ezen felül csak a kerek ezreseket és a milliósokat, például: tizennégy, nyolcszázkilencvenhat, "
            "ezerhétszázhetvenkettő, ötvenháromezer, hatvankétmillió\"")
HYPHEN = (AKH.format(291) + ", a): \"Kétezren felül (kivéve az évszámokat), ha az ezres után a szám még folytatódik, az "
          "összetett számnevet a hátulról számolt szokásos hármas számcsoportok szerint tagoljuk, és a csoportok közé "
          "kötőjelet teszünk, például: kétezer-egy háromezer-tizenhat negyvenhétezer-ötszázhatvanhárom "
          "hétmillió-négyszázkilencvenezer-ötszázharminc négyezer-hatszázötödik\"")
YEAR = (AKH.format(291) + ", a): \"Kétezren felül (kivéve az évszámokat)\", \"de: kétezertizennégy májusában\". A year "
        "from 2001 to 9999 is one word. A year up to 2000 is the cardinal, which is one word. No saved source writes a "
        "year above 9999, so such a year is the cardinal")
TWO = (WIKT.format("kettő", "kettő", "") + ": \"two (mostly used in place of a whole noun phrase or as a predicate, but "
       "not usually as a counter before nouns)\", \"kettő meg egy az három\"; " + WIKT.format("két", "két", "")
       + ": \"two (only as counter before nouns)\", \"két ember\"; " + AKH.format(291) + ": \"ezerhétszázhetvenkettő\", "
       "\"kétezer-egy\"; " + AKH.format(293) + ": \"két harmad\". A number ends in «kettő»; the count of «száz», «ezer», "
       "a scale word, a part word and «egész» is «két». " + SINGER.format(29) + ", footnote: \"Kettő if standing by itself, and két if followed by a "
       "substantive; for instance két ember, two men.\". " + SINGER_SPELLING)
THOUSAND = (AKH.format(291) + ": \"ezerhétszázhetvenkettő\": 1000 is «ezer» with no count; "
            + WIKT.format("ezer", "ezer", "") + " gives «egyezer» as a synonym. CLDR hu, %spellout-cardinal \"1000: "
            "ezer[­>>];\". SILVER: a group of 1 after a million is «ezer» too (\"egymillió-ezer-ötszáz\"), as in CLDR")
SCALE = (AKH.format(291) + ": \"hatvankétmillió\", \"hétmillió-négyszázkilencvenezer-ötszázharminc\"; " + CLDR
         + ", %spellout-cardinal \"1000000: <%%spellout-cardinal-initial<­millió[­>>];\", \"1000000000: "
         "<%%spellout-cardinal-initial<­milliárd[­>>];\", \"1000000000000: <%%spellout-cardinal-initial<­billió[­>>];\", "
         "\"1000000000000000: <%%spellout-cardinal-initial<­billiárd[­>>];\", %%spellout-cardinal-initial \"1: egy;\": "
         "a scale word always has its count, «egymillió». The soft hyphens of CLDR are not written")
NEGATIVE = (CLDR + ", %spellout-cardinal \"-x: mínusz >>;\"; " + WIKT.format("második", "második", "")
            + ": \"In compounds numerals, as well as in negatives, exceptionally the regularly formed term kettedik is "
            "used instead of the usual form második: tizenkettedik, huszonkettedik, ezerkettedik and mínusz kettedik\"")
ORDINAL = (AKH.format(291) + ": \"nyolcszázkilencvenhatodik, hatmilliomodik\", \"négyezer-hatszázötödik\"; "
           + WIKT.format("második", "második", "") + ": \"In compounds numerals, as well as in negatives, exceptionally "
           "the regularly formed term kettedik is used instead of the usual form második: tizenkettedik, "
           "huszonkettedik, ezerkettedik\", \"The distribution is the same with első\"; " + WIKT.format("tized", "tized", "")
           + ", usage notes: \"Compare tizedik and huszadik, tizen- and huszon-\"; " + WIKT.format("harmadik", "harmadik", "")
           + ", " + WIKT.format("ötödik", "ötödik", "") + ": ordinal numbers. The forms of 3 to 90, 100 and 1000 are those of "
           + CLDR + ", %%spellout-ordinal-larger: \"1: egyedik;\", \"2: kettedik;\", \"3: harmadik;\", \"4: negyedik;\", "
           "\"5: ötödik;\", \"6: hatodik;\", \"7: hetedik;\", \"8: nyolcadik;\", \"9: kilencedik;\", \"10: tizedik;\", "
           "\"20: huszadik;\", \"30: harminc>%%spellout-ordinal-adik>;\", \"40: negyven>>;\", \"100: "
           "száz>%%spellout-ordinal-adik>;\", \"1000: ezr>>;\". The pattern of the suffix: " + SINGER.format("28-29") + ", Table of Numerals, "
           "Ordinals: -adik after «harminc», «száz», -edik after «negyven», «ötven», «hetven», «kilencven», «ezer». " + SINGER_SPELLING + ". " + MODULE
           + ": the ordinal of 0 is: ordinal = \"nulladik\"; the ordinals of the scale words are: ordinal = \"milliomodik\", "
           "ordinal = \"milliárdodik\", ordinal = \"billiomodik\", ordinal = \"billiárdodik\". SILVER: a count before a "
           "scale word and a hyphen after it, as AkH 291 writes the cardinal (\"hétmillió-négyszázkilencvenezer-ötszázharminc\") "
           "and the ordinal (\"négyezer-hatszázötödik\"); no saved text prints an ordinal above 999999999, so "
           "«egymilliárd-egyedik» follows that pattern")
DECIMAL = (AKH.format(293) + ": \"harmincnyolc egész egy tized\"; " + AKH.format(274) + ": \"38,6 (= harmincnyolc "
           "egész hat tized); 1,23 (= egy egész huszonhárom század)\": the whole part, «egész», then the decimals as a "
           "fraction of a power of ten. " + CLDR + ", %spellout-cardinal \"x.x: << egész >>;\" reads the decimals digit by digit, "
           "which is the variant. SILVER: in both readings the count of «egész» is the counter form «két» («két egész öt "
           "tized», «két egész kettő öt»), as before a part word (AkH 293: \"két harmad\"); a digit name is «kettő», as "
           "it stands by itself")
FRACTION = (AKH.format(293) + ": \"Ha a törtszámnévnek tőszámnévi jelzője van, s a jelzett szó főnévi értékű, a kapcsolat "
            "két tagját különírjuk, például: egy negyed, két harmad, harmincnyolc egész egy tized\". The part word does "
            "not change after the count. " + WIKT.format("fél", "fél", "") + ": \"half (1/2)\"; "
            + WIKT.format("harmad", "harmad", "") + ": \"third (one of three equal parts of a whole)\"; "
            + WIKT.format("negyed", "negyed", "") + ": \"quarter, fourth (one of four equal parts)\"; "
            + WIKT.format("ötöd", "ötöd", "") + ": \"fifth (one of five equal parts of a whole)\"; "
            + WIKT_PAPERS.format("hatod", "hatod") + ": \"sixth (one of six equal parts of a whole)\"; "
            + WIKT_PAPERS.format("heted", "heted") + ": \"seventh (one of seven equal parts of a whole)\"; "
            + WIKT_PAPERS.format("nyolcad", "nyolcad") + ": \"eighth (one of eight equal parts of a whole)\"; "
            + WIKT_PAPERS.format("kilenced", "kilenced") + ": \"ninth (one of nine equal parts of a whole)\"; "
            + WIKT.format("tized", "tized", "") + ": \"a tenth (one of ten equal parts of a whole)\"; "
            + WIKT.format("század", "század", "") + ": \"one hundredth (1/100)\"; English Wiktionary, entry «ezred», "
            "Hungarian section: \"thousandth (1/1000)\". The pattern of the part word, the ordinal with no -ik: " + SINGER.format("28-29")
            + ", Table of Numerals, Distributives, with the values 1/3 to 1/10, 1/100 and 1/1000. " + SINGER_SPELLING + ". SILVER: Singer prints "
            "«másod» for 1/2; «fél» for 1/2 follows Wiktionary only")
HALVES = ("English Wiktionary, entry «másfél», Hungarian section: \"# [[one and a half]]\", with coordinate terms "
          "\"harmadfél\", \"negyedfél\", \"ötödfél\" that \"are considered archaic today\" (saved as wiktionary_en_masfel.html). "
          "Beszéd és szöveg, \"Másfél\" (2024), prints the half after a whole as separate words: \"összesen kettő és fél\", "
          "\"négy és fél órát\" (saved as beszedesszoveg_2024_masfel.html). SILVER: the odd halves 5/2 up to the "
          "cardinal maximum are the cardinal of the whole part and «és fél» (the saved texts print the pattern «négy és fél» "
          "with a small whole part; the same pattern with a large whole part, «száz és fél», «ötszázmilliárd és fél», is a "
          "generalisation that no saved text prints); no saved text prints «két és fél», so the writer gives the cardinal «kettő» "
          "and no other count; 3/2 is «másfél»; no saved text prints an even n/2 as a whole number, so the writer refuses it")
PART_NOTE = (MODULE + ": the part word of each number from 3 to 99 (fractional = \"tizenegyed\" for 11, fractional = "
             "\"huszad\" for 20, fractional = \"harmincad\" for 30), of each hundred (fractional = \"kétszázad\"), of each "
             "thousand (fractional = \"kétezred\"), of 10000, 20000, 50000 and 100000 (fractional = \"tízezred\", "
             "fractional = \"százezred\") and of the scale words (fractional = \"milliomod\", fractional = "
             "\"milliárdod\", fractional = \"billiomod\", fractional = \"billiárdod\"); for 1 fractional = \"egyed\" and "
             "for 2 fractional = {\"fél\", \"ketted\"}. " + AKH.format(27) + ": \"huszadik, huszad, huszon-\"; "
             "\"tizedik, tized, tizen-\"; " + AKH.format(131) + ": \"huszonötödmagunkkal, tizenkilenced-magunkkal\". "
             "SILVER: the part word of a denominator that no saved text prints is the ordinal with no -ik, as the listed "
             "ones are. It covers a denominator above 100 that is no listed round number (101, 231, 1001), a round "
             "multiple of 1000 that the module does not list («harmincezred», «háromszázezred», "
             "«kilencszázkilencvenkilencezred»), and a count before the part word of a scale word («kétmilliomod», "
             "«tízmilliomod»; the module lists only the bare «milliomod»). For example: the module has ordinal = \"huszonegyedik\" and fractional = \"huszonegyed\" for 21, ordinal = "
             "\"kétszázadik\" and fractional = \"kétszázad\" for 200. A denominator with a hyphen group after «ezer» or a "
             "scale word («négyezer-hatszázötöd») has no rule, as the reader does not read it (numtag issue 237). "
             "A denominator of 2 has no part word but «fél» for 1/2, and the reader reads «egy fél» as two numbers, "
             "so the writer has no other count of «fél». " + HALVES)

UNITS = ("nulla", "egy", None, "három", "négy", "öt", "hat", "hét", "nyolc", "kilenc")
TENS = {30: "harminc", 40: "negyven", 50: "ötven", 60: "hatvan", 70: "hetven", 80: "nyolcvan", 90: "kilencven"}
# 10^exponent, the cardinal word, the ordinal of the round number
SCALES = [(6, "millió", "milliomodik"), (9, "milliárd", "milliárdodik"), (12, "billió", "billiomodik"),
          (15, "billiárd", "billiárdodik")]
ORD_UNITS = ("nulladik", "egyedik", "kettedik", "harmadik", "negyedik", "ötödik", "hatodik", "hetedik", "nyolcadik",
             "kilencedik")
ORD_TENS = {30: "harmincadik", 40: "negyvenedik", 50: "ötvenedik", 60: "hatvanadik", 70: "hetvenedik",
            80: "nyolcvanadik", 90: "kilencvenedik"}
COUNT = "←%cardinal-attr←"


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(two, grouped):
    """«kettő» or «két» at the end; ``grouped`` puts a hyphen after «ezer» also below 2000, as after a million."""
    name = "cardinal" + ("-attr" if two == "két" else "") + ("-grouped" if grouped else "")
    rest = "→%" + name.removesuffix("-grouped") + "-grouped→"
    rules = [] if grouped else [R("-x", "mínusz →→", NEGATIVE if two == "kettő" else None)]
    rules += [R(0, "nulla"), R(1, "egy", ONE_WORD if not grouped and two == "kettő" else None),
              R(2, two, TWO if not grouped else None)]
    rules += [R(i, w) for i, w in enumerate(UNITS) if i >= 3]
    rules += [R(10, "tíz"), R(11, "tizen→→"), R(20, "húsz"), R(21, "huszon→→")]
    rules += [R(v, f"{w}[→→]") for v, w in TENS.items()]
    rules += [R(100, "száz[→→]"), R(200, f"{COUNT}száz[→→]")]
    rules += [R(1000, f"ezer[{'-' if grouped else ''}→→]", THOUSAND), R(2000, f"{COUNT}ezer[-→→]", HYPHEN)]
    rules += [R(10 ** e, f"{COUNT}{word}[-{rest}]", SCALE if e == 6 else None) for e, word, _ in SCALES]
    return name, rules


def ordinal_tail(grouped):
    """The ordinal at the end of a number, where 1 and 2 are «egyedik» and «kettedik»."""
    name = "ordinal-tail" + ("-grouped" if grouped else "")
    rules = [R(i, w) for i, w in enumerate(ORD_UNITS) if i >= 1]
    rules += [R(10, "tizedik"), R(11, "tizen→→"), R(20, "huszadik"), R(21, "huszon→→")]
    rules += [R(v, f"[{TENS[v]}→→|{w}]") for v, w in ORD_TENS.items()]
    rules += [R(100, "[száz→→|századik]"), R(200, f"[{COUNT}száz→→|{COUNT}századik]")]
    rules += [R(1000, f"[ezer{'-' if grouped else ''}→→|ezredik]"), R(2000, f"[{COUNT}ezer-→→|{COUNT}ezredik]")]
    rules += [R(10 ** e, f"[{COUNT}{word}-→%ordinal-tail-grouped→|{COUNT}{last}]") for e, word, last in SCALES]
    return name, rules


def ordinal():
    return "ordinal", [R("-x", "mínusz →%ordinal-tail→", NEGATIVE), R(0, ORD_UNITS[0], ORDINAL), R(1, "első"),
                       R(2, "második"), R(3, "=%ordinal-tail=")]


def year():
    return "year", [R("-x", "mínusz →→"), R(0, "=%cardinal="), R(2000, f"{COUNT}ezer[→%cardinal→]", YEAR),
                    R(10000, "=%cardinal=")]


PARTS = ("egyed", "ketted", "harmad", "negyed", "ötöd", "hatod", "heted", "nyolcad", "kilenced")
PART_TENS = {v: w.removesuffix("ik") for v, w in ORD_TENS.items()}


def part_tail():
    """The part word at the end of a denominator: the ordinal with no -ik. A hyphen group after «ezer» or a scale
    word has no rule: the reader does not read a part word with a hyphen (#237)."""
    rules = [R(i + 1, w) for i, w in enumerate(PARTS)]
    rules += [R(10, "tized"), R(11, "tizen→→"), R(20, "huszad"), R(21, "huszon→→")]
    rules += [R(v, f"[{TENS[v]}→→|{PART_TENS[v]}]") for v in TENS]
    rules += [R(100, "[száz→→|század]"), R(200, f"[{COUNT}száz→→|{COUNT}század]")]
    rules += [R(1000, "[ezer→→|ezred]"), R(2000, f"[{COUNT}ezer-→%no-part→|{COUNT}ezred]")]
    for e, word, last in SCALES:  # the part word of a scale word has no count of 1: «milliomod», «milliárdod»
        part = last.removesuffix("ik")
        rules += [R(10 ** e, f"[→%no-part→|{part}]"), R(2 * 10 ** e, f"[{COUNT}{word}-→%no-part→|{COUNT}{part}]")]
    return "part-tail", rules


def part():
    return "part", [R(1, "=%no-part="), R(2, "=%no-part="), R(3, "=%part-tail=")]


sets = [cardinal(two, grouped) for two in ("kettő", "két") for grouped in (False, True)]
sets += [year(), ordinal(), ordinal_tail(False), ordinal_tail(True), part(), part_tail(), ("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name == "year":
        return YEAR
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE
    if name.startswith("ordinal"):
        return ORDINAL + ". " + HYPHEN
    grouped = ". After a million every group of three digits that goes on takes a hyphen. " if name.endswith(
        "-grouped") else ". "
    return ONE_WORD + ". " + HYPHEN + grouped + TWO + ". " + THOUSAND + ". " + SCALE


maximum = "9" * 18
block = {
    "source": AKH.format("290-293") + "; " + CLDR + ". Hungarian counts in the long scale: «milliárd» for 10^9, "
              "«billió» for 10^12, «billiárd» for 10^15.",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}], "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "0", "maximum": maximum},
        "year": {"variants": [{"ruleset": "year", "reason": "standard"}], "maximum": maximum},
    },
    "decimal": {"word": "egész", "places": 3, "read": "fraction", "variant_read": ["digits"], "whole_ruleset": "cardinal-attr",
                "by_case": {"nominative": {"numerator": "cardinal-attr", "one": "part", "other": "part",
                                           "whole": {"one": "egész", "other": "egész"}}},
                "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "egy {denominator}", "named": {}, "words": {"1/2": "fél", "3/2": "másfél"}, "mixed_words": {"1/2": "{whole} és fél"}, "mixed_words_below": "1" + "0" * 18, "denominator": "{cardinal}",
                 "numerator": "cardinal-attr", "by_count": [{"count": r"\d+", "ruleset": "part"}],
                 "source": FRACTION + ". " + PART_NOTE},
}
splice(LEXICON, block, check="--check" in sys.argv)
