"""Write the writer block of el (Modern Greek cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_el.py [el] [--check]

A cardinal agrees in gender where Greek declines it: one, three, four, the hundreds, «χίλια» and the count of «χιλιάδες»
(feminine). A scale word of a million or more has a neuter count: «δύο εκατομμύρια». The ordinal is a one-word stem
with the ending of the gender: «εικοστός πρώτος». The place words stop at «τρισεκατομμύριο»: 10^15 is a thousand of
them.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/el.json"
PAPERS = "Papers/Languages/Greek/"
CLDR = "CLDR RBNF el (common/rbnf/el.xml, unicode-org/cldr, cldrVersion 50; scripts/cldr/el.xml)"
WIKT = "English Wiktionary, Appendix:Greek numerals (" + PAPERS + "wiktionary_appendix_greek_numerals.wikitext)"
ONP = "ovos-number-parser numbers_el.py"
TRI = "Triantafyllidis, Λεξικό της κοινής νεοελληνικής, entry «{0}» (" + PAPERS + "triantafyllides_num_{0}.html)"
SPELLING = (CLDR + " spells «χίλιάδες» and «εννενήντα»; the writer spells «χιλιάδες» and «ενενήντα». "
            + TRI.format("χιλιάδα") + ": \"Δύο / τρεις χιλιάδες άνθρωποι\"; " + TRI.format("ενενήντα")
            + ": \"ενενήντα [enenínda] (άκλ.) αριθμτ. επίθ. απόλ.\"")
CARDINAL = (CLDR + ", %spellout-cardinal-masculine, -feminine and -neuter: «ένας», «μία», «ένα»; «τρεις», «τρία»; "
            "«διακόσιοι», «διακόσιες», «διακόσια»; \"1000: χίλιοι[ →→];\"; \"2000: ←%spellout-cardinal-feminine← "
            "χιλιάδες[ →→];\"; \"1000000: ←%spellout-cardinal-neuter← εκατομμύρια[ →→];\". " + SPELLING)
HUNDRED = (TRI.format("εκατό") + ": \"εκατό [ekató] & (μόνο για τα αριθμητικά με δύο ή περισσότερες λέξεις από το 101-199) εκατόν "
           "[ekatón]\", \"Εκατόν δέκα / εκατόν ένα / εκατόν μία\"; " + CLDR + ", \"100: εκατό[ν →→];\"")
ORDINAL = (CLDR + ", %spellout-ordinal-masculine, -feminine and -neuter: «πρώτος», «πρώτη», «πρώτο»; \"13: δέκατος[ →→];\"; "
           "\"20: εικοστός[ →→];\"; \"1000: χιλιοστός[ →→];\"; " + WIKT + ": «εικοστός πρώτος», «δισχιλιοστός». "
           "CLDR spells «εννενηκοστός», «τρετρακοσιοστή», «εξακοσιοστός» (neuter) and «όγδο» (neuter); the writer "
           "spells «ενενηκοστός», «τετρακοσιοστή», «εξακοσιοστό» and «όγδοο»; Triantafyllidis: «εννιακοσιοστός ... [λόγ. εννεακοσιοστός]», the form that the writer spells")
SCALE = (CLDR + ", \"1000000: ←%spellout-cardinal-neuter← εκατομμύρια[ →→];\", \"1000000000: ... δισεκατομμύρια\", "
         "\"1000000000000: ... τρισεκατομμύρια\"; " + WIKT + ": 10^12 «τρισεκατομμύριο». SILVER: a number from 10^15 is a "
         "count of «τρισεκατομμύρια» («χίλια τρισεκατομμύρια»), as in " + ONP + ", which counts «χίλια δισεκατομμύρια» for 10^12; "
         "CLDR and " + WIKT + " name 10^15 «τετράκις εκατομμύριο», which the reader of el does not read")
NEGATIVE = CLDR + ", %spellout-cardinal-neuter \"-x: μείον →→;\""
DECIMAL = (CLDR + ", \"x.x: ←← κόμμα →→;\": each decimal is a cardinal; " + ONP + ": «ένα κόμμα δύο πέντε»")
SCIENTIFIC = (ONP + " pronounce_number_el, scientific=True: «ένα κόμμα πέντε επί δέκα στη δύναμη του εννέα». SILVER: no saved "
              "source names the reading")
FRACTION = (TRI.format("διακοσιοστός") + ": \"το διακοσιοστό, το ένα από τα διακόσια ίσα μέρη ενός συνόλου: Tο ένα διακοσιοστό.\"; "
            + TRI.format("χιλιοστός") + ": \"Mου ανήκουν τα ογδόντα χιλιοστά του οικοπέδου.\"; " + WIKT + ": the Fraction column "
            "(«εκατοστό», «χιλιοστό»). SILVER: «μισό» for 1/2 and the neuter plural of every part word («τρία τρίτα», "
            "«πέντε εικοστά πέμπτα») follow the same pattern; " + ONP + " nice_number_el gives «μισό», «τρίτο», «δύο τρίτα». "
            "From 10000 three denominators have a word: el.wikipedia «Δύναμη του 10» rev 11550596, the table rows of 10^-4 "
            "\"δεκάκις χιλιοστό\" and of 10^-5 \"εκατοντάκις χιλιοστό\"; el.wikipedia «Ώνγκστρεμ» rev 11695937: \"μονάδα μήκους ίση "
            "με ένα δεκάκις χιλιοστό του μικρού\"; " + TRI.format("εκατομμύριο") + ", «εκατομμυριοστός»: \"το εκατομμυριοστό, το ένα από τα ένα εκατομμύριο ίσα μέρη ενός συνόλου\"")
SCALE_ORDINAL = (CLDR + ", %spellout-ordinal-masculine \"1000000: ←%spellout-cardinal-neuter← εκατομμυριοστός [ →→];\", "
                 "\"1000000000: ... δισεκατομμυριοστός[ →→];\", \"1000000000000: ... τρισεκατομμυριοστός[ →→];\"; " + WIKT
                 + ": «εκατομμυριοστός», «δισεκατομμυριοστός», «τρισεκατομμυριοστός»; " + ONP + " writes 10^6 «εκατομμυριοστός». "
                 "The ordinal of one scale word has no count. SILVER: a count stands before the scale word as in CLDR («δύο "
                 "εκατομμυριοστός»), the count is the neuter cardinal, and a scale word that a remainder follows is the "
                 "cardinal («ένα εκατομμύριο πρώτος»), as the ordinals of 20 to 99 keep the tens and units apart")
COUNTED = (CLDR + ", %spellout-ordinal-masculine \"11000: ←%spellout-cardinal-neuter← χιλιοστός[ →→];\" (radix 1000). SILVER: "
           "a number from 10000 spells the thousands as the cardinal («είκοσι μία χιλιάδες πρώτος») and the ordinal of "
           "a round count of thousands is «είκοσι χιλιοστός»; the ordinal of 10000 uses the cardinal «δέκα χιλιοστός» in place of the multiplier «δεκάκις χιλιοστός» of CLDR, "
           "which the reader does not read; no saved source prints a counted ordinal")
MIN_ZERO = CLDR + ", %spellout-ordinal-masculine \"0: μηδενικός;\", -feminine «μηδενική», -neuter «μηδενικό»"

# gender: m, f, n
ONE = {"m": "ένας", "f": "μία", "n": "ένα"}
THREE = {"m": "τρεις", "f": "τρεις", "n": "τρία"}
FOUR = {"m": "τέσσερις", "f": "τέσσερις", "n": "τέσσερα"}
UNITS = "μηδέν ένα δύο τρία τέσσερα πέντε έξι επτά οκτώ εννέα".split()
TEENS = {10: "δέκα", 11: "έντεκα", 12: "δώδεκα"}
TEEN_STEMS = {5: "δεκαπέντε", 6: "δεκαέξι", 7: "δεκαεπτά", 8: "δεκαοκτώ", 9: "δεκαεννέα"}
TENS = {20: "είκοσι", 30: "τριάντα", 40: "σαράντα", 50: "πενήντα", 60: "εξήντα", 70: "εβδομήντα", 80: "ογδόντα", 90: "ενενήντα"}
THIRTEEN = {"m": "δεκατρείς", "f": "δεκατρείς", "n": "δεκατρία"}
FOURTEEN = {"m": "δεκατέσσερις", "f": "δεκατέσσερις", "n": "δεκατέσσερα"}
HUNDRED_STEMS = {2: "διακόσι", 3: "τριακόσι", 4: "τετρακόσι", 5: "πεντακόσι", 6: "εξακόσι", 7: "επτακόσι", 8: "οκτακόσι", 9: "εννιακόσι"}
HUNDRED_END = {"m": "οι", "f": "ες", "n": "α"}
THOUSAND = {"m": "χίλιοι", "f": "χίλιες", "n": "χίλια"}
# (exponent, one, plural)
SCALES = [(6, "εκατομμύριο", "εκατομμύρια"), (9, "δισεκατομμύριο", "δισεκατομμύρια"), (12, "τρισεκατομμύριο", "τρισεκατομμύρια")]

# a stem that holds its accent takes the plain ending; the others take the accented ending
ORD_FIRST = "μηδενικ* πρώτ δεύτερ τρίτ τέταρτ πέμπτ έκτ έβδομ όγδο ένατ δέκατ ενδέκατ δωδέκατ".split()
ORD_TENS = {20: "εικοστ", 30: "τριακοστ", 40: "τεσσαρακοστ", 50: "πεντηκοστ", 60: "εξηκοστ", 70: "εβδομηκοστ", 80: "ογδοηκοστ", 90: "ενενηκοστ"}
ORD_HUNDREDS = {100: "εκατοστ", 200: "διακοσιοστ", 300: "τριακοσιοστ", 400: "τετρακοσιοστ", 500: "πεντακοσιοστ",
                600: "εξακοσιοστ", 700: "επτακοσιοστ", 800: "οκτακοσιοστ", 900: "εννιακοσιοστ"}
ORD_THOUSANDS = {1000: "χιλιοστ", 2000: "δισχιλιοστ", 3000: "τρισχιλιοστ", 4000: "τετρακισχιλιοστ", 5000: "πεντακισχιλιοστ",
                 6000: "εξακισχιλιοστ", 7000: "επτακισχιλιοστ", 8000: "οκτακισχιλιοστ", 9000: "εννεακισχιλιοστ"}
ORD_SCALES = [(6, "εκατομμυριοστ"), (9, "δισεκατομμυριοστ"), (12, "τρισεκατομμυριοστ")]
# the end of an ordinal stem: masculine, feminine, neuter, neuter plural
ORD_END = {"m": "ός", "f": "ή", "n": "ό", "p": "ά"}
ORD_PLAIN = {"m": "ος", "f": "η", "n": "ο", "p": "α"}


def R(value, text, source=None, radix=None):
    rule = {"value": str(value), "text": text + ";"}
    if radix:
        rule["radix"] = radix
    if source:
        rule["source"] = source
    return rule


def cardinal(g):
    rules = [R("-x", "μείον →→", NEGATIVE), R(0, "μηδέν")]
    rules += [R(1, ONE[g], CARDINAL), R(2, "δύο"), R(3, THREE[g]), R(4, FOUR[g])]
    rules += [R(i, UNITS[i]) for i in range(5, 10)]
    rules += [R(v, w) for v, w in TEENS.items()]
    rules += [R(13, THIRTEEN[g]), R(14, FOURTEEN[g])]
    rules += [R(10 + i, w) for i, w in TEEN_STEMS.items()]
    rules += [R(v, f"{w}[ →→]") for v, w in TENS.items()]
    rules += [R(100, "[εκατόν →→|εκατό]", HUNDRED)]
    rules += [R(100 * k, f"{w}{HUNDRED_END[g]}[ →→]") for k, w in HUNDRED_STEMS.items()]
    rules += [R(1000, f"{THOUSAND[g]}[ →→]"), R(2000, "←%cardinal-f← χιλιάδες[ →→]")]
    for e, one, many in SCALES:
        rules += [R(10 ** e, f"ένα {one}[ →→]", SCALE if e == 6 else None),
                  R(2 * 10 ** e, f"←%cardinal-n← {many}[ →→]")]
    return f"cardinal-{g}", rules


def ordinal(g, plural=False, part=False):
    """The ordinal rules; ``part`` is the fraction word: «μισό» for 2, no word for 1."""
    end = ORD_END["p" if plural else g]
    rest = f"[ →%ordinal-{'p' if plural else g}→]" if part else "[ →→]"
    plain = ORD_PLAIN["p" if plural else g]
    first = ORD_FIRST[1:] if plural and not part else ORD_FIRST
    rules = [R(i, w[:-1] + end if w.endswith("*") else w + plain, ORDINAL if i == 0 else None)
             for i, w in enumerate(first, len(ORD_FIRST) - len(first))]
    if part:
        rules = [R(0, "=%no-part="), R(1, "=%no-part="), R(2, "μισά" if plural else "μισό", FRACTION)] + rules[3:]
    rules += [R(13, "δέκατ" + plain + rest)]
    rules += [R(v, f"{w}{end}{rest}") for v, w in {**ORD_TENS, **ORD_HUNDREDS, **ORD_THOUSANDS}.items()]
    if part:
        for value, stem in ((10000, "δεκάκις χιλιοστ"), (100000, "εκατοντάκις χιλιοστ"), (10 ** 6, "εκατομμυριοστ")):
            rules += [R(value, stem + end, FRACTION), R(value + 1, "=%no-part=")]
    else:
        rules.append(R(10000, f"←%cardinal-n← χιλιοστ{end}[ →→]", COUNTED, radix=1000))
        for e, stem in ORD_SCALES:
            rules += [R(10 ** e, f"{stem}{end}[ →→]", SCALE_ORDINAL if e == 6 else None),
                      R(2 * 10 ** e, f"←%cardinal-n← {stem}{end}[ →→]")]
    return rules


def ordinal_set(g, plural=False, part=False):
    name = "part" if part else "ordinal"
    return f"{name}-{'p' if plural else g}", ordinal(g, plural, part)


sets = [cardinal(g) for g in ("m", "f", "n")]
sets += [ordinal_set(g) for g in ("m", "f", "n")]
sets += [ordinal_set("n", plural=True)]
sets += [ordinal_set("n", part=True), ordinal_set("n", plural=True, part=True), ("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + FRACTION
    if name.startswith("part"):
        return FRACTION
    if name.startswith("ordinal"):
        return ORDINAL
    return CARDINAL + ". " + HUNDRED + ". " + SCALE


def variants(name):
    return [{"ruleset": name, "reason": "standard"}]


block = {
    "source": CLDR + "; " + WIKT + "; " + ONP + " (the spellings that the writer checks). " + SPELLING,
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": variants("cardinal-n"),
                     "gender": {"masculine": variants("cardinal-m"), "feminine": variants("cardinal-f"),
                                "neuter": variants("cardinal-n")}, "maximum": "9" * 18},
        "ordinal": {"variants": variants("ordinal-m"),
                    "gender": {"masculine": variants("ordinal-m"), "feminine": variants("ordinal-f"),
                               "neuter": variants("ordinal-n")}, "minimum": "0", "maximum": "9" * 18},
    },
    "decimal": {"word": "κόμμα", "places": 3, "read": "digits", "source": DECIMAL},
    "scientific": {"times": "επί δέκα στη δύναμη του", "source": SCIENTIFIC},
    "fraction": {"mixed": False, "limit": 10, "single": "ένα {denominator}", "named": {}, "words": {"1/2": "μισό"},
                 "denominator": "{cardinal}", "numerator": "cardinal-n",
                 "by_count": [{"count": "1", "ruleset": "part-n"}, {"count": r"\d+", "ruleset": "part-p"}],
                 "source": FRACTION},
}
splice(LEXICON, block, check="--check" in sys.argv)
