"""Write the writer block of sl (Slovene cardinals, ordinals, decimals and fractions) from the sl.wikipedia number
articles, the Fran entries of SSKJ² and Slovenski pravopis, the Wiktionary Slovene sections and CLDR RBNF sl.

usage: python scripts/writer_sl.py [sl] [--check]

The default cardinal is the feminine, the form of a number that counts no noun: ena, dve, tri, štiri. The spoken count
with "dva" is a variant spelling with the name "dva". A gender call gives en, dva, trije, štirje
(masculine), ena, dve, tri, štiri (feminine) and eno, dve, tri, štiri (neuter). A scale word of 10^6 and above takes the
plural category of its count: dva milijona, trije milijoni, pet milijonov. An ordinal is one word: stoprvi,
dvatisočprvi, dvamilijonaprvi.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/sl.json"
PAPERS = "Papers/Languages/Slavic/Slovene/numerals/"
CLDR = ("CLDR RBNF sl (common/rbnf/sl.xml, unicode-org/cldr c0b65ae; knowledge/wiki/audits/numtag/issue-fixes/"
        "review-batch-195-213-evidence/sources/sl/cldr-sl.xml)")
WP = f"sl.wikipedia, «N (število)» ({PAPERS}sl-wikipedia-number-articles.txt)"
WP102 = "sl.wikipedia, «102 (število)» (https://sl.wikipedia.org/wiki/102_(število))"
WPT = f"sl.wikipedia, «Števnik» ({PAPERS}sl-wikipedia-stevnik.wikitext)"
FRAN = "Fran (SSKJ², Slovenski pravopis), «<word>» (" + PAPERS + "fran-<word>.txt)"
WIKT = "Wiktionary (en), «<word>», Slovene (" + PAPERS + "wikt-sl-<word>.wikitext)"
PLURAL_RULES = ("CLDR plural rules sl (Babel 2.18.0, Locale('sl').plural_form): \"one: v in 0 and i mod 100 in 1\", "
                "\"two: v in 0 and i mod 100 in 2\", \"few: v in 0 and i mod 100 in 3..4 or v not in 0\"")


def fran(word):
    return FRAN.replace("<word>", word)


def wikt(word):
    return WIKT.replace("<word>", word)


LD = ("Lektorsko društvo Slovenije, «Količine in števniki» (https://www.lektorsko-drustvo.si/wp-content/uploads/2022/02/"
      "19-jp-Kolicine-in-stevniki1.pdf)")
SVET = ("«Spletna jezikovna svetovalnica za slovenski jezik», «Uporaba ‘dva’ in ‘dve’», p. 91 to 95 (https://ung.si/documents/"
        "714/SPLETNA_JEZIKOVNA_SVETOVALNICA_ZA_SLOVENSKI_JEZIK.pdf)")
DVA = (LD + ": \"v vsakdanjem življenju verjetno tudi sami uporabljamo pogovorno štetje nič/nula, ena, dva, tri, štiri …\"; "
       + WP + ": \"2 (dvá)\"; " + SVET + ": \"trije drugi priročniki pa navajajo tako ‘dve’ kot ‘dva’\". The spelling has the name "
       "\"dva\"")
COUNTING = (WP + ": \"1 (êna)\", \"3 (trí)\", \"4 (štíri)\"; " + wikt("ena") + ": \"This is the usual form "
            "used when counting or reciting numbers.\"; " + wikt("dva") + ": \"When counting or reciting numbers, the "
            "feminine form dvé is formally used.\"; " + wikt("trije") + ": \"When counting or reciting numbers, the "
            "feminine form trí is normally used.\"")
DVE = ("The default is the feminine, the form of a number that counts no noun: " + LD + ": \"Pravopis uči, da so števke "
       "ženskega spola, zato zborno pravilno štejemo: nič, ena, dve, tri, štiri …\", \"Če upoštevamo pravopisno "
       "priporočilo o spolu števk, je npr. leto 2002 pravilno samo kot [dva tisoč dve]\", \"1 + 1 = 2 [ena plus ena je dve]\"; " + SVET + ": \"SSKJ in SP pa ponujata samo obliko ‘dve’\"; " + CLDR + ", %spellout-numbering \"0: "
       "=%spellout-cardinal-feminine-accusative=;\", and in that set \"2: dve;\", \"100: sto[ >>];\" and "
       "\"1000: tisoč[ >>];\", which give \"sto dve\" and \"tisoč dve\" (neither guide prints the words for 102 or 1002; " + WP102 + " prints \"stó dvá\", the form of the second spelling); the count takes the nominative \"ena\" of "
       "the other sources, not the \"eno\" of that set. The "
       "count before \"tisoč\" and the unit of a joined ten keep \"dva\": " + SVET + ": \"tako SSKJ kot SP navajata ‘dva "
       "tisoč’\", and of \"dvaintrideset\": \"možna samo oblika ‘dva’, ne pa ‘dve’\"")
GENDER = (wikt("en") + ": \"The form eden is used when the word does not modify a noun directly, but stands in predicate "
          "position. When counting or reciting numbers, the feminine form éna is normally used\"; " + wikt("dva")
          + ": \"The neuter nominative/accusative/vocative form dvȃ is a consequence of common loss of dual of neuter "
          "nouns\", \"dve okni | two windows (formally)\"; " + wikt("dve") + ": \"two (feminine and neuter)\"; "
          + wikt("trije") + ": \"Declension\" with \"trȋje\" for the masculine and \"trȋ\" for the feminine and neuter; "
          + CLDR + ", %spellout-cardinal-masculine \"1: en;\", \"3: trije;\", \"4: štirje;\", %spellout-cardinal-feminine "
          "\"1: ena;\", \"2: dve;\", %spellout-cardinal-neuter \"1: eno;\". SILVER: \"štirje\" has no saved declension "
          "table; it follows \"trije\" in CLDR")
TEENS = (WP + ": \"11 (enájst)\", \"12 (dvánajst ali dvanájst)\", \"13 (trínajst ali trinájst)\", \"14 (štírinajst ali "
         "štirinájst)\", \"19 (devétnajst ali devetnájst)\", \"20 (dvájset)\"; " + CLDR + ", %spellout-cardinal-masculine "
         "\"11: enajst;\", \"20: [>%spellout-cardinal-masculine-accusative>in]dvajset;\", \"30: [>%spellout-cardinal-"
         "masculine-accusative>in]trideset;\"")
INNER = (WP + ": \"21 (ênaindvájset)\", \"22 (dváindvájset)\", \"23 (tríindvájset)\", \"24 (štíriindvájset)\", "
         "\"25 (pétindvájset)\", \"31 (enaintrideset)\", \"42 (dváinštírideset)\", \"43 (tríinštírideset)\", \"51 "
         "(ênainpétdeset)\", \"99 (devétindevétdeset)\"; " + wikt("enaindvajset") + ": \"twenty-one\" (ēnaindvȃjset). The "
         "unit, \"in\" and the ten are one word, and the unit is the counting form (ena, dva, tri, štiri) whatever the "
         "gender. CLDR %spellout-cardinal-masculine reads the unit in the accusative (\"enega\"), so its 21 would be "
         "\"enegaindvajset\"; the writer follows the articles")
HUNDRED = (WP + ": \"100 (stó)\", \"101 (stó êna)\", \"111 (stó enájst)\", \"121 (stó ênaindvájset)\"; " + fran("sto")
           + ": \"v prilastkovi rabi: zbralo se je več sto ljudi\"; " + fran("dvesto") + ": \"dvésto -- tudi -tih štev. ( ẹ̑ ) "
           "izraža število ali številko dvesto [200]: dvesto deset kilometrov\"; " + fran("tristo") + ": \"izraža število "
           "ali številko tristo [300]\"; " + fran("petsto") + ": \"izraža število ali številko petsto [500]\"; "
           + fran("šeststo") + ": \"izraža število ali številko šeststo [600]\"; " + fran("sedemsto") + ": \"izraža "
           "število ali številko sedemsto [700]\"; " + fran("osemsto") + ": \"izraža število ali številko osemsto [800]\"; "
           + fran("devetsto") + ": \"izraža število ali številko devetsto [900]\". The hundred is one word from 200 and "
           "has no count before \"sto\"; the Wikipedia articles print \"dvé stó\", \"trí stó\" with a space, and the "
           "dictionary entries are solid. SILVER: \"štiristo\", which has no saved entry; it follows \"tristo\"")
THOUSAND = (WP + ": \"1000 (tisoč)\", \"2000 (dvá tisoč)\", \"10000 (desét tisoč)\"; " + fran("dva") + ": \"dva tisoč\"; "
            + fran("tisoč") + ": \"tri tisoč metrov\": \"tisoč\" has no ending after a count, and 1000 has no count. SILVER: "
            "a count of 100 or more before \"tisoč\" that ends in 1 (\"sto ena tisoč\"); no saved example, the count is "
            "the counting form")
SCALE = (fran("milijon") + ": \"dva milijona in pol\", \"pet milijonov\", \"milijoni umirajo od lakote\"; "
         + fran("milijarda") + ": \"pet milijard frankov\", \"tri milijarde ton\", \"milijarda petsto tisoč\"; Pravopis "
         "\"dve ~i; tri ~e tolarjev\" under \"milijárda\"; " + fran("bilijon") + ": \"bilijón -a m ( ọ̑ ) milijon "
         "milijonov: mnogo bilijonov let\", Pravopis \"~ let ‹10 12 ›\". The word takes the plural category of its count "
         "(" + PLURAL_RULES + "): \"dva milijona\", \"pet milijonov\", \"dve milijardi\", \"tri milijarde\", \"pet "
         "milijard\"; the count of a masculine word is masculine (CLDR $(cardinal,one{milijon}two{milijona}few{milijoni}"
         "other{milijonov})$), of a feminine word feminine. 1 reads the bare word. SILVER: \"trije milijoni\" (CLDR "
         "writes the accusative count \"tri\" before the nominative \"milijoni\"), \"sto en milijon\" for a count that "
         "ends in 01, and \"bilijarda\" (10^15) with the forms of \"milijarda\": no saved entry has \"bilijarda\"")
NEGATIVE = CLDR + ", %spellout-cardinal-masculine \"-x: minus >>;\"; " + fran("ničti") + " has no minus; the minus word is \"minus\""
ZERO = CLDR + ", %spellout-cardinal-masculine \"0: nič;\"; " + fran("ničti") + ": \"níčti -a -o prid. ( ȋ ) publ. nanašajoč se na število nič\""

ORD_STEMS = (fran("prvi") + ": \"pŕvi -a -o štev.\"; " + fran("drugi") + ": \"drúgi -a -o štev.\"; " + fran("tretji")
             + ": \"trétji -a -e štev.\"; " + fran("četrti") + ": \"četŕti -a -o štev.\"; " + fran("peti") + ": \"pêti 1 -a -o "
             "štev.\"; " + fran("šesti") + ": \"šêsti -a -o štev.\"; " + fran("sedmi") + ": \"sêdmi -a -o štev.\"; "
             + fran("osmi") + ": \"ôsmi -a -o štev.\"; " + fran("deveti") + ": \"devêti -a -o štev.\"; "
             + fran("dvanajsti") + ": \"dvánajsti in dvanájsti -a -o štev.\"; " + fran("dvajseti") + ": \"dvájseti -a -o "
             "štev.\"; " + fran("ničti") + ": \"níčti -a -o\"; " + CLDR + ", %spellout-ordinal-masculine \"10: deseti;\", "
             "\"11: enajsti;\", \"19: devetnajsti;\", \"30: [>%spellout-cardinal-masculine-accusative>in]trideseti;\". "
             "The ending is -i (masculine), -a (feminine) and -o (neuter), and -e for \"tretji\" and \"tisoči\" "
             "(\"trétji -a -e\", \"tísoči -a -e\")")
ORD_COMPOUND = (fran("enaindvajseti") + ": \"ênaindvájseti -a -o štev. ( ē-ȃ ) ki v zapovrstju ustreza številu "
                "enaindvajset\"; the unit, \"in\" and the ten are one word, and the ending goes on the ten")
ORD_HUNDRED = (fran("stoti") + ": \"stôti -a -o štev. ( ó ) ki v zapovrstju ustreza številu sto\"; " + fran("stoprvi")
               + ": \"stópŕvi -a -o vrstil. štev. (ọ̑ȓ) ~a ponovitev predstave ‹101.›\"; " + fran("dvestoti")
               + ": \"dvéstoti -a -o vrstil. štev.\"; " + fran("tristoti") + ": \"trístoti -a -o vrstil. štev.\"; "
               + fran("petstoti") + ": \"pétstoti -a -o vrstil. štev.\"; " + fran("šeststoti") + ": \"šéststoti -a -o "
               "vrstil. štev.\". The hundred and the ordinal that follows it are one word (\"stoprvi\"). SILVER: "
               "\"štiristoti\", \"sedemstoti\", \"osemstoti\" and \"devetstoti\" have no saved entry, and a remainder "
               "above 1 (\"dvestodvajseti\") follows \"stoprvi\" by the same pattern; CLDR %spellout-ordinal-masculine "
               "\"100: sto[>>|ti];\" joins them too")
ORD_THOUSAND = (fran("tisoči") + ": \"tísoči -a -e štev. ( ȋ ) ki v zapovrstju ustreza številu tisoč\"; " + fran("dvatisoč")
                + ": \"dvátísoč.. prvi del podr. zlož.\": the count and \"tisoč\" are one word in a compound; "
                + CLDR + ", %spellout-ordinal-masculine \"1000: tisoč[>>|i];\", \"2000: <%spellout-cardinal-masculine-"
                "accusative<tisoč[>>|i];\". SILVER: the counts \"dvatisoči\", \"tritisoči\" and \"stoenatisoči\" and a rest joined to a thousand \"tisočprvi\" have no saved "
                "example; CLDR joins the count and the rest to the thousand with a soft hyphen, which a reader drops, and "
                "ovos-number-parser writes the same solid word")
ORD_SCALE = (fran("milijonti") + ": \"milijónti -a -o štev. ( ọ̑ ) ki v zapovrstju ustreza številu milijon\"; "
             + fran("milijardti") + ": \"milijárdti -a -o vrstil. štev.\"; " + fran("bilijonti") + ": \"bilijónti -a -o "
             "vrstil. štev.\". SILVER: \"bilijardti\" (10^15) has no saved entry; a count and a rest join the scale word "
             "(\"dvamilijonti\", \"milijonprvi\", \"dvamilijonaprvi\"; CLDR %spellout-ordinal-masculine \"2000000: "
             "[<%spellout-cardinal-masculine-accusative<$(cardinal,one{milijon}two{milijona}few{milijone}other{milijonov})$"
             ">>|<<milijonti];\" with soft hyphens)")

DECIMAL = (
    "Fran (SSKJ²), «stotinka» (knowledge/wiki/audits/numtag/follow-up-prs/sources/sl/fran-stotinka.txt): \"mat. ena "
           "cela, pet stotink 1,05\"; " + CLDR + ", %spellout-cardinal-feminine \"x.x: << $(cardinal,one{cela}two{celi}"
           "few{cele}other{celih})$ >>;\": the whole word takes the plural category of the whole part, and the whole part "
           "and the count of the decimals are feminine cardinals; the decimals are a fraction of a power of ten with the "
           "words «desetinka», «stotinka» and «tisočinka», which the lexicon lists with their forms (SSKJ² «desetinka», "
           "«tisočinka»). SILVER: \"nič celih\" for a whole part of 0, and the plural forms of «tisočinka» (\"tri tisočinke\")")
PART = ("Fran (SSKJ²), «stotinka» (knowledge/wiki/audits/numtag/follow-up-prs/sources/sl/fran-stotinka.txt): \"stotínka -e "
        "ž ( ȋ ) del na sto enakih delov razdeljene merske enote\", \"ena cela, pet stotink\"; the lexicon entries of "
        "«polovica», «tretjina», «petina» and «tisočina» (SSKJ²): the part is feminine, \"-a\" after 1, \"-i\" after 2, "
        "\"-e\" after 3 and 4, and the bare stem after 5 and more and after a count that ends in 11 to 14, 21, 22 and so on")
PART_LARGE = ("SILVER: a part from 11 to 99 is the cardinal and \"-ina\" (\"enajstina\", \"dvajsetina\", \"enaindvajsetina\"), "
              "by the pattern of \"desetina\" and of the inner unit of \"enaindvajset\"; no saved text prints such a part")
FRACTION = (PART + ". A fraction reads the feminine count and the part: \"ena tretjina\", \"dve tretjini\", \"tri "
            "četrtine\", \"pet šestin\". SILVER: no saved text prints \"dve tretjini\" or \"pet šestin\"; the lexicon has the "
            "forms and the plural rule gives the choice. A denominator from 101 to 999 and above 1000 has no word, and one from 11 to 99 is written by the SILVER pattern \"cardinal and -ina\"")

UNITS = ("nič", "ena", "dva", "tri", "štiri", "pet", "šest", "sedem", "osem", "devet")
ONE_TO_FOUR = {"c": ("ena", "dva", "tri", "štiri"), "m": ("en", "dva", "trije", "štirje"),
               "f": ("ena", "dve", "tri", "štiri"), "n": ("eno", "dve", "tri", "štiri")}
TEENS_WORDS = ("deset enajst dvanajst trinajst štirinajst petnajst šestnajst sedemnajst osemnajst devetnajst").split()
TENS = {20: "dvajset", 30: "trideset", 40: "štirideset", 50: "petdeset", 60: "šestdeset", 70: "sedemdeset",
        80: "osemdeset", 90: "devetdeset"}
HUNDREDS = {100: "sto", 200: "dvesto", 300: "tristo", 400: "štiristo", 500: "petsto", 600: "šeststo", 700: "sedemsto",
            800: "osemsto", 900: "devetsto"}
FIRST = ("ničti prvi drugi tretji četrti peti šesti sedmi osmi deveti deseti enajsti dvanajsti trinajsti štirinajsti "
         "petnajsti šestnajsti sedemnajsti osemnajsti devetnajsti").split()
TENTHS = {20: "dvajseti", 30: "trideseti", 40: "štirideseti", 50: "petdeseti", 60: "šestdeseti", 70: "sedemdeseti",
          80: "osemdeseti", 90: "devetdeseti"}
HUNDREDTHS = {100: "stoti", 200: "dvestoti", 300: "tristoti", 400: "štiristoti", 500: "petstoti", 600: "šeststoti",
              700: "sedemstoti", 800: "osemstoti", 900: "devetstoti"}
# 10^exponent, singular, dual, few, other, ordinal, the gender of the count: the scale words of sl.json (long scale).
SCALES = [(6, "milijon", "milijona", "milijoni", "milijonov", "milijonti", "m"),
          (9, "milijarda", "milijardi", "milijarde", "milijard", "milijardti", "f"),
          (12, "bilijon", "bilijona", "bilijoni", "bilijonov", "bilijonti", "m"),
          (15, "bilijarda", "bilijardi", "bilijarde", "bilijard", "bilijardti", "f")]
GENDERS = ("m", "f", "n")


def R(value, text, source=None, round_text=None):
    rule = {"value": str(value), "text": text + ";"}
    if round_text:
        rule["round"] = round_text + ";"
    if source:
        rule["source"] = source
    return rule


def inner():
    """The unit of a compound ten: "dva" in "dvaindvajset"."""
    return "inner", [R(i, UNITS[i], COUNTING if i == 1 else None) for i in range(1, 10)]


def cardinal(name, g, sep=" "):
    """The cardinal of the gender g (c counting, m, f, n) as far as 999999; a scale word ends the rules of a set with
    scales. ``sep`` is the space before a rest: "" makes the solid count that joins a round ordinal."""
    one, two, three, four = ONE_TO_FOUR[g]
    rules = [] if name == "solid" else [R("-x", "minus →→", NEGATIVE), R(0, "nič", ZERO)]
    rules += [R(1, one, COUNTING), R(2, two), R(3, three), R(4, four)]
    rules += [R(i, w) for i, w in enumerate(UNITS) if i >= 5]
    rules += [R(10 + i, w, TEENS if i == 1 else None) for i, w in enumerate(TEENS_WORDS)]
    rules += [R(v, f"[→%inner→in]{w}", INNER if v == 20 else None) for v, w in TENS.items()]
    rules += [R(v, f"{w}[{sep}→→]", HUNDRED if v == 100 else None) for v, w in HUNDREDS.items()]
    if name != "solid":
        rules += [R(1000, "tisoč[ →→]", THOUSAND), R(2000, "←%cardinal-c← tisoč[ →→]")]
        for exponent, singular, dual, few, other, _, count in SCALES:
            plural = f"$(cardinal,one{{{singular}}}two{{{dual}}}few{{{few}}}other{{{other}}})$"
            rules += [R(10 ** exponent, f"{singular}[ →→]", SCALE if exponent == 6 else None),
                      R(2 * 10 ** exponent, f"←%cardinal-{count}← {plural}[ →→]")]
    return name, rules


def form(word, g):
    """The ordinal of the gender: -i, -a, -o, and -e after "tretji" and "tisoči"."""
    if g == "m":
        return word
    return word[:-1] + ("a" if g == "f" else "e" if word.endswith(("tretji", "tisoči")) else "o")


def ordinal(g):
    rules = [R("-x", "minus →→")] + [R(i, form(w, g), ORD_STEMS if i == 1 else None) for i, w in enumerate(FIRST)]
    rules += [R(v, f"[→%inner→in]{form(w, g)}", ORD_COMPOUND if v == 20 else None) for v, w in TENTHS.items()]
    rules += [R(v, f"{HUNDREDS[v]}→→", ORD_HUNDRED if v == 100 else None, form(w, g)) for v, w in HUNDREDTHS.items()]
    rules += [R(1000, "tisoč→→", ORD_THOUSAND, form("tisoči", g)),
              R(2000, "←%solid←tisoč→→", None, f"←%solid←{form('tisoči', g)}")]
    for exponent, singular, dual, few, other, ordinal_word, _ in SCALES:
        plural = f"$(cardinal,one{{{singular}}}two{{{dual}}}few{{{few}}}other{{{other}}})$"
        rules += [R(10 ** exponent, f"{singular}→→", ORD_SCALE if exponent == 6 else None, form(ordinal_word, g)),
                  R(2 * 10 ** exponent, f"←%solid←{plural}→→", None, f"←%solid←{form(ordinal_word, g)}")]
    return f"ordinal-{g}", rules


def part(name, words, category):
    """The word of a power of ten or of a denominator by the plural category of its count."""
    end = {"one": "a", "two": "i", "few": "e", "other": ""}[category]
    rules = [R(value, stem + end, PART if value == 10 else None) for value, stem in words.items()]
    if words is FRACTION_PARTS:
        rules += [R(10 + i, f"{w}in{end}", PART_LARGE if i == 1 else None) for i, w in enumerate(TEENS_WORDS) if i]
        rules += [R(v, f"[→%inner→in]{w}in{end}") for v, w in TENS.items()]
    return name, sorted(rules + [R(b, "=%no-part=") for b in (101, 1001)], key=lambda rule: int(rule["value"]))


DECIMAL_PARTS = {10: "desetink", 100: "stotink", 1000: "tisočink"}
FRACTION_PARTS = {2: "polovic", 3: "tretjin", 4: "četrtin", 5: "petin", 6: "šestin", 7: "sedmin", 8: "osmin", 9: "devetin",
                  10: "desetin", 100: "stotin", 1000: "tisočin"}
CATEGORIES = ("one", "two", "few", "other")

sets = ([inner()] + [cardinal(f"cardinal-{g}", g) for g in ("c", *"mfn")] + [cardinal("solid", "c", "")]
        + [ordinal(g) for g in GENDERS]
        + [part(f"decimal-{c}", DECIMAL_PARTS, c) for c in CATEGORIES] + [part(f"part-{c}", FRACTION_PARTS, c) for c in CATEGORIES]
        + [("no-part", [])])
SOURCES = {
    "no-part": "A rule set with no rule: a denominator that has no word raises. " + FRACTION,
    "inner": INNER, "solid": "The cardinal 2 to 999 with no space, the count that a round ordinal joins: " + ORD_THOUSAND,
    "cardinal-c": COUNTING + ". " + DVA, "cardinal-m": GENDER, "cardinal-f": GENDER + ". " + DVE, "cardinal-n": GENDER,
    "ordinal-m": ORD_STEMS, "ordinal-f": ORD_STEMS, "ordinal-n": ORD_STEMS,
}
SOURCES.update({f"decimal-{c}": DECIMAL for c in CATEGORIES})
SOURCES.update({f"part-{c}": FRACTION for c in CATEGORIES})
rulesets = {name: {"source": SOURCES[name], "rules": rules} for name, rules in sets}
maximum = "9" * 18


def standard(name):
    return [{"ruleset": name, "reason": "standard"}]


block = {
    "source": CLDR + "; " + WP + "; " + WPT + ". Slovene counts in the long scale of this lexicon: \"milijarda\" for 10^9, "
              "\"bilijon\" for 10^12, up to \"bilijarda\".",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [*standard("cardinal-f"),
                                  {"ruleset": "cardinal-c", "reason": "variant_spelling", "names": ["dva"], "source": DVA}],
                     "gender": {"masculine": standard("cardinal-m"), "feminine": standard("cardinal-f"),
                                "neuter": standard("cardinal-n")}, "maximum": maximum},
        "ordinal": {"variants": standard("ordinal-m"),
                    "gender": {"masculine": standard("ordinal-m"), "feminine": standard("ordinal-f"),
                               "neuter": standard("ordinal-n")}, "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "cela", "places": 3, "read": "fraction",
                "by_case": {"nominative": {"numerator": "cardinal-f", "one": "decimal-one", "two": "decimal-two",
                                           "few": "decimal-few", "other": "decimal-other",
                                           "whole": {"zero": "celih", "one": "cela", "two": "celi", "few": "cele",
                                                     "other": "celih"}}},
                "source": DECIMAL},
    "plural": [{"category": "one", "mod10": [1], "not_mod100": [10 * k + 1 for k in range(1, 10)], "source": PLURAL_RULES},
               {"category": "two", "mod10": [2], "not_mod100": [10 * k + 2 for k in range(1, 10)], "source": PLURAL_RULES},
               {"category": "few", "mod10": [3, 4], "not_mod100": [10 * k + u for k in range(1, 10) for u in (3, 4)],
                "source": PLURAL_RULES}],
    "fraction": {"mixed": False, "limit": 10, "single": "ena {denominator}", "named": {},
                 "denominator": "{cardinal}", "numerator": "cardinal-f",
                 "by_count": [{"count": r"(\d*0)?1", "ruleset": "part-one"}, {"count": r"(\d*0)?2", "ruleset": "part-two"},
                              {"count": r"(\d*0)?[34]", "ruleset": "part-few"}, {"count": r"\d+", "ruleset": "part-other"}],
                 "source": FRACTION + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
