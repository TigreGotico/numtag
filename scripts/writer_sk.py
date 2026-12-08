"""Write the writer block of sk (Slovak cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_sk.py [sk] [--check]

The default cardinal is the masculine counting form, written as one word below a million: dvadsaťsedem,
sedemtisícdesať, dvetisíc (Pravidlá slovenského pravopisu). Millions and higher scale words are separate words that
agree with their count: jeden milión, dva milióny, päť miliónov. The variant spelling separates the thousands, the
hundreds and the tens with units: sedemtisíc dvesto osemdesiattri. An ordinal keeps the thousands and hundreds as a
cardinal prefix on the first ordinal word, and writes the unit apart: stodvadsiaty štvrtý, stoprvý, dvetisícdruhý.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/sk.json"
PAPERS = "Papers/Languages/Slavic/"
CLDR = "CLDR RBNF sk (common/rbnf/sk.xml, unicode-org/cldr c0b65ae; scripts/cldr/sk.xml)"
PSP = "Pravidlá slovenského pravopisu (JÚĽŠ SAV, 3rd ed., 2000; " + PAPERS + "psp2000_pravidla_slovenskeho_pravopisu.pdf)"
SRAM = ("Šrámeková, Kultúra slova 57(5), 2023, p. {} (" + PAPERS
        + "sramekova2023_dvojsty_dvesty_kultura_slova_57_5.pdf)")
MSJ = "Dvonč et al., Morfológia slovenského jazyka (1966), p. {} (" + PAPERS + "dvonc_et_al1966_morfologia_slovenskeho_jazyka_lq.pdf)"
PLURAL_RULES = ("CLDR plural rules sk (common/supplemental/plurals.xml, unicode-org/cldr c0b65ae), whole numbers: \"one\": "
                "\"i = 1 and v = 0\", \"few\": \"i = 2..4 and v = 0\", other for the rest")

SOLID = (PSP + ", Písanie čísloviek: \"Dovedna sa píšu číslovky v základnom tvare, napr. pätnásť, dvadsaťsedem, stojeden, "
         "sedemstodvadsať, tisícpäť, sedemtisícdesať.\"; \"Číslovky označujúce stovky a tisícky sa píšu spolu, napr. dvesto, "
         "sedemsto, tritisíc, dvadsaťsedemtisíc, stoosemdesiatdvatisíc.\" The default is the masculine counting form; "
         + CLDR + ", %spellout-cardinal-masculine \"1: jeden;\", \"2: dva;\"")
SPLIT = (PSP + ", Písanie čísloviek: \"V zložitých prípadoch možno na zvýšenie prehľadnosti oddeľovať tisícky, stovky a "
         "desiatky s jednotkami, napr. 7 283 – sedemtisíc dvesto osemdesiattri, 15 348 848 – pätnásť miliónov "
         "tristoštyridsaťosemtisíc osemsto štyridsaťosem.\" The variant writes every number in this way")
GENDER = (CLDR + ", %spellout-cardinal-feminine \"1: jedna;\", \"2: dve;\", %spellout-cardinal-neuter \"1: jedno;\", "
          "\"2: dve;\"")
THOUSAND = (PSP + ": \"tisícpäť\", \"tritisíc\", \"dvadsaťsedemtisíc\", \"stoosemdesiatdvatisíc\", \"dvetisícdruhý\": 1000 is "
            "«tisíc» with no count, a count joins «tisíc» as one word, and «tisíc» does not change after its count. The count "
            "2 is «dve» (\"dvetisícdruhý\"); a longer count ends in the masculine form (\"stoosemdesiatdvatisíc\"). SILVER: a "
            "count that ends in 1 («dvadsaťjedentisíc») follows the masculine form of that example")
SCALE = (MSJ.format(329) + ": \"V spojeniach jeden milión, dva/tri/štyri milióny číslovka milión sa skloňuje\", \"Píšu sa "
         "vždy oddelene: dva milióny, desať miliónov\"; " + PSP + ": \"Číslovky označujúce milióny, miliardy, bilióny sa píšu "
         "oddelene, napr. štyri milióny, päť miliónov, tri miliardy, sedem biliónov.\" The scale word takes the plural "
         "category of its count (" + PLURAL_RULES + "). The count of «milión» and «bilión» is masculine, of «miliarda» and "
         "«biliarda» feminine, as in " + CLDR + ", %spellout-cardinal-masculine \"1000000000: <%spellout-cardinal-feminine< "
         "$(cardinal,one{miliarda}few{miliardy}other{miliárd})$[ >>];\"")
NEGATIVE = CLDR + ", %spellout-cardinal-masculine \"-x: mínus >>;\""
ORDINAL = (PSP + ", Písanie čísloviek: \"V číslovkách od 21 vyššie píšeme oddelene od ostatnej časti jednotky\", \"b) v "
           "radových číslovkách, napr. stodvadsiaty štvrtý účastník, stodvadsiateho štvrtého účastníka, v "
           "tisícdeväťstoosemdesiatom piatom roku.\"; \"Spolu sa píšu aj radové číslovky zložené z jednotiek, stovák a "
           "tisícok, napr. stoprvý, dvetisícdruhý.\" The thousands and hundreds stay cardinal and join the first ordinal "
           "word; the ten and the unit are both ordinal and are separate words. " + MSJ.format(342) + ": \"Radové číslovky "
           "k základným číslovkám jeden, dva, tri, štyri majú nepravidelnú podobu prvý, druhý, tretí, štvrtý. Začínajúc "
           "číslovkou piaty sa radové číslovky tvoria od základu základnej číslovky príponou -ý, -á, -é\", \"piaty, šiesty, "
           "siedmy, ôsmy, deviaty, desiaty, dvadsiaty, tridsiaty, štyridsiaty\", \"jedenásty ... devätnásty; päťdesiaty ... "
           "deväťdesiaty\", \"radovej číslovky stý\", \"Číslovky nultý, miliónty, miliardtý majú rozšírenú príponu -tý/-ty.\". "
           "The gender forms of «tretí» are those of " + CLDR + ", %spellout-ordinal-feminine \"3: tretia;\", "
           "%spellout-ordinal-neuter \"3: tretie;\"")
ORD_ROUND = (MSJ.format(342) + ": \"1000. — tisíci\", \"(pri číslovke tisíci príponou -i, -a, -e)\", \"tretí a tisíci sa "
             "skloňujú podľa vzoru cudzí\": the feminine is «tisíca» and the neuter «tisíce». In support, " + MSJ.format(226) + ": \"5. radové číslovky: tretí, tisíci;\", \"Pádové "
             "prípony sa v rámci vzoru cudzí skracujú podľa rytmického zákona\", \"rýdzi — rýdzeho — rýdzemu — rýdzim — "
             "rýdza — rýdzu — rýdze\". "
             + MSJ.format(333) + ", on older and folk usage: \"tretia, siedma, ôsma ... tisíca čiastka\". The reader of this "
             "lexicon does not read these forms back as ordinals: it reads «tisíca» and «päťtisíce» as cardinals and «tisíce» as no number (numtag issue 757). The ordinals of "
             "«miliarda» and «biliarda» (miliardtý, biliardtý) are those of " + CLDR + "; " + MSJ.format(342) + " prints "
             "«miliardtý». The ordinals of 200, 300, 400, 2000, 3000 and 4000 "
             "are «dvojstý», «trojstý», «štvorstý», «dvojtisíci», «trojtisíci» and «štvortisíci» (DVOJ and TROJ below). "
             "SILVER: the ordinals of 500 to 900 («päťstý») follow " + CLDR + ". «biliónty» follows «miliónty»; a count before a round scale ordinal (\"dva miliónty\") is a separate word, as in "
             + CLDR + ", %spellout-ordinal-masculine \"2000000: <%spellout-cardinal-masculine< milióntý[ >>];\"")
DVOJ = (SRAM.format(269) + ": \"Podoba radovej číslovky utvorenej od základnej číslovky dvesto má v slovenskom jazyku "
        "svoju kodifikovanú podobu dvojstý. V súčasnosti možno nájsť kodifikovaný výraz dvojstý v Krátkom slovníku "
        "slovenského jazyka (2003; ďalej KSSJ) či v Pravidlách slovenského pravopisu (2013; ďalej PSP).\", \"dvojstý "
        "(kodifikované) – dvestý (nekodifikované)\", \"dvojtisíci (kodifikované) – dvetisíci (nekodifikované)\"; "
        + SRAM.format(270) + ": \"dvojstý, dvojstého.\"; " + SRAM.format(272) + ": \"kodifikovanú podobu (dvojsté)\", "
        "\"kodifikovaná podoba v ženskom rode (dvojstá)\": KSSJ 2003, PSP 2013 and SSSJ 2006 via Šrámeková 2023. The "
        "feminine and neuter of «dvojtisíci» follow the pattern cudzí of " + MSJ.format(226))
TROJ = (SRAM.format(270) + ", on Ondrus 1969: \"uvádza len tvary dvojstý a ďalšie prípady trojstý, štvorstý, dvojtisíci, "
        "trojtisíci, štvortisíci\"; in support, " + SRAM.format(282) + ": \"trojstý – *tristý, štvorstý – *štyristý, "
        "trojtisíci – *tritisíci; štvortisíci – *štyritisíci, ktoré by sa pociťovali už ako priveľmi kakofonické či "
        "umelé\". Ondrus 1969 via Šrámeková 2023; no saved text codifies «trojstý», «štvorstý», «trojtisíci» or "
        "«štvortisíci». The feminine and neuter of «trojtisíci» and «štvortisíci» follow the pattern cudzí of "
        + MSJ.format(342))
DVE = (SRAM.format(272) + ": \"Nekodifikovaný výraz dvestý sa bežne používa a nevníma sa ako príznakový.\"; "
       + SRAM.format(269) + ": \"dvojtisíci (kodifikované) – dvetisíci (nekodifikované)\". The variant writes «dvestý» "
       "and «dvetisíci», as " + CLDR + " does, and «tristý», «štyristý», «tritisíci» and «štyritisíci» of " + CLDR)
DECIMAL = (CLDR + ", %spellout-cardinal-masculine \"x.x: << čiarka >>;\": the whole part, \"čiarka\", then the decimals. "
           "The writer reads the decimals as one number after a \"nula\" for each leading zero (\"tri čiarka štrnásť\", "
           "\"dva čiarka nula päť\"), which the reader of this lexicon reads; ICU reads them digit by digit")
FRACTION = (PSP + ", p. 66: \"1/3 , 2/5 (jedna tretina, dve pätiny)\"; " + MSJ.format(316) + ": \"dve šestiny a tri šestiny "
            "je päť šestín\". The count is a feminine cardinal; the part is the nominative singular after 1, the nominative "
            "plural after 2, 3 and 4 and the genitive plural after any other count (" + PLURAL_RULES + "). SILVER: the "
            "genitive plural of every part but «šestina» follows «šestín», and the nominative plural of every part but «šestina» "
            "follows «šestiny»")
PART_NOTE = ("A denominator has a word from 2 to 10, for 100 («stotina») and for 1000 («tisícina»): the words the reader "
             "reads as a part. «polovica» has a word after 1 only: the reader of this lexicon reads «polovice» as a singular, "
             "and no saved text prints the genitive plural «polovíc». The writer has no rule for any other denominator or "
             "count and raises UnsupportedFormError")

UNITS = ("nula", None, None, "tri", "štyri", "päť", "šesť", "sedem", "osem", "deväť")
ONE_TWO = {"m": ("jeden", "dva"), "f": ("jedna", "dve"), "n": ("jedno", "dve")}
TEENS = "desať jedenásť dvanásť trinásť štrnásť pätnásť šestnásť sedemnásť osemnásť devätnásť".split()
TENS = {20: "dvadsať", 30: "tridsať", 40: "štyridsať", 50: "päťdesiat", 60: "šesťdesiat", 70: "sedemdesiat",
        80: "osemdesiat", 90: "deväťdesiat"}
HUNDREDS = {100: "sto", 200: "dvesto", 300: "tristo", 400: "štyristo", 500: "päťsto", 600: "šesťsto", 700: "sedemsto",
            800: "osemsto", 900: "deväťsto"}
# 10^exponent, one, few, other, ordinal, the gender of the count (long scale)
SCALES = [(6, "milión", "milióny", "miliónov", "miliónty", "m"), (9, "miliarda", "miliardy", "miliárd", "miliardtý", "f"),
          (12, "bilión", "bilióny", "biliónov", "biliónty", "m"), (15, "biliarda", "biliardy", "biliárd", "biliardtý", "f")]
ORD_FIRST = "nultý prvý druhý tretí štvrtý piaty šiesty siedmy ôsmy deviaty".split()
ORD_TEENS = "desiaty jedenásty dvanásty trinásty štrnásty pätnásty šestnásty sedemnásty osemnásty devätnásty".split()
ORD_TENS = {20: "dvadsiaty", 30: "tridsiaty", 40: "štyridsiaty", 50: "päťdesiaty", 60: "šesťdesiaty", 70: "sedemdesiaty",
            80: "osemdesiaty", 90: "deväťdesiaty"}


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def gform(word, g):
    """The gender form of an ordinal: prvý/prvá/prvé, piaty/piata/piate, tretí/tretia/tretie, tisíci/tisíca/tisíce."""
    if g == "m":
        return word
    if word.endswith("i"):
        return word[:-1] + ("a" if g == "f" else "e")
    if word.endswith("í"):
        return word[:-1] + ("ia" if g == "f" else "ie")
    return word[:-1] + ("á" if g == "f" else "é") if word.endswith("ý") else word[:-1] + ("a" if g == "f" else "e")


def plural(one, few, other):
    return f"$(cardinal,one{{{one}}}few{{{few}}}other{{{other}}})$"


def scale_rules(rest, ruleset=None):
    """The rules of 10^6 and up; ``rest`` is the text of the remainder."""
    rules = []
    for e, one, few, other, _, count in SCALES:
        first = "jeden" if count == "m" else "jedna"
        rules += [R(10 ** e, f"{first} {one}[ {rest}]", SCALE if e == 6 else None),
                  R(2 * 10 ** e, f"←%cardinal-{count}← {plural(one, few, other)}[ {rest}]")]
    return rules


def cardinal(g, split):
    gap = " " if split else ""
    rules = [R("-x", "mínus →→", NEGATIVE), R(0, "nula")]
    rules += [R(1, ONE_TWO[g][0], (SPLIT if split else SOLID) if g == "m" else GENDER), R(2, ONE_TWO[g][1])]
    rules += [R(i, w) for i, w in enumerate(UNITS) if i >= 3]
    rules += [R(10 + i, w) for i, w in enumerate(TEENS)]
    rules += [R(v, f"{w}[→→]") for v, w in TENS.items()]
    rules += [R(v, f"{w}[{gap}→→]") for v, w in HUNDREDS.items()]
    rules += [R(1000, f"tisíc[{gap}→→]", THOUSAND), R(2000, f"←%count-k←tisíc[{gap}→→]")]
    rules += scale_rules("→→")
    return f"cardinal-{g}{'-split' if split else ''}", rules


def count_k():
    """The count of «tisíc»: «dve» alone, the masculine form at the end of a longer count."""
    rules = [R(2, "dve")] + [R(i, w) for i, w in enumerate(UNITS) if i >= 3]
    rules += [R(10 + i, w) for i, w in enumerate(TEENS)]
    rules += [R(v, f"{w}[→%cardinal-m→]") for v, w in TENS.items()]
    rules += [R(v, f"{w}[→%cardinal-m→]") for v, w in HUNDREDS.items()]
    return "count-k", rules


def ordinal(g, dve):
    rules = [R("-x", "mínus →→", NEGATIVE)]
    rules += [R(i, gform(w, g), ORDINAL if i == 0 else None) for i, w in enumerate(ORD_FIRST)]
    rules += [R(10 + i, gform(w, g)) for i, w in enumerate(ORD_TEENS)]
    rules += [R(v, f"{gform(w, g)}[ →→]") for v, w in ORD_TENS.items()]
    prefix = {2: "dvoj", 3: "troj", 4: "štvor"}
    note = {2: DVOJ, 3: TROJ}
    rules += [R(v, f"[{w}→→|{gform(prefix[v // 100] + 'stý' if v // 100 in prefix and not dve else w[:-1] + 'ý', g)}]",
                ORD_ROUND if v == 100 else DVE if dve and v == 200 else note.get(v // 100) if not dve else None)
              for v, w in HUNDREDS.items()]
    rules += [R(1000, f"[tisíc→→|{gform('tisíci', g)}]")]
    rules += [R(n * 1000, f"[{c}tisíc→→|{gform((c if dve else prefix[n]) + 'tisíci', g)}]")
              for n, c in ((2, "dve"), (3, "tri"), (4, "štyri"))]
    rules += [R(5000, f"[←%count-k←tisíc→→|←%count-k←{gform('tisíci', g)}]")]
    for e, one, few, other, word, count in SCALES:
        first = "jeden" if count == "m" else "jedna"
        rules += [R(10 ** e, f"[{first} {one} →→|{gform(word, g)}]"),
                  R(2 * 10 ** e, f"[←%cardinal-{count}← {plural(one, few, other)} →→|←%cardinal-{count}← {gform(word, g)}]")]
    return f"ordinal-{g}{'-dve' if dve else ''}", rules


PARTS = {2: ("polovica", None, None), 3: ("tretina", "tretiny", "tretín"),
         4: ("štvrtina", "štvrtiny", "štvrtín"), 5: ("pätina", "pätiny", "pätín"), 6: ("šestina", "šestiny", "šestín"),
         7: ("sedmina", "sedminy", "sedmín"), 8: ("osmina", "osminy", "osmín"), 9: ("devätina", "devätiny", "devätín"),
         10: ("desatina", "desatiny", "desatín"), 100: ("stotina", "stotiny", "stotín"),
         1000: ("tisícina", "tisíciny", "tisícín")}


def part(category):
    k = ("one", "few", "other").index(category)
    rules = [R(v, forms[k] if forms[k] else "=%no-part=") for v, forms in PARTS.items()]
    rules += [R(b, "=%no-part=") for b in (11, 101, 1001)]
    return f"part-{category}", sorted(rules, key=lambda rule: int(rule["value"]))


sets = []
for g in ("m", "f", "n"):
    sets += [cardinal(g, False), cardinal(g, True)]
sets.append(count_k())
sets += [ordinal(g, dve) for g in ("m", "f", "n") for dve in (False, True)]
sets += [part(c) for c in ("one", "few", "other")] + [("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE
    if name.startswith("ordinal"):
        return ORDINAL + ". " + ORD_ROUND + ". " + (DVE if name.endswith("-dve") else DVOJ)
    if name == "count-k":
        return THOUSAND
    return (SPLIT if name.endswith("-split") else SOLID) + ". " + GENDER + ". " + THOUSAND + ". " + SCALE


def standard(name):
    return [{"ruleset": name, "reason": "standard"},
            {"ruleset": name + "-split", "reason": "variant_spelling", "source": SPLIT}]


def ordinals(g):
    return [{"ruleset": f"ordinal-{g}", "reason": "standard"},
            {"ruleset": f"ordinal-{g}-dve", "reason": "variant_spelling", "source": DVE}]


maximum = "9" * 18
block = {
    "source": CLDR + "; " + PSP + "; " + MSJ.format("226-342") + ". Slovak counts in the long scale: «miliarda» for "
              "10^9, «bilión» for 10^12, «biliarda» for 10^15.",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": standard("cardinal-m"),
                     "gender": {"masculine": standard("cardinal-m"), "feminine": standard("cardinal-f"),
                                "neuter": standard("cardinal-n")}, "maximum": maximum},
        "ordinal": {"variants": ordinals("m"),
                    "gender": {"masculine": ordinals("m"), "feminine": ordinals("f"), "neuter": ordinals("n")},
                    "minimum": "0", "maximum": maximum},
    },
    "plural": [{"category": "one", "equals": [1], "source": PLURAL_RULES},
               {"category": "few", "equals": [2, 3, 4], "source": PLURAL_RULES}],
    "decimal": {"word": "čiarka", "places": 3, "read": "number", "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "jedna {denominator}", "named": {},
                 "denominator": "{cardinal}", "numerator": "cardinal-f",
                 "by_count": [{"count": "1", "ruleset": "part-one"},
                              {"count": "[234]", "ruleset": "part-few"},
                              {"count": r"\d+", "ruleset": "part-other"}],
                 "source": FRACTION + ". " + PART_NOTE},
}
splice(LEXICON, block, check="--check" in sys.argv)
