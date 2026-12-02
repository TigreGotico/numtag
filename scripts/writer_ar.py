"""Write the writer block of ar (cardinals, nominative, unvocalised) from Wright, the Cairo Academy and CLDR RBNF ar.

usage: python scripts/writer_ar.py [--check]
"""
import re
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/ar.json"
AR = "Papers/Languages/Semitic/Arabic/"
WRIGHT = f"Wright, A Grammar of the Arabic Language, vol. 1, 3rd ed. (1896; {AR}wright1896_vol1_grammarofarabicl01caspuoft_djvu.txt, Arabic read from the page images wright1896_vol1_p<page>_*.png)"
CLDR = f"CLDR RBNF ar (common/rbnf/ar.xml, commit ee05a4a; {AR}cldr_ee05a4a_common_rbnf_ar.xml)"
CAIRO = f"Cairo Arabic Language Academy, fatwa 23 ({AR}majma_m-a-arabia_fatwa23_maia_alif_cairo1963.html)"
CAIRO_ORDER = f"Arabic Language Academy fatwa 1383 ({AR}majma_m-a-arabia_fatwa1383_number_order.html)"
POLARITY = (WRIGHT + ", §319 p. 254: \"The cardinal numbers from 3 to 10 take the fem. form, when the objects numbered are of the "
            "masc. gender; and conversely, the masc. form, when the objects numbered are fem.\"")
SILVER_BARE = ("SILVER: the numeral with no noun reads as for a masculine noun, with the -a forms (ثلاثة); no saved source "
               "states the bare form")
SILVER_OBLIQUE = ("SILVER: Wright prints the oblique اثني عشر and اثنتي عشرة only; the oblique اثنين, اثنتين, the tens in -īna, "
                  "مئتين and ألفين follow from the dual and sound plural endings of §308 and §323 Rem. b, and the "
                  "construct مئتي and the duals مليونين and مليارين from the same rule")
SILVER_JOINED = ("SILVER: the joined hundreds (ثلاثمئة) follow the Academy's mention of ثلاثمائة and the rows ar-041, ar-310, "
                 "ar-358, ar-366 and ar-371 of the text2spoken ar gold set, which cite Ryding, A Reference Grammar of Modern "
                 "Standard Arabic (2005), pp. 348 and 350; no saved file holds Ryding, so the joined spellings are not "
                 "quoted from it")
SILVER_CHOICE = ("Where Wright and CLDR differ, the writer takes the modern form: CLDR has \"إحدى عشر\" and \"إثنتان\" with a "
                 "hamza of kasra and gives the feminine 3 to 10 the masculine form, and Wright gives the polarity")

UNIT_M = dict(enumerate("صفر واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة".split()))
UNIT_F = dict(enumerate("صفر واحدة اثنتان ثلاث أربع خمس ست سبع ثمان تسع عشر".split()))
TEEN_M = {11: "أحد عشر", 12: "اثنا عشر", **{n: f"{UNIT_M[n - 10]} عشر" for n in range(13, 20)}}
TEEN_F = {11: "إحدى عشرة", 12: "اثنتا عشرة", **{n: f"{UNIT_F[n - 10]} عشرة" for n in range(13, 20)}}
TEEN_F[18] = "ثماني عشرة"
TENS = dict(zip(range(20, 100, 10), "عشرون ثلاثون أربعون خمسون ستون سبعون ثمانون تسعون".split()))
# The oblique (genitive and accusative): the dual and the sound masculine plural end in -ayn and -īna, not -ān and -ūna.
UNIT_M_O = {**UNIT_M, 2: "اثنين"}
UNIT_F_O = {**UNIT_F, 2: "اثنتين"}
TEEN_M_O = {**TEEN_M, 12: "اثني عشر"}
TEEN_F_O = {**TEEN_F, 12: "اثنتي عشرة"}
TENS_O = {n: word[:-2] + "ين" for n, word in TENS.items()}
# hundreds 300 to 900: the unit stands in the masculine form before the feminine noun مئة, written apart.
HUNDRED_UNITS = {3: "ثلاث", 4: "أربع", 5: "خمس", 6: "ست", 7: "سبع", 8: "ثماني", 9: "تسع"}
# Written joined, the unit loses its final ي: ثمان + مئة.
HUNDRED_UNITS_JOINED = {**HUNDRED_UNITS, 8: "ثمان"}
# 10^exponent, singular, dual, plural.
SCALES = [(6, "مليون", "مليونان", "ملايين"), (9, "مليار", "ملياران", "مليارات")]


