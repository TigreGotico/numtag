"""Write the writer block of cs from the Internetová jazyková příručka (ÚJČ AV ČR), CLDR RBNF cs and the scale
words of the lexicon.

usage: python scripts/writer_cs.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/cs.json"
CLDR = "CLDR RBNF cs (common/rbnf/cs.xml as shipped in unicode-rbnf 2.5.1)"
IJP = ("Internetová jazyková příručka (ÚJČ AV ČR), «Členění čísel, víceslovné číslovkové výrazy» "
       "(Papers/Languages/Slavic/ijc_prirucka_791_viceslovne_cislovkove_vyrazy.html)")
WORDS = (IJP + ": \"píšeme každé slovo zvlášť, např. dvacet jedna, padesát čtyři, devět set, dva tisíce (jedno) sto "
         "šedesát osm, dva tisíce dvě stě třicet jedna, jeden milion tři sta tisíc sedm set osmdesát tři\"")
ORDINAL = IJP + ": \"dvacátý pátý, stý padesátý, čtyřstý sedmdesátý osmý, tisící devítistý padesátý šestý\""
SCALE = (CLDR + ", %spellout-cardinal-masculine: \"2000: ←%spellout-cardinal-masculine← "
         "$(cardinal,one{tisíc}few{tisíce}other{tisíc})$\", \"2000000: … milióny\", \"5000000: … miliónů\"; the "
         "spelling \"milion\" of " + IJP + " (\"jeden milion tři sta tisíc\")")
COUNT = (IJP + ": \"0,1 – nula/žádná celá jedna (desetina)\", \"5,1 – pět celých jedna (desetina)\": a number "
         "with no counted noun reads 1 as \"jedna\"")
SILVER_ORD = ("SILVER: the joined count of a round scale word (\"dvoutisící\", \"třítisící\", \"dvoumiliontý\") by the "
              "pattern of \"čtyřstý\", \"devítistý\" in " + IJP + "; no saved example")
SILVER_BIG = ("SILVER: a count of 10 or more before a scale word stays a cardinal and only the last word is ordinal "
              "(\"dvacet pět tisící\", \"dvacet pět tisíc první\"); no saved example of a joined form")
SILVER_PART = ("SILVER: a part from 11 to 99 is one word, with the units first and \"a\" as in \"pětadvacátý\" of "
               "the Internetová jazyková příručka (\"jedenáctina\", \"pětadvacetina\"); another part above 99 is the ordinal "
               "(\"jedna stá první\"); no saved example")
FRACTION = ("Internetová jazyková příručka (ÚJČ AV ČR), «Členění čísel»: \"1000,05 – tisíc celých pět setin\", "
            "\"0,1 – nula celá jedna (desetina)\", \"0,2 – nula celá dvě (desetiny)\", \"0,5 – nula celá pět (desetin)\": "
            "the part is \"-ina\" after 1, \"-iny\" after 2 to 4 and \"-in\" after 5 or more")
DECIMAL = (IJP + ": \"1,2 – jedna celá dvě (desetiny)\", \"2,3 – dvě celé tři (desetiny)\", \"5,1 – pět celých jedna "
           "(desetina)\", \"25,4 – dvacet pět celých čtyři (desetiny)\", \"103,8 – sto tři celé/celých osm (desetin)\", "
           "\"1000,05 – tisíc celých pět setin\", \"0,1 – nula/žádná celá jedna (desetina)\": the whole part and the "
           "decimals are feminine cardinals, and the whole word agrees with the whole part")
DECIMAL_WRITTEN = ("Written: the denominator that the page shows in parentheses, and the first form of \"celé/celých\". "
                   "Attested and not written: \"žádná\" for \"nula\", \"jedna celá dva\" with no denominator, "
                   "\"celých\" after 103 and 1024")
DECIMAL_SILVER = ("SILVER: the whole word and the denominator of a number that ends in 1 (21, 101) follow the last "
                  "numeral as in \"sto tři celé\" (the page gives no such number), 3,14 as \"tři celé čtrnáct setin\" "
                  "by the pattern of \"pět setin\", and any reading with four or more decimals")
AGREE = (IJP + ": \"dvě celé tři\", \"pět celých jedna\", \"sto tři celé/celých osm\": the whole word agrees with the "
         "last numeral, \"celé\" after 2 to 4. SILVER: the singular after 21 and 101, and \"celých\" after 12 to 14, "
         "that the page does not show")

PARADIGMS = "Internetová jazyková příručka (ÚJČ AV ČR), tables in Papers/Languages/Slavic/Czech/prirucka_cislovky_paradigms/"
CARDINAL_CASE = (PARADIGMS + "jedna.txt: \"2. pád | jedné\", \"4. pád | jednu\", \"7. pád | jednou\"; id_jeden.txt (m. živ.): "
                 "\"2. pád | jednoho\", \"3. pád | jednomu\", \"6. pád | jednom\", \"7. pád | jedním\"; id_jeden_1.txt "
                 "(m. neživ.): \"4. pád | jeden\"; dva.txt: \"2. pád | dvou\", \"3. pád | dvěma\", \"4. pád | dva, dvě\"; "
                 "tři.txt: \"2. pád | tří, třech\", \"3. pád | třem\", \"7. pád | třemi\"; čtyři.txt: \"2. pád | čtyř, "
                 "čtyřech\", \"3. pád | čtyřem\", \"7. pád | čtyřmi\"; \"Podoba třech ve 2. pádě je hovorová\" (tři.txt), "
                 "so the second spelling of the genitive is \"třech\", \"čtyřech\". The neuter \"jedno\" has no printed table "
                 "(id_jedno.txt is empty), so no neuter case set exists. The writer reads 1 to 4 only; a greater count has "
                 "no rule")
ORDINAL_CASE = (IJP.replace("«Členění čísel, víceslovné číslovkové výrazy» (Papers/Languages/Slavic/ijc_prirucka_791_viceslovne_cislovkove_vyrazy.html)",
                            "(Papers/Languages/Slavic/Czech/prirucka_cislovky_paradigms/první.txt)")
                + ", entry první: \"prvního (1.) ledna\" (genitive masculine); "
                "Papers/Languages/Slavic/Czech/czechonline_g11_hodiny_en.pdf: \"After the phrase půl…, the ordinal genitive of "
                "the feminine form is used (půl druhé, půl třetí, půl desáté, except for the phrase půl jedné)\". "
                "SILVER: every other form. No saved file prints an ordinal paradigm; the forms follow the adjective "
                "declension from the nominative ending, hard \"-ý\" (m gen \"-ého\", f gen and loc \"-é\"), soft \"-í\" "
                "(m gen \"-ího\", f gen and loc \"-í\"), by the printed \"prvního\", \"druhé\", \"třetí\", \"desáté\"")

UNITS = ("nula jedna dva tři čtyři pět šest sedm osm devět deset jedenáct dvanáct třináct čtrnáct patnáct šestnáct "
         "sedmnáct osmnáct devatenáct").split()
TENS = {20: "dvacet", 30: "třicet", 40: "čtyřicet", 50: "padesát", 60: "šedesát", 70: "sedmdesát", 80: "osmdesát",
        90: "devadesát"}
HUNDREDS = {100: "sto", 200: "dvě stě", 300: "tři sta", 400: "čtyři sta", 500: "pět set", 600: "šest set",
            700: "sedm set", 800: "osm set", 900: "devět set"}
FIRST = ("nultý první druhý třetí čtvrtý pátý šestý sedmý osmý devátý desátý jedenáctý dvanáctý třináctý čtrnáctý "
         "patnáctý šestnáctý sedmnáctý osmnáctý devatenáctý").split()
TENTHS = {20: "dvacátý", 30: "třicátý", 40: "čtyřicátý", 50: "padesátý", 60: "šedesátý", 70: "sedmdesátý",
          80: "osmdesátý", 90: "devadesátý"}
PREFIX = {2: "dvou", 3: "tří", 4: "čtyř", 5: "pěti", 6: "šesti", 7: "sedmi", 8: "osmi", 9: "devíti"}
HUNDREDTHS = {100: "stý", **{k * 100: p + "stý" for k, p in PREFIX.items()}}
# 10^exponent, singular, few (after 2-4), other, ordinal: the scale words of cs.json (long scale).
SCALES = [(3, "tisíc", "tisíce", "tisíc", "tisící"), (6, "milion", "miliony", "milionů", "miliontý"),
          (9, "miliarda", "miliardy", "miliard", "miliardtý"), (12, "bilion", "biliony", "bilionů", "biliontý"),
          (15, "biliarda", "biliardy", "biliard", "biliardtý")]
GENDER = {"m": ("jeden", "dva"), "f": ("jedna", "dvě"), "n": ("jedno", "dvě")}
PART = {2: "polovin", 3: "třetin", 4: "čtvrtin", 5: "pětin", 6: "šestin", 7: "sedmin", 8: "osmin", 9: "devítin",
        10: "desetin", 100: "setin", 1000: "tisícin", 10 ** 6: "miliontin"}


def R(value, text, source=None, round_text=None):
    rule = {"value": str(value), "text": text + ";"}
    if round_text:
        rule["round"] = round_text + ";"
    if source:
        rule["source"] = source
    return rule


def tail(g):
    """1 to the maximum inside a number: "jedna" for 1 ("dvacet jedna"), the gender form of 2."""
    rules = [R(1, "jedna", WORDS), R(2, GENDER[g][1])] + [R(i, w) for i, w in enumerate(UNITS) if i > 2]
    rules += [R(t, f"{w}[ →→]") for t, w in TENS.items()] + [R(h, f"{w}[ →→]") for h, w in HUNDREDS.items()]
    for exponent, singular, *_ in SCALES:
        one = singular if exponent == 3 else ("jeden " if singular.endswith("n") else "jedna ") + singular
        rules += [R(10 ** exponent, f"{one}[ →→]"), R(2 * 10 ** exponent, f"←%sc-{singular}←[ →→]")]
    return f"tail-{g}", rules


def cardinal(g):
    one = "jedna" if g == "c" else GENDER[g][0]
    return f"cardinal-{g}", [R("-x", "minus →→"), R(0, "nula"), R(1, one, COUNT if g == "c" else None),
                             R(2, f"=%tail-{'m' if g == 'c' else g}=")]


def scale_count(singular, few, other):
    """The count of a scale word and the word: "dva tisíce", "pět tisíc", "dvacet dva tisíce"."""
    female = singular.endswith("a")
    rules = [R(0, other), R(1, f"jedna {other}"), R(2, f"={'%tail-f' if female else '%tail-m'}= {few}"),
             R(5, f"=%tail-m= {other}")]
    rules += [R(t, f"{w} →→") for t, w in TENS.items()] + [R(h, f"{w} →→") for h, w in HUNDREDS.items()]
    return f"sc-{singular}", rules


# The ending of an ordinal by the nominative ending, the gender and the case.
ENDINGS = {"ý": {("m", "nominative"): "ý", ("f", "nominative"): "á", ("n", "nominative"): "é",
                 ("m", "genitive"): "ého", ("f", "genitive"): "é", ("f", "prepositional"): "é"},
           "í": {("m", "nominative"): "í", ("f", "nominative"): "í", ("n", "nominative"): "í",
                 ("m", "genitive"): "ího", ("f", "genitive"): "í", ("f", "prepositional"): "í"}}
# The cardinals 1 to 4 by case: the masculine, the feminine, the second spelling of the genitive, the animate
# masculine accusative.
CASES = {
    "genitive": {"m": "jednoho dvou tří čtyř", "f": "jedné dvou tří čtyř"},
    "dative": {"m": "jednomu dvěma třem čtyřem", "f": "jedné dvěma třem čtyřem"},
    "accusative": {"m": "jeden dva tři čtyři", "f": "jednu dvě tři čtyři"},
    "instrumental": {"m": "jedním dvěma třemi čtyřmi", "f": "jednou dvěma třemi čtyřmi"},
    "prepositional": {"m": "jednom dvou třech čtyřech", "f": "jedné dvou třech čtyřech"},
}
GENITIVE_COLLOQUIAL = {"m": "jednoho dvou třech čtyřech", "f": "jedné dvou třech čtyřech"}
ACCUSATIVE_ANIMATE = "jednoho dva tři čtyři"
ORDINAL_CASES = (("m", "genitive"), ("f", "genitive"), ("f", "prepositional"))


def form(word, g, case="nominative"):
    """The ordinal of the gender and case: a hard "-ý" takes "-á" (f) and "-é" (n); a soft "-í" stays."""
    return word[:-1] + ENDINGS[word[-1]][g, case]


def ordinal(g, case="nominative"):
    name = f"ordinal-{g}" + ("" if case == "nominative" else f"-{case}")
    rules = [R("-x", "minus →→")] + [R(i, form(w, g, case), ORDINAL if i == 1 else None) for i, w in enumerate(FIRST)]
    rules += [R(t, f"{form(w, g, case)}[ →→]") for t, w in TENTHS.items()]
    rules += [R(h, f"{form(w, g, case)}[ →→]") for h, w in HUNDREDTHS.items()]
    for exponent, singular, _, _, ordinal_word in SCALES:
        if exponent > 3:  # SILVER_BIG: with a rest, the scale word stays a cardinal
            one = ("jeden " if singular.endswith("n") else "jedna ") + singular
            rules += [R(10 ** exponent, f"{one} →→", None, form(ordinal_word, g, case)),
                      R(2 * 10 ** exponent, f"←%sc-{singular}← →→", None, f"←%prefix←{form(ordinal_word, g, case)}"),
                      dict(R(10 * 10 ** exponent, f"←%sc-{singular}← →→", None, f"←%tail-m← {form(ordinal_word, g, case)}"),
                           radix=1000)]
            continue
        rules += [R(10 ** exponent, f"{form(ordinal_word, g, case)}[ →→]"),
                  R(2 * 10 ** exponent, f"←%prefix←{form(ordinal_word, g, case)}[ →→]", SILVER_ORD if exponent == 3 else None),
                  dict(R(10 * 10 ** exponent, f"←%sc-{singular}← →→", SILVER_BIG if exponent == 3 else None,
                         f"←%tail-m← {form(ordinal_word, g, case)}"), radix=1000)]
    return name, rules


def prefix():
    return "prefix", [R(1, "jedno")] + [R(k, w) for k, w in PREFIX.items()]


JOINED = {1: "jedn", 2: "dva", 3: "tři", 4: "čtyři", 5: "pět", 6: "šest", 7: "sedm", 8: "osm", 9: "devět"}


def part_words(ending):
    """value -> the word of a part: "třetina", "jedenáctina", "pětadvacetina"."""
    words = {v: stem + ending for v, stem in PART.items() if v <= 10}
    words.update({i: f"{w}in{ending}" for i, w in enumerate(UNITS) if 11 <= i})
    for t, w in TENS.items():
        words[t] = f"{w}in{ending}"
        words.update({t + u: f"{unit}a{w}in{ending}" for u, unit in JOINED.items()})
    return words


def part(name, ending, g):
    """The word of a part; above 99 the round 100, 1000 and 10^6, else the ordinal of the gender."""
    rules = [R(v, w, FRACTION if v == 3 else None) for v, w in part_words(ending).items()]
    rules += [R(v, f"=%ordinal-{g}=", SILVER_PART if v == 100 else None, PART[v] + ending) for v in (100, 1000, 10 ** 6)]
    rules += [R(200, f"=%ordinal-{g}="), R(2000, f"=%ordinal-{g}="), R(2 * 10 ** 6, f"=%ordinal-{g}=")]
    return name, sorted(rules, key=lambda rule: int(rule["value"]))


def cardinal_case(name, words):
    """The cardinals 1 to 4 of a case; a count above 4 calls a rule set that has no rule."""
    rules = [R(i, w) for i, w in enumerate(words.split(), 1)] + [R(5, "=%no-case-above-4=")]
    return name, rules


def cardinal_cases():
    sets = []
    for case, genders in CASES.items():
        sets += [cardinal_case(f"cardinal-{g}-{case}", words) for g, words in genders.items()]
    sets += [cardinal_case(f"cardinal-{g}-genitive-colloquial", words) for g, words in GENITIVE_COLLOQUIAL.items()]
    return sets + [cardinal_case("cardinal-m-accusative-animate", ACCUSATIVE_ANIMATE), ("no-case-above-4", [])]


sets = ([tail(g) for g in GENDER] + [cardinal(g) for g in (*GENDER, "c")]
        + [scale_count(singular, few, other) for _, singular, few, other, _ in SCALES]
        + [ordinal(g) for g in GENDER] + [ordinal(g, case) for g, case in ORDINAL_CASES] + cardinal_cases() + [prefix(), part("part-1", "a", "f"), part("part-2", "y", "n"), part("part-5", "", "n")])
SOURCES = {
    "cardinal-m": CLDR + ", %spellout-cardinal-masculine, with the scale words of this lexicon. " + WORDS + ". " + SCALE,
    "cardinal-c": COUNT + ". " + WORDS,
    "cardinal-f": CLDR + ", %spellout-cardinal-feminine: \"1: jedna;\", \"2: dvě;\"",
    "cardinal-n": CLDR + ", %spellout-cardinal-neuter: \"1: jedno;\", \"2: dvě;\"",
    "ordinal-m": ORDINAL + ". " + SILVER_ORD,
    "ordinal-f": ORDINAL + ": the feminine \"-á\"",
    "ordinal-n": ORDINAL + ": the neuter \"-é\"",
    "prefix": SILVER_ORD,
    "no-case-above-4": "A rule set with no rule: a case form of a count above 4 raises. " + CARDINAL_CASE,
}
SOURCES.update({name: ORDINAL_CASE for name, _ in (ordinal(g, case) for g, case in ORDINAL_CASES)})
SOURCES.update({name: CARDINAL_CASE for name, _ in cardinal_cases()})
SOURCES.update({f"tail-{g}": WORDS for g in GENDER})
SOURCES.update({f"sc-{s}": SCALE for _, s, *_ in SCALES})
SOURCES.update({f"part-{n}": FRACTION + ". " + SILVER_PART for n in (1, 2, 5)})
rulesets = {name: {"source": SOURCES.get(name) or "a part of " + name.rsplit("-", 1)[0], "rules": rules}
            for name, rules in sets}


def standard(name):
    return [{"ruleset": name, "reason": "standard"}]


def cardinal_by_case():
    table = {"nominative": {"masculine": standard("cardinal-m"), "feminine": standard("cardinal-f"),
                            "neuter": standard("cardinal-n"), "variants": standard("cardinal-c")}}
    for case in CASES:
        table[case] = {gender: standard(f"cardinal-{g}-{case}")
                       for gender, g in (("masculine", "m"), ("feminine", "f"))}
    for case in ("genitive", "accusative"):
        for gender, g in (("masculine", "m"), ("feminine", "f")):
            second = f"cardinal-{g}-genitive-colloquial" if case == "genitive" else "cardinal-m-accusative-animate"
            if case == "genitive" or g == "m":
                table[case][gender].append({"ruleset": second, "reason": "variant_spelling"})
    return table | {"ablative": table["instrumental"], "locative": table["prepositional"]}


def ordinal_by_case():
    return {"nominative": {"masculine": standard("ordinal-m"), "feminine": standard("ordinal-f"),
                           "neuter": standard("ordinal-n"), "variants": standard("ordinal-m")},
            "genitive": {"masculine": standard("ordinal-m-genitive"), "feminine": standard("ordinal-f-genitive"),
                         "variants": standard("ordinal-m-genitive")},
            "prepositional": {"feminine": standard("ordinal-f-prepositional")},
            "locative": {"feminine": standard("ordinal-f-prepositional")}}


maximum = "9" * 18
block = {
    "source": CLDR + ". Czech counts in the long scale of this lexicon: \"miliarda\" for 10^9, \"bilion\" for 10^12.",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal-c", "reason": "standard"}],
                     "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"}],
                                "feminine": [{"ruleset": "cardinal-f", "reason": "standard"}],
                                "neuter": [{"ruleset": "cardinal-n", "reason": "standard"}]},
                     "case": cardinal_by_case(), "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal-m", "reason": "standard"}],
                    "gender": {"masculine": [{"ruleset": "ordinal-m", "reason": "standard"}],
                               "feminine": [{"ruleset": "ordinal-f", "reason": "standard"}],
                               "neuter": [{"ruleset": "ordinal-n", "reason": "standard"}]},
                    "case": ordinal_by_case(), "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "celá", "places": 3, "read": "fraction", "by_case": {"nominative": {
        "numerator": "cardinal-f", "one": "part-1", "few": "part-2", "other": "part-5",
        "whole": {"zero": "celá", "one": "celá", "few": "celé", "other": "celých"}}},
                "source": DECIMAL + ". " + DECIMAL_WRITTEN + ". " + DECIMAL_SILVER},
    "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": AGREE},
               {"category": "few", "mod10": [2, 3, 4], "not_mod100": [12, 13, 14], "source": AGREE}],
    "scientific": {"times": "krát deset na", "source": "Not checked against a grammar."},
    "fraction": {"mixed": False, "limit": 10, "single": "jedna {denominator}", "named": {},
                 "denominator": "{cardinal}", "numerator": "cardinal-f",
                 "by_count": [{"count": "1", "ruleset": "part-1"},
                              {"count": r"(\d*[02-9])?[234]", "ruleset": "part-2"},
                              {"count": r"\d+", "ruleset": "part-5"}],
                 "source": FRACTION + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
