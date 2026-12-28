"""Write the writer block of ar (cardinals, nominative, unvocalised) from Wright, the Cairo Academy decision that Makkah Academy fatwa 23 reports, and CLDR RBNF ar.

usage: python scripts/writer_ar.py [--check]
"""
import re
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import R, splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/ar.json"
AR = "Papers/Languages/Semitic/Arabic/"
WRIGHT = f"Wright, A Grammar of the Arabic Language, vol. 1, 3rd ed. (1896; {AR}wright1896_vol1_grammarofarabicl01caspuoft_djvu.txt, Arabic read from the page images wright1896_vol1_p<page>_*.png)"
WRIGHT2 = f"Wright, vol. 2, 3rd ed. (1898; {AR}wright1898_arabic_grammar_vol2.pdf)"
CLDR = f"CLDR RBNF ar (common/rbnf/ar.xml, commit ee05a4a; {AR}cldr_ee05a4a_common_rbnf_ar.xml)"
CAIRO = f"Makkah Arabic Language Academy fatwa 23, which reports the decision of the Cairo Arabic Language Academy (session 29, 1963) ({AR}majma_m-a-arabia_fatwa23_maia_alif_cairo1963.html)"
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
# Ordinals, the masculine and the feminine column of Wright §328 p. 260 with the article and without it.
ORD_UNIT_M = "أول ثاني ثالث رابع خامس سادس سابع ثامن تاسع عاشر".split()
ORD_UNIT_F = "أولى ثانية ثالثة رابعة خامسة سادسة سابعة ثامنة تاسعة عاشرة".split()
ORD_ONES = {"m": {1: "حادي"}, "f": {1: "حادية"}}
ORD_TENS = dict(zip(range(20, 100, 10), "عشرون ثلاثون أربعون خمسون ستون سبعون ثمانون تسعون".split()))
ORD_TENS_O = {n: word[:-2] + "ين" for n, word in ORD_TENS.items()}
MAXIMUM = "9" * 18
CARDINAL_MAXIMUM = "9" * 24
LONG_MAXIMUM = "9" * 12
# The part words of 1/2 to 1/10: singular, dual, plural (Harder/Thatcher p. 228 prints the singular and the plural; the
# duals of 3 to 10 take the ending -ān).
FRACTION_NOUNS = {2: ("نصف", "نصفان", "أنصاف"), 3: ("ثلث", "ثلثان", "أثلاث"), 4: ("ربع", "ربعان", "أرباع"),
                  5: ("خمس", "خمسان", "أخماس"), 6: ("سدس", "سدسان", "أسداس"), 7: ("سبع", "سبعان", "أسباع"),
                  8: ("ثمن", "ثمنان", "أثمان"), 9: ("تسع", "تسعان", "أتساع"), 10: ("عشر", "عشران", "أعشار")}
HOMOGRAPH_PARTS = (5, 7, 8, 9, 10)
YAA = ("The spelling \"تريليون\" with ي is the one of ar.wikipedia \"مليار\" (\"بلغت قيمتها 2 تريليون دولار أمريكي\") and \"سندات الخزينة "
       "الأميركية\" (\"نحو 8 تريليونات دولار\"); CLDR and ar.wikipedia \"ترليون\" write \"ترليون\", which comes first. The dual and the plural "
       "of تريليون are SILVER, as those of ترليون")
# 10^exponent, singular, dual, plural.
SCALES = [(6, "مليون", "مليونان", "ملايين"), (9, "مليار", "ملياران", "مليارات"),
          (12, "ترليون", "ترليونان", "ترليونات"), (15, "كوادرليون", "كوادرليونان", "كوادرليونات")]
YAA_SCALES = [(e, *(w.replace("ترليون", "تريليون") for w in words)) for e, *words in SCALES]
FASILA = (f"en.wiktionary \"فاصلة\", revision 92636743 ({AR}wiktionary_en_fasila_decimal_point_oldid92636743.wikitext): the sense "
          "\"decimal point\", with the example \"مِحْرَارٌ يُظْهِرُ مِئَتَيْنِ وَاثْنَتَيْنِ وَثَلَاثِينَ، فَاصِلَةً، ثَمَانِيًا وَسَبْعِينَ دَرَجَةً مِئَوِيَّةً\" "
          "(\"a thermometer with 232.78 °C\")")
