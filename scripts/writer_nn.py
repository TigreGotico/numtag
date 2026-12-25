"""Write the writer block of nn from CLDR RBNF nn, Nynorskordboka, Språkrådet and the scale words of the lexicon.

usage: python scripts/writer_nn.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/nn.json"
CLDR = "CLDR RBNF nn (common/rbnf/nn.xml as shipped in unicode-rbnf 2.5.1)"
NO = "Nynorskordboka (ord.uib.no; Papers/Languages/Germanic/Norwegian Nynorsk/)"
SR_FRACTION = ("Språkrådet, «Tredjedel, tredel, fjerdedel, firedel og så vidare» (Papers/Languages/Germanic/Norwegian "
               "Nynorsk/sprakradet_tredjedel-tredel-fjerdedel-firedel.html)")
ACCENT = ("Språkrådet, «Aksentteikn» (Papers/Languages/Germanic/Norwegian Nynorsk/sprakradet_aksentteikn.html): \"Vi kan "
          "bruke aksentteikn for å skilje den ubundne artikkelen ein/en frå talordet éin/én.\"")
CARDINAL = (CLDR + ", %spellout-cardinal-reale: \"1: éin;\", \"20: tjue[­→→];\", \"100: ←%spellout-cardinal-neuter← "
            "hundre[ og →→];\", \"1000: ←%spellout-cardinal-neuter← tusen[ og →→];\", \"1000000: éin million[ →→];\", "
            "\"2000000: ←← millionar[ →→];\". " + NO + ", «tjueein»: \"grunntalet 21\"; «hundre»: \"bli hundre år\"; "
            "«tusen»: \"fleire tusen fans møtte opp\": no count before a lone hundre or tusen")
GENDER = (NO + ", «ein»: \"ein meter, ei mil, eit hekto\"; " + CLDR + ", %spellout-cardinal-neuter: \"1: eitt;\". "
          + ACCENT + " \"Det var berre eitt spørsmål han ikkje greidde å svare på.\"; the gender changes only the lone 1, "
          "as the CLDR sets do")
THOUSAND_COUNT = (CLDR + ", %spellout-cardinal-reale: \"1000: ←%spellout-cardinal-neuter← tusen[ og →→];\", and "
                  "%spellout-cardinal-neuter: \"1: eitt;\", \"2: =%spellout-cardinal-reale=;\": the neuter differs only in "
                  "the lone 1, so the count of \"tusen\" is the plain count (\"tjueein tusen\"); the accent and the "
                  "lone \"hundre\" as for the cardinal")
NO_ACCENT = ("Språkrådet, «Aksentteikn» (Papers/Languages/Germanic/Norwegian Nynorsk/sprakradet_aksentteikn.html): "
             "\"Aksentteikna kan sløyfast i alle ord så nær som i namn.\"; the lone 1 is \"ein\" with no accent, "
             "the plain form is the first spelling and the accented \"éin\", \"éi\" the second")
ACCENTED = {"ein": "éin", "ei": "éi", "eitt": "eitt"}
SEVEN = CLDR + ", %spellout-cardinal-reale: \"7: sju;\". " + NO + ", «sju» (article 66341), lemma \"sju\", suggest [\"sju\"]"
SCALE = (NO + ", «million»: \"grunntalet 1 000 000\", plural \"millionar\"; «milliard»: \"tusen millionar\", plural "
         "\"milliardar\"; «billion»: \"grunntalet 1 000 000 000 000\", \"ein million millionar\"")
ORDINAL = (NO + ", «første»: \"suggest\": [\"første\", \"fyrste\"], \"rekkjetal til éin (1.)\"; «tjuande»: \"rekkjetal til 20\"; «tjueførste»: "
           "\"rekkjetal til 21\"; «hundrede»: \"rekkjetal til 100\"; «million»: \"millionte\"; «milliard»: \"milliardte\"; "
           "«billion»: \"billionte\"; «nulte» (article 53264): \"rekkjetal til null (teiknet 0)\"; «tusende» (article 82574): "
           "\"rekkjetal til 1000\"; Nynorskordboka has no «nullte» and no «tusande»; the first form listed")
SILVER_ORD = ("SILVER: \"hundre og første\" and \"to millionar første\" follow the cardinal and the "
              "Bokmål pattern of CLDR no; CLDR nn has no ordinal rules; no saved example")
FRACTION = (SR_FRACTION + ": \"Åttedel og åttandedel er heilt jamstilte former, som tredel og tredjedel, firedel og "
            "fjerdedel\", \"No er trettendel og trettandedel osb. valfrie former.\"; " + NO + ", «tredel»: \"ein tredel av "
            "løna\", plural \"tredelar\"; the writer takes the cardinal form, the first form of each pair")
SILVER_FRACTION = ("SILVER: \"ein halv\" and \"tre halve\"; a denominator from 100 is one word with \"og\" "
                   "(\"hundreogeindel\"), as in Bokmål; no saved example")

PART_ORDINAL = ("Nynorskordboka, the ordinal and «del» as a listed lemma, masculine, each \"kvar av $ like delar\" (ordbokene.no articles "
                "«tredjedel» 80670, «fjerdedel» 18124, «femtedel» 17239, «sjettedel» 64527, «sjuandedel» 66343, «åttandedel» 92999, «niandedel» 52706, «tiandedel» 78685, «ellevtedel» 14982, «tolvtedel» 79833, «milliontedel» 49792); "
                + SR_FRACTION + ": \"Åttedel og åttandedel er heilt jamstilte former, som tredel og tredjedel\", \"I tall til og med 12 kan vi velge om vi vil bruke grunntall eller ordenstall i nevneren\"")
MIXED = (NO + ", «halv» (article 28427): \"to og ein halv\"")
PART_ORDINALS = {'tredjedel': 3, 'fjerdedel': 4, 'femtedel': 5, 'sjettedel': 6, 'sjuandedel': 7, 'åttandedel': 8, 'niandedel': 9, 'tiandedel': 10, 'ellevtedel': 11, 'tolvtedel': 12}

UNITS = "null ein to tre fire fem seks sju åtte ni ti elleve tolv tretten fjorten femten seksten sytten atten nitten".split()
TENS = {20: "tjue", 30: "tretti", 40: "førti", 50: "femti", 60: "seksti", 70: "sytti", 80: "åtti", 90: "nitti"}
FIRST = ("nulte første andre tredje fjerde femte sjette sjuande åttande niande tiande ellevte tolvte trettande fjortande "
         "femtande sekstande syttande attande nittande").split()
# 10^exponent, singular, plural: the scale_noun entries of nn.json (long scale).
SCALES = [(6, "million", "millionar"), (9, "milliard", "milliardar"), (12, "billion", "billionar"),
          (15, "billiard", "billiardar"), (18, "trillion", "trillionar"), (21, "trilliard", "trilliardar")]


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(name, one, accent=False):
    """``one`` is the lone 1: "ein", "ei" or "eitt", with the accent when ``accent``; in a compound 1 is "ein"
    ("tjueein", "hundre og ein")."""
    sfx = "-accent" if accent else ""
    lone = ACCENTED[one] if accent else one
    scale_one = ACCENTED["ein"] if accent else "ein"
    rules = [R("-x", "minus →→"), R(0, "null"), R(1, lone, GENDER if one != "ein" else NO_ACCENT)]
    rules += [R(i, w, SEVEN if i == 7 else None) for i, w in enumerate(UNITS) if i > 1]
    rules += [R(t, f"{w}[→%count{sfx}→]") for t, w in TENS.items()]
    rules += [R(100, f"hundre[ og →%count{sfx}→]", CARDINAL), R(200, f"←%count{sfx}← hundre[ og →%count{sfx}→]"),
              R(1000, f"tusen[ og →%count{sfx}→]"), R(2000, f"←%count{sfx}← tusen[ og →%count{sfx}→]", THOUSAND_COUNT)]
    for exponent, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"{scale_one} {singular}[ →%count{sfx}→]", SCALE if exponent == 6 else None),
                  R(2 * 10 ** exponent, f"←%count{sfx}← {plural}[ →%count{sfx}→]")]
    return name + sfx, rules


def count(accent=False):
    """A cardinal with "ein" for 1, the count inside a number; the accent only marks the 1 of a scale word."""
    sfx = "-accent" if accent else ""
    scale_one = ACCENTED["ein"] if accent else "ein"
    rules = [R(i, w) for i, w in enumerate(UNITS)] + [R(t, f"{w}[→→]") for t, w in TENS.items()]
    rules += [R(100, "hundre[ og →→]"), R(200, "←← hundre[ og →→]"), R(1000, "tusen[ og →→]"), R(2000, "←← tusen[ og →→]")]
    for exponent, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"{scale_one} {singular}[ →→]"), R(2 * 10 ** exponent, f"←← {plural}[ →→]")]
    return "count" + sfx, rules


def ordinal(accent=False):
    sfx = "-accent" if accent else ""
    scale_one = ACCENTED["ein"] if accent else "ein"
    rules = [R("-x", "minus →→")] + [R(i, w) for i, w in enumerate(FIRST)]
    rules += [R(20, "tjuande", ORDINAL), R(21, f"tjue→%ordinal{sfx}→")]
    rules += [R(t, f"{w}→%ordinal{sfx}-ande→") for t, w in TENS.items() if t > 20]
    rules += [R(100, f"hundre→%ordinal{sfx}-de→", SILVER_ORD), R(200, f"←%count{sfx}← hundre→%ordinal{sfx}-de→"),
              R(1000, f"tus→%ordinal{sfx}-thousand→"), R(2000, f"←%count{sfx}← tus→%ordinal{sfx}-thousand→")]
    for exponent, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"[{scale_one} ]{singular}→%ordinal{sfx}-scale→"),
                  R(2 * 10 ** exponent, f"←%count{sfx}← {singular}→%ordinal{sfx}-scales→")]
    o = "ordinal" + sfx
    # After a scale word the count of a lower scale word stays: "tre milliardar ein millionte" is no 3 x 10^15.
    after = [R(0, f"=%{o}=")]
    for exponent, singular, _ in SCALES:
        after += [R(10 ** exponent, f"{scale_one} {singular}→%{o}-scale→"), R(2 * 10 ** exponent, f"=%{o}=")]
    return [(o, rules),
            (o + "-ande", [R(0, "ande"), R(1, f"=%{o}=")]),
            (o + "-de", [R(0, "de"), R(1, f" og =%{o}=")]),
            (o + "-thousand", [R(0, "ende"), R(1, f"en og =%{o}=")]),
            (o + "-after", after),
            (o + "-scale", [R(0, "te"), R(1, f" =%{o}-after=")]),
            (o + "-scales", [R(0, "te"), R(1, f"ar =%{o}-after=")])]


def denominator():
    """The word of a part: the cardinal and "del", one word ("tredel", "trettifiredel", "hundreogeindel")."""
    rules = [R(i, f"{w}del") for i, w in enumerate(UNITS) if i > 1]
    rules += [R(t, f"{w}[→%count→]del") for t, w in TENS.items()]
    rules += [R(100, "hundre[og→%count→]del", SILVER_FRACTION), R(200, "←%count←hundre[og→%count→]del"),
              R(1000, "tusen[og→%count→]del"), R(2000, "←%denominator-count←tusen[og→%count→]del")]
    for exponent, singular, _ in SCALES:
        rules += [R(10 ** exponent, f"{singular}[og→%count→]del"), R(2 * 10 ** exponent, f"←%denominator-count←{singular}[og→%count→]del")]
    return "denominator", rules


def denominator_count():
    """The count of a scale word inside a denominator, one word with it ("tohundretusendel")."""
    rules = [R(i, w) for i, w in enumerate(UNITS)] + [R(t, f"{w}[→→]") for t, w in TENS.items()]
    return "denominator-count", rules + [R(100, "hundre[og→→]"), R(200, "←←hundre[og→→]")]


def part_ordinal(name, ending):
    """The ordinal-based part word of 3 to 12 and of a millionth: "tredjedel", "tolvtedel", "milliontedel"."""
    rules = [R(0, "=%no-part=")] + [R(v, w[:-3] + ending, PART_ORDINAL if v == 3 else None)
                                    for w, v in PART_ORDINALS.items()]
    return name, rules + [R(13, "=%no-part="), R(1000000, "milliontedel"[:-3] + ending), R(1000001, "=%no-part=")]


sets = [cardinal(name, one, accent) for accent in (False, True)
        for name, one in (("cardinal-m", "ein"), ("cardinal-f", "ei"), ("cardinal-n", "eitt"))]
sets += [count(), count(True)] + ordinal() + ordinal(True) + [denominator(), denominator_count(), part_ordinal("part-ordinal-one", "del"), part_ordinal("part-ordinal-other", "delar"), ("no-part", [])]
SOURCES = {
    "cardinal-m": CARDINAL + ". " + ACCENT,
    "cardinal-f": GENDER,
    "cardinal-n": GENDER,
    **{f"cardinal-{g}-accent": ACCENT for g in "mfn"},
    "count-accent": CARDINAL,
    "count": CARDINAL,
    "ordinal": ORDINAL + ". " + SILVER_ORD,
    "ordinal-accent": ACCENT,
    "denominator": FRACTION + ". " + SILVER_FRACTION,
    "denominator-count": SILVER_FRACTION,
    "part-ordinal-one": PART_ORDINAL,
    "part-ordinal-other": PART_ORDINAL,
    "no-part": "A rule set with no rule: a denominator that has no ordinal part word raises. " + PART_ORDINAL,
}
rulesets = {name: {"source": SOURCES.get(name) or "a part of " + name.rsplit("-", 1)[0], "rules": rules}
            for name, rules in sets}
maximum = "9" * 24


def pair(name):
    return [{"ruleset": name, "reason": "standard"}, {"ruleset": name + "-accent", "reason": "variant_spelling"}]


block = {
    "source": CLDR + ". Nynorsk counts in the long scale of this lexicon: \"milliard\" for 10^9, \"billion\" for 10^12. "
              + SCALE + ".",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": pair("cardinal-m"),
                     "gender": {"masculine": pair("cardinal-m"), "feminine": pair("cardinal-f"),
                                "neuter": pair("cardinal-n")},
                     "maximum": maximum},
        "ordinal": {"variants": pair("ordinal"), "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "komma", "places": 3, "source": CLDR + ", %spellout-cardinal-reale x.x: \"←← komma →→\"."},
    "scientific": {"times": "gonger ti opphøgd i", "source": "Not checked against a grammar."},
    "fraction": {"mixed": False, "limit": 10, "single": "ein {denominator}", "plural": {"halv": "halve", "del": "delar"},
                 "named": {"2": "halv"}, "denominator": "{cardinal}del", "ruleset": "denominator",
                 "mixed_words": {"1/2": "{whole} og ein halv"}, "mixed_words_below": "1000000000000000000",
                 "variant_by_count": [[{"count": "1", "ruleset": "part-ordinal-one"}, {"count": r"\d+", "ruleset": "part-ordinal-other"}]],
                 "numerator": "count", "source": FRACTION + ". " + SILVER_FRACTION + ". " + MIXED + ". " + PART_ORDINAL + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
