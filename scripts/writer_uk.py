"""Write the writer block of uk (Ukrainian cardinals, ordinals, decimals and fractions) from CLDR RBNF uk.

usage: python scripts/writer_uk.py [--check]

The rule sets are copied from scripts/cldr/uk.xml, the CLDR file common/rbnf/uk.xml (unicode-org/cldr c0b65ae;
Unicode License v3, LICENSE-CLDR). The default cardinal is the masculine counting form: один, два. A gender call gives
один/одна/одне and два/два/дві. A scale word takes the plural category of its count: одна тисяча, дві тисячі,
пʼять тисяч.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/uk.json"
XML = Path(__file__).parent / "cldr/uk.xml"
PAPERS = "Papers/Languages/Slavic/Ukrainian/numerals/"
CLDR = "CLDR RBNF uk (common/rbnf/uk.xml, unicode-org/cldr c0b65ae; scripts/cldr/uk.xml)"
WIKT = "Wiktionary (en), Ukrainian, «{}» (" + PAPERS + "wikt-en-uk-{}.txt)"
WP = "uk.wikipedia, «Числівник» (" + PAPERS + "wp-uk-chyslivnyk.txt)"
PLURAL = ("CLDR plural rules uk (Babel 2.18.0, Locale('uk').plural_form): \"one: v = 0 and i % 10 = 1 and i % 100 != 11\", "
          "\"few: v = 0 and i % 10 = 2..4 and i % 100 != 12..14\", many for the other whole numbers")

GENDER = (WIKT.format("один", "odyn") + ": \"Masculine: оди́н\", \"Neuter: одне́ or одно́\", \"Feminine: одна́\"; "
          + WP + ": \"зберегли родові форми числівників «один» і «два»\" (один, одна, одне, два, дві); the neuter of два "
          "is the masculine form; " + CLDR + ", %spellout-cardinal-masculine \"1: один;\", \"2: два;\", "
          "%spellout-cardinal-feminine \"1: одна;\", \"2: дві;\", %spellout-cardinal-neuter \"1: одне;\", \"2: два;\". The "
          "default is the masculine counting form of %spellout-numbering. The writer takes the neuter \"одне\", not "
          "\"одно\"")
SCALE = (WIKT.format("тисяча", "tysyacha") + ": nominative singular \"ти́сяча\", nominative plural \"ти́сячі\", genitive "
         "plural \"ти́сяч\"; " + WIKT.format("мільйон", "milyon") + ": \"мільйо́н\", \"мільйо́ни\", \"мільйо́нів\"; "
         + WP + ": «тисяча» and «мільйон» keep the properties of nouns; " + CLDR + ", %spellout-cardinal-masculine \"1000: "
         "<%spellout-cardinal-feminine< $(cardinal,one{тисяча}few{тисячі}other{тисяч})$[ >>];\": the scale word takes the "
         "plural category of its count (" + PLURAL + "), so 1000 is \"одна тисяча\", 2000 \"дві тисячі\", 5000 \"пʼять "
         "тисяч\" and 21000 \"двадцять одна тисяча\". The count of «тисяча» is feminine, and the count of «мільйон», "
         "«мільярд», «трильйон» and «квадрильйон» is masculine. Ukrainian counts in the short scale: Кравчук, Янченко, «Математика 5» (2022), p. 31 (Papers/Languages/Slavic/Ukrainian/numerals/scale/kravchuk_yanchenko2022_matematyka5.pdf): «один трильйон» for 1 000 000 000 000 and «один квадрильйон» for 10^15; СУМ-20 «трильйон» (slovnykme_sum20_trylion.html): «Число, що дорівнює тисячі мільярдів.». CLDR writes «більйон» and «більярд»; the writer replaces them")
SILVER_SCALE = (" SILVER: no saved dictionary prints «мільярд», «трильйон» and «квадрильйон» with a count; their forms follow "
                "«мільйон» in CLDR")
ORDINAL = (WIKT.format("третій", "tretij") + ": \"тре́тій (m.), тре́тє (n.), тре́тя (f.), тре́ті (pl.)\", genitive plural "
           "\"тре́тіх\", and the ordinals 0th to 99th with compounds \"двадцять тре́тій\", \"сорок тре́тій\"; "
           + WP + ": ordinals answer «котрий?» and decline like adjectives; " + CLDR + ", %spellout-ordinal-masculine, "
           "-feminine, -neuter: only the last word is ordinal (\"дві тисячі двадцять третій\"). A round ordinal is one "
           "word: \"двохсотий\", \"пʼятисотий\", \"тисячний\", \"двотисячний\", \"мільйонний\" and the genitive stem of the "
           "count joins it (%%prefixconjoined). The ordinal of 1000 with a rest has no count: \"тисяча перший\"")
SILVER_ORDINAL = (" SILVER: no saved dictionary prints the joined stems of a count from 21 on (\"двадцятиоднотисячний\") "
                  "or the ordinals «трильйонний» and «квадрильйонний»; they follow CLDR")
FRACTION = (CLDR + ", %%fractions-feminine \"10: <%spellout-cardinal-feminine< $(cardinal,one{десята}other{десятих})$;\", "
            "\"100: … $(cardinal,one{сота}other{сотих})$;\": the count is a feminine cardinal and the denominator is a "
            "feminine ordinal, in the nominative singular after a count of the plural category one and in the genitive "
            "plural after any other (\"одна десята\", \"три десятих\"). The writer applies the same pattern to each denominator that has a word, "
            "with %spellout-ordinal-feminine and %spellout-ordinal-plural-genitive. SILVER: no saved text "
            "prints \"дві третіх\" or \"пʼять шостих\"; the denominators from 11 up have no saved example")
DECIMAL = (CLDR + ", %spellout-cardinal-masculine \"x.x: <%spellout-cardinal-feminine< $(cardinal,one{ціла}other{цілих})$ "
           ">%%fractions-feminine>;\": the whole part is a feminine cardinal, then \"ціла\" after the plural category one "
           "and \"цілих\" after any other, then the decimals as a fraction of a power of ten with the count feminine "
           "(\"одна ціла пʼять сотих\", \"дві цілих пʼять десятих\"). SILVER: no saved text prints a decimal in words; "
           "the form \"цілих\" after the plural category few is the CLDR form. The decimal word of a digit-by-digit reading is "
           "\"кома\": CLDR RBNF uk of unicode-rbnf 2.5.1, %spellout-cardinal-masculine \"x.x: ←← кома →→;\"; the reader "
           "does not read it")
NEGATIVE = CLDR + ", %spellout-cardinal-masculine \"-x: мінус >>;\" and %spellout-ordinal-masculine \"-x: мінус >>;\""
ZERO = CLDR + ", %spellout-cardinal-masculine \"0: нуль;\" and %spellout-ordinal-masculine \"0: нульовий;\""

PART_ROUND = {"30", "40", "50", "60", "70", "80", "100"}
PART_REFUSED = (21, 31, 41, 51, 61, 71, 81, 90, 101, 1001)
PART_NOTE = ("A denominator has a word from 2 to 20, for 30, 40, 50, 60, 70 and 80, for 100 and, after a count of 1, for 1000: the "
             "feminine ordinal. SILVER: no saved text prints a part from 11 to 99 (\"одинадцята\", \"двадцятих\"); the "
             "lexicon lists these as denominators. The writer has no rule for any other denominator and raises: a compound "
             "part (\"двадцять перша\") reads as two numbers, the feminine ordinal of 90 (\"девʼяноста\") is also a case "
             "form of the cardinal, and a larger part (200, 10^6) has no cited form.")

NAMES = {"spellout-cardinal-masculine": "cardinal-m", "spellout-cardinal-feminine": "cardinal-f",
         "spellout-cardinal-neuter": "cardinal-n", "spellout-ordinal-masculine": "ordinal-m",
         "spellout-ordinal-feminine": "ordinal-f", "spellout-ordinal-neuter": "ordinal-n",
         "spellout-ordinal-plural-genitive": "ordinal-p", "spellout-cardinal-masculine-genitive": "genitive",
         "%prefixconjoined": "prefix"}
DROP = re.compile(r"(x\.x|0\.x|Inf)")


def cldr_sets():
    """The rule sets of NAMES as {name: [(value, text)]}, with the CLDR rule syntax in the numtag syntax."""
    sets, name = {}, None
    for line in XML.read_text(encoding="utf-8").splitlines():
        if match := re.fullmatch(r"%(%?[\w-]+):", line):
            name = NAMES.get(match.group(1))
            sets[name] = [] if name else None
        elif name and (match := re.fullmatch(r"([^:]+): (.*);", line)):
            value, text = match.groups()
            if DROP.fullmatch(value) or len(value) > 18 or text.startswith("=#"):
                continue
            sets[name].append((value, text))
    return {name: rules for name, rules in sets.items() if rules is not None}


def convert(text):
    """CLDR rule text in the numtag syntax: the quotient and remainder marks and the new rule set names."""
    text = re.sub(r"(%%?)([\w-]+)", lambda m: "%" + NAMES[m.group(2) if m.group(1) == "%" else "%" + m.group(2)], text)
    text = text.replace("більйон", "трильйон").replace("більярд", "квадрильйон")
    return text.replace("<%", "←%").replace(">>", "→→").replace("<<", "←←").replace("<", "←")


def R(value, text, source=None):
    rule = {"value": value, "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def ruleset_source(name):
    if name.startswith("cardinal"):
        return GENDER + ". " + SCALE + "." + SILVER_SCALE
    if name in ("genitive", "prefix"):
        return ORDINAL + "; the genitive stem that a joined ordinal takes (CLDR %spellout-cardinal-masculine-genitive, below 1000)." + SILVER_ORDINAL
    return ORDINAL + "." + SILVER_ORDINAL


def build():
    sets = cldr_sets()
    rulesets = {}
    for name, rules in sets.items():
        out = []
        for value, text in rules:
            if name == "genitive" and len(value) > 3:
                continue
            source = None
            if value == "-x":
                source = NEGATIVE
            elif value == "0":
                source = ZERO
            elif value == "1" and name.startswith("cardinal"):
                source = GENDER
            elif value == "1000" and name == "cardinal-m":
                source = SCALE
            out.append(R(value, convert(text), source))
        if name == "genitive":
            out = [r for r in out if r["value"] != "-x"]
        rulesets[name] = {"source": ruleset_source(name), "rules": out}
    for name in ("ordinal-f", "ordinal-p"):
        part = name.replace("ordinal", "part")
        thousand = "1000" if name == "ordinal-f" else ""
        kept = [r for r in rulesets[name]["rules"] if r["value"] != "-x" and (int(r["value"]) <= 20 or r["value"] in PART_ROUND | {thousand})]
        kept += [R(str(n), "=%no-part=") for n in PART_REFUSED + (() if thousand else (1000,))]
        rulesets[part] = {"source": FRACTION + " " + PART_NOTE, "rules": sorted(kept, key=lambda r: int(r["value"]))}
    rulesets["no-part"] = {"source": "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE, "rules": []}
    return rulesets


def standard(name):
    return [{"ruleset": name, "reason": "standard"}]


maximum = "9" * 18
block = {
    "source": CLDR + "; " + WP + ". Ukrainian counts in the short scale: «мільярд» for 10^9, «трильйон» "
              "for 10^12, «квадрильйон» for 10^15.",
    "rulesets": build(),
    "forms": {
        "cardinal": {"variants": standard("cardinal-m"),
                     "gender": {"masculine": standard("cardinal-m"), "feminine": standard("cardinal-f"),
                                "neuter": standard("cardinal-n")}, "maximum": maximum},
        "ordinal": {"variants": standard("ordinal-m"),
                    "gender": {"masculine": standard("ordinal-m"), "feminine": standard("ordinal-f"),
                               "neuter": standard("ordinal-n")}, "minimum": "0", "maximum": maximum},
    },
    "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": PLURAL},
               {"category": "few", "mod10": [2, 3, 4], "not_mod100": [12, 13, 14], "source": PLURAL}],
    "decimal": {"word": "кома", "places": 3, "read": "fraction",
                "by_case": {"nominative": {"numerator": "cardinal-f", "one": "ordinal-f", "few": "ordinal-p",
                                           "other": "ordinal-p",
                                           "whole": {"one": "ціла", "few": "цілих", "other": "цілих"}}},
                "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "одна {denominator}", "named": {},
                 "denominator": "{cardinal}", "numerator": "cardinal-f",
                 "by_count": [{"count": r"(\d*[02-9])?1", "ruleset": "part-f"}, {"count": r"\d+", "ruleset": "part-p"}],
                 "source": FRACTION + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