# From 10^18 the count of «تريليون» is the whole part from 10^12 up, so no number holds two scale words above مليار.
ABOVE = (f"From 10^18 the count before \"تريليون\" is the whole part from 10^12 up, and the rest is below 10^12: ar.wikipedia "
         f"\"كوينتليون\", revision 73540045 ({AR}wikipedia_ar_kwintilyun_rev73540045.wikitext): \"كوينتليون هو عدد يساوي مليون تريليون\", "
         "and the page gives the value \"10^18\". This source is a wiki, and it prints 10^18 only. SILVER: every other count "
         "(\"مليون وألف تريليون\", \"مليار تريليون\") follows the rule of the count before a scale word, with the singular after "
         f"it, also after a count that ends in 3 to 10, where {WRIGHT2}, §104 p. 239, puts the noun \"under the government of the "
         "last numeral\" (\"ثلاثة آلاف وثلثمائة وأربع سنين\", 3304 years), that is in the plural. A dual at the end of the count stands in the construct (\"مليونا تريليون\"), as in \"مائتا ألف\" of " + WRIGHT + ", §326 p. 259. "
         "The word has the ي of the quote in every spelling. The limit is 10^24 - 1")


WRIGHT_ORD = WRIGHT + ", §328 p. 260"
ORD_DEFINED = ("Wright §330 pp. 261-262: \"If a compound of this sort be defined, both its parts take the article\", so the "
               "compound takes the article on the unit and on the ten (\"الحادي والعشرون\", \"الرابع والعشرون\"). "
               "Wright §329 Rem.: the numerals 11 to 19 \"even if defined by the article ... remain unchanged\" (\"الحادي عشر\")")
ORD_ARTICLE_FIRST = ("The spelling with the article comes first: it is the form of CLDR RBNF ar %spellout-ordinal-masculine "
                     "(\"1: الأول;\", \"2: الثاني;\", \"21: >%%ordinal-ones-masculine> والعشرون;\") and of Wright's defined forms. "
                     "The spelling without it is Wright's printed list")
SILVER_ORD_FEM = ("SILVER: Wright prints the feminine of the compound only for 21 (\"حادية وعشرون\"); the feminine unit of 22 to 29 "
                  "and of the later tens follows from the rule that the ordinals of the units precede the ten and agree "
                  "with the noun (§330), and from CLDR \"21: >%%ordinal-ones-feminine> والعشرون;\"")
SILVER_ORD_TENS = ("SILVER: the tens 20 to 90 have the form of the cardinals (§330: \"identical in form with the cardinals\"); "
                   "the article makes it the ordinal, as Wright prints \"عشرون\" twentieth and \"العشرون\" the twentieth, and "
                   "CLDR \"20: العشرون;\", \"30: الثلاثون;\". The forms 20 to 90 have no bare ordinal spelling: without the "
                   "article they are the cardinals")


ORD_OBLIQUE = (WRIGHT + ", §330 p. 262 prints the accusative \"الحادي والعشرين\" (\"the twenty-first\") beside the nominative "
               "\"الحادي والعشرون\". The units and the teens do not change in unvocalised script (§329 Rem.). SILVER: the tens 30 "
               "to 90 take -īna by the rule of §323 Rem. b, which Wright states for the cardinals that the ordinal tens equal (§330)")


