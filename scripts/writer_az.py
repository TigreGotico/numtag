"""Write the writer block of az (Azerbaijani cardinals and ordinals) from the az.wikipedia number pages and the Wiktionary headwords.

usage: python scripts/writer_az.py [az] [--check]

The words stand apart ("iyirmi beş", "yüz iyirmi beşinci"). A hundred and a thousand take no "bir"; the scale
words milyon, milyard, trilyon and katrilyon take a count. The ordinal suffix follows the last word, with four-way vowel harmony.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/az.json"
PAPERS = "Papers/Languages/Turkic/"
SOURCES = "knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/"
SAY = f"az.wikipedia, \"Say (qrammatika)\" ({PAPERS}az_wikipedia_say_dilcilik_miqdar_saylari.html)"
WIKT = f"Wiktionary, \"<word>\" ({SOURCES}wikt-az-<word>.rendered.txt)"
WIKTIONARY_FORMS = f"Wiktionary az inflected forms ({SOURCES}wikt-forms-az.json)"

SIMPLE = (SAY + ": \"Azərbaycan dilində quruluşca sadə olan müəyyən miqdar saylarının cəmi 23-dür: bir, iki, üç, dörd, beş, "
          "altı, yeddi, səkkiz, doqquz, on, iyirmi, otuz, qırx, əlli, altmış, yetmiş, səksən, doxsan, milyon.\"")
WRITTEN = (SAY + ": \"Azərbaycan dilində bəzi sayların yazılışı və tələffüzü fərqlənir. Bu cür saylar, əsasən aşağıdakılardır: "
           "dörd — [dört], səkkiz — [səkgiz], doqquz — [dokquz], altmış — [atmış]\": the script keeps «altmış» "
           "(the form «atmış» is the pronunciation)")
MINUS = WIKT + ", mənfi: \"negative\"; \"minus ( below zero degrees Celsius )\": the headword is the minus word"
ZERO = WIKT + ", sıfır: \"Cardinal : sıfır\", Numeral \"zero\""
COMPOUND = (SAY + ": \"Mürəkkəb saylar ... on iki, otuz üç, yüz iyirmi beşinci\"; \"Bitişik yazılan mürəkkəb say yoxdur.\": "
            "the parts of a number stand apart")
HUNDRED = (SAY + ": \"Məsələn: beş, on, yüz, otuz üç, yüz on və s.\"; " + WIKT + ", yüz: \"Cardinal : yüz\", derived terms "
           "\"iki yüz\", \"üç yüz\", \"dörd yüz\", \"beş yüz\", \"altı yüz\", \"yeddi yüz\", \"səkkiz yüz\", \"doqquz yüz\": "
           "the hundred takes no \"bir\" and the count comes before it")
THOUSAND = (WIKT + ", min: \"Cardinal : min\", Numeral \"thousand\": the headword stands alone for 1000 and takes no \"bir\". "
            "SILVER: no saved source prints a count before \"min\" (\"iki min\", \"yüz min\"); the writer follows the "
            "hundred (\"iki yüz\") and CLDR 48 RBNF az %spellout-cardinal, ICU 78 rendering of 2000: \"iki min\"")
MILYON = (SAY + ": the list of simple numbers ends in \"milyon\". SILVER: no saved source prints a count before \"milyon\" "
          "or the word \"milyard\"; CLDR 48 RBNF az %spellout-cardinal, ICU 78 rendering of 1000000: \"bir milyon\", of "
          "2000000: \"iki milyon\", of 1000000000: \"bir milyard\", of 2000000000: \"iki milyard\"")
AZ_SRC = PAPERS + "Azerbaijani/"
WIKIBOOKS = (f"English Wikibooks, \"Azerbaijani/Contents (Latin)/Cardinal numbers\", section 1000+ ({AZ_SRC}"
             "enwikibooks_azerbaijani_cardinal_numbers_1000plus.wikitext)")
TRILYON = (WIKIBOOKS + ": \"|align=center|'''1,000,000,000,000'''\" with \"|align=center|'''trilyon'''\", and \"After millions, all "
           "values have the same names as their English equivalents, although spelt differently (e.g. trillion = ''trilyon'' in "
           "English and Azerbaijani respectively).\"; az.wikipedia, \"Trilyon\" (" + AZ_SRC + "azwiki_Trilyon.wikitext): \"Min "
           "milyarda bərabər ədəd (say). Qısa yazılışı 10<sup>12</sup>.\"; Of Languages and Numbers, \"Azerbaijani numbers\" (" + AZ_SRC
           + "languagesandnumbers_count_in_azerbaijani.html): \"Azerbaijani language uses the short scale for big numbers\" and \"<i>bir "
           "trilyon</i> (<i>бир трилжон</i>) is 10<sup>12</sup>\"; CLDR 49, \"Verify Number Formats: Azerbaijani\" (" + AZ_SRC +
           "cldr49_verify_numbers_az.html): \"<td class='dtf-s'>2 trilyon</td>\". SILVER: no saved source prints a spelled count before "
           "\"trilyon\" except \"bir trilyon\"; the writer follows \"iki milyon\" (the count comes first)")
KATRILYON = (WIKIBOOKS + ": \"|align=center|\'\'\'1,000,000,000,000,000\'\'\'\" with \"|align=center|\'\'\'katrilyon\'\'\'\"; CLDR 48 RBNF az "
             "%spellout-cardinal, ICU 78 rendering of 1000000000000000: \"bir katrilyon\"; unicode-rbnf 2.5.2 (CLDR RBNF az data), "
             "%spellout-cardinal, rule 1000000000000000: \"←← katrilyon[ →→];\", and %spellout-ordinal, rule 1000000000000000: "
             "\"←%spellout-numbering← katrilyon→%%uncu→;\". SILVER: no saved text prints a count before \"katrilyon\" or any "
             "ordinal of it. The CLDR 49 chart \"Verify Number Formats: Azerbaijani\" (" + AZ_SRC + "cldr49_verify_numbers_az.html) "
             "prints 1.100.000.000.000.000 as \"1100 trilyon\" in its compact patterns, which stop at \"trilyon\". The writer stops below "
             "10^18 because no saved source names a word for 10^18")
SCALE_SOURCES = {12: TRILYON, 15: KATRILYON}
CARDINAL = " ".join([COMPOUND + ".", SIMPLE + ".", ZERO + ".", MINUS + ".", WRITTEN + ".", HUNDRED + ".", THOUSAND + ".", MILYON + ".", TRILYON + ".", KATRILYON + "."])

ORD_RULE = (SAY + ": \"Sıra sayları müəyyən miqdar saylarına -ıncı⁴ şəkilçisini artırmaqla düzəlir: altmışıncı, səksəninci, "
            "doqquzuncu, dördüncü.\"; \"Kökü saitlə bitən saylara qoşulduqda bu şəkilçinin ilk saiti düşür: altıncı, ikinci və "
            "s.\"; \"qırxıncı, səkkizinci, onuncu\"; \"on birinci, otuz ikinci\", \"yüz iyirmi beşinci\"")
ORD_LINES = [("bir", "birinci"), ("iki", "ikinci"), ("üç", "üçüncü"), ("dörd", "dördüncü"), ("beş", "beşinci"), ("altı", "altıncı"),
             ("yeddi", "yeddinci"), ("səkkiz", "səkkizinci"), ("doqquz", "doqquzuncu"), ("on", "onuncu"), ("iyirmi", "iyirminci"),
             ("otuz", "otuzuncu"), ("qırx", "qırxıncı"), ("əlli", "əllinci"), ("altmış", "altmışıncı"), ("yetmiş", "yetmişinci"),
             ("səksən , həştad", "səksəninci , həştadıncı"), ("doxsan", "doxsanıncı"), ("yüz", "yüzüncü"), ("min", "mininci")]
ORD_HEADWORDS = WIKT + ", the line of each headword: " + "; ".join(f'"Cardinal : {c} Ordinal : {o}"' for c, o in ORD_LINES)
ORDINAL = (ORD_RULE + ". " + ORD_HEADWORDS + ". The suffix goes on the last word and the words before it stay cardinal "
           "(\"yüz iyirmi beşinci\"). SILVER: no saved source prints sıfırıncı, milyonuncu, milyardıncı, trilyonuncu or katrilyonuncu; they follow the "
           "harmony of the last vowel (CLDR 48 RBNF az %spellout-ordinal, ICU 78 rendering of 0: \"sıfırıncı\")")
SUFFIX = ORD_RULE + ". SILVER: the suffix of a word with no printed ordinal is chosen by the harmony rule"
LOCATIVE = (SAY + ": \"Kəsr sayları müəyyən miqdar sayları və -da² şəkilçisinin köməyi ilə yaranır. Məsələn: beşdə üç (3/5)\"; "
            "\"ikidə bir\"; Wiktionary, \"-da\" (" + SOURCES + "wikt-az--da.rendered.txt): the suffix is -da after a / ı / o / u and "
            "-də after the other vowels, with no assimilation of the consonant; " + WIKTIONARY_FORMS + " lists beşdə, ikidə, "
            "altıda, altmışda, onda, mində, milyonda, milyardda, dörddə. SILVER: the locative of a "
            "word that list lacks follows the harmony rule")
FRACTION = (LOCATIVE + ". Wiktionary, \"yarım\" (" + SOURCES + "wikt-az-yarım.rendered.txt): \"Fractional : yarım\" "
            "for 1/2; " + SAY + ": \"ikidə bir\" is the other spelling of 1/2")
DECIMAL = (SAY + ": \"Kəsr sayları ... Məsələn: beşdə üç (3/5), iki tam onda beş (2,5) və s.\" prints the word \"tam\" between the "
           "whole part and the rest. SILVER: the writer says each decimal digit after \"tam\" (\"iki tam beş\", CLDR 48 RBNF az "
           "%spellout-cardinal, ICU 78 rendering of 2.5); no saved source prints that form, and the printed form \"iki tam "
           "onda beş\" has the denominator before the count, which the decimal block cannot write")

UNIT_WORDS = "sıfır bir iki üç dörd beş altı yeddi səkkiz doqquz".split()
TENS = {10: "on", 20: "iyirmi", 30: "otuz", 40: "qırx", 50: "əlli", 60: "altmış", 70: "yetmiş", 80: "səksən", 90: "doxsan"}
SCALE_WORDS = [(6, "milyon"), (9, "milyard"), (12, "trilyon"), (15, "katrilyon")]
FRONT_ROUNDED, BACK_ROUNDED, BACK, FRONT = "öü", "ou", "aı", "eəi"
SUFFIX_FORMS = {"inci": "inci", "ici-back": "ıncı", "uncu": "uncu", "uncu-front": "üncü", "nci": "nci", "nci-back": "ncı"}


def last_vowel(word):
    return next(c for c in reversed(word) if c in "aıoueəiöü")


def suffix_name(word):
    """The ordinal suffix of the word: -ıncı with four-way harmony, -ncı after a vowel."""
    vowel = last_vowel(word)
    name = ("ici-back" if vowel in BACK else "uncu" if vowel in BACK_ROUNDED else "uncu-front" if vowel in FRONT_ROUNDED
            else "inci")
    if word[-1] in "aıoueəiöü":
        return {"inci": "nci", "ici-back": "nci-back"}[name]
    return name


def ordinal_word(word):
    return word + SUFFIX_FORMS[suffix_name(word)]


def locative(word):
    return word + ("da" if last_vowel(word) in BACK + BACK_ROUNDED else "də")


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal():
    rules = [R("-x", "mənfi →→", MINUS)] + [R(i, w, ZERO if i == 0 else None) for i, w in enumerate(UNIT_WORDS)]
    rules += [R(v, f"{w}[ →→]") for v, w in TENS.items()]
    rules += [R(100, "yüz[ →→]", HUNDRED), R(200, "←← yüz[ →→]"), R(1000, "min[ →→]", THOUSAND), R(2000, "←← min[ →→]")]
    rules += [R(10 ** e, f"←← {w}[ →→]", SCALE_SOURCES.get(e, MILYON)) for e, w in SCALE_WORDS]
    return rules


def ordinal():
    rules = [R("-x", "mənfi →→")] + [R(i, ordinal_word(w)) for i, w in enumerate(UNIT_WORDS)]
    rules += [R(v, f"{w}→%ordinal-{suffix_name(w)}→") for v, w in TENS.items()]
    rules += [R(100, f"yüz→%ordinal-{suffix_name('yüz')}→"), R(200, f"←%cardinal← yüz→%ordinal-{suffix_name('yüz')}→"),
              R(1000, f"min→%ordinal-{suffix_name('min')}→"), R(2000, f"←%cardinal← min→%ordinal-{suffix_name('min')}→")]
    rules += [R(10 ** e, f"←%cardinal← {w}→%ordinal-{suffix_name(w)}→") for e, w in SCALE_WORDS]
    return rules


def locatives():
    rules = [R("-x", "mənfi →→")] + [R(i, locative(w)) for i, w in enumerate(UNIT_WORDS)]
    rules += [R(v, f"{w}→%locative-{locative(w)[len(w):]}→") for v, w in TENS.items()]
    rules += [R(100, "yüz→%locative-də→"), R(200, "←%cardinal← yüz→%locative-də→"),
              R(1000, "min→%locative-də→"), R(2000, "←%cardinal← min→%locative-də→")]
    rules += [R(10 ** e, f"←%cardinal← {w}→%locative-{locative(w)[len(w):]}→") for e, w in SCALE_WORDS]
    return rules


rulesets = {"cardinal": {"source": CARDINAL, "rules": cardinal()}, "ordinal": {"source": ORDINAL, "rules": ordinal()},
            "locative": {"source": LOCATIVE, "rules": locatives()}}
for name in ("da", "də"):
    rulesets[f"locative-{name}"] = {"source": LOCATIVE, "rules": [R(0, name), R(1, " =%locative=")]}
for name, text in SUFFIX_FORMS.items():
    if name == "nci-back": continue  # no ten or scale word ends in a back vowel
    rulesets[f"ordinal-{name}"] = {"source": SUFFIX, "rules": [R(0, text), R(1, " =%ordinal=")]}
maximum = "9" * 18
block = {
    "source": COMPOUND + ". " + SAY + ". The block counts in the short scale of the lexicon, up to katrilyon (10^15). The writer stops at 10^18 - 1 because no saved source names a word for 10^18.",
    "rulesets": rulesets,
    "forms": {"cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}], "maximum": maximum},
              "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "0", "maximum": maximum}},
    "fraction": {"mixed": False, "limit": 2, "ordinal": False, "named": {}, "ruleset": "locative",
                 "denominator": "{denominator} {numerator}", "single": "{denominator} bir", "words": {"1/2": "yarım"},
                 "variant_words": {"1/2": ["ikidə bir"]}, "source": FRACTION},
    "decimal": {"word": "tam", "places": 3, "source": DECIMAL},
}
splice(LEXICON, block, check="--check" in sys.argv)