def R(value, text, **extra):
    return {"value": str(value), "text": text + ";", **extra}


def gender_forms(g, obl):
    if g == "m":
        return (UNIT_M_O, TEEN_M_O) if obl else (UNIT_M, TEEN_M)
    return (UNIT_F_O, TEEN_F_O) if obl else (UNIT_F, TEEN_F)


def unit_rules(g, obl):
    units, _ = gender_forms(g, obl)
    return [R(n, units[n]) for n in range(1, 11)]


def teen_rules(g, obl):
    return [R(n, text) for n, text in gender_forms(g, obl)[1].items()]


def below_100(g, ug, obl):
    o = "-o" if obl else ""
    rules = [R(1, f"=%unit-{g}{o}="), R(11, f"=%teen-{g}{o}=")]
    return rules + [R(n, f"[→%unit-{ug}{o}→ و]{word}") for n, word in (TENS_O if obl else TENS).items()]


def below_1000(g, ug, maia, count, joined, obl):
    o = "-o" if obl else ""
    hundred = "مائة" if maia else "مئة"
    two = "مائتي" if obl else "مائتا"
    two = two if maia else two.replace("مائ", "مئ")
    dual = ("مائتين" if obl else "مائتان") if maia else ("مئتين" if obl else "مئتان")
    rest = f"[ و→%below-100-{g}{ug}{o}→]"
    rules = [R(1, f"=%below-100-{g}{ug}{o}="), R(100, hundred + rest)]
    if count:
        rules.append(R(200, f"[{dual} و→%below-100-{g}{ug}{o}→|{two}]"))
    else:
        rules.append(R(200, dual + rest))
    units, gap = (HUNDRED_UNITS_JOINED, "") if joined else (HUNDRED_UNITS, " ")
    return rules + [R(100 * n, f"{unit}{gap}{hundred}{rest}") for n, unit in units.items()]


def cardinal(g, ug, maia, cldr_scale, joined, obl):
    s = ("-maia" if maia else "") + ("-joined" if joined else "")
    o = "-o" if obl else ""
    below = f"=%below-1000-{g}{ug}{s}{o}="
    count = f"%count{s}{o}"
    rules = [R("-x", "ناقص →→"), R(0, "صفر"), R(1, below),
             R(1000, "ألف[ و→→]"), R(2000, ("ألفين" if obl else "ألفان") + "[ و→→]"),
             R(3000, "←%unit-m← آلاف[ و→→]"), R(11000, f"←{count}← ألف[ و→→]", radix=1000)]
    for exponent, one, two, many in SCALES:
        base = 10 ** exponent
        rules.append(R(base, f"{one}[ و→→]"))
        if cldr_scale:
            rules.append(R(2 * base, f"←{count}← {one}[ و→→]"))
        else:
            rules += [R(2 * base, (two[:-2] + "ين" if obl else two) + "[ و→→]"), R(3 * base, f"←%unit-m← {many}[ و→→]"),
                      R(11 * base, f"←{count}← {one}[ و→→]", radix=base)]
    return rules


def name(g, ug, maia, cldr_scale, joined, obl):
    return (f"cardinal-{g}" + ("-maia" if maia else "") + ("-joined" if joined else "") + ("-cldr-units" if ug != g else "")
            + ("-cldr-scale" if cldr_scale else "") + ("-o" if obl else ""))