def ordinal_source(g, bare, kind):
    gender = "Masc." if g == "m" else "Fem."
    if kind in ("unit", "ones"):
        text = (WRIGHT_ORD + f", the {gender} column, unvocalised (the page prints the vowel marks): "
                + ("\"الأول\", \"ثان\", \"ثالث\", \"رابع\", \"خامس\", \"سادس\", \"سابع\", \"ثامن\", \"تاسع\", \"عاشر\"" if g == "m" else
                   "\"الأولى\", \"ثانية\", \"ثالثة\", \"رابعة\", \"خامسة\", \"سادسة\", \"سابعة\", \"ثامنة\", \"تاسعة\", \"عاشرة\"")
                + ". Rem. b p. 261: ثان is the form with tanwin; \"with the art.\" it is \"الثاني\"")
        if kind == "ones":
            text += (". The unit before a ten stands in its ordinal form, with 1 as \"حاد\" (§330 p. 261: \"حاد وعشرون\"; fem. \"حادية وعشرون\"), "
                     "\"الحادي\" with the article")
        if bare:
            text += ". This rule set writes the form without the article. SILVER: the bare 1 (أول, أولى): Wright prints only the defined form and notes the tanwin of the noun"
        return text + ". " + ORD_ARTICLE_FIRST
    if kind == "teen":
        return (WRIGHT + f", §329 p. 261, the {gender} column: " + (
            "\"حادي عشر\", \"ثاني عشر\", \"ثالث عشر\", \"رابع عشر\" etc." if g == "m" else
            "\"حادية عشرة\", \"ثانية عشرة\", \"ثالثة عشرة\", \"رابعة عشرة\" etc.")
                + ". " + ORD_DEFINED + ". " + ORD_ARTICLE_FIRST)
    return (WRIGHT + ", §§328-330 pp. 260-262: the ordinals 1 to 10, 11 to 19 and the tens with the unit before the ten joined by "
            "\"و\" (\"حاد وعشرون\" one and twentieth). " + ORD_DEFINED + ". " + ORD_ARTICLE_FIRST + ". " + SILVER_ORD_TENS
            + ". " + SILVER_ORD_FEM + ". The ordinals above 99 are in the rule sets ordinal-big")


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


def cardinal(g, ug, maia, cldr_scale, joined, obl, scales=SCALES, before_noun=False):
    """The rules of a cardinal, or with ``before_noun`` those of the count before «تريليون», where a final dual is a construct."""
    s = ("-maia" if maia else "") + ("-joined" if joined else "")
    o = "-o" if obl else ""
    count = f"%count{s}{o}"

    def dual(noun):
        full, construct = (noun + "ين", noun + "ي") if obl else (noun + "ان", noun + "ا")
        return f"[{full} و→→|{construct}]" if before_noun else f"{full}[ و→→]"

    rules = [] if before_noun else [R("-x", "ناقص →→"), R(0, "صفر")]
    rules += [R(1, f"={count}=" if before_noun else f"=%below-1000-{g}{ug}{s}{o}="), R(1000, "ألف[ و→→]"), R(2000, dual("ألف")),
             R(3000, "←%unit-m← آلاف[ و→→]"), R(11000, f"←{count}← ألف[ و→→]", radix=1000)]
    for exponent, one, two, many in scales:
        base = 10 ** exponent
        rules.append(R(base, f"{one}[ و→→]"))
        if cldr_scale:
            rules.append(R(2 * base, f"←{count}← {one}[ و→→]"))
        else:
            rules += [R(2 * base, dual(two[:-2])), R(3 * base, f"←%unit-m← {many}[ و→→]"),
                      R(11 * base, f"←{count}← {one}[ و→→]", radix=base)]
    if not before_noun:
        rules.append(R(10 ** 18, f"←%{trillions(maia, cldr_scale, joined, obl)}← تريليون[ و→→]", radix=10 ** 12))
    return rules


def trillions(maia, cldr_scale, joined, obl):
    return name("m", "m", maia, cldr_scale, joined, obl).replace("cardinal-m", "trillions")


def name(g, ug, maia, cldr_scale, joined, obl):
    return (f"cardinal-{g}" + ("-maia" if maia else "") + ("-joined" if joined else "") + ("-cldr-units" if ug != g else "")
            + ("-cldr-scale" if cldr_scale else "") + ("-o" if obl else ""))


