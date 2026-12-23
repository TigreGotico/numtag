"""Write the writer block of bg (Bulgarian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_bg.py [--check]

The default cardinal is the neuter, the form of a number that counts no noun: едно, две, двайсет и едно. It takes the
short forms that the Официален правописен речник (2012) recommends: единайсет, двайсет, четиресет, шейсет (the default
rule sets of CLDR RBNF bg). The long doublets (единадесет, двадесет, четиридесет, шестдесет) are a variant spelling. A
gender call gives един/една/едно and два/две/две. "и" stands before the last element: двайсет и един, сто и един, сто
двайсет и един, хиляда сто и двайсет.
An ordinal changes only its last word: двайсет и първи.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/bg.json"
PAPERS = "Papers/Languages/Slavic/Bulgarian/"
CLDR = "CLDR RBNF bg (common/rbnf/bg.xml, unicode-org/cldr c0b65ae; scripts/cldr/bg.xml)"
IBL1 = ("ИБЕ БАН, Езикови справки, «Числителни имена» (" + PAPERS + "ibl_ezikovi_spravki_chislitelni_p1.txt)")
IBL2 = ("ИБЕ БАН, Езикови справки, «Числителни имена», page 2 (" + PAPERS + "ibl_ezikovi_spravki_chislitelni_p2.txt)")
IBL_NAME = ("Ванина Сумрова, ИБЕ БАН, «Не една и две грешки» (в. «Аз-буки», бр. 2, 2025; "
            "https://ibl.bas.bg/pishi_pravilno/ne-edna-i-dve-greshki/)")
KANCHEVA = ("P. Kancheva, «Числително име», Medical University Sofia, 2016 (https://deos.mu-sofia.bg/"
            "sector_bulgarian_programs/materiali/grammar/7%20numerale.pdf)")
BGWIKI = "bg.wikipedia, «Числително име» (" + PAPERS + "bgwiki_chislitelno_ime.txt)"
BGWIKI_NUMBER = "bg.wikipedia, «Число в българския език» (https://bg.wikipedia.org/wiki/Число_в_българския_език)"
WIKT = "Wiktionary (en), Bulgarian, «{}» (" + PAPERS + "enwikt_bg_{}.txt)"

DOUBLETS = (IBL2 + ": \"Формите шестнайсет и шестнадесет са дублетни, т.е. и двата варианта са правилни. Официалният "
            "правописен речник препоръчва употребата на по-кратката форма: шестнайсет.\" (Официален правописен речник "
            "(2012), с. 667); " + IBL1 + ": \"Официалният правописен речник (2012 г.) посочва като препоръчителен "
            "по-краткия вариант шейсет.\"; " + IBL2 + ": \"Правилно е четиресетте разбойници.\" (с. 661). The default is "
            "the short form, as in " + CLDR + ", %spellout-cardinal-masculine \"11: единайсет;\", \"20: <<йсет[ и >>];\", "
            "\"40: четиресет[ и >>];\", \"60: шейсет[ и >>];\"")
LONG = ("The long doublets are correct forms too (" + IBL2 + ": \"и двата варианта са правилни\") and the forms of "
        + CLDR + ", %spellout-cardinal-masculine-financial \"11: единадесет;\", \"13: >>надесет;\", \"20: двадесет[ и >>];\", "
        "\"30: <<десет[ и >>];\" (четиридесет, шестдесет); " + BGWIKI + ": \"тридесет и три\"")
GENDER = (WIKT.format("един", "edin") + ": \"еди́н • (edín) m (feminine една́, neuter едно́)\"; " + WIKT.format("два", "dva")
          + ": \"два • (dva) (feminine/neuter две)\"; " + CLDR + ", %spellout-cardinal-feminine \"1: една;\", \"2: две;\", "
          "%spellout-cardinal-neuter \"1: едно;\", \"2: две;\"")
NEUTER = ("The default is the neuter, the form of a number that counts no noun: " + CLDR + ", %spellout-numbering \"0: "
          "=%spellout-cardinal-neuter=;\"; " + BGWIKI_NUMBER + ": \"Формата за среден род две изразява и съответното "
          "математическо понятие: Две и две прави четири.\", \"Осем минус едно е равно на седем.\"; " + IBL_NAME
          + ": of \"петдесет и едно\" and \"двайсет и едно\", which it corrects where a noun is meant: \"се изговаря просто "
          "названието на числото, вместо да се има предвид броят на предметите, и числителното да се съгласува с рода на "
          "съществителното, което ги назовава\": the neuter is the name of the number, and "
          "a number whose noun is only meant takes the gender of that noun; " + KANCHEVA + ": \"1001 хиляда и едно\", "
          "\"62 892 шестдесет и две хиляди осемстотин деветдесет и две\". SILVER: \"сто и две\" and the other "
          "compounds above 99 follow CLDR")
JOINER = (BGWIKI + ": \"тридесет и три, сто тридесет и три, хиляда сто тридесет и три\"; " + IBL1 + ": \"осемдесет и една "
          "хиляди триста и два лева\"; " + CLDR + ", %%spellout-cardinal-masculine-and \"0: и =%spellout-cardinal-masculine=;\", "
          "\"21: <%spellout-cardinal-masculine<йсет >>;\", \"100: =%spellout-cardinal-masculine=;\": \"и\" stands before the "
          "last element only. SILVER: no saved text prints \"сто и един\" or \"хиляда и един\"; they follow CLDR")
SCALE = (IBL1 + ": \"осемдесет и една хиляди … се съгласува с думата хѝляда, която е от женски род\": the count of "
         "«хиляда» is feminine and the word is «хиляди» after it; " + WIKT.format("хиляда", "hilyada") + ": \"Три хиляди "
         "овце\"; " + WIKT.format("милион", "milion") + ": count form \"милио́на\"; " + CLDR + ", %spellout-cardinal-masculine "
         "\"1000: хиляда[ …];\", \"2000: <%spellout-cardinal-feminine< хиляди[ …];\", \"1000000: <%spellout-cardinal-masculine< "
         "$(cardinal,one{милион}other{милиона})$[ …];\". SILVER: «милиард», «трилион» and «квадрилион» have no saved "
         "entry; their forms follow «милион» in CLDR")
PLURAL = ("CLDR plural rules bg (Babel 2.18.0, Locale('bg').plural_form): \"one: n = 1\", other for the other numbers: "
          "«милион» after 1 only, «милиона» after 21")
ORDINAL = (IBL2 + ": \"1. (първи), 2. (втори), 3. (трети), 4. (четвърти), 5. (пети), 20. (двайсети), 36. (трийсет и "
           "шести)\" (Официален правописен речник (2012), т. 109.3; 114.3); " + IBL1 + ": \"Правилната форма на "
           "числителното е четиресети\"; " + BGWIKI + ": \"девети, осемнадесети, сто петдесет и шести\": only the last "
           "word is ordinal; " + CLDR + ", %spellout-ordinal-masculine, -feminine, -neuter: the ending is -и, -а, -о, and "
           "-ен, -на, -но for a round hundred or scale word")
ORD_ROUND = (WIKT.format("двеста", "dvesta") + ": \"Ordinal: двусто́тен (dvustóten)\"; " + WIKT.format("четиристотин",
             "chetiristotin") + ": \"Ordinal: четиристо́тен (četiristóten)\"; " + WIKT.format("хиляда", "hilyada")
             + ": \"Ordinal: хи́ляден (híljaden)\"; " + WIKT.format("милион", "milion") + ": \"Ordinal: милио́нен "
             "(miliónen)\". CLDR writes \"двастотен\" for 200; the writer takes \"двустотен\". SILVER: \"стотен\", "
             "\"тристотен\" and the hundreds from 500 have no saved entry and follow \"четиристотен\"; a count before a "
             "round scale ordinal is a separate word, as in CLDR (\"две хиляден\", %spellout-ordinal-masculine \"2000: "
             "<%spellout-cardinal-feminine< хиляд>…>;\"); no saved text prints a joined form; «милиарден», «трилионен» "
             "and «квадрилионен» follow «милионен». The count 1 stays out before a round ordinal, as in \"хиляден\": \"милионен\"")
FRACTION = (BGWIKI + ": \"(например 5/8, чете се пет осми)\"; " + WIKT.format("два", "dva") + ": \"Fractional: … една́ "
            "вто́ра (edná vtóra)\"; " + WIKT.format("хиляда", "hilyada") + ": \"Fractional: една́ хи́лядна\"; "
            + WIKT.format("милион", "milion") + ": \"Fractional: една́ милио́нна\": the count is a feminine cardinal and the "
            "part is the feminine ordinal after 1 and the plural ordinal after any other count. SILVER: no saved text "
            "prints \"две трети\", \"три четвърти\" or \"пет стотни\"; they follow \"пет осми\"")
PART_NOTE = ("A denominator has a word from 2 to 20, for 30, 40, 50, 60, 70, 80, 90, for 100 and for 1000: the words the "
             "reader reads as a part. The writer has no rule for any other denominator and raises: a compound part from 21 "
             "to 99 (\"една двайсет и първа\") reads as a count and an ordinal, a part above 100 has no reader entry, and "
             "the plural part of 2 (\"три втори\") has no saved source and no reader entry.")
PART_SILVER = ("SILVER: no saved text prints a part from 11 to 20 or of a round ten up to 90 (\"една единайсета\", \"три двайсети\"); the lexicon "
               "lists these as denominators. The part follows \"пет осми\"; the short doublet comes first (" + IBL2 + ": "
               "\"препоръчва употребата на по-кратката форма: шестнайсет\") and the long one is a variant (\"и двата варианта са правилни\")")
DECIMAL = (CLDR + ", %spellout-cardinal-neuter \"x.x: << цяло и >>;\": the whole part, \"цяло и\", then the decimals. "
           "The whole part takes the neuter count of that rule set, which agrees with the neuter «цяло», and the decimals "
           "read as one number: " + KANCHEVA + ": \"1.25 - едно цяло и двадесет и пет\", \"2.365 - две цяло и триста "
           "шестдесет и пет\". SILVER: a zero word stands for each leading zero (\"две цяло и нула пет\"), and a last 1 "
           "or 2 of the decimals is neuter as in CLDR (\"нула цяло и едно\"). A call with gender=\"masculine\" or "
           "\"feminine\" writes \"два цяло\" or \"една цяло\", as the rule set of that gender in CLDR does; the agreeing count is issue #745. ICU reads the digits after \"x.x\" one by one; the writer reads them as one number, which the reader of this lexicon reads")
NEGATIVE = CLDR + ", %spellout-cardinal-masculine \"-x: минус >>;\" and %spellout-ordinal-masculine \"-x: минус >>;\""
ZERO = (CLDR + ", %spellout-cardinal-masculine \"0: нула;\". CLDR %spellout-ordinal-masculine writes the cardinal "
        "\"нула\" for 0 and no source gives an ordinal of 0, so the ordinal form starts at 1")

UNITS = ("нула", None, None, "три", "четири", "пет", "шест", "седем", "осем", "девет")
ONE_TWO = {"m": ("един", "два"), "f": ("една", "две"), "n": ("едно", "две")}
TEENS = {"short": "десет единайсет дванайсет тринайсет четиринайсет петнайсет шестнайсет седемнайсет осемнайсет "
                  "деветнайсет".split(),
         "long": "десет единадесет дванадесет тринадесет четиринадесет петнадесет шестнадесет седемнадесет осемнадесет "
                 "деветнадесет".split()}
TENS = {"short": {20: "двайсет", 30: "трийсет", 40: "четиресет", 50: "петдесет", 60: "шейсет", 70: "седемдесет",
                  80: "осемдесет", 90: "деветдесет"},
        "long": {20: "двадесет", 30: "тридесет", 40: "четиридесет", 50: "петдесет", 60: "шестдесет", 70: "седемдесет",
                 80: "осемдесет", 90: "деветдесет"}}
HUNDREDS = {100: "сто", 200: "двеста", 300: "триста", 400: "четиристотин", 500: "петстотин", 600: "шестстотин",
            700: "седемстотин", 800: "осемстотин", 900: "деветстотин"}
SCALES = [(6, "милион", "милиона"), (9, "милиард", "милиарда"), (12, "трилион", "трилиона"),
          (15, "квадрилион", "квадрилиона")]
ORD_FIRST = (None, "първи", "втори", "трети", "четвърти", "пети", "шести", "седми", "осми", "девети")
ORD_HUNDREDS = {100: "стотен", 200: "двустотен", 300: "тристотен", 400: "четиристотен", 500: "петстотен",
                600: "шестстотен", 700: "седемстотен", 800: "осемстотен", 900: "деветстотен"}


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def gform(word, g):
    """The gender form of an ordinal: първи/първа/първо, стотен/стотна/стотно."""
    if g == "m":
        return word
    end = "а" if g == "f" else "о"
    return word[:-2] + "н" + end if word.endswith("ен") else word[:-1] + end


def low_words(kind, g, style):
    """The words 0 to 19 of a cardinal (kind "c") or 1 to 19 of an ordinal (kind "o")."""
    if kind == "c":
        return [UNITS[0], *ONE_TWO[g], *UNITS[3:], *TEENS[style]]
    return [None] + [gform(w, g) for w in ORD_FIRST[1:]] + [gform(w + "и", g) for w in TEENS[style]]


def number(name, kind, g, style):
    """A cardinal or an ordinal rule set. The rest after a hundred or a scale word reads with the set "<name>-and"."""
    low = low_words(kind, g, style)
    tens = TENS[style]
    rest = f"→%{name}-and→"
    rules = [R("-x", "минус →→", NEGATIVE)]
    rules += [R(i, w, ZERO if i == 0 else GENDER if i == 1 and kind == "c" else ORDINAL if i == 1 else
                DOUBLETS if i == 11 and style == "short" else LONG if i == 11 else None)
              for i, w in enumerate(low) if w is not None]
    if kind == "c":
        rules += [R(v, f"{w}[ и →→]", JOINER if v == 20 else None) for v, w in tens.items()]
        rules += [R(v, f"{w}[ {rest}]") for v, w in HUNDREDS.items()]
        rules += [R(1000, f"хиляда[ {rest}]", SCALE), R(2000, f"←%cardinal-f← хиляди[ {rest}]")]
        rules += [R(10 ** e, f"←%cardinal-m← $(cardinal,one{{{one}}}other{{{other}}})$[ {rest}]") for e, one, other in SCALES]
    else:
        rules += [R(v, f"[{w} и →→|{gform(w + 'и', g)}]") for v, w in tens.items()]
        rules += [R(v, f"[{HUNDREDS[v]} {rest}|{gform(w, g)}]", ORD_ROUND if v == 100 else None)
                  for v, w in ORD_HUNDREDS.items()]
        rules += [R(1000, f"[хиляда {rest}|{gform('хиляден', g)}]"),
                  R(2000, f"[←%cardinal-f← хиляди {rest}|←%cardinal-f← {gform('хиляден', g)}]")]
        for e, one, other in SCALES:
            rules += [R(10 ** e, f"[един {one} {rest}|{gform(one + 'ен', g)}]"),
                      R(2 * 10 ** e, f"[←%cardinal-m← {other} {rest}|←%cardinal-m← {gform(one + 'ен', g)}]")]
    return name, rules


def and_rest(name, kind, g, style):
    """The rest after a hundred or a scale word: "и" before a rest of one element (сто и пет, сто и двайсет), none
    before a rest of more (сто двайсет и пет, хиляда сто)."""
    main = name[:-len("-and")]
    rules = [R(1, f"и =%{main}=")]
    rules += [R(v, f"[{w} и →%{main}→|и =%{main}=]") for v, w in TENS[style].items()]
    return name, rules + [R(100, f"=%{main}=")]


def part(name, plural, style="short"):
    """The word of a denominator: the feminine ordinal after the count 1, the plural ordinal after any other."""
    rules = [R(2, "=%no-part=" if plural else "втора")]
    rules += [R(v, ORD_FIRST[v][:-1] + ("и" if plural else "а")) for v in range(3, 10)]
    rules += [R(10, "десети" if plural else "десета")]
    rules += [R(v, w + ("и" if plural else "а"), PART_SILVER if v == 11 else None) for v, w in enumerate(TEENS[style][1:], 11)]
    for v, w in TENS[style].items():
        rules += [R(v, w + ("и" if plural else "а"), PART_SILVER if v == 20 else None), R(v + 1, "=%no-part=")]
    rules += [R(100, "стотни" if plural else "стотна"), R(101, "=%no-part="),
              R(1000, "хилядни" if plural else "хилядна"), R(1001, "=%no-part=")]
    return name, rules


sets = []
for g in ("m", "f", "n"):
    for style, suffix in (("short", ""), ("long", "-long")):
        sets += [number(f"cardinal-{g}{suffix}", "c", g, style), and_rest(f"cardinal-{g}{suffix}-and", "c", g, style)]
    sets += [number(f"ordinal-{g}", "o", g, "short"), and_rest(f"ordinal-{g}-and", "o", g, "short")]
sets += [part("part-f", False), part("part-p", True), part("part-f-long", False, "long"), part("part-p-long", True, "long"),
         ("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE + (". The long doublets are a variant spelling: " + LONG if "-long" in name else "")
    if name.startswith("ordinal"):
        return ORDINAL + ". " + ORD_ROUND
    return (LONG if "-long" in name else DOUBLETS) + ". " + GENDER + ". " + NEUTER + ". " + SCALE + ". " + JOINER


def standard(name):
    return [{"ruleset": name, "reason": "standard"}, {"ruleset": name + "-long", "reason": "variant_spelling", "source": LONG}]


maximum = "9" * 18
block = {
    "source": CLDR + "; " + IBL1 + "; " + IBL2 + "; " + BGWIKI + ". Bulgarian counts in the short scale: «милиард» for "
              "10^9, «трилион» for 10^12, «квадрилион» for 10^15.",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": standard("cardinal-n"),
                     "gender": {"masculine": standard("cardinal-m"), "feminine": standard("cardinal-f"),
                                "neuter": standard("cardinal-n")}, "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal-m", "reason": "standard"}],
                    "gender": {"masculine": [{"ruleset": "ordinal-m", "reason": "standard"}],
                               "feminine": [{"ruleset": "ordinal-f", "reason": "standard"}],
                               "neuter": [{"ruleset": "ordinal-n", "reason": "standard"}]},
                    "minimum": "1", "maximum": maximum},
    },
    "plural": [{"category": "one", "equals": [1], "source": PLURAL}],
    "decimal": {"word": "цяло и", "places": 3, "read": "number", "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "една {denominator}", "named": {},
                 "denominator": "{cardinal}", "numerator": "cardinal-f",
                 "by_count": [{"count": "1", "ruleset": "part-f"}, {"count": r"\d+", "ruleset": "part-p"}],
                 "variant_by_count": [[{"count": "1", "ruleset": "part-f-long"}, {"count": r"\d+", "ruleset": "part-p-long"}]],
                 "source": FRACTION + ". " + PART_NOTE},
}
splice(LEXICON, block, check="--check" in sys.argv)
