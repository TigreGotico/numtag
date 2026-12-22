"""Write the writer block of oc (cardinals, ordinals and fractions) from Carrera, "Elements bàsics de llengua occitana", Lamuela (CINLO), the
Lo Congrès Wikigram, Omniglot, "Numbers in Occitan", the fr.wiktionary entries of the Occitan numerals and the forms
of the lexicon.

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
        "\"1 000 000 000 un miliard\"")
CARRERA = ("Carrera, \"Elements bàsics de llengua occitana\" (Generalitat de Catalunya, 2010), §11 Numerals, p. 12 "
           "(Papers/Languages/Romance/Occitan/gencat2010_elements_basics_p12_numerals.png, read from the page image; "
           "the classical norm, general Languedocian-based): \"0 zèro\", \"1 un, una\", \"2 dos, doas\", "
           "\"17 dètz-e-sèt\", \"18 dètz-e-uèch\", \"19 dètz-e-nòu\", \"20 vint\", \"30 trenta\", \"100 cent\", "
           "\"1000 mila (o mil)\", \"1.000.000 un milion\", \"1.000.000.000 un miliard\"; \"Llevat d'aquests casos "
           "especials, l'occità no utilitza el guionet: trenta dos, quaranta cinc, nòu cents\"; \"Les centenes no "
           "tenen femení en occità: tres cents personas.\"")
LAMUELA = ("Lamuela, \"Nòrmas ortogràficas, chausias morfològicas e vocabulari de l'occitan alpin oriental\" (CINLO), "
           "p. 42 (Papers/Languages/Romance/Occitan/locongres_alpin_p42_numerals.png, read from the page image; "
           "Alpine Occitan): \"17 dètz-e-sèt\", \"21 vint-e-un\", \"31 trenta un\", \"101 cent e un\", "
           "\"200 dui cents\", \"1000 mila, una milha\", \"1001 mila e un\", \"2000 dui mila\", "
           "\"2000000 dui milions\", \"1000000000 un miliard\"")
WIKIGRAM = ("Lo Congrès, Wikigram, \"3. N. Numéraux\", revision 7364 (Papers/Languages/Romance/Occitan/"
            "wikigram_gascon_numeraux_oldid7364.txt; Gascon): \"Au-delà de 16, les composants des numéraux (dizaines "
            "et unités) sont reliés par e de 17 à 19 et de 22 à 29, puis juxtaposés à partir de 31\"; \"Cent prend le "
            "pluriel à partir de dus cents ; de même vint (v. ci-dessous), milion et miliard\"; \"on a duas cents "
            "devant un nom féminin, même sous-entendu\"; \"Dus mila reste aussi invariable devant un nom féminin\"; "
            "\"setanta ua mila liuras\"")
WIKT = ("fr.wiktionary (Papers/Languages/Romance/Occitan/wiktionary_fr_occitan_numerals.json, refs Lo Congrès, "
        "Cantalausa, Laux, Ubaud): \"un\" \"(f : una)\", \"vint e un\", \"vint e dos, vint e doas\", \"trenta un\", "
        "\"trenta dos, trenta doas\", \"Dos cents mètres\", \"mil\" \"variantes mila\", \"milion\" and \"miliard\" "
        "(masculine nouns)")
SILVER = ("SILVER: the rest after a hundred or after \"mila\" with no joiner (\"dos cents trenta\", \"mila dos cents\"): "
          "Carrera and the Wikigram print none, and the Alpine norm prints \"cent e un\" and \"mila e un\", which "
          "this writer does not use; \"bilion\" 10^12 (ovos-number-parser numbers_oc.py, a lead that cites Lo Congrès "
          "dicod'Òc)")
PRINCIPIS = ("Institut d'Estudis Aranesi, \"Gramatica occitana: principis gramaticals de l'occitan\" (2019; "
             "Papers/Languages/Romance/Occitan/ordinals-fractions/ieaa2019_gramatica_occitana_principis.pdf), which "
             "restates Alibèrt")
ORDINALS = (PRINCIPIS + ", [36], p. 37: \"primièr\", \"segond | dosen\", \"tèrç | tresen\", \"quart | quatren\", "
            "\"quint | cinquen\", \"seisen\", \"seten\", \"oiten | ochen\", \"noven\", \"desen\", \"onzen\", \"dotzen\", "
            "\"tretzen\", \"catorzen\", \"quinzen\", \"setzen\", \"dètz-e-seten\", \"dètz-e-oiten\", \"dètz-e-noven\", "
            "\"vinten, vint-e-unen, vint-e-dosen, etc.\", \"trenten, trenta unen, trenta dosen, etc.\", \"quaranten\", "
            "\"cinquanten\", \"seissanten\", \"oitanten\", \"nonanten\", \"centen, cent-unen, etc.\", \"dos centen, etc.\", "
            "\"milen, dos milen, etc.\", \"milionen\"; \"lo sufixe ordinal de l'anciana lenga encara viu en catalan: -en, "
            "-ena\"; \"nos pareis preferible de recomandar lo sufixe ordinal de l'anciana lenga ... -en, -ena\"; [37] \"Los collectius son identics al femenin dels ordinals en -ena: cinquena, seisena, … setantena, "
            "… centena\"")
CARRERA_ORD = (CARRERA + ", p. 12: \"Els ordinals es formen, amb l'excepció de primièr i de segond, amb el sufix -en: tresen, "
               "seten, centen...\"")
SILVER_ORDINAL = (CARRERA_ORD + ", so \"segond\" is the first spelling of 2 and the \"-en\" word is the first spelling of 3 to 5 "
                  "(\"tresen\", \"quatren\", \"cinquen\"); the printed \"tèrç\", \"quart\" and \"quint\" and \"dosen\" are the second spelling. "
                  "SILVER: the list has no 70th (\"setanten\" follows the printed collective \"setantena\"); the "
                  "compounds past \"trenta dosen\", \"cent-unen\" and \"dos milen\" follow those printed ones, with the "
                  "cardinal of this writer before the last word (\"ochanta unen\"); no feminine of \"primièr\" or "
                  "\"segond\" is printed (\"primièra\", \"segonda\" are the entries of the lexicon); the list stops at "
                  "\"milionen\", so \"miliarden\" and \"bilionen\" put \"-en\" on the scale noun as \"milionen\" does, and a "
                  "negative ordinal is \"mens\" and the ordinal")
FRACTIONS = (PRINCIPIS + ", [39], p. 38: \"Conven de restablir los ordinals nòstres: mitat, tèrç, quart, cinquen, seisen, "
             "seten, etc., per expremir 1,1/2, 1/3, 1/4, 1/5, 1/6, 1/7, etc.\" SILVER: no plural of a fraction is "
             "printed; the plurals are the entries of the lexicon (\"tèrces\", \"quarts\", \"cinquens\"), \"mièges\" "
             "follows \"tèrces\", and \"un\" stands before one part")
UNITS = "zèro un dos tres quatre cinc sièis sèt uèch nòu dètz onze dotze tretze catòrze quinze setze".split()
TENS = "vint trenta quaranta cinquanta seissanta setanta ochanta nonanta".split()
# 10^exponent, singular, plural: the scale_noun entries of oc.json.
SCALES = [(6, "milion", "milions"), (9, "miliard", "miliards"), (12, "bilion", "bilions")]


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(name, feminine=False, mil=False, spaced17=False, hyphen21=False):
    """A rule set for the cardinals. The feminine takes "una" and "doas" in the compounds; 2000 keeps "dos"."""
    one, two = ("una", "doas") if feminine else ("un", "dos")
    units = UNITS[:]
    units[1], units[2] = one, two
    thousand = "mil" if mil else "mila"
    teen = " e " if spaced17 else "-e-"
    rules = [R("-x", "mens →→")] + [R(i, w) for i, w in enumerate(units)]
    rules += [R(17, f"dètz{teen}sèt"), R(18, f"dètz{teen}uèch"), R(19, f"dètz{teen}nòu")]
    rules += [R(20, "vint[-e-→→]" if hyphen21 else "vint[ e →→]")]
    rules += [R(30 + 10 * i, f"{w}[ →→]") for i, w in enumerate(TENS[1:])]
    rules += [R(100, "cent[ →→]")]
    rules += [R(100 * h, f"{units[h]} cents[ →→]") for h in range(2, 10)]
    rules += [R(1000, f"{thousand}[ →→]")]
    rules += [R(2000, f"dos {thousand}[ →→]"), R(3000, f"←← {thousand}[ →→]")]
    for exponent, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"un {singular}[ →→]"), R(2 * 10 ** exponent, f"←%cardinal-m← {plural}[ →→]")]
    return name, rules


ORD = ("unen dosen tresen quatren cinquen seisen seten oiten noven desen onzen dotzen tretzen catorzen quinzen setzen "
       "dètz-e-seten dètz-e-oiten dètz-e-noven").split()
ORD_TENS = "vinten trenten quaranten cinquanten seissanten setanten oitanten nonanten".split()


def ordinal(gender):
    """The rule sets of the ordinals of a gender: the "-en" words and their compounds, the set of the first
    printed words of 1 to 5, the set of the second printed words, and the ends after a hundred or a scale word."""
    a = "a" if gender == "f" else ""
    en, rest = f"ordinal-{gender}-en", f"→%ordinal-{gender}-en→"
    rules = [R(i + 1, w + a) for i, w in enumerate(ORD)]
    rules += [R(20, ORD_TENS[0] + a), R(21, f"vint-e-{rest}")]
    for i, (word, cardinal_ten) in enumerate(zip(ORD_TENS[1:], TENS[1:])):
        rules += [R(30 + 10 * i, word + a), R(31 + 10 * i, f"{cardinal_ten} {rest}")]
    rules += [R(100, "centen" + a), R(101, f"cent-{rest}"), R(200, f"←%cardinal-m← cent→%{en}-cent→"),
              R(1000, "milen" + a), R(1001, f"mila {rest}"), R(2000, f"←%cardinal-m← mil→%{en}-mil→"),
              R(10 ** 6, "milionen" + a), R(10 ** 6 + 1, f"un milion {rest}"),
              R(2 * 10 ** 6, f"←%cardinal-m← milion→%{en}-milion→")]
    for exponent, singular, plural in SCALES[1:]:
        rules += [R(10 ** exponent, singular + "en" + a), R(10 ** exponent + 1, f"un {singular} {rest}"),
                  R(2 * 10 ** exponent, f"←%cardinal-m← {singular}→%{en}-{singular}→")]
    first = ["primièr", "segond", "tresen", "quatren", "cinquen"] if gender == "m" else ["primièra", "segonda"]
    second = ["primièr", "dosen", "tèrç", "quart", "quint"] if gender == "m" else ["primièra"]
    scales = [(f"{en}-{singular}", [R(0, "en" + a), R(1, f"s =%{en}=")]) for _, singular, _ in SCALES]
    return [(en, rules),
            (f"ordinal-{gender}", [R("-x", "mens →→")] + [R(i + 1, w) for i, w in enumerate(first)]
             + [R(len(first) + 1, f"=%{en}=")]),
            (f"ordinal-{gender}-alt", [R("-x", "mens →→")] + [R(i + 1, w) for i, w in enumerate(second)]
             + [R(len(second) + 1, f"=%{en}=")] + [R(8, "ochen" + a), R(9, f"=%{en}=")]),
            (f"{en}-cent", [R(0, "en" + a), R(1, f"-=%{en}=")]),
            (f"{en}-mil", [R(0, "en" + a), R(1, f"a =%{en}=")]), *scales]


FLAGS = {"": {}, "-mil": {"mil": True}, "-spaced17": {"spaced17": True}, "-hyphen21": {"hyphen21": True}}
specs = [cardinal(f"cardinal-{g}{flag}", g == "f", **kw) for g in "mf" for flag, kw in FLAGS.items()]
M_SOURCE = (CARRERA + ". " + OMNI + ". " + WIKT + ". " + WIKIGRAM + ". 17 to 19 take the hyphens that Carrera prints "
            "(\"dètz-e-sèt\"); 21 to 29 join with \"e\" as Omniglot prints (\"vint e un\"), and 31 to 99 have none "
            "(\"trenta un\"). The hundreds 200 to 900 are the count and \"cents\" (\"dos cents\"), 100 is \"cent\", and "
            "the thousand is the invariable \"mila\" with no \"un\" before it. The plurals \"milions\" and \"miliards\" "
            "follow the Wikigram and the Alpine \"dui milions\". " + SILVER)
VARIANT = {"-mil": "This set writes \"mil\" for the thousand (Carrera: \"1000 mila (o mil)\")",
           "-spaced17": "This set writes 17 to 19 with spaces, \"dètz e sèt\" (Omniglot)",
           "-hyphen21": "This set writes 21 to 29 with hyphens, \"vint-e-un\" (Lamuela p. 42: \"21 vint-e-un\")"}
FEM = (CARRERA + ". " + WIKT + ". " + WIKIGRAM + ". The feminine of \"un\" is \"una\" and of \"dos\" is \"doas\" (Carrera), "
       "in \"vint e una\", \"vint e doas\", \"trenta una\" and \"trenta doas\"; \"doas cents\" has the feminine count "
       "before \"cents\", which itself does not inflect (Carrera); 2000 keeps \"dos mila\" as the Wikigram and the "
       "Alpine norm print it, and a larger count agrees (\"setanta ua mila liuras\" in the Wikigram). A count before "
       "a scale noun is masculine, as the noun is. " + SILVER)
SOURCES = {}
for name, _ in specs:
    gender, _, flag = name.removeprefix("cardinal-").partition("-")
    flag = "-" + flag if flag else ""
    SOURCES[name] = (M_SOURCE if gender == "m" else FEM) + (". " + VARIANT[flag] if flag else "")
for gender in "mf":
    for name, rules in ordinal(gender):
        specs.append((name, rules))
        SOURCES[name] = ORDINALS + ". " + SILVER_ORDINAL
rulesets = {name: {"source": SOURCES[name], "rules": rules} for name, rules in specs}
maximum = "9" * (6 + 12)


def variants(gender):
    return [{"ruleset": f"cardinal-{gender}{flag}", "reason": "standard" if not flag else "variant_spelling"}
            for flag in FLAGS]


ORDINAL = {g: [{"ruleset": f"ordinal-{g[0]}", "reason": "standard"},
                {"ruleset": f"ordinal-{g[0]}-alt", "reason": "variant_spelling"}] for g in ("masculine", "feminine")}
forms = {"cardinal": {"variants": variants("m"),
                      "gender": {"masculine": variants("m"), "feminine": variants("f")},
                      "maximum": maximum},
         "ordinal": {"variants": ORDINAL["masculine"], "gender": ORDINAL, "minimum": "1", "maximum": maximum}}
block = {
    "source": CARRERA + ". " + OMNI + ". The block spells the cardinals in the long scale of this lexicon (milion, "
              "miliard, bilion) with a count up to 999999 before \"bilion\", so the maximum is 999999999999999999.",
    "rulesets": rulesets,
    "forms": forms,
    "decimal": {"word": "virgula", "places": 3, "read": "number",
                "source": "The lexicon entry \"virgula\" (ovos-number-parser numbers_oc.py, a lead). SILVER: the "
                          "decimals read as one number, as in pt-PT, and no saved source reads a decimal part"},
    "fraction": {"mixed": False, "limit": 10, "single": "un {denominator}", "plural": {"ç": "ces", "g": "ges", "t": "ts", "n": "ns"},
                 "named": {"2": "mièg", "3": "tèrç", "4": "quart"}, "words": {"1/2": "mitat"},
                 "denominator": "{cardinal}", "ruleset": "ordinal-m-en", "numerator": "cardinal-m",
                 "source": FRACTIONS},
}
splice(LEXICON, block, check="--check" in sys.argv)