def ordinal_rulesets():
    """The ordinal rule sets 1 to 99: ``ordinal-<g>`` with the article, ``ordinal-<g>-bare`` without it."""
    rs = {}
    for g, units in (("m", ORD_UNIT_M), ("f", ORD_UNIT_F)):
        for bare in (False, True):
            al = "" if bare else "ال"
            sfx = "-bare" if bare else ""
            unit = {n: al + units[n - 1] for n in range(1, 11)}
            if bare and g == "m":
                unit[2] = "ثان"
            ones = {n: al + units[n - 1] for n in range(1, 10)}
            ones[1] = al + ORD_ONES[g][1]
            if bare and g == "m":
                ones[1], ones[2] = "حاد", "ثان"
            teen = {n: f"{al}{units[n - 10 - 1] if n > 11 else ORD_ONES[g][1]} " + ("عشر" if g == "m" else "عشرة")
                    for n in range(11, 20)}
            rs[f"ordinal-unit-{g}{sfx}"] = {"source": ordinal_source(g, bare, "unit"), "rules": [R(n, w) for n, w in unit.items()]}
            rs[f"ordinal-ones-{g}{sfx}"] = {"source": ordinal_source(g, bare, "ones"), "rules": [R(n, w) for n, w in ones.items()]}
            rs[f"ordinal-teen-{g}{sfx}"] = {"source": ordinal_source(g, bare, "teen"), "rules": [R(n, w) for n, w in teen.items()]}
            for obl in (False, True):
                tens = [R(n, f"[→%ordinal-ones-{g}{sfx}→ و{al}|ال]{word}") for n, word in (ORD_TENS_O if obl else ORD_TENS).items()]
                rs[f"ordinal-{g}{sfx}" + ("-o" if obl else "")] = {
                    "source": ordinal_source(g, bare, "all") + (". " + ORD_OBLIQUE if obl else ""),
                    "rules": [R(1, f"=%ordinal-unit-{g}{sfx}="), R(11, f"=%ordinal-teen-{g}{sfx}=")] + tens}
    return rs


ORD_BIG = (WRIGHT + ", §330 pp. 261-262: \"If a compound of this sort be defined, both its parts take the article\". Makkah Arabic Language Academy (مجمع اللغة العربية بمكة المكرمة) fatwa 2091 (" + AR
           + "majma_m-a-arabia_fatwa2091_ordinal_hundreds.html): the ordinal \"يأتي على صيغة اسم الفاعل ما عدا ألفاظ العقود وما فوقها من مئةٍ وألفٍ ونحو ذلك فتبقى على "
           "هيئتها\", so \"الصفحة المئة والثالثة والعشرون\": the hundred, the thousand and the scale words keep the form of the cardinal, with the article, "
           "and the last two digits take the ordinal form. The ordinal before the ten joins with و as below 100. SILVER: the fatwa prints one "
           "group before the ordinal; a number of several groups (ألف والمئة والثالث والعشرون) puts the article on each group by the rule of "
           "§330, the group counts (الثلاث مئة, الخمسة آلاف) take the article on the first word, and the duals (المئتان, الألفان) and the scale "
           "words follow the same rule. The CLDR RBNF ar file (Papers/Languages/Semitic/Arabic/cldr_ee05a4a_common_rbnf_ar.xml) prints them with the "
           "article, as this rule does: %spellout-ordinal-masculine \"100: المائة[ و>%%spellout-numbering-m>];\", \"200: المائتان[ و>%%spellout-numbering-m>];\", "
           "\"1000: الألف[ و>%%spellout-numbering-m>];\", \"1000000: المليون[ و>%%spellout-numbering-m>];\", \"1000000000: المليار[ و>%%spellout-numbering-m>];\"; "
           "%spellout-ordinal-feminine \"100: المائة[ و>%spellout-cardinal-feminine>];\", \"1000: الألف[ و>%spellout-cardinal-feminine>];\". Both rule sets "
           "write the remainder above 99 as a cardinal; numtag follows the fatwa and ends the remainder in the ordinal. CLDR prints the dual of "
           "1000 only in the construct form (\"2000: الألفي[ …]\"). SILVER: no saved source prints "
           "الألفان or the group counts before an ordinal remainder. The oblique has المئتين and الألفين by the "
           "rule of the cardinal oblique, and the feminine ordinal has the same hundreds and thousands as the masculine (the fatwa prints "
           "\"المئة\" before a feminine \"الثالثة\")")


