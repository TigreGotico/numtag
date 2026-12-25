"""Write the writer block of lb from the official orthography, the dictionary LOD and CLDR RBNF lb.

usage: python scripts/writer_lb.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/lb.json"
SAVED = "Papers/Languages/Germanic/Luxembourgish/"
CLDR = "CLDR RBNF lb (common/rbnf/lb.xml, scripts/cldr/lb.xml)"
ORTH = ("D'Lëtzebuerger Orthografie (CPLL and ZLS, 2019, 6th printing 2024; " + SAVED
        + "cpll_zls2019_d_letzebuerger_orthografie_6oplo2024.pdf)")
LOD = "Lëtzebuerger Online Dictionnaire (LOD, open data of 2026-12-18; " + SAVED + "lod_2026-12-18_numerals_art_excerpt.xml)"
TABLE = "LOD, declension tables (" + SAVED + "lod_2026-12-18_numerals_tab_excerpt.xml)"
WIKI = "lb.wikipedia (" + SAVED + "lbwiki_2026-12-25_fractions_and_scale_words.txt)"
ONE_WORD = (ORTH + ", § 8.6, p. 69: \"Kardinalzuelen ënner enger Millioun gi klenggeschriwwen\": \"E Schaltjoer huet "
            "dräihonnertsechsasechzeg Deeg.\"")
N_RULE = (ORTH + ", § 6.1.1, p. 47: \"Den n (oder nn) gëtt prinzipiell net virun de Konsonante geschwat a geschriwwen, "
          "ausser virun d, h, n, t an z.\"")
N_COMPOUND = N_RULE + " § 6.1.2.3, p. 49: \"D’n-Reegel gëllt och an den zesummegesate Wierder\""
TENS_60_80 = (ORTH + ", § 4.3.4.8, p. 39: \"zwanzeg, drësseg, véierzeg, fofzeg, sechzeg (oder: siechzeg), siwwenzeg, "
              "achtzeg (oder: uechtzeg), nonzeg\"")
HUNDREDS = (LOD + ", «dräizénghonnert»: \"eisen neien Dësch huet dräizénghonnert Euro kascht\". LOD has an entry for each "
            "word from «eelefhonnert» to «nonzénghonnert»")
ORDINAL = (TABLE + ", «zweet»: masculine \"zweeten\", feminine \"zweet\", dative \"zweeter\", neuter \"zweet\", dative "
           "\"zweeten\". LOD, «honnertst» and «dausendst»: the stem takes -st, where " + CLDR
           + " writes \"honnerten\" and \"dausenden\"")
MILLIONTH = (WIKI + ", «Meter»: \"op den zéngmilliounsten Deel vun der Distanz\". SILVER: the count of another scale word "
             "follows this one word, and a rest keeps the " + CLDR + " order, \"eng Millioun éischten\"")
FEMININE = LOD + ", «Millioun» and «Milliard» are feminine nouns: \"zwou Milliounen Euro\""

UNITS = "null eent zwee dräi véier fënnef sechs siwen aacht néng zéng eelef zwielef dräizéng véierzéng fofzéng siechzéng " \
        "siwwenzéng uechtzéng nonzéng".split()
TENS = {20: "zwanzeg", 30: "drësseg", 40: "véierzeg", 50: "fofzeg", 60: "sechzeg", 70: "siwwenzeg", 80: "achtzeg",
        90: "nonzeg"}
FIRST = {1: "éischt", 2: "zweet", 3: "drëtt", 8: "aacht"}
# 10^exponent, singular, plural with no final n: the scale_noun entries of lb.json (long scale).
SCALES = [(6, "Millioun", "Millioune"), (9, "Milliard", "Milliarde"), (12, "Billioun", "Billioune"),
          (15, "Billiard", "Billiarde"), (18, "Trillioun", "Trillioune"), (21, "Trilliard", "Trilliarde")]
KEEPS_N = "aeiouäëéöüdhntz"


def R(value, text, source=None, radix=None, round_text=None):
    rule = {"value": str(value), "text": text + ";"}
    if radix:
        rule["radix"] = radix
    if round_text:
        rule["round"] = round_text + ";"
    if source:
        rule["source"] = source
    return rule


def zing(word):
    return word.replace("zéng", "zing").replace("néng", "ning")


def cardinal(name, one, two="zwee", seven="siwen", tens=TENS, spelling=str):
    """``one``, ``two`` and ``seven`` are the forms of 1, 2 and 7 at the end of the number."""
    units = [spelling(word) for word in UNITS]
    last = {1: one, 2: two, 7: seven}
    count = {"numbering": "count", "ten-variants": "count-ten-variants", "zing": "count-zing"}.get(name, "count")
    rules = [R("-x", "minus →→")] + [R(i, last.get(i, word)) for i, word in enumerate(units)]
    for ten, word in tens.items():
        joiner = "an" if word[0] in KEEPS_N else "a"
        rules += [R(ten, word, TENS_60_80 if ten in (60, 80) else None)]
        rules += [R(ten + u, ("een" if u == 1 else units[u]) + joiner + word, N_COMPOUND if ten + u == 41 else None)
                  for u in range(1, 10)]
    rules += [R(100, "honnert[→→]", ONE_WORD), R(200, f"←%{count}←honnert[→→]"),
              R(1000, "dausend[→→]"), R(2000, f"←%{count}←dausend[→→]")]
    for exponent, singular, plural in SCALES:
        feminine = "feminine" if singular[0] in "tT" else "feminine-count"
        rules += [R(10 ** exponent, f"eng {singular}[ →→]", FEMININE if exponent == 6 else None),
                  R(2 * 10 ** exponent, f"←%{feminine}← {plural}→%final-n→[ →→]", N_RULE if exponent == 6 else None)]
    return name, rules


def first_letter(value):
    """The first letter of a number from 1 to 999."""
    if 100 <= value < 200:
        return "h"
    lead = value // 100 if value >= 200 else value % 10 if value > 20 and value % 10 else value
    return (UNITS[lead] if lead < 20 else TENS[lead])[0]


def final_n():
    """The n of a plural scale word before the first word of the rest, or at the end of the number."""
    rules = [R(0, "n")]
    kept = True
    for value in range(1, 1000):
        if (first_letter(value) in KEEPS_N) != kept:
            kept = not kept
            rules.append(R(value, "n" if kept else ""))
    # From 1000 on the word starts with "dausend" or with the count of the thousands or of the scale word.
    for exponent in range(3, 24, 3):
        rules += [R(10 ** exponent, "n"), R(2 * 10 ** exponent, "←←")]
    return "final-n", rules


def ordinal(name, end):
    """``end`` is the ending of the declension: "en", "er" or ""."""
    rules = [R("-x", "minus →→"), R(0, "nullt" + end)]
    rules += [R(n, (FIRST.get(n) or UNITS[n] + "t") + end) for n in range(1, 20)]
    rules += [R(20, f"=%numbering=st{end}")]
    rules += [R(100, f"honnert→%{name}-tail→", ONE_WORD), R(200, f"←%count←honnert→%{name}-tail→"),
              R(1000, f"dausend→%{name}-tail→"), R(2000, f"←%count←dausend→%{name}-tail→")]
    for exponent, singular, plural in SCALES:
        feminine, count = ("feminine", "count") if singular[0] in "tT" else ("feminine-count", "count-before-scale")
        stem = singular.lower()
        rules += [R(10 ** exponent, f"eng {singular} →→", MILLIONTH if exponent == 6 else None, round_text=f"{stem}st{end}"),
                  R(2 * 10 ** exponent, f"←%{feminine}← {plural}→%final-n→ →→", round_text=f"←%{count}←{stem}st{end}")]
    return [(name, rules), (f"{name}-tail", [R(0, "st" + end), R(1, f"=%{name}=")])]


OTHER_TENS = {**TENS, 60: "siechzeg", 80: "uechtzeg"}
ZING_TENS = {ten: zing(word) for ten, word in TENS.items()}
sets = [
    cardinal("numbering", "eent"),
    cardinal("masculine", "een"),
    cardinal("masculine-older", "een", "zwéin"),
    cardinal("feminine", "eng", "zwou"),
    cardinal("dative", "engem"),
    cardinal("feminine-dative", "enger", "zwou"),
    cardinal("ten-variants", "eent", tens=OTHER_TENS),
    cardinal("zing", "eent", tens=ZING_TENS, spelling=zing),
    # The counts of "honnert" and "dausend", where "siwen" keeps its n, and those of a scale word that drops it.
    cardinal("count", "eent"),
    cardinal("count-ten-variants", "eent", tens=OTHER_TENS),
    cardinal("count-zing", "eent", tens=ZING_TENS, spelling=zing),
    cardinal("count-before-scale", "ee", seven="siwe"),
    cardinal("feminine-count", "eng", "zwou", "siwe"),
    # The whole part before "Komma" and the numerator before a part word drop the n too.
    cardinal("before-komma", "eent", seven="siwe"),
    final_n(),
    # 1100 to 1999 as hundreds: "nonzénghonnertvéieranachtzeg".
    ("hundreds", [R("-x", "minus →→"), R(0, "=%numbering="), R(1100, "←%count←honnert[→%numbering→]", HUNDREDS, radix=100),
                  R(2000, "=%numbering=")]),
    *ordinal("ordinal-en", "en"), *ordinal("ordinal-er", "er"), *ordinal("ordinal", ""),
    ("part", [R(3, "=%ordinal=el"), R(4, "Véierel"), R(5, "=%ordinal=el")]),
]
SOURCES = {
    "numbering": CLDR + ", %spellout-numbering, with the tens and the n rule of the orthography. " + ONE_WORD + ". "
                 + N_COMPOUND + ". " + LOD + ", «eent»: \"eent, zwee, dräi, lass!\"",
    "masculine": TABLE + ", «een»: masculine \"een\". " + LOD + ", «een»: \"zwou Fraen an ee Mann\"; the n goes before the noun "
                 "by the n rule",
    "masculine-older": LOD + ", «zwee»: \"männlech (zwee Ieselen, eeler Variant: zwéin Ieselen), weiblech (zwou Kéi) oder "
                       "sächlech (zwee Päerd)\"",
    "feminine": TABLE + ", «een»: feminine \"eng\". " + LOD + ", «zwee»: \"weiblech (zwou Kéi)\"",
    "dative": TABLE + ", «een»: masculine and neuter dative \"engem\"",
    "feminine-dative": TABLE + ", «een»: feminine dative \"enger\"",
    "ten-variants": TENS_60_80 + ". " + LOD + " has entries for «eenasiechzeg» and «eenanuechtzeg»",
    "zing": LOD + " has entries for the spellings «ning», «zing», «fofzing», «fofzinghonnert» and «eelefhonnert»",
    "final-n": N_RULE + " LOD: \"duerch eng nei Steier konnt de Staat siwe Milliounen Euro anzéien\"",
    "hundreds": HUNDREDS,
    "part": LOD + ", «Drëttel», «Véierel» and «Sechstel»; " + WIKI + ": \"Véier Fënneftel\", \"ee Siwentel\", \"5-7 Aachtel\", "
            "\"ee Néngtel\", \"een Zéngtel\", \"engem Zwanzegstel an engem Honnertstel\". SILVER: the other part words, the ordinal stem with -el",
}
SOURCES.update(dict.fromkeys(("ordinal-en", "ordinal-er", "ordinal"), ORDINAL + ". " + MILLIONTH))
rulesets = {name: {"source": SOURCES.get(name) or "a part of numbering or of ordinal", "rules": rules} for name, rules in sets}


def variant(ruleset, reason="standard", **more):
    return {"ruleset": ruleset, "reason": reason, **more}


maximum = "9" * 24
masculine = [variant("masculine"), variant("masculine-older", "variant_spelling", names=["older"])]
neuter = [variant("masculine"), variant("numbering", "variant_spelling")]
feminine = [variant("feminine")]
cases = {"nominative": {"masculine": masculine, "feminine": feminine, "neuter": neuter}}
cases["accusative"] = cases["nominative"]
cases["dative"] = {"masculine": [variant("dative")], "feminine": [variant("feminine-dative")], "neuter": [variant("dative")]}
ending = {"masculine": [variant("ordinal-en")], "feminine": [variant("ordinal")], "neuter": [variant("ordinal")]}
oblique = {"masculine": [variant("ordinal-en")], "feminine": [variant("ordinal-er")], "neuter": [variant("ordinal-en")]}
block = {
    "source": CLDR + ". The long scale: \"Milliard\" is 10^9 and \"Billioun\" 10^12.",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [variant("numbering"), variant("ten-variants", "variant_spelling"),
                                  variant("zing", "variant_spelling"), variant("hundreds", "variant_spelling")],
                     "gender": cases["nominative"], "case": cases, "maximum": maximum},
        "ordinal": {"variants": [variant("ordinal-en")], "gender": ending,
                    "case": {"nominative": ending, "accusative": ending, "dative": oblique, "genitive": oblique},
                    "minimum": "0", "maximum": maximum},
        "year": {"variants": [variant("hundreds"), variant("numbering", "variant_spelling")], "maximum": maximum},
    },
    "decimal": {"word": "Komma", "places": 3, "whole_ruleset": "before-komma",
                "source": CLDR + ", %spellout-cardinal-masculine x.x: \"←← Komma →→\". " + N_RULE},
    "fraction": {"mixed": False, "limit": 10,
                 "words": {"1/2": "een halleft", "3/2": "annerhallef"},
                 "mixed_words": {"1/2": "{whole} an en halleft"},
                 "named": {"2": "hallef"}, "single": "een {denominator}",
                 "plural": "", "ruleset": "part", "numerator": "masculine", "capitalise": True,
                 "numerator_by_denominator": {str(n): "count-before-scale" for n in range(3, 100) if first_letter(n) not in KEEPS_N},
                 "denominator": "{cardinal}stel",
                 "source": SOURCES["part"] + ". " + TABLE + ", «hallef»: neuter \"halleft\". " + LOD
                           + ", «annerhallef»: \"de Film dauert annerhallef Stonn\". " + WIKI + ": \"zwee an en halleft Joerzéngt\". SILVER: a count of halves"},
}
splice(LEXICON, block, check="--check" in sys.argv)
