"""Write the writer block of et (Estonian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_et.py [et] [--check]

-teist(kümmend), -kümmend and -sada are written with the count before them, every other part apart: kakskümmend kaks,
kakssada kolmkümmend, kolm tuhat neli, kaks miljonit (EKK O 43). 100 is «sada» and 1000 is «tuhat»; the variant
spelling counts the one: «ükssada», «üks tuhat». An ordinal puts every part but the last in the genitive:
kahekümne esimene, tuhande üheksasaja viiekümne üheksas. A fraction is the count and a part word in the partitive:
kaks kolmandikku. 1/2 is «pool», 3/2 «poolteist», and an odd n/2 above that is the whole part and «ja pool». A decimal
reads each digit after «koma».
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import R, splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/et.json"
PAPERS = "Papers/Languages/Uralic/Estonian/"
VAULT = Path.home() / "Vault/TigreGotico" / PAPERS
SOURCES = "knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/"
WIKT_DIR = Path.home() / "AgentWorkspaces" / SOURCES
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
EKI = "EKI ühendsõnastik 2026 (Sõnaveeb, " + PAPERS + "eki_sonaveeb_<entry>.html), entry «{}»: "
TM = "EKI teatmik, «Arvsõnade käänamine» (" + PAPERS + "eki_teatmik_arvsonade_kaanamine.html): "
AK = "Rehemaa, Arvukirjutus (EKI, 2020; " + PAPERS + "eki_rehemaa2020_arvukirjutus.pdf), p. {}: "
WIKT = "English Wiktionary, entry «{0}», Estonian section (" + SOURCES + "wikt-et-{0}.wikitext)"


def eki(entry: str, *texts: str) -> str:
    """EKI ühendsõnastik 2026, the page of ``entry`` on Sõnaveeb."""
    return EKI.format(entry) + "; ".join(quote(f"eki_sonaveeb_{entry}.txt", t) for t in texts)


def wikt(entry: str, *texts: str) -> str:
    """English Wiktionary, Estonian section of ``entry``; where the saved page is on this machine, each text must be in it."""
    path = WIKT_DIR / f"wikt-et-{entry}.rendered.txt"
    if path.exists():
        for text in texts:
            assert text in path.read_text(encoding="utf-8"), (entry, text)
    return WIKT.format(entry) + ": " + "; ".join(f'"{text}"' for text in texts)


def ekk(page: str, *texts: str) -> str:
    return EKK + page + ": " + "; ".join(quote(EKK_T, t) for t in texts)


def os_(entry: str, *texts: str) -> str:
    return OS.format(entry) + "; ".join(quote(OS_T, t) for t in texts)


def ak(page: str, *texts: str) -> str:
    return AK.format(page) + "; ".join(quote(AK_T, t) for t in texts)


def tm(*texts: str) -> str:
    return TM + "; ".join(quote(TM_T, t) for t in texts)


EKSS_BILJARD = ("EKSS 2009 (" + PAPERS + "eki_ekss_biljard.html), entry «biljard»: "
                "\"10 15 Soomes, Saksamaal ja Suurbritannias; Eestis kvadriljon\"")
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
         + eki("triljon", "tuhat miljardit (10 12 )", "Arv 10 12 on eesti keeles triljon .") + "; "
         + cldr("1000000: << miljon[ >>];", "2000000: << miljonit[ >>];", "1000000000: << miljard[ >>];",
                "2000000000: << miljardit[ >>];")
         + ": a scale word has its count, «üks miljon», and the partitive after a count above 1. CLDR has «biljon» for "
         "10^12, a sense that EKI ühendsõnastik 2026, entry «biljon», marks as dated: " + quote("eki_sonaveeb_biljon.txt", "vananenud (Inglismaal ja Mandri-Euroopas:) miljon miljonit (10 12 )")
         + ". 10^15 is «kvadriljon»: " + EKSS_BILJARD + "; the partitive «kvadriljonit»: "
         + eki("kvadriljon", "kvadriljon kvadriljoni d kvadriljoni kvadriljoni te kvadriljoni t"))
LONG_NOTE = ("In the long scale the word of 10^12 is «biljon»: " + eki("biljon", "miljon miljonit (10 12 )") + "; "
             + cldr("1000000000000: << biljon[ >>];", "2000000000000: << biljonit[ >>];") + ". CLDR has «biljard» for 10^15, "
             "which is no word of Estonian: " + EKSS_BILJARD + ". The reader does not read it, so 10^15 is «tuhat biljonit»")
BARE = (ak("11", "miljon ehk 106") + "; " + ak("43", "1 291 720 (ühe miljoni kahesaja üheksakümne ühe tuhande seitsmesaja "
        "kahekümne) euro") + "; " + ekk("p. 598", "ligi miljon sõdurit ja ohvitseri") + "; "
        + ekk("rule O 43, p. 103", "mõni miljon") + "; " + wikt("miljon", "Cardinal : miljon") + "; "
        + wikt("miljard", "Cardinal : miljard") + ": a scale word alone names 10^6, and a count of 1 before it is optional "
        "as before «tuhat» and «sada»: the variant «miljon» has no count, the standard «üks miljon» has it (CLDR and the "
        "genitive «ühe miljoni» in Arvukirjutus p. 43). SILVER: no saved text prints «miljard», «triljon», «kvadriljon» or «biljon» as a bare "
        "cardinal in running text; the writer takes "
        "them after the pattern of «miljon»")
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
ORD_RANGE = ("The ordinal of a scale word: " + tm("Järgarvsõnade tüve lõpus olev -s asendub alates omastavast nda-lõpuga (nt kolmas : kolmanda, "
                 "kümnes : kümnendat, sajas : sajandasse, tuhandes : tuhandendas, miljones : miljonendast, miljardes : "
                 "miljardendale).") + "; "
             + ekk("rule O 43, p. 103", "kolm miljonit kolmemiljones, kolmemiljondik, kolmemiljoni(li)ne ~ kolme miljones, "
                   "kolme miljondik, kolme miljoni(li)ne") + "; "
             + wikt("miljon", "Ordinal : miljones") + "; " + wikt("miljard", "Ordinal : miljardes")
             + ". SILVER: no saved text prints «triljones», «kvadriljones» or «biljones»; each follows the pattern of «miljones»")
ORD_JOINED = ekk("rule O 43, p. 103", "Nii kokku kui ka lahku võib kirjutada:", "kaks tuhat kahetuhandes, kahetuhandik, "
                 "kahetuhande(li)ne ~ kahe tuhandes, kahe tuhandik, kahe tuhande(li)ne", "kolm miljonit kolmemiljones, "
                 "kolmemiljondik, kolmemiljoni(li)ne ~ kolme miljones, kolme miljondik, kolme miljoni(li)ne") \
    + ": the ordinal of a round count of a thousand, a million or a milliard may be one word or two. The one-word variant "\
      "has a count from 2 to 9; the sources print «kahetuhandes» and «kolmemiljones». SILVER: the nearest printed pattern is «poolemiljardes, poolemiljardik» (EKK p. 103, «pool miljardit»); no saved text prints the "\
      "one-word spelling of «miljardes» with a count, nor of 10 to 999 with a scale word; the writer joins a count from 2 to 9 "\
      "before «miljardes» after the pattern of «kolmemiljones»"
ORD_ZERO = (wikt("null", "Ordinal : nullis") + ": the Estonian numbers box of the entry «null» (the Module:number list data) lists "
            "«nullis» as the ordinal of 0. SILVER: neither ÕS 2018 nor EKK 2020 prints an ordinal of 0 in the saved files, "
            "and «nullis» is also the inessive of «null» («in zero»); the reader reads «nullis» as 0, not as an ordinal")
DECIMAL = (cldr("x.x: << koma >>;") + ": the decimal word «koma», then each decimal digit. " + WIKT.format("koma")
           + ': "[[decimal point]]". ' + ekk("p. 134", "kümnendmurru täis- ja murdosa: 16,79; 15,2 (koma järel ei ole "
                                           "tühikut).") + ". No saved text prints a spoken reading of a decimal; the "
           "writer reads each decimal digit, as CLDR does, and has no reading of the decimals as one number")
PARTS = (ak("45", "Kui tahetakse kirjutada murdarvu sõnadega, siis soovitan kirjutada sõnadega kogu arvu, mitte ainult pool. "
            "Nt üks kolmandik, kaks viiendikku, viis kaheteistkümnendikku.") + "; "
         + os_("kolmandik", "kolmand`ik < 25 : -diku, -d`ikku >", "Kolm (ja) kaks kolmandikku", "Seitseteist kahekümne kolmandikku")
         + "; " + os_("üksteist", "Üheksa üheteistkümnendikku") + "; " + os_("kümnes", "Kümnes osa üks kümnendik") + "; "
         + os_("sajas", "Sajas osa üks sajandik") + "; " + os_("sada", "Sada tuhandikku") + "; "
         + ekk("rule O 43, p. 103", "kakskümmend viis nelja tuhande seitsmesaja kolmekümne kaheksandikku",
               "kaheteistkümnendikud", "kolm miljonit kolmemiljones, kolmemiljondik, kolmemiljoni(li)ne ~ kolme miljones, "
               "kolme miljondik, kolme miljoni(li)ne") + "; "
         + ekk("p. 354", "b) murdarvude nimetusi, nt kolmandik, kuuendik, tuhandik;") + "; "
         + ekk("p. 536", "märgib miljardikku") + "; "
         + wikt("viis", "Fractional : viiendik") + "; " + wikt("kuus", "Fractional : kuuendik") + "; "
         + wikt("seitse", "Fractional : seitsmendik") + "; " + wikt("kaheksa", "Fractional : kaheksandik") + "; "
         + wikt("üheksa", "Fractional : üheksandik") + "; " + wikt("kümme", "Fractional : kümnendik") + "; "
         + wikt("üksteist", "Fractional : üheteistkümnendik") + "; " + wikt("sada", "Fractional : sajandik") + "; "
         + wikt("tuhat", "Fractional : tuhandik") + "; " + wikt("miljon", "Fractional : miljondik")
         + ". The part word is the ordinal with «-ndik» in the place of «-s» (viies, viiendik); the scale words take «-dik» "
         "(«tuhandik», «miljondik»). A count of 2 to 9 before «tuhandik», «miljondik» or «miljardik» is one word with it: "
         + ekk("rule O 43, p. 103", "kahetuhandes, kahetuhandik, kahetuhande(li)ne ~ kahe tuhandes, kahe tuhandik, kahe "
               "tuhande(li)ne") + ". SILVER: no saved text prints «triljondik» or «kvadriljondik», the teens «kolmeteistkümnendik» to "
         "«üheksateistkümnendik», «kahekümnendik» to «üheksakümnendik», «kahesajandik» to «üheksasajandik», «kolmetuhandik» to "
         "«üheksatuhandik», «kahemiljondik» (the source prints «kolmemiljondik») and «kahemiljardik» to «üheksamiljardik»; "
         "each follows the pattern of the printed forms")
FRACTION = (PARTS + "; "
            + os_("veerand", "veerand < 2 e : -i > neljandik") + "; "
            + ekk("p. 104", "Sõna pool kirjutatakse järgnevast nimisõnast lahku, kui ta esineb hulgasõnana ning käändub: "
                  "pool aastat") + ". The part word is the ordinal stem and «-dik», «-dikku» after a count above 1: "
            "«üks kolmandik», «kaks kolmandikku», «kaks viiendikku». 1/2 is «pool», 3/2 «poolteist» and an odd n/2 above that "
            "the whole part and «ja pool». «veerand» is the variant of «neljandik»")
VEERAND = (os_("veerand", "veerand < 2 e : -i > neljandik", "Veerand raamatut v raamatust on loetud") + ". «veerandit» "
           "after a count above 1 follows the partitive of the entry «veerand < 2 e : -i >»; "
           + WIKT.format("veerand") + " has it too")
HALVES = (os_("pool", "Kolm ja pool aastat", "Pool+sada aastat = pool sajandit") + "; "
          + ekk("p. 423", "murdarv poolteist, nt Ta ostis poolteist kilo banaane") + "; "
          + ak("7", "murdarvsõnadeks, millega väljendatakse murdarve või osa tervikust (nt neljandik, poolteist, pool)") + "; "
          + wikt("poolteist", "one and a half (1.5)", "poolteist tundi ― an hour and a half")
          + ". The odd half n/2 is the cardinal of the whole part and «ja pool», as ÕS prints «kolm ja pool aastat». "
          "SILVER: the pattern with a large whole part («sada ja pool») and «üks ja pool», the variant of «poolteist», is "
          "no saved text; no saved text prints an even n/2 as a whole number, so the writer refuses it. "
          "«poolteist» is the word for 3/2")
PART_NOTE = ("The writer has a part word of one word for the denominators 3 to 19, the tens and the hundreds to 900, 1000 to "
             "9000, 10^6 to 9x10^6, 10^9 to 9x10^9, 10^12 and 10^15. The reader reads no part word of several words, such as "
             "«kahekümne kolmandik» or «kahe tuhandik» (Rehemaa, Arvukirjutus p. 45 prints «viis kaheteistkümnendikku», "
             "and EKK p. 103 «kahe tuhandik»), so the writer has no rule for any other denominator and raises "
             "UnsupportedFormError (numtag issue 773). Of those denominators none has a count of 1 or 2 as last part "
             "(21, 22, 101, 1001): no saved text turns «esimene» or «teine» into a part word. 1/2 is «pool» and the "
             "writer has no other count of «pool»")


UNITS = ("null", "üks", "kaks", "kolm", "neli", "viis", "kuus", "seitse", "kaheksa", "üheksa")
GENITIVE = ("", "ühe", "kahe", "kolme", "nelja", "viie", "kuue", "seitsme", "kaheksa", "üheksa")
ORD_UNITS = ("", "esimene", "teine", "kolmas", "neljas", "viies", "kuues", "seitsmes", "kaheksas", "üheksas")
# the ordinal with -ndik in place of -s: kolmas, kolmandik
PART_STEMS = {3: "kolman", 4: "neljan", 5: "viien", 6: "kuuen", 7: "seitsmen", 8: "kaheksan", 9: "üheksan"}
# 10^exponent, the word after 1, the partitive after a larger count, the genitive, the ordinal, the part word
SCALES = [(6, "miljon", "miljonit", "miljoni", "miljones", "miljondik"),
          (9, "miljard", "miljardit", "miljardi", "miljardes", "miljardik"),
          (12, "triljon", "triljonit", "triljoni", "triljones", "triljondik"),
          (15, "kvadriljon", "kvadriljonit", "kvadriljoni", "kvadriljones", "kvadriljondik")]
LONG = SCALES[:2] + [(12, "biljon", "biljonit", "biljoni", "biljones", "biljondik")]
MAXIMUM = "9" * 18


def cardinal(name, one_hundred, one_scale, scales=SCALES):
    """``one_hundred`` writes the one before «sada» and «tuhat», ``one_scale`` before «miljon» and the larger words."""
    rules = [R("-x", "miinus →→", NEGATIVE)]
    rules += [R(i, w, COMPOUND if i == 1 else None) for i, w in enumerate(UNITS)]
    rules += [R(10, "kümme"), R(11, "→→teist"), R(20, "←←kümmend[ →→]")]
    rules += [R(100, "←←sada[ →→]" if one_hundred else "sada[ →→]", ONE if one_hundred else None), R(200, "←←sada[ →→]")]
    rules += [R(1000, "←← tuhat[ →→]" if one_hundred else "tuhat[ →→]"), R(2000, "←← tuhat[ →→]")]
    for e, one, other, *_ in scales:
        rules += [R(10 ** e, f"←← {one}[ →→]" if one_scale else f"{one}[ →→]", SCALE if e == 6 else None),
                  R(2 * 10 ** e, f"←← {other}[ →→]")]
    return name, rules


def genitive():
    """The count before the last part of an ordinal or a part word, up to 999999: kahekümne, kolmesaja, tuhande."""
    rules = [R(i, w) for i, w in enumerate(GENITIVE) if i]
    rules += [R(10, "kümne"), R(11, "→→teistkümne"), R(20, "←←kümne[ →→]"), R(100, "saja[ →→]"), R(200, "←←saja[ →→]")]
    rules += [R(1000, "tuhande[ →→]"), R(2000, "←← tuhande[ →→]")]
    return "genitive", rules


def ordinal(name="ordinal", scales=SCALES):
    rules = [R(0, "nullis", ORD_ZERO)]
    rules += [R(i, w, ORDINAL if i == 1 else None) for i, w in enumerate(ORD_UNITS) if i]
    rules += [R(10, "kümnes"), R(11, "→%genitive→teistkümnes")]
    rules += [R(20, f"[←%genitive←kümne →%{name}→|←%genitive←kümnes]")]
    rules += [R(100, f"[saja →%{name}→|sajas]"), R(200, f"[←%genitive←saja →%{name}→|←%genitive←sajas]")]
    rules += [R(1000, f"[tuhande →%{name}→|tuhandes]"),
              R(2000, f"[←%genitive← tuhande →%{name}→|←%genitive← tuhandes]")]
    for e, _, _, gen, ordinal_word, _ in scales:
        rules += [R(10 ** e, f"[{gen} →%{name}→|{ordinal_word}]", ORD_RANGE if e == 6 else None),
                  R(2 * 10 ** e, f"[←%genitive← {gen} →%{name}→|←%genitive← {ordinal_word}]")]
    return name, rules


def ordinal_joined(name="ordinal-joined", ordinal_name="ordinal"):
    """The ordinal of a round count from 2 to 9 of thousands, millions or milliards as one word: kahetuhandes."""
    rules = [R(0, f"=%{ordinal_name}=")]
    scales = [(3, "tuhande", "tuhandes")] + [(e, gen, ordinal_word) for e, _, _, gen, ordinal_word, _ in SCALES[:2]]
    for e, gen, ordinal_word in scales:
        for count in range(2, 10):
            rules.append(R(count * 10 ** e, f"[{GENITIVE[count]} {gen} →%{ordinal_name}→|{GENITIVE[count]}{ordinal_word}]",
                           ORD_JOINED if (e, count) in ((3, 2), (6, 3)) else None))
        rules.append(R(10 ** (e + 1), f"=%{ordinal_name}="))
    return name, rules


def part_words(scales=SCALES) -> dict[int, str]:
    """The denominators that have a part word of one word, with the word: viiendik, kahekümnendik, kahetuhandik. The
    reader reads no part word of several words, so the writer has none for any other denominator."""
    words = {n: stem + "dik" for n, stem in PART_STEMS.items()}
    words.update({10: "kümnendik", 100: "sajandik"})
    words.update({10 + u: GENITIVE[u] + "teistkümnendik" for u in range(1, 10)})
    words.update({10 * t: GENITIVE[t] + "kümnendik" for t in range(2, 10)})
    words.update({100 * h: GENITIVE[h] + "sajandik" for h in range(2, 10)})
    for e, *_, word in [(3, 0, 0, 0, 0, "tuhandik")] + scales:
        words.update({k * 10 ** e: (GENITIVE[k] if k > 1 else "") + word for k in range(1, 10) if e < 12 or k == 1})
    return words


def part(name, suffix, scales=SCALES):
    """Each denominator of ``part_words`` has its word, with -ku for the partitive after a count above 1; the numbers
    between them have none."""
    words = part_words(scales)
    rules = [R(1, "=%no-part=")]
    keys = sorted(words)
    for k, n in enumerate(keys):
        rules.append(R(n, words[n] + suffix, PARTS if n == 3 else None))
        if k + 1 == len(keys) or keys[k + 1] > n + 1:
            rules.append(R(n + 1, "=%no-part="))
    return name, rules


def veerand(name, word):
    return name, [R(2, "=%no-part="), R(4, word), R(5, "=%no-part=")]


sets = [cardinal("cardinal", False, True), cardinal("cardinal-one", True, True), cardinal("cardinal-bare", False, False),
        genitive(), ordinal(), ordinal_joined(), part("part-one", ""), part("part-other", "ku"),
        veerand("veerand-one", "veerand"), veerand("veerand-other", "veerandit"), ("no-part", []),
        cardinal("cardinal-long", False, True, LONG), cardinal("cardinal-one-long", True, True, LONG),
        cardinal("cardinal-bare-long", False, False, LONG), ordinal("ordinal-long", LONG),
        ordinal_joined("ordinal-joined-long", "ordinal-long"),
        part("part-one-long", "", LONG), part("part-other-long", "ku", LONG)]


def ruleset_source(name):
    if name.endswith("-long"):
        return ruleset_source(name.removesuffix("-long")) + ". " + LONG_NOTE
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name.startswith("veerand"):
        return VEERAND + ". " + PART_NOTE
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE
    if name == "ordinal-joined":
        return ORD_JOINED
    if name in ("ordinal", "genitive"):
        return ORDINAL + ". " + SILVER_ORD + ". " + ORD_RANGE + ". " + ORD_ZERO
    if name == "cardinal-bare":
        return BARE + ". " + COMPOUND + ". " + SCALE
    return COMPOUND + ". " + SILVER_CARD + ". " + SCALE + (". " + ONE if name.endswith("one") else "")


def cardinal_form(scale):
    return {"variants": [{"ruleset": "cardinal" + scale, "reason": "standard"},
                         {"ruleset": "cardinal-one" + scale, "reason": "variant_spelling", "source": ONE},
                         {"ruleset": "cardinal-bare" + scale, "reason": "variant_spelling", "source": BARE}],
            "maximum": MAXIMUM}


def ordinal_form(scale):
    return {"variants": [{"ruleset": "ordinal" + scale, "reason": "standard"},
                         {"ruleset": "ordinal-joined" + scale, "reason": "variant_spelling", "source": ORD_JOINED}],
            "minimum": "0", "maximum": MAXIMUM}


block = {
    "source": JOINED + "; " + CLDR + ". The scale is short: 10^12 is «triljon» and 10^15 «kvadriljon» (EKI ühendsõnastik 2026, EKSS 2009).",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {"cardinal": {**cardinal_form(""), "scale": {"long": cardinal_form("-long")}},
              "ordinal": {**ordinal_form(""), "scale": {"long": ordinal_form("-long")}}},
    "decimal": {"word": "koma", "places": 3, "read": "digits", "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "üks {denominator}", "named": {},
                 "words": {"1/2": "pool", "3/2": "poolteist"},
                 "mixed_words": {"1/2": "{whole} ja pool"}, "mixed_words_below": "1" + "0" * 18,
                 "variant_words": {"3/2": ["üks ja pool"]},
                 "denominator": "{cardinal}", "by_count": [{"count": "1", "ruleset": "part-one"},
                                                           {"count": r"\d+", "ruleset": "part-other"}],
                 "variant_by_count": [[{"count": "1", "ruleset": "veerand-one"},
                                       {"count": r"\d+", "ruleset": "veerand-other"}]],
                 "scale": {"long": {"by_count": [{"count": "1", "ruleset": "part-one-long"},
                                                 {"count": r"\d+", "ruleset": "part-other-long"}]}},
                 "source": FRACTION + ". " + PART_NOTE + ". " + HALVES},
}
splice(LEXICON, block, check="--check" in sys.argv)