def ordinal_big_rulesets():
    """The ordinals above 99: the group words of the cardinal with the article, then the ordinal of the last two digits."""
    rs = {}
    for g, bare, obl in product("mf", (False, True), (False, True)):
        al, sfx, o = ("" if bare else "ال"), ("-bare" if bare else ""), ("-o" if obl else "")
        count = "%count" + o
        rules = [R(1, f"=%ordinal-{g}{sfx}{o}="), R(100, al + "مئة[ و→→]"), R(200, al + ("مئتين" if obl else "مئتان") + "[ و→→]")]
        rules += [R(100 * n, f"{al}{unit} مئة[ و→→]") for n, unit in HUNDRED_UNITS.items()]
        rules += [R(1000, al + "ألف[ و→→]"), R(2000, al + ("ألفين" if obl else "ألفان") + "[ و→→]"),
                  R(3000, al + "←%unit-m← آلاف[ و→→]"), R(11000, f"{al}←{count}← ألف[ و→→]", radix=1000)]
        for exponent, one, two, many in SCALES:
            base = 10 ** exponent
            rules += [R(base, f"{al}{one}[ و→→]"), R(2 * base, al + (two[:-2] + "ين" if obl else two) + "[ و→→]"),
                      R(3 * base, f"{al}←%unit-m← {many}[ و→→]"), R(11 * base, f"{al}←{count}← {one}[ و→→]", radix=base)]
        rs[f"ordinal-big-{g}{sfx}{o}"] = {"source": ORD_BIG + (". " + ORD_OBLIQUE if obl else "") + ". " + ORD_ARTICLE_FIRST, "rules": rules}
    return rs


THATCHER = (f"Harder/Thatcher, Arabic Grammar of the Written Language, 3rd ed. (1911; {AR}thatcher1911_p228_s4_fractions_200dpi.png), "
            "printed p. 228, Lesson 33 §4: the table prints ½ \"نصف\", ⅓ \"ثلث\" pl. \"أثلاث\", ¼ \"ربع\" pl. \"أرباع\", ⅕ \"خمس\" pl. "
            "\"أخماس\", ⅙ \"سدس\" pl. \"أسداس\", ⅐ \"سبع\" pl. \"أسباع\", ⅛ \"ثمن\" pl. \"أثمان\", ⅑ \"تسع\" pl. \"أتساع\", "
            "1/10 \"عشر\" pl. \"أعشار\", and the examples \"²/₃ ثَلْثَانِ; ³/₄ ثَلَاثَةُ أَرْبَاعٍ\"")
WRIGHT_FRACTION = (WRIGHT + ", §336 pp. 263-264: \"The fractions, from a third up to a tenth, are expressed by words of the forms فُعْل، فُعُل\", "
                   "pl. أَفْعَال; \"A half is نِصْف ... pl. أَنْصَاف. The fractions above a tenth are expressed by a circumlocution; e.g. "
                   "ثَلَاثَةُ أَجْزَاءٍ مِنْ عِشْرِينَ جُزْءًا three parts out of twenty\"")
LECT_FRACTION = (
    f"The lects that extend ar write the same singular words. Haddad & Albright, Spoken Arabic of Palestine (1927; {AR}haddad_albright1927_p22_fractions_150dpi.png "
    "and _p23_), pp. 22-23, \"Fractional numbers\", singular: \"خُمس\" 1/5, \"سُبع\" 1/7, \"ثُمن\" 1/8, \"تُسع\" 1/9, \"عُشر\" 1/10. Ben Sedira, "
    f"Dictionnaire français-arabe (Algerian, 1882; {AR}bensedira1882_p289_huitieme_pdf357_130dpi.png and _p156_dixieme_), p. 289 \"Huitième ... "
    "(fractionnaire), ثُمُن thoumoun\", p. 156 \"Dixième ... (fraction), عُشُر ôchour\". Feghali, Gulf Arabic (2008; "
    f"{AR}feghali2008_p58_fractions_pdf45_200dpi.png), printed p. 58, §2.2.5.3: \"Fractions are derived from the cardinals three to ten\", 1/5 xums, "
    "1/7 subʕ, 1/8 θumn, 1/9 tusʕ, 1/10 ʕuʃur. Willmore, The Spoken Arabic of Egypt (1905; OCR text "
    f"{AR}willmore1905_spoken_arabic_of_egypt_djvu.txt), §108 p. 95, has \"khums\" and \"tumn\". SILVER: no saved source writes these words for "
    "Hijazi, Najdi, Moroccan or Tunisian")