def build():
    rs = {}
    for obl in (False, True):
        o = "-o" if obl else ""
        for g in "mf":
            rs[f"unit-{g}{o}"] = {"source": POLARITY + ". " + (
                WRIGHT + ", §318 p. 253, the Fem. column: \"ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة\" for 3 to 10, which a masculine noun takes, and \"واحد\", \"اثنان\" for 1 and 2, which agree. " + SILVER_BARE if g == "m" else
                WRIGHT + ", §318 p. 253, the Masc. column: \"ثلاث أربع خمس ست سبع ثمان تسع عشر\" for 3 to 10, which a feminine noun takes, and \"واحدة\", \"اثنتان\" for 1 and 2, which agree")
                + (". " + WRIGHT + ", §308 (2) pp. 234-235: the dual ends in -āni in the nominative and in -ayni in the genitive and accusative. " + SILVER_OBLIQUE if obl else ""), "rules": unit_rules(g, obl)}
            rs[f"teen-{g}{o}"] = {"source": WRIGHT + ", §322 p. 256, " + (
                "the Masc. column: \"أحد عشر\", \"اثنا عشر\", \"ثلاثة عشر\", \"أربعة عشر\" to \"تسعة عشر\"; Rem. b: \"the ten ... has here the form عَشَرَ with masculine nouns\"" if g == "m" else
                "the Fem. column: \"إحدى عشرة\", \"اثنتا عشرة\", \"ثلاث عشرة\", \"أربع عشرة\", \"ثماني عشرة\", \"تسع عشرة\"; Rem. b: \"عَشْرَةَ with feminine\", the units 3 to 9 by the rule of §319. Rem. a gives \"ثمان عشرة\" as a second form of 18, which this writer leaves out"
            ) + ". " + SILVER_CHOICE + (". Rem. c: the numerals 11 to 19 are indeclinable \"except 12\", whose oblique is \"اثني عشر\" (fem. \"اثنتي عشرة\")" if obl else ""), "rules": teen_rules(g, obl)}
        for g, ug in (("m", "m"), ("f", "f"), ("f", "m")):
            rs[f"below-100-{g}{ug}{o}"] = {"source": WRIGHT + ", §323 p. 257 (the tens \"عشرون\" to \"تسعون\", nominative" + ("; Rem. b: the oblique ends in -īna, \"عشرين\"" if obl else "") + ") and §324: \"prefixing the unit to the ten, and uniting them by the conjunction و\" (\"أحد وعشرون\"); " + CLDR + ", %spellout-numbering: \"20: [>%spellout-numbering> و]عشرون;\". " + (
                "The unit stands in the form that agrees with the noun, as when it stands alone. SILVER: Wright §324 does not state the gender of the unit" if ug == g else
                "The unit stands in the masculine form, which CLDR %spellout-cardinal-feminine uses for every feminine unit before a ten") + (". " + SILVER_OBLIQUE if obl else ""), "rules": below_100(g, ug, obl)}
            for maia, joined in product((False, True), repeat=2):
                s = ("-maia" if maia else "") + ("-joined" if joined else "")
                rs[f"below-1000-{g}{ug}{s}{o}"] = {"source": WRIGHT + ", §325 p. 258 and §327: \"ثلاث مائة\", \"سبع مائة\"; " + CAIRO + ": «فيكتب العدد (300) هكذا: ثلاث مئة بدلاً من ثلاث مائة، ومن ثلاثمائة». The unit of 300 to 900 stands in the masculine form (§319, مئة is feminine); 200 is \"مئتان\" (Wright: \"مائتان\"). The tens and units join with و after the hundreds (" + CAIRO_ORDER + ": «ألفٌ وثلاثُمائةٍ وخمسون»). 800 is \"ثماني مئة\": Wright §325 Rem. b, in the bracket of the editor, \"the correct form is ثَمَانِي مِائَة\"" + ("; this rule set writes the unit and the hundred as one word, ثلاثمئة, with ثمانمئة for 800. " + SILVER_JOINED if joined else "; this rule set writes them apart") + ("; this rule set spells مائة, which Wright §325 Rem. a gives as the older form" if maia else "; this rule set spells مئة, the form of the Academy") + ("; the oblique of 200 is \"مئتين\" (\"مائتين\"). " + SILVER_OBLIQUE if obl else ""), "rules": below_1000(g, ug, maia, False, joined, obl)}
        for maia, joined in product((False, True), repeat=2):
            s = ("-maia" if maia else "") + ("-joined" if joined else "")
            rs[f"count{s}{o}"] = {"source": WRIGHT + ", §326 p. 259: \"200,000\" is \"مائتا ألف\", \"100,000\" \"مائة ألف\", \"300,000\" \"ثلثمائة ألف\"; the count before a scale word is masculine (ألف is masculine). SILVER: the count \"مئتا\" before مليون and مليار, which Wright does not print" + ("; " + SILVER_JOINED if joined else "") + ("; the oblique of the construct مئتا is مئتي. " + SILVER_OBLIQUE if obl else ""), "rules": below_1000("m", "m", maia, True, joined, obl)}
    block_variants = []
    for obl, g, maia, cu, cs, joined in product((False, True), "mf", (False, True), (False, True), (False, True), (False, True)):
        if g == "m" and cu or joined and (cu or cs) or obl and (cu or cs):
            continue
        ug = "m" if cu else g
        n = name(g, ug, maia, cs, joined, obl)
        rs[n] = {"source": (
            CLDR + ", %spellout-cardinal-masculine: \"-x: ناقص >>;\", \"0: صفر;\", \"1000: ألف[ و>%%spellout-numbering-m>];\", \"1000000: مليون[ و>%%spellout-numbering-m>];\", \"1000000000: مليار[ و>%%spellout-numbering-m>];\", \"11000/1000: <%%spellout-numbering-m< ألف[ و>%%spellout-numbering-m>];\"; the groups run from large to small and join with و ("
            + CAIRO_ORDER + ": «هو الأكثر شيوعًا في عصرنا الحاضر»). 2000 is \"ألفان\" and 3000 to 10000 \"آلاف\" (" + WRIGHT + ", §326: \"ألفان\", \"ثلاثة آلاف\", \"آلاف with all numerals from 3 to 10\", \"أحد عشر ألفًا\"; the tanwin is not written). "
            + ("CLDR writes the count before مليون and مليار as a number and the noun in the singular (\"2000000: <%%spellout-numbering-m< مليون\"), so \"ثلاثة مليون\". " if cs else
               "SILVER: the dual \"مليونان\" and \"ملياران\" and the plurals \"ملايين\" and \"مليارات\" after 3 to 10 follow Wright's ألفان and آلاف; the lexicon holds them with en.wiktionary \"مليون\": \"مِلْيُونَانِ\", \"مَلايِين\" and \"مليار\": \"مِلْيَارَات\", which no saved file holds. CLDR has the singular after every count. ")
            + ("" if g == "m" else "A feminine noun takes the feminine form of the last group only. " + ("The unit before a ten stands in the masculine form, as CLDR has it. " if cu else ""))
            + ("The oblique: 2000 is \"ألفين\", 2000000 \"مليونين\" and 2000000000 \"مليارين\". " + SILVER_OBLIQUE + ". CLDR has no oblique form, so no CLDR variant is written for it. " if obl else "")
            + SILVER_CHOICE), "rules": cardinal(g, ug, maia, cs, joined, obl)}
    used = {n for n in rs if n.startswith("cardinal-")}
    while True:
        more = used | {ref for n in used for rule in rs[n]["rules"] for ref in re.findall(r"%([a-z0-9-]+)", rule["text"])}
        if more == used:
            break
        used = more
    return {n: rs[n] for n in rs if n in used}


