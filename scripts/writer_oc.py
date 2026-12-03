"""Write the writer block of oc (cardinals) from Omniglot, "Numbers in Occitan", the fr.wiktionary entries of the
Occitan numerals and the forms of the lexicon.

usage: python scripts/writer_oc.py oc [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/oc.json"
OMNI = ("Omniglot, \"Numbers in Occitan\" (Papers/Languages/Romance/Occitan/omniglot_numbers_occitan.html): "
        "\"1 un\", \"2 dos\", \"3 tres\", \"4 quatre\", \"5 cinc\", \"6 sièis\", \"7 sèt\", \"8 uèch\", \"9 nòu\", "
        "\"10 dètz\", \"11 onze\", \"12 dotze\", \"13 tretze\", \"14 catòrze\", \"15 quinze\", \"16 setze\", "
        "\"17 dètz e sèt\", \"18 dètz e uèch\", \"19 dètz e nòu\", \"20 vint\", \"21 vint e un\", \"22 vint e dos\", "
        "\"29 vint e nòu\", \"30 trenta\", \"40 quaranta\", \"50 cinquanta\", \"60 seissanta\", \"70 setanta\", "
        "\"80 ochanta\", \"90 nonanta\", \"100 cent\", \"200 dos cents\", \"300 tres cents\", \"1 000 mila\", "
        "\"2 000 dos mila\", \"10 000 dètz mila\", \"100 000 cent mila\", \"1 000 000 un milion\", "
        "\"1 000 000 000 un miliard\". The page names no dialect; the classical orthography is the one of the "
        "fr.wiktionary entries (\"oc-norme classique\")")
WIKT = ("fr.wiktionary (Papers/Languages/Romance/Occitan/wiktionary_fr_occitan_numerals.json, refs Lo Congrès, "
        "Cantalausa, Laux, Ubaud): \"un\" \"(f : una)\", \"dos\" \"équiv-pour des noms féminins doas\", the derived "
        "cardinals of \"vint\" \"vint e un\", \"vint e dos, vint e doas\" and of \"trenta\" \"trenta un\", \"trenta dos, "
        "trenta doas\", \"cent\" \"Dos cents mètres\", \"milion\" and \"miliard\" (masculine nouns)")
SILVER = ("SILVER, with the source of the lexicon entry (ovos-number-parser numbers_oc.py, a lead that cites Lo "
          "Congrès, dicod'Òc): \"zèro\", the rest after a hundred or after \"mila\" with no joiner (\"dos cents trenta\", "
          "\"mila dos cents\"), \"bilion\" 10^12, and the long scale")
UNITS = "zèro un dos tres quatre cinc sièis sèt uèch nòu dètz onze dotze tretze catòrze quinze setze".split()
TENS = "vint trenta quaranta cinquanta seissanta setanta ochanta nonanta".split()
# 10^exponent, singular, plural: the scale_noun entries of oc.json.
SCALES = [(6, "milion", "milions"), (9, "miliard", "miliards"), (12, "bilion", "bilions")]


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(name, feminine=False, mil=False):
    """A rule set for the cardinals. The feminine takes "una" and "doas" in the compounds and before "mila"."""
    one, two = ("una", "doas") if feminine else ("un", "dos")
    units = UNITS[:]
    units[1], units[2] = one, two
    thousand = "mil" if mil else "mila"
    rules = [R("-x", "mens →→")] + [R(i, w) for i, w in enumerate(units)]
    rules += [R(17, "dètz e sèt"), R(18, "dètz e uèch"), R(19, "dètz e nòu")]
    rules += [R(20, "vint[ e →→]")] + [R(30 + 10 * i, f"{w}[ →→]") for i, w in enumerate(TENS[1:])]
    rules += [R(100, "cent[ →→]")]
    rules += [R(100 * h, f"{units[h]} cents[ →→]") for h in range(2, 10)]
    rules += [R(1000, f"{thousand}[ →→]"), R(2000, f"←← {thousand}[ →→]")]
    for exponent, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"un {singular}[ →→]"), R(2 * 10 ** exponent, f"←%cardinal-m← {plural}[ →→]")]
    return name, rules


specs = [cardinal("cardinal-m"), cardinal("cardinal-m-mil", mil=True), cardinal("cardinal-f", True),
         cardinal("cardinal-f-mil", True, True)]
M_SOURCE = (OMNI + ". " + WIKT + ". 17 to 19 and 21 to 29 join with \"e\" (\"dètz e sèt\", \"vint e un\"); 31 to 99 "
            "have none (\"trenta un\"). The hundreds 200 to 900 are the count and \"cents\" (\"dos cents\"), 100 is "
            "\"cent\", and the thousand is the invariable \"mila\" with no \"un\" before it. " + SILVER)
SOURCES = {
    "cardinal-m": M_SOURCE,
    "cardinal-m-mil": M_SOURCE + ". This set writes \"mil\", the variant of \"mila\" (fr.wiktionary, \"mil\": "
                                 "\"variantes mila\"), for the thousand",
    "cardinal-f": (OMNI + ". " + WIKT + ". The feminine of \"un\" is \"una\" and of \"dos\" is \"doas\", in \"vint e una\", "
                   "\"vint e doas\", \"trenta una\" and \"trenta doas\". SILVER: the feminine count before \"cents\" "
                   "(\"doas cents\", \"cents\" invariable) and before \"mila\" (\"doas mila\") has no saved source; a "
                   "count before a scale noun is masculine, as the noun is. " + SILVER),
    "cardinal-f-mil": "The set cardinal-f with \"mil\", the variant of \"mila\" (fr.wiktionary, \"mil\": \"variantes mila\")",
}
rulesets = {name: {"source": SOURCES[name], "rules": rules} for name, rules in specs}
maximum = "9" * (6 + 12)
forms = {"cardinal": {"variants": [{"ruleset": "cardinal-m", "reason": "standard"},
                                   {"ruleset": "cardinal-m-mil", "reason": "variant_spelling"}],
                      "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"},
                                               {"ruleset": "cardinal-m-mil", "reason": "variant_spelling"}],
                                 "feminine": [{"ruleset": "cardinal-f", "reason": "standard"},
                                              {"ruleset": "cardinal-f-mil", "reason": "variant_spelling"}]},
                      "maximum": maximum}}
block = {
    "source": OMNI + ". The block spells the cardinals in the long scale of this lexicon (milion, miliard, bilion) with "
              "a count up to 999999 before \"bilion\", so the maximum is 999999999999999999.",
    "rulesets": rulesets,
    "forms": forms,
    "decimal": {"word": "virgula", "places": 3, "read": "number",
                "source": "The lexicon entry \"virgula\" (ovos-number-parser numbers_oc.py, a lead). SILVER: the "
                          "decimals read as one number, as in pt-PT, and no saved source reads a decimal part"},
}
splice(LEXICON, block, check="--check" in sys.argv)