SILVER_FRACTION_DUAL = ("SILVER: the dual of 4 to 10 (ربعان, خمسان, ... عشران) and of a half (نصفان) and the dual \"جزءان\" follow the "
                        "dual ending -āni of Wright §308 (2) pp. 234-235 and the dual \"ثَلْثَانِ\" of Thatcher p. 228; no saved source prints them")
SILVER_FRACTION_PART = ("SILVER, five points. (1) A part over 10 reads \"جزء من\" and the denominator in the genitive, \"ثلاثة أجزاء من عشرين\", after "
                        "Wright's \"ثَلَاثَةُ أَجْزَاءٍ مِنْ عِشْرِينَ جُزْءًا\" without the closing \"جزءا\". (2) The same phrase is "
                        "the later spelling, named phrase, of one part of 5, 7, 8, 9 and 10 (\"جزء من خمسة\"), and it writes these parts after a "
                        "count of 11 or more (\"أحد عشر جزء من خمسة\"). No saved source does so: Wright §336 pp. 263-264 uses the فُعْل words "
                        "up to a tenth. Unvocalised, \"خمس\", \"سبع\", \"تسع\" and \"عشر\" are also the cardinals 5, 7, 9 and 10 and \"ثمن\" is "
                        "also \"price\", so the reader does not read the part word alone as the fraction, and it reads the phrase. (3) The plural \"أجزاء\" and the plural "
                        "part words after a count of 3 to 10, and the singular after 11 and more, follow the rule of Wright §319 and §326 that a "
                        "counted noun is plural after 3 to 10 and singular after 11; no saved source prints a counted part word above 10. "
                        "(4) The plural after a count that ends in 3 to 10 above a hundred (\"مئة وثلاثة أخماس\") extends that rule. (5) A half "
                        "after a count of 11 or more reads as the phrase (\"أحد عشر جزء من اثنين\"), because the reader takes \"نصف\" after a "
                        "count as a mixed number")


def fraction_rulesets():
    """fraction-one (a count of 1), -dual (2), -plural (3 to 10) and -many (11 and more, the singular of 1)."""
    rs = {}
    for label, k, source in (("one", 0, "the singular"), ("dual", 1, "the dual"), ("plural", 2, "the plural"), ("many", 0, "the singular")):
        part = ("جزء", "جزءان", "أجزاء")[k]
        phrase = f"{part} من =%cardinal-m-o="
        # After a count, the unvocalised singular of 5, 7, 9 and 10 is a second cardinal (خمس) and that of 8 is the noun "price" (ثمن).
        # A half is no noun that a count of 11 or more can stand before: the reader takes "نصف" after a count as a mixed number.
        phrased = {2, *HOMOGRAPH_PARTS} if label == "many" else ()
        rules = [R(n, phrase if n in phrased else words[k]) for n, words in FRACTION_NOUNS.items()] + [R(11, phrase)]
        rs[f"fraction-{label}"] = {"source": THATCHER + ". " + WRIGHT_FRACTION + ". This rule set holds " + source
                                   + " of the part word of each denominator from 2 to 10 and, from 11, \"" + part + " من\" and the denominator "
                                   "in the genitive (\"مِنْ عِشْرِينَ\", Wright §323 Rem. b: the tens end in -īna there). "
                                   + SILVER_FRACTION_PART + (". " + SILVER_FRACTION_DUAL if k == 1 else ""), "rules": rules}
    return rs


