"""Write the writer block of hr (Croatian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_hr.py [hr] [--check]

The default cardinal is the masculine counting form with no "i" between the ten and the unit: dvadeset jedan, as in
the definitions of the Školski rječnik hrvatskoga jezika. "dvadeset i jedan" (CLDR RBNF hr) is a variant spelling. A
gender call gives jedan/jedna/jedno and dva/dvije/dva. 1000 is "tisuću"; a count before "tisuća" is feminine and the
word takes the plural category of its count: dvije tisuće, pet tisuća. An ordinal changes only its last word:
dvadeset prvi.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/hr.json"
PAPERS = "Papers/Languages/Slavic/Serbo-Croatian/"
CLDR = "CLDR RBNF hr (common/rbnf/hr.xml, unicode-org/cldr c0b65ae; scripts/cldr/hr.xml)"
SR = "Školski rječnik hrvatskoga jezika (IHJJ, rjecnik.hr), «{}» (" + PAPERS + "ihjj_skolski_rjecnik_croatian_numeral_entries.txt)"
HJP = "Hrvatski jezični portal, «{}» (" + PAPERS + "hjp_croatian_numeral_entries.txt)"
HRWIKI = "hr.wikipedia, «Brojevi (vrsta riječi)» (" + PAPERS + "hrwiki_brojevi_vrsta_rijeci.wikitext)"
PLURAL_RULES = ("CLDR plural rules hr (common/supplemental/plurals.xml, unicode-org/cldr c0b65ae), whole numbers: \"one\": "
                "\"v = 0 and i % 10 = 1 and i % 100 != 11\", \"few\": \"v = 0 and i % 10 = 2..4 and i % 100 != 12..14\", "
                "other for the rest")

COUNTING = (SR.format("dvadeset") + ": \"broj koji se obilježuje s 20, za jedan veći od broja devetnaest i za jedan manji "
            "od broja dvadeset jedan\"; " + SR.format("dvjesto") + ": \"za jedan manji od broja dvjesto jedan\": the ten "
            "and the unit are separate words with no \"i\". The default is the masculine counting form; "
            + HJP.format("jedan") + ": \"jèdan (I) br. (glavni)\"; " + CLDR + ", %spellout-cardinal-masculine \"1: jedan;\", "
            "\"2: dva;\"")
WITH_I = (HRWIKI + ": \"Složeni brojevi pišu se odvojeno, a posljednja se dva člana mogu povezati [[veznik]]om ''i'':\"; "
          + CLDR + ", %spellout-cardinal-masculine \"20: <%%cardinal-prefix-tens<deset[ i >>];\": \"dvadeset i jedan\". "
          "The variant puts \"i\" between the ten and the unit only, as CLDR does")
GENDER = (HJP.format("dvije") + ": \"dvȉje ž br.\"; " + HJP.format("dva") + ": \"dvȃ br.\"; " + CLDR
          + ", %spellout-cardinal-feminine \"1: jedna;\", \"2: dvije;\", %spellout-cardinal-neuter \"1: jedno;\", \"2: dva;\"")
HUNDRED = (SR.format("dvjesto") + ": \"dvjȅsto glav. br. 〈 neskl. 〉 broj koji se obilježuje s 200\", \"sin. dvjesta zast.\"; "
           + HRWIKI + ": \"300 – tristo (rjeđe trista)\", \"500 – petsto – pet stotina\", \"900 – devetsto – devet "
           "stotina\"; " + CLDR + ", %%cardinal-prefix-hundreds \"2: dvje;\" and %spellout-cardinal-masculine \"100: sto[ >>];\". "
           "No \"i\" follows a hundred")
THOUSAND = (SR.format("tisuću") + ": \"tȉsuću glav. br. broj koji se obilježuje s 1000, za jedan veći od broja devetsto "
            "devedeset devet i za jedan manji od broja tisuću jedan\"; " + SR.format("tisuća") + ": \"[ dvije tisuće kuna ; "
            "pet tisuća uzvanika ]\"; " + SR.format("milijun") + ": \"[ dva milijuna kuna ; pet milijuna uzvanika ]\"; "
            + SR.format("milijarda") + ": \"[ dvije milijarde kuna ]\", \"G milìjārdā/milìjārdī\". The count of «tisuća» and "
            "«milijarda» is feminine, of «milijun» masculine, and the word takes the plural category of its count ("
            + PLURAL_RULES + "). SILVER: the form after a count that ends in 1 (\"dvadeset jedna tisuća\": «tisuću» is the bare numeral for 1000, "
            "after a count «tisuća» is the noun and «jedna» agrees with it; Matas Ivanković (2020) p. 860: «imenica tisuća (u dvije tisuće), "
            "broj tisuću (u tisuću kuna)»; no saved source prints 21000) and \"dvadeset jedan "
            "milijun\" and the words «bilijun» (10^12) and «bilijarda» (10^15) follow " + CLDR + ", %spellout-cardinal-"
            "masculine \"2000: <%spellout-cardinal-feminine< $(cardinal,one{tisuću}few{tisuće}other{tisuća})$[ >>];\", "
            "\"1000000: <%spellout-cardinal-masculine< $(cardinal,one{milijun}few{milijuna}other{milijuna})$[ >>];\"")
SIX_HUNDRED = (HJP.format("šeststo") + ": \"šȇststo br. (glavni)\", \"broj šest stotina koji se obilježava brojkom 600\"; "
               + CLDR + ", %%cardinal-prefix-hundreds \"3: =%spellout-cardinal-masculine=;\": \"šeststo\". "
               + SR.format("šesto") + " has the headword \"šȇsto glav. br.\" with \"sin. šeststo\"; " + HJP.format("šesto")
               + " has \"v. šeststo\". «šeststo» is first and «šesto» is the variant `sesto`. The variant reads back as the "
               "neuter ordinal of 6 when it ends the number («šesto», «tisuću šesto»), because that is the same word")
SCALE = (SR.format("milijun") + ": \"milìjūn glav. br. broj koji se obilježava s 1 000 000, za jedan veći od broja "
         "devetsto devedeset devet tisuća devetsto devedeset devet i za jedan manji od broja milijun jedan\": the scale "
         "word of 1 has no count, as «tisuću». SILVER: «milijarda», «bilijun» and «bilijarda» follow «milijun»; " + CLDR
         + " writes a count before each (\"jedan milijun\")")
NEGATIVE = (SR.format("minus") + ": \"2. negativni predznak uz broj [ Izmjereno je ~ pet Celzijevih stupnjeva. ]\"; " + CLDR
            + ", %spellout-cardinal-masculine \"-x: minus >>;\"")
ORDINAL = (HRWIKI + ": \"U složenim rednim brojevima samo je posljednji član redni broj, a ostali članovi imaju oblik glavnog "
           "broja:\", \"sto pedeset drugi, petsto sedamdeset sedmi\"; " + SR.format("nulti") + ": \"nȕltī red. br. 〈 G n ȕ "
           "ltōg(a) ; ž. n ȕ ltā , s. n ȕ ltō 〉 1. koji je prije prvoga\"; " + HJP.format("drugi") + ": \"drȕgī br. prid. "
           "( drȕgā ž , drȕgo sr )\"; " + HJP.format("prvi") + ", «četvrti», «stoti», «dvjestoti»: \"ženski rod jednina N "
           "prva\", \"ženski rod jednina N četvrta\", \"ženski rod jednina N stota\", \"ženski rod jednina N dvjestota\"; "
           + CLDR + ", %spellout-ordinal-masculine \"11: =%spellout-cardinal-masculine=i;\", \"20: <%%cardinal-prefix-tens"
           "<deset[ >>|i];\". The ending is -i, -a, -o, and -i, -a, -e for «treći». SILVER: the neuter «treće»; no saved "
           "table gives it")
ORD_2000 = ("SILVER: the ordinal of 2000 («dvije tisućiti»): " + PAPERS + "ihjj_skolski_rjecnik_dvijetisućiti.html has no result "
            "for «dvijetisućiti» and Matas Ivanković (2020) prints no ordinal with a count before «tisućiti»; the writer "
            "keeps the count as a separate word")
ORD_ROUND = (SR.format("šeststoti") + ": \"šȅststotī red. br.\"; " + HJP.format("stoti") + ": \"stȏtī prid. br. (redni)\"; " + HJP.format("dvjestoti") + ": \"dvjȅstōtī prid. br. "
             "(redni)\"; " + SR.format("tisućiti") + ": \"tȉsućitī prid. 〈 G t ȉ sućitōg(a) ; ž. t ȉ sućitā , s. t ȉ "
             "sućitō 〉 koji je iza devetsto devedeset devetoga, a prije tisuću prvoga\"; " + HJP.format("milijunti")
             + ": \"milìjūntī br. (redni)\". SILVER: the ordinals of 300, 400, 500, 700, 800 and 900, «milijarditi», «bilijunti» "
             "and «bilijarditi» follow these entries; a count before a round scale ordinal is a separate word (\"dvije "
             "tisućiti\"), where " + CLDR + " joins it (%%prefixconjoined); no saved text prints either form")
DECIMAL = (CLDR + ", %spellout-cardinal-masculine \"x.x: << zarez >>;\": the whole part, \"zarez\", then the decimals. "
           "The writer reads the decimals as one number after a \"nula\" for each leading zero (\"tri zarez četrnaest\", "
           "\"dva zarez nula pet\"), which the reader of this lexicon reads; ICU reads them digit by digit. "
           + HJP.format("cio") + " prints a decimal with «cijelo»: \"[ jedno cijelo i dvadeset ; dva cijela i pedeset ]\"; "
           "the reader of this lexicon does not read that form (issue #747)")
FRACTION = (HJP.format("polovina") + ", «trećina», «četvrtina»: \"jednina N trećina G trećine\", \"množina N trećine G "
            "trećina\"; " + HJP.format("stotinka") + ": \"jednina N stotinka\", \"množina N stotinke G stotinaka\"; "
            + SR.format("polovina") + ": \"polòvina im. ž. 〈 G polòvinē ; mn. N polòvine , G polòvīnā 〉 1. mat. broj koji "
            "pomnožen s dva daje cijeli broj\"; " + HJP.format("tisućinka") + ": \"tisućinka … tisućiti dio čega; tisùćina\". "
            "The count is a feminine cardinal; the part is the nominative singular after a count in the category one, the "
            "nominative plural after few and the genitive plural after other (" + PLURAL_RULES + "). SILVER: no saved text "
            "prints a fraction with a count, such as \"dvije trećine\" or \"pet osmina\"; the declension tables give the forms")
MATAS = ("Matas Ivanković, «Tvorba brojevnih riječi» (Rasprave 46/2, 2020; " + PAPERS + "matas_ivankovic2020_tvorba_brojevnih_"
         "rijeci_rasprave46_2.pdf), pp. 863-864: «Nazivnici razlomaka tvore se od osnova rednih brojeva i sufiksa -ina "
         "(četvrtina, petina, dvadesetina, tisućina)»; " + HJP.format("jedanaestina") + " (" + PAPERS + "hjp_jedanaestina.html): "
         "«jedanaesti dio jednog cijelog»")
SILVER_PART = ("SILVER: «milijuntina» (10^-6) follows the same rule; the Hrvatski jezični portal has only «milijuntinka» ("
               + PAPERS + "hjp_milijuntinka.html: «milijuniti dio sekunde») and the Školski rječnik has no result for "
               "«milijuntina» (" + PAPERS + "ihjj_skolski_rjecnik_milijuntina.html)")
PART_NOTE = ("A denominator has a word from 2 to 20 and for 30 to 90 (the stem of the ordinal and «-ina»: " + MATAS + "), for 100 («stotinka»), "
             "1000 («tisućina») and 1000000 («milijuntina», " + SILVER_PART + "): the words the reader reads as a part. "
             "The writer has no rule for any other denominator and raises UnsupportedFormError")

UNITS = ("nula", None, None, "tri", "četiri", "pet", "šest", "sedam", "osam", "devet")
ONE_TWO = {"m": ("jedan", "dva"), "f": ("jedna", "dvije"), "n": ("jedno", "dva")}
TEENS = "deset jedanaest dvanaest trinaest četrnaest petnaest šesnaest sedamnaest osamnaest devetnaest".split()
TENS = {20: "dvadeset", 30: "trideset", 40: "četrdeset", 50: "pedeset", 60: "šezdeset", 70: "sedamdeset",
        80: "osamdeset", 90: "devedeset"}
HUNDREDS = {100: "sto", 200: "dvjesto", 300: "tristo", 400: "četiristo", 500: "petsto", 600: "šeststo", 700: "sedamsto",
            800: "osamsto", 900: "devetsto"}
# 10^exponent, one, few, other, ordinal, the gender of the count (long scale)
SCALES = [(6, "milijun", "milijuna", "milijuna", "milijunti", "m"), (9, "milijarda", "milijarde", "milijardi", "milijarditi", "f"),
          (12, "bilijun", "bilijuna", "bilijuna", "bilijunti", "m"), (15, "bilijarda", "bilijarde", "bilijardi", "bilijarditi", "f")]
ORD_FIRST = "nulti prvi drugi treći četvrti peti šesti sedmi osmi deveti".split()


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def gform(word, g):
    """The gender form of an ordinal: prvi/prva/prvo, treći/treća/treće."""
    if g == "m":
        return word
    return word[:-1] + ("a" if g == "f" else "e" if word.endswith("ći") else "o")


def accusative(word, g):
    """The accusative singular of the feminine ordinal: prvu, treću."""
    return gform(word, "f")[:-1] + "u"


def plural(one, few, other):
    return f"$(cardinal,one{{{one}}}few{{{few}}}other{{{other}}})$"


def cardinal(g, joiner):
    suffix = "-i" if joiner else ""
    name = f"cardinal-{g}{suffix}"
    rules = [R("-x", "minus →→", NEGATIVE), R(0, "nula")]
    rules += [R(1, ONE_TWO[g][0], COUNTING if g == "m" else GENDER), R(2, ONE_TWO[g][1])]
    rules += [R(i, w) for i, w in enumerate(UNITS) if i >= 3]
    rules += [R(10 + i, w) for i, w in enumerate(TEENS)]
    rules += [R(v, f"{w}[ {'i ' if joiner else ''}→→]", (WITH_I if joiner else COUNTING) if v == 20 else None)
              for v, w in TENS.items()]
    rules += [R(v, f"{w}[ →→]", HUNDRED if v == 100 else SIX_HUNDRED if v == 600 else None) for v, w in HUNDREDS.items()]
    rules += [R(1000, "tisuću[ →→]", THOUSAND),
              R(2000, f"←%cardinal-f{suffix}← {plural('tisuća', 'tisuće', 'tisuća')}[ →→]")]
    for e, one, few, other, _, count in SCALES:
        rules += [R(10 ** e, f"{one}[ →→]", SCALE if e == 6 else None),
                  R(2 * 10 ** e, f"←%cardinal-{count}{suffix}← {plural(one, few, other)}[ →→]")]
    return name, rules


def ordinal(g, acc=False):
    gform = accusative if acc else globals()["gform"]
    rules = [R("-x", "minus →→", NEGATIVE)]
    rules += [R(i, gform(w, g), ORDINAL if i == 0 else None) for i, w in enumerate(ORD_FIRST)]
    rules += [R(10 + i, gform(w + "i" if i else "deseti", g)) for i, w in enumerate(TEENS)]
    rules += [R(v, f"[{w} →→|{gform(w + 'i', g)}]") for v, w in TENS.items()]
    rules += [R(v, f"[{w} →→|{gform(w + 'ti', g)}]", ORD_ROUND if v == 100 else None) for v, w in HUNDREDS.items()]
    rules += [R(1000, f"[tisuću →→|{gform('tisućiti', g)}]"),
              R(2000, f"[←%cardinal-f← {plural('tisuća', 'tisuće', 'tisuća')} →→|←%cardinal-f← {gform('tisućiti', g)}]")]
    for e, one, few, other, word, count in SCALES:
        rules += [R(10 ** e, f"[{one} →→|{gform(word, g)}]"),
                  R(2 * 10 ** e, f"[←%cardinal-{count}← {plural(one, few, other)} →→|←%cardinal-{count}← {gform(word, g)}]")]
    return f"ordinal-{g}-acc" if acc else f"ordinal-{g}", rules


PARTS = {2: "polovin", 3: "trećin", 4: "četvrtin", 5: "petin", 6: "šestin", 7: "sedmin", 8: "osmin", 9: "devetin",
         10: "desetin", 11: "jedanaestin", 12: "dvanaestin", 13: "trinaestin", 14: "četrnaestin", 15: "petnaestin",
         16: "šesnaestin", 17: "sedamnaestin", 18: "osamnaestin", 19: "devetnaestin", 20: "dvadesetin", 30: "tridesetin",
         40: "četrdesetin", 50: "pedesetin", 60: "šezdesetin", 70: "sedamdesetin", 80: "osamdesetin", 90: "devedesetin",
         1000: "tisućin", 1000000: "milijuntin"}


def part(category):
    end = {"one": "a", "few": "e", "other": "a"}[category]
    rules = [R(v, stem + end) for v, stem in PARTS.items()]
    rules.append(R(100, {"one": "stotinka", "few": "stotinke", "other": "stotinaka"}[category]))
    values = {int(rule["value"]) for rule in rules}
    rules += [R(v + 1, "=%no-part=") for v in sorted(values) if v + 1 not in values]
    return f"part-{category}", sorted(rules, key=lambda rule: int(rule["value"]))


sets = []
for g in ("m", "f", "n"):
    sets += [cardinal(g, False), cardinal(g, True)]
sets += [ordinal(g) for g in ("m", "f", "n")] + [ordinal("f", acc=True)]
sets += [part(c) for c in ("one", "few", "other")] + [("no-part", [])]


def sesto(name, rules):
    """The copy of a cardinal rule set that writes 600 «šesto»; its references read the copies."""
    own = {n for n, _ in sets if n.startswith("cardinal-")}
    copy = []
    for rule in rules:
        text = re.sub(r"%(cardinal-[a-z-]+)(?=[←→=])", lambda m: "%" + m.group(1) + "-sesto" if m.group(1) in own else m.group(0),
                      rule["text"])
        if rule["value"] == "600":
            text = "šesto[ →→];"
        copy.append({**rule, "text": text})
    return name + "-sesto", copy


sets += [sesto(n, r) for n, r in sets if n.startswith("cardinal-")]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE
    if name == "ordinal-f-acc":
        return SCIENTIFIC + ". The rule set is the feminine ordinal in the accusative"
    if name.startswith("ordinal"):
        return ORDINAL + ". " + ORD_ROUND + ". " + ORD_2000
    if name.endswith("-sesto"):
        return SIX_HUNDRED + ". The rest of the rule set is " + name.removesuffix("-sesto")
    return ((WITH_I if name.endswith("-i") else COUNTING) + ". " + GENDER + ". " + HUNDRED + ". " + THOUSAND + ". "
            + SCALE)


def standard(name):
    return [{"ruleset": name, "reason": "standard"}, {"ruleset": name + "-i", "reason": "variant_spelling", "source": WITH_I},
            {"ruleset": name + "-sesto", "reason": "variant_spelling", "names": ["sesto"], "source": SIX_HUNDRED},
            {"ruleset": name + "-i-sesto", "reason": "variant_spelling", "names": ["sesto"], "source": SIX_HUNDRED}]


def ordinals(g):
    return [{"ruleset": f"ordinal-{g}", "reason": "standard"}]


SCIENTIFIC = (HJP.format("milijun") + ": \"broj 10 na šestu potenciju, 10 6\"; " + HJP.format("milijarda") + ": \"broj 10 na devetu potenciju\" "
              "(the exponent is the accusative of the feminine ordinal after «na», before «potenciju»). SILVER: the other exponents "
              "(the accusative -u of every feminine ordinal), «puta» between the mantissa and «deset», and «minus» before a negative "
              "exponent (\"na minus četvrtu potenciju\") and before a negative number follow " + CLDR + " «minus» and no saved text prints them. "
              "The mantissa reads its decimals digit by digit after «zarez»")
SCIENTIFIC_SHORT = ("SILVER: ovos-number-parser numbers_hr.py writes the exponent as the cardinal with no «potenciju» "
                    "(\"četiri puta deset na jedan\", \"jedan puta deset na minus četiri\"); no saved text prints this form")
maximum = "9" * 18
block = {
    "source": CLDR + "; " + SR.format("tisuću") + "; " + HJP.format("dvije") + "; " + HRWIKI + ". Croatian counts in the "
              "long scale: «milijarda» for 10^9, «bilijun» for 10^12, «bilijarda» for 10^15.",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": standard("cardinal-m"),
                     "gender": {"masculine": standard("cardinal-m"), "feminine": standard("cardinal-f"),
                                "neuter": standard("cardinal-n")}, "maximum": maximum},
        "ordinal": {"variants": ordinals("m"),
                    "gender": {"masculine": ordinals("m"), "feminine": ordinals("f"), "neuter": ordinals("n")},
                    "minimum": "0", "maximum": maximum},
    },
    "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": PLURAL_RULES},
               {"category": "few", "mod10": [2, 3, 4], "not_mod100": [12, 13, 14], "source": PLURAL_RULES}],
    "scientific": {"times": "puta deset na", "mantissa": "digits", "exponent": "ordinal-f-acc", "after": "potenciju",
                   "source": SCIENTIFIC,
                   "variants": [{"names": ["kratko"], "exponent": "cardinal-m", "after": "", "source": SCIENTIFIC_SHORT}]},
    "decimal": {"word": "zarez", "places": 3, "read": "number", "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "jedna {denominator}", "named": {},
                 "denominator": "{cardinal}", "numerator": "cardinal-f",
                 "by_count": [{"count": r"(\d*[02-9])?1", "ruleset": "part-one"},
                              {"count": r"(\d*[02-9])?[234]", "ruleset": "part-few"},
                              {"count": r"\d+", "ruleset": "part-other"}],
                 "source": FRACTION + ". " + PART_NOTE},
}
splice(LEXICON, block, check="--check" in sys.argv)