def forms(rs):
    def variants(g, obl):
        names = [n for n in rs if n.startswith(f"cardinal-{g}") and n.endswith("-o") == obl]
        names.sort(key=lambda n: (("-cldr-units" in n) + ("-cldr-scale" in n) * 2 + ("-maia" in n) * 4 + ("-joined" in n) * 8, n))
        return [{"ruleset": n, "reason": "standard" if i == 0 else "variant_spelling"} for i, n in enumerate(names)]

    def by_gender(obl):
        return {"masculine": variants("m", obl), "feminine": variants("f", obl), "variants": variants("m", obl)}
    return {"cardinal": {"variants": variants("m", False), "gender": {"masculine": variants("m", False), "feminine": variants("f", False)},
                         "case": {"nominative": by_gender(False), "genitive": by_gender(True), "accusative": by_gender(True)},
                         "maximum": "9" * 12}}


rulesets = build()
block = {
    "source": CLDR + " and " + WRIGHT + ", §§318-327, as the rule sets quote them. The block spells the cardinals of Modern Standard Arabic, unvocalised, with the case option nominative (the default), genitive and accusative; the genitive and the accusative write the oblique forms (اثنين, مئتين, ألفين). The gender is the gender of the counted noun, with the polarity of §319 for 3 to 10. The limit is 999999999999: the lexicon reads ترليون as 10^12 in the short scale and 10^18 in the long scale, and CLDR has no rule past it that the block copies.",
    "rulesets": rulesets,
    "forms": forms(rulesets),
    "decimal": {"word": "فاصل", "places": 3, "read": "digits",
                "source": CLDR + ", %spellout-cardinal-masculine: \"x.x: <%%spellout-numbering-m< فاصل >>;\"; the lexicon lists the word \"فاصلة\" with en.wiktionary \"فاصلة\": \"comma\", \"decimal point\". SILVER: each digit after the word reads as one cardinal; no saved source spells the decimals"},
}
splice(LEXICON, block, check="--check" in sys.argv)