def build():
    rs = {**ordinal_rulesets(), **ordinal_big_rulesets(), **fraction_rulesets()}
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
            CLDR + ", %spellout-cardinal-masculine: \"-x: ناقص >>;\", \"0: صفر;\", \"1000: ألف[ و>%%spellout-numbering-m>];\", \"1000000: مليون[ و>%%spellout-numbering-m>];\", \"1000000000: مليار[ و>%%spellout-numbering-m>];\", \"1000000000000: ترليون[ و>%%spellout-numbering-m>];\", \"1000000000000000: كوادرليون[ و>%%spellout-numbering-m>];\", \"11000/1000: <%%spellout-numbering-m< ألف[ و>%%spellout-numbering-m>];\"; the groups run from large to small and join with و ("
            + CAIRO_ORDER + ": «هو الأكثر شيوعًا في عصرنا الحاضر»). 2000 is \"ألفان\" and 3000 to 10000 \"آلاف\" (" + WRIGHT + ", §326: \"ألفان\", \"ثلاثة آلاف\", \"آلاف with all numerals from 3 to 10\", \"أحد عشر ألفًا\"; the tanwin is not written). "
            + ("CLDR writes the count before مليون, مليار, ترليون and كوادرليون as a number and the noun in the singular (\"2000000: <%%spellout-numbering-m< مليون\"), so \"ثلاثة مليون\". " if cs else
               "SILVER: the duals \"مليونان\", \"ملياران\", \"ترليونان\" and \"كوادرليونان\" and the plurals \"ملايين\", \"مليارات\", \"ترليونات\" and \"كوادرليونات\" after 3 to 10 follow Wright's ألفان and آلاف; the lexicon holds them with en.wiktionary \"مليون\": \"مِلْيُونَانِ\", \"مَلايِين\" and \"مليار\": \"مِلْيَارَات\", which no saved file holds. CLDR has the singular after every count. ")
            + ("" if g == "m" else "A feminine noun takes the feminine form of the last group only. " + ("The unit before a ten stands in the masculine form, as CLDR has it. " if cu else ""))
            + ("The oblique: 2000 is \"ألفين\", 2000000 \"مليونين\" and 2000000000 \"مليارين\". " + SILVER_OBLIQUE + ". CLDR has no oblique form, so no CLDR variant is written for it. " if obl else "")
            + SILVER_CHOICE + ". " + ABOVE), "rules": cardinal(g, ug, maia, cs, joined, obl)}
    for obl, g, maia, joined in product((False, True), "mf", (False, True), (False, True)):
        n = name(g, g, maia, False, joined, obl)
        rs[n.replace("cardinal-" + g, "cardinal-" + g + "-yaa")] = {
            "source": rs[n]["source"] + ". " + YAA, "rules": cardinal(g, g, maia, False, joined, obl, YAA_SCALES)}
    for obl, maia, cs, joined in product((False, True), repeat=4):
        rs[trillions(maia, cs, joined, obl)] = {
            "source": ABOVE, "rules": cardinal("m", "m", maia, cs, joined, obl, SCALES[:2], before_noun=True)}
    used = {n for n in rs if n.startswith(("cardinal-", "ordinal-", "fraction-"))}
    while True:
        more = used | {ref for n in used for rule in rs[n]["rules"] for ref in re.findall(r"%([a-z0-9-]+)", rule["text"])}
        if more == used:
            break
        used = more
    return {n: rs[n] for n in rs if n in used}


def ordinal_form():
    def variants(g, obl=False):
        o = "-o" if obl else ""
        return [{"ruleset": f"ordinal-big-{g}{o}", "reason": "standard"}, {"ruleset": f"ordinal-big-{g}-bare{o}", "reason": "variant_spelling"}]

    def by_gender(obl):
        return {"masculine": variants("m", obl), "feminine": variants("f", obl), "variants": variants("m", obl)}
    return {"variants": variants("m"), "gender": {"masculine": variants("m"), "feminine": variants("f")},
            "case": {"nominative": by_gender(False), "genitive": by_gender(True), "accusative": by_gender(True)},
            "minimum": "1", "maximum": MAXIMUM}


def variant_names(ruleset):
    """The names of a cardinal variant: "joined" for the one-word hundreds, "alif" for مائة in place of مئة."""
    names = [word for flag, word in (("-joined", "joined"), ("-maia", "alif"), ("-yaa", "yaa")) if flag in ruleset]
    return {"names": names} if names else {}


