"""Write the writer block of et (Estonian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_et.py [et] [--check]

-teist(kümmend), -kümmend and -sada are written with the count before them, every other part apart: kakskümmend kaks,
kakssada kolmkümmend, kolm tuhat neli, kaks miljonit (EKK O 43). 100 is «sada» and 1000 is «tuhat»; the variant
spelling counts the one: «ükssada», «üks tuhat». An ordinal puts every part but the last in the genitive:
kahekümne esimene, tuhande üheksasaja viiekümne üheksas. A fraction is the count and a part word in the partitive:
kaks kolmandikku. 1/2 is «pool». A decimal reads each digit after «koma».
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/et.json"
PAPERS = "Papers/Languages/Uralic/Estonian/"
VAULT = Path.home() / "Vault/TigreGotico" / PAPERS
SOURCES = "knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/"
CLDR_FILE = ROOT / "scripts/cldr/et.xml"
CLDR = "CLDR RBNF et (common/rbnf/et.xml, unicode-org/cldr c0b65ae; scripts/cldr/et.xml)"


def quote(file: str, text: str) -> str:
    """The quote in straight double quotes; where the saved file is on this machine, the text must be in it."""
    path = VAULT / file
    if path.exists():
        assert text in path.read_text(encoding="utf-8"), (file, text)
    return f'"{text}"'


def cldr(*rules: str) -> str:
    text = CLDR_FILE.read_text(encoding="utf-8")
    for rule in rules:
        assert rule in text, rule
    return CLDR + ", %spellout-cardinal " + ", ".join(f'"{rule}"' for rule in rules)


EKK = "Eesti keele käsiraamat (EKI, 2020; " + PAPERS + "eki_ekk2020_eesti_keele_kasiraamat.pdf), "
EKK_T, OS_T = "eki_ekk2020_eesti_keele_kasiraamat.txt", "eki_os2018_numeral_entries.txt"
TM_T, AK_T = "eki_teatmik_arvsonade_kaanamine.txt", "eki_rehemaa2020_arvukirjutus.txt"
OS = "ÕS 2018 (" + PAPERS + "eki_os2018_<entry>.html), entry «{}»: "
TM = "EKI teatmik, «Arvsõnade käänamine» (" + PAPERS + "eki_teatmik_arvsonade_kaanamine.html): "
AK = "Rehemaa, Arvukirjutus (EKI, 2020; " + PAPERS + "eki_rehemaa2020_arvukirjutus.pdf), p. {}: "
WIKT = "English Wiktionary, entry «{0}», Estonian section (" + SOURCES + "wikt-et-{0}.wikitext)"


def ekk(page: str, *texts: str) -> str:
    return EKK + page + ": " + "; ".join(quote(EKK_T, t) for t in texts)


def os_(entry: str, *texts: str) -> str:
    return OS.format(entry) + "; ".join(quote(OS_T, t) for t in texts)


def ak(page: str, *texts: str) -> str:
    return AK.format(page) + "; ".join(quote(AK_T, t) for t in texts)


def tm(*texts: str) -> str:
    return TM + "; ".join(quote(TM_T, t) for t in texts)


JOINED = ekk("rule O 43, p. 103",
             "Eelneva arvsõnaga kokku kirjutatakse sõnad -teist(kümmend), -kümmend ja -sada: kolmteist, "
             "seitseteistkümmend, viiskümmend, kaheksakümmend, kakssada, üheksasada.",
             "Muud arvsõnad kirjutatakse eelnevast arvsõnast lahku: sada kaheksa, nelikümmend kolm, viis tuhat, kuus "
             "miljonit, kaks miljardit kaheksasada kolmkümmend seitse tuhat, viissada kakskümmend üks tuhat nelisada "
             "üheksakümmend kaks.")
COMPOUND = (JOINED + "; " + os_("kakskümmend", "Kakskümmend üks") + "; " + os_("sada", "Sada tuhat, miljonit", "Sada kaks")
            + "; " + os_("tuhat", "Tuhat kakssada v 1200 , parem kui 1,2 tuhat") + "; "
            + tm("viis tuhat kolmsada kaheksakümmend neli") + "; " + ak("20", "23 mandaati (loe: kakskümmend kolm mandaati)")
            + "; " + cldr("11: >>teist;", "20: <<kümmend[ >>];", "100: <<sada[ >>];", "1000: << tuhat[ >>];"))
ONE = (ak("43", "tuhat ~ üks tuhat ükssada viiskümmend eurot ja 35 senti", "2500 (kaks tuhat viissada) eurot") + "; "
       + cldr("100: <<sada[ >>];", "1000: << tuhat[ >>];") + ": the variant counts the one, «ükssada», «üks tuhat»")
SCALE = (ekk("rule O 43, p. 103", "kaks miljardit kaheksasada kolmkümmend seitse tuhat") + "; "
         + ekk("p. 122", "Suuremate arvude puhul on sõnad miljon, miljard ja nende lühendid sobivad: 5 mln ehk 5 miljonit "
               "ehk 5 000 000; 5 mld ehk 5 miljardit ehk 5 000 000 000 ehk 5·109.") + "; "
         + os_("biljon", "miljard, 10 9 ; miljon miljonit, 10 12") + "; "
         + cldr("1000000: << miljon[ >>];", "2000000: << miljonit[ >>];", "1000000000: << miljard[ >>];",
                "2000000000: << miljardit[ >>];", "1000000000000: << biljon[ >>];", "2000000000000: << biljonit[ >>];")
         + ": a scale word has its count, «üks miljon», and the partitive after a count above 1. CLDR has «biljard» for "
         "10^15; no saved Estonian dictionary has the word (ÕS 2018 gives only «piljard», a pool game), and the reader "
         "does not read it, so 10^15 is «tuhat biljonit»")
NEGATIVE = cldr("-x: miinus >>;")
ORDINAL = (ekk("rule O 43, p. 103", "tuhande üheksasaja viiekümne üheksas aasta",
               "Kokkukirjutuse eeskujuks on muude tuletiste kirjutamine. Lahkukirjutuse puhul laienevad põhiarvsõnade "
               "kirjutamise põhimõtted ka järg- ja murdarvsõnadele") + "; "
           + ekk("rule M 160, p. 300", "Liitjärgarvsõnade käänamisel muutub ainult viimane sõna, arvsõna esi- komponendid "
                 "jäävad kõigis käänetes omastavasse.") + "; "
           + ekk("p. 437", "kahekümne neljandal jaanuaril", "tuhande üheksasaja kahekümne neljandal aastal") + "; "
           + ak("20", "iga 25. noor (loe: kahekümne viies noor)", "30. sünnipäev (loe: kolmekümnes sünnipäev)",
                "Ta oli järjekorras 13. (loe: kolmeteistkümnes)") + "; "
           + os_("kümnes", "Kolmesaja kümnes", "Neljateist+ kümnes , kuue+kümnes") + "; "
           + os_("sajas", "Poole+ sajas , kahe+sajas") + "; "
           + tm("viie tuhande kolmesaja kaheksak`ümne neljas", "Järgarvsõnade tüve lõpus olev -s asendub alates omastavast "
                "nda-lõpuga (nt kolmas : kolmanda, kümnes : kümnendat, sajas : sajandasse, tuhandes : tuhandendas, "
                "miljones : miljonendast, miljardes : miljardendale).") + "; "
           + WIKT.format("esimene") + ", " + WIKT.format("teine") + ", " + WIKT.format("kolmas") + ", "
           + WIKT.format("viies") + ", " + WIKT.format("tuhandes") + ": the ordinal of each count word")
SILVER_CARD = ("SILVER: «neliteist» follows the pattern of «kolmteist»; no saved text prints it, and «kolmteist» is the "
               "EKK example")
SILVER_ORD = ("SILVER: no saved text prints «kahekümnes», «neljakümnes», «seitsmekümnes», «kaheksakümnes», "
              "«üheksakümnes», «kuuesajas», «neljasajas», «seitsmesajas», «kaheksasajas», «üheksasajas», "
              "«viieteistkümnes», «seitsmeteistkümnes», «kaheksateistkümnes», "
              "«üheksateistkümnes», the genitives «kaheksasaja», «neljateistkümne», «kuueteistkümne», "
              "«seitsmeteistkümne» and «üheksateistkümne»; each follows the "
              "pattern of the printed forms «kolmekümnes», «viiekümnes», «kahesajas», «kolmeteistkümnes», "
              "«kaheksateistkümnendal»")
ORD_RANGE = ("The ordinal ends below 10^6: the reader does not read «miljones» or «miljardes», the ordinal of a whole "
             "million, which " + ekk("rule O 43, p. 103", "kolm miljonit kolmemiljones, kolmemiljondik, "
                                     "kolmemiljoni(li)ne ~ kolme miljones, kolme miljondik, kolme miljoni(li)ne")
             + " prints")
DECIMAL = (cldr("x.x: << koma >>;") + ": the decimal word «koma», then each decimal digit. " + WIKT.format("koma")
           + ': "[[decimal point]]". ' + ekk("p. 134", "kümnendmurru täis- ja murdosa: 16,79; 15,2 (koma järel ei ole "
                                           "tühikut).") + ". No saved text prints a spoken reading of a decimal; the "
           "writer reads each decimal digit, as CLDR does, and has no reading of the decimals as one number")
FRACTION = (ak("45", "Nt üks kolmandik, kaks viiendikku, viis kaheteistkümnendikku.") + "; "
            + os_("kolmandik", "kolmand`ik < 25 : -diku, -d`ikku >", "Kolm (ja) kaks kolmandikku") + "; "
            + os_("veerand", "veerand < 2 e : -i > neljandik") + "; "
            + ekk("p. 104", "Sõna pool kirjutatakse järgnevast nimisõnast lahku, kui ta esineb hulgasõnana ning käändub: "
                  "pool aastat") + ". The part word is the ordinal stem and «-dik», «-dikku» after a count above 1: "
            "«üks kolmandik», «kaks kolmandikku». The writer has the denominators 3 and 4 and 1/2 «pool»; the reader reads "
            "no other part word, so any other denominator raises UnsupportedFormError. «veerand» is the variant of "
            "«neljandik»")
VEERAND = (os_("veerand", "veerand < 2 e : -i > neljandik", "Veerand raamatut v raamatust on loetud") + ". «veerandit» "
           "after a count above 1 follows the partitive of the entry «veerand < 2 e : -i >»; "
           + WIKT.format("veerand") + " has it too")
PART_NOTE = ("The et writer has a part word for the denominators 3 and 4 only. Estonian has more («kaks viiendikku», "
             "Arvukirjutus p. 45), but the reader reads no other counted part word (#773), so the writer has no rule "
             "for any other denominator and raises UnsupportedFormError. 1/2 is «pool»; the writer has no other count "
             "of «pool»")

UNITS = ("null", "üks", "kaks", "kolm", "neli", "viis", "kuus", "seitse", "kaheksa", "üheksa")
GENITIVE = ("", "ühe", "kahe", "kolme", "nelja", "viie", "kuue", "seitsme", "kaheksa", "üheksa")
ORD_UNITS = ("", "esimene", "teine", "kolmas", "neljas", "viies", "kuues", "seitsmes", "kaheksas", "üheksas")
# 10^exponent, the word after 1, the partitive after a larger count
SCALES = [(6, "miljon", "miljonit"), (9, "miljard", "miljardit"), (12, "biljon", "biljonit")]


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(counted):
    """``counted`` writes the one: ükssada, üks tuhat."""
    rules = [R("-x", "miinus →→", NEGATIVE)]
    rules += [R(i, w, COMPOUND if i == 1 else None) for i, w in enumerate(UNITS)]
    rules += [R(10, "kümme"), R(11, "→→teist"), R(20, "←←kümmend[ →→]")]
    rules += [R(100, "←←sada[ →→]" if counted else "sada[ →→]", ONE if counted else None), R(200, "←←sada[ →→]")]
    rules += [R(1000, "←← tuhat[ →→]" if counted else "tuhat[ →→]"), R(2000, "←← tuhat[ →→]")]
    for e, one, other in SCALES:
        rules += [R(10 ** e, f"←← {one}[ →→]", SCALE if e == 6 else None), R(2 * 10 ** e, f"←← {other}[ →→]")]
    return "cardinal-one" if counted else "cardinal", rules


def genitive():
    """The count before the last part of an ordinal: kahekümne, kolmesaja."""
    rules = [R(i, w) for i, w in enumerate(GENITIVE) if i]
    rules += [R(10, "kümne"), R(11, "→→teistkümne"), R(20, "←←kümne[ →→]"), R(100, "saja[ →→]"), R(200, "←←saja[ →→]")]
    return "genitive", rules


def ordinal():
    rules = [R(i, w, ORDINAL if i == 1 else None) for i, w in enumerate(ORD_UNITS) if i]
    rules += [R(10, "kümnes"), R(11, "→%genitive→teistkümnes")]
    rules += [R(20, "[←%genitive←kümne →%ordinal→|←%genitive←kümnes]")]
    rules += [R(100, "[saja →%ordinal→|sajas]"), R(200, "[←%genitive←saja →%ordinal→|←%genitive←sajas]")]
    rules += [R(1000, "[tuhande →%ordinal→|tuhandes]"),
              R(2000, "[←%genitive← tuhande →%ordinal→|←%genitive← tuhandes]")]
    return "ordinal", rules


def part(name, words):
    """``words`` maps a denominator to its (one, other) words."""
    index = 0 if name.endswith("one") else 1
    rules = [R(v, w[index]) for v, w in sorted(words.items())]
    rules += [R(b, "=%no-part=") for b in (2, max(words) + 1)]
    return name, sorted(rules, key=lambda rule: int(rule["value"]))


NEIGHBOURS = {3: ("kolmandik", "kolmandikku"), 4: ("neljandik", "neljandikku")}
sets = [cardinal(False), cardinal(True), genitive(), ordinal(), part("part-one", NEIGHBOURS),
        part("part-other", NEIGHBOURS), part("veerand-one", {4: ("veerand", "veerandit")}),
        part("veerand-other", {4: ("veerand", "veerandit")}), ("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name.startswith("veerand"):
        return VEERAND + ". " + PART_NOTE
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE
    if name in ("ordinal", "genitive"):
        return ORDINAL + ". " + SILVER_ORD + ". " + ORD_RANGE
    return COMPOUND + ". " + SILVER_CARD + ". " + SCALE + (". " + ONE if name.endswith("one") else "")


maximum = "9" * 18
block = {
    "source": JOINED + "; " + CLDR + ". Estonian counts in the long scale: «biljon» for 10^12.",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"},
                                  {"ruleset": "cardinal-one", "reason": "variant_spelling", "source": ONE}],
                     "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "1", "maximum": "999999"},
    },
    "decimal": {"word": "koma", "places": 3, "read": "digits", "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "üks {denominator}", "named": {}, "words": {"1/2": "pool"},
                 "denominator": "{cardinal}", "by_count": [{"count": "1", "ruleset": "part-one"},
                                                           {"count": r"\d+", "ruleset": "part-other"}],
                 "variant_by_count": [[{"count": "1", "ruleset": "veerand-one"},
                                       {"count": r"\d+", "ruleset": "veerand-other"}]],
                 "source": FRACTION + ". " + PART_NOTE},
}
splice(LEXICON, block, check="--check" in sys.argv)