def forms(rs):
    def variants(g, obl):
        names = [n for n in rs if n.startswith(f"cardinal-{g}") and n.endswith("-o") == obl]
        names.sort(key=lambda n: (("-cldr-units" in n) + ("-cldr-scale" in n) * 2 + ("-maia" in n) * 4 + ("-joined" in n) * 8 + ("-yaa" in n) * 16, n))
        return [{"ruleset": n, "reason": "standard" if i == 0 else "variant_spelling", **variant_names(n)} for i, n in enumerate(names)]

    def by_gender(obl):
        return {"masculine": variants("m", obl), "feminine": variants("f", obl), "variants": variants("m", obl)}
    cardinal = {"variants": variants("m", False), "gender": {"masculine": variants("m", False), "feminine": variants("f", False)},
                "case": {"nominative": by_gender(False), "genitive": by_gender(True), "accusative": by_gender(True)},
                "maximum": CARDINAL_MAXIMUM}
    ordinal = ordinal_form()
    # the long scale has no trillion below 10^18 but a billion at 10^12: the words stop where the two scales part
    for form in (cardinal, ordinal):
        form["scale"] = {"long": {**form, "maximum": LONG_MAXIMUM}}
    return {"cardinal": cardinal, "ordinal": ordinal}


# The فُعْل words that are also a cardinal or a noun, under the name of the pattern, and the phrase that is no homograph.
# The fuel word is the first spelling, so the name fuel gives the spellings of the call with no variant.
VARIANT_NAMED = {"fuel": {f"1/{n}": [FRACTION_NOUNS[n][0]] for n in HOMOGRAPH_PARTS},
                 "phrase": {"1/5": ["جزء من خمسة"], "1/7": ["جزء من سبعة"], "1/8": ["جزء من ثمانية"], "1/9": ["جزء من تسعة"],
                            "1/10": ["جزء من عشرة"]}}
FRACTION_PLURAL_COUNT = r"[3-9]|10|\d*(?:0[3-9]|10)"


def fraction_block():
    return {"mixed": False, "limit": 10, "named": {}, "denominator": "{cardinal}", "single": "{denominator}",
            "variant_named": VARIANT_NAMED,
            "by_count": [{"count": "1", "ruleset": "fraction-one", "bare": True},
                         {"count": "2", "ruleset": "fraction-dual", "bare": True},
                         {"count": FRACTION_PLURAL_COUNT, "ruleset": "fraction-plural"},
                         {"count": ".*", "ruleset": "fraction-many"}],
            "source": THATCHER + ". " + WRIGHT_FRACTION + ". A count of 1 or 2 is in the part word (\"ثلث\", \"ثلثان\"), a count of 3 to 10 "
                      "(and a count that ends in 3 to 10 after a hundred) stands before the plural (\"ثلاثة أرباع\"), and any other count before "
                      "the singular (\"أحد عشر ربع\"). " + LECT_FRACTION + ". " + SILVER_FRACTION_PART + ". " + SILVER_FRACTION_DUAL}


rulesets = build()
block = {
    "source": CLDR + " and " + WRIGHT + ", §§318-327, as the rule sets quote them. The block spells the cardinals of Modern Standard Arabic, unvocalised, with the case option nominative (the default), genitive and accusative; the genitive and the accusative write the oblique forms (اثنين, مئتين, ألفين). The gender is the gender of the counted noun, with the polarity of §319 for 3 to 10. CLDR spells the groups up to كوادرليون (10^15) and writes the digits from 10^18 (\"1000000000000000000: =#,##0=;\"). " + ABOVE + " for a cardinal, and the ordinals stop below 10^18. The dual and the plural of ترليون and كوادرليون (ترليونان, ترليونات, كوادرليونان, كوادرليونات) are SILVER: they follow ملياران and مليارات, and no saved source prints them.",
    "rulesets": rulesets,
    "forms": forms(rulesets),
    "fraction": fraction_block(),
    "decimal": {"word": "فاصل", "variant_word": ["فاصلة"], "places": 3, "read": "digits",
                "source": CLDR + ", %spellout-cardinal-masculine: \"x.x: <%%spellout-numbering-m< فاصل >>;\". The second word \"فاصلة\": " + FASILA + ". This source is a wiki. In its example the whole part and the decimals stand in the accusative after the verb (\"مئتين\", \"سبعين\"), so an accusative call writes the decimals in the oblique forms. SILVER: a genitive call writes the same oblique forms, and no source that was read prints or states the case of the decimals of a genitive. SILVER: each digit after the word reads as one cardinal; no saved source spells the decimals one by one"},
}
splice(LEXICON, block, check="--check" in sys.argv)
