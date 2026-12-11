"""Write the writer block of fi (Finnish cardinals, ordinals, decimals and fractions, in the nominative).

usage: python scripts/writer_fi.py [fi] [--check]

A number below a thousand is one word: kaksikymmentäyksi, viisisataaviisi. A space follows the thousands when the
number goes on: kolmetuhatta neljäsataakuusikymmentä (Kotus); the variant writes one word: kolmetuhattakuusi. «miljoona» and
the larger scale words are separate words: kaksi miljoonaa. After a count above 1, «sata», «tuhat» and the scale words
take the partitive: kaksisataa, kaksituhatta, kaksi miljoonaa (Kotus). An ordinal marks each part: neljäskymmeneskuudes,
sadaskolmaskymmeneskolmas; 1 and 2 are «ensimmäinen» and «toinen», and inside a number the variant gives «yhdes» and
«kahdes». A fraction is the cardinal and a part word in -osa, in the partitive after a count above 1: kaksi kolmasosaa.
A decimal reads the decimals after «pilkku».
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/fi.json"
PAPERS = "Papers/Languages/Uralic/Finnish/"
SOURCES = "knowledge/wiki/audits/numtag/lang-ports/uralic-turkic/sources/"
CLDR = "CLDR RBNF fi (common/rbnf/fi.xml, unicode-org/cldr c0b65ae; scripts/cldr/fi.xml)"
KOTUS = ("Kotus, Kielitoimiston ohjepankki, «{}» (kielitoimistonohjepankki.fi/ohje/{}/; " + PAPERS + "kotus_{}.html), "
         "section «{}»; the web page has no page numbers")
PERUS = "luvut-ja-numerot-peruslukujen-taivuttaminen"
JARJ = "luvut-ja-numerot-jarjestysluvut"
KOTUS_PERUS = lambda section: KOTUS.format("Luvut ja numerot: peruslukujen taivuttaminen", PERUS, PERUS, section)
KOTUS_JARJ = lambda section: KOTUS.format("Luvut ja numerot: järjestysluvut", JARJ, JARJ, section)
WIKT = "English Wiktionary, entry «{0}», Finnish section (" + SOURCES + "wikt-fi-{0}.wikitext)"
WIKIPEDIA = "English Wikipedia, «Finnish numerals» (" + SOURCES + "wikipedia-Finnish_numerals.rendered.txt), line {}"

PITKAT = "luvut-ja-numerot-pitkat-luvut-aaneen-luettaessa"
KOTUS_PITKAT = KOTUS.format("Luvut ja numerot: pitkät luvut ääneen luettaessa", PITKAT, PITKAT, "Koko ohje")
MURTO = "luvut-ja-numerot-murtoluvut"
DESIM = "luvut-ja-numerot-desimaaliluvut"

SOLID = (KOTUS_PERUS("Tiesitkö? Viisikolmatta") + ": \"kaksikymmentä ('2 × 10') viisisataa ('5 × 100')\", "
         "\"kaksikymmentäkuusi (26) viisisataaviisi (505)\"; " + KOTUS_PERUS("Esimerkkejä peruslukujen "
         "taivutusmuodoista") + ": \"3 000:ta (kolmeatuhatta)\", \"125:tä (sataakahtakymmentäviittätoista)\"; "
         + WIKIPEDIA.format(243) + ": \"3721 is kolme-tuhatta-seitsemän-sataa-kaksi-kymmentä-yksi (actually written "
         "as one long word with no dashes in between)\"; " + KOTUS_PITKAT + ": \"3 006:ta [kolmeatuhattakuutta]\"; " + CLDR + ", %spellout-cardinal \"20: <<­kymmentä[­>>];\", "
         "\"100: sata[­>>];\", \"200: <<­sataa[­>>];\", \"1000: tuhat[­>>];\", \"2000: <<­tuhatta[­>>];\". The soft "
         "hyphens of CLDR are not written")
SPLIT = (KOTUS_PITKAT + ": \"29 153:een kahteenkymmeneenyhdeksääntuhanteen sataanviiteenkymmeneenkolmeen ~ "
         "kaksikymmentäyhdeksäntuhatta sataviisikymmentäkolmeen\", \"3 460:ssä [kolmessatuhannessa "
         "neljässäsadassakuudessakymmenessä ~ kolmetuhatta neljäsataakuudessakymmenessä]\", \"3 400. [kolmastuhannes "
         "neljässadas]\"; " + KOTUS_PERUS("Miten taivutuspääte merkitään peruslukuun?") + ": \"8 564:stä = kahdeksastatuhannesta "
         "viidestäsadastakuudestakymmenestäneljästä\"; " + WIKIPEDIA.format(247) + ": \"Long numbers (like 32534756) "
         "are separated in three-digit sections with spaces beginning from the end of the number (for example 32 534 "
         "756). Writing it with letters follows the same spacing\". A space follows the thousands when the number goes on; the variant writes "
         "the number as one word")
TEENS = (KOTUS_PERUS("Tiesitkö? Viisikolmatta") + ": \"Luvut 11–19 ovat poikkeus. Sana -toista viittaa siihen, että "
         "ollaan toisella kymmenluvulla: kaksitoista kahdeksantoista\"; " + CLDR + ", %spellout-cardinal \"11: >>toista;\"")
SCALE = (WIKIPEDIA.format(247) + ": \"in numbers over one million, miljoona \\\"million\\\" is written separately\", "
         "\"kolme-kymmentä-kaksi miljoonaa viisi-sataa-kolme-kymmentä-neljä-tuhatta seitsemän-sataa-viisi-kymmentä-kuusi\"; "
         + KOTUS_PERUS("Milloin taivutuspääte merkitään peruslukuun?") + ": \"19 miljoonalla [yhdeksällätoista]\"; "
         + CLDR + ", %spellout-cardinal \"1000000: << miljoona[ >>];\", \"2000000: << miljoonaa[ >>];\", "
         "\"1000000000: << miljardi[ >>];\", \"2000000000: << miljardia[ >>];\", \"1000000000000: << biljoona[ >>];\", "
         "\"2000000000000: << biljoonaa[ >>];\": a scale word has its count, «yksi miljoona». " + WIKT.format("miljardi")
         + ": \"billion (short scale), milliard (long scale), 10^9\". CLDR has no word for 10^15 and reads it «tuhat "
         "biljoonaa»; the reader does not read «biljardi»")
NEGATIVE = (CLDR + ", %spellout-cardinal \"-x: miinus >>;\", %spellout-ordinal \"-x: miinus >>;\"; "
            + WIKT.format("miinus") + ": \"minus\"")
ORDINAL = (KOTUS_JARJ("Järjestysluvun tunnus") + ": \"Järjestysluvun merkkinä eli tunnuksena on perusmuodossa -s "
           "(kolmas, seitsemäs)\", \"Moniosaisissa järjestysluvuissa tunnus toistuu periaatteessa luvun kaikissa "
           "osissa\", \"viideskymmenesviides\", \"Luvuissa, joiden lopussa on -toista (11–19), järjestysluvun tunnus on "
           "vain ensimmäisessä osassa: viidestoista\"; " + KOTUS_JARJ("Järjestysluku numeroin: merkintätavat")
           + ": \"2. [toinen]\", \"46. [neljäskymmeneskuudes]\", \"133. [sadaskolmaskymmeneskolmas]\", \"4:s [neljäs]\", "
           "\"13:s [kolmastoista]\", \"11:s. [yhdestoista]\", \"1:nen [ensimmäinen]\"; " + KOTUS_JARJ("Ensimmäinen ja "
           "yhdes, toinen ja kahdes") + ": \"Peruslukuja yksi ja kaksi vastaavat järjestysluvut ensimmäinen ja toinen. "
           "Järjestyslukumuotoja yhdes ja kahdes käytetään varsinkin luvuissa yhdestoista ja kahdestoista, "
           "kahdeskymmenes, kahdessadas jne.\"; " + KOTUS_JARJ("Tiesitkö? Sadas ja sadannes") + ": \"sadas taas on "
           "järjestysluku\"; " + KOTUS_PITKAT + ": \"3 400. [kolmastuhannes neljässadas]\", \"548. "
           "[viidessadasneljäskymmeneskahdeksas ~ viisisataaneljäkymmentäkahdeksas]\"; " + WIKT.format("tuhannes") + ": \"thousandth\"; " + CLDR + ", %spellout-ordinal \"0: "
           "nollas;\" to \"10: kymmenes;\", \"20: <%%spellout-ordinal-larger<­kymmenes[­>>];\", \"100: sadas[­>>];\", "
           "\"1000: tuhannes[­>>];\", \"1000000: miljoonas[­>>];\", \"1000000000: miljardis[­>>];\", "
           "\"1000000000000: biljoonas[ >>];\", %%spellout-ordinal-larger \"2: kahdes;\". " + WIKIPEDIA.format(461)
           + ": \"kolmas-kymmenes-kahdes miljoonas viides-sadas-kolmas-kymmenes-neljäs-tuhannes "
           "seitsemäs-sadas-viides-kymmenes-kuudes\": a space after «miljoonas», where CLDR has none. SILVER: «nollas», "
           "«miljardis» and «biljoonas» follow CLDR only")
ORD_21 = (KOTUS_JARJ("Ensimmäinen ja yhdes, toinen ja kahdes") + ": \"yhdes ja kahdes esiintyvät joskus "
          "yhdyssanan jälkiosana, esim. kahdeskymmenesyhdes, kolmaskymmeneskahdes, mutta tavallisempia ovat kuitenkin "
          "vaihtoehdot kahdeskymmenesensimmäinen, kolmaskymmenestoinen\"; " + WIKIPEDIA.format("417-435")
          + ": \"kahdeskymmenesensimmäinen\", \"Also kahdeskymmenesyhdes\"")
DECIMAL = (KOTUS.format("Luvut ja numerot: desimaaliluvut", DESIM, DESIM, "Koko ohje") + ": \"Puolueen "
           "kannatusprosentti laski 18,4:ään. [kahdeksaantoista pilkku neljään]\"; " + CLDR + ", %spellout-cardinal \"x.x: << pilkku >>;\": the decimal word «pilkku», then each decimal digit; "
           + WIKT.format("pilkku") + ", sense 3: \"(mathematics) dot (symbol , used for separating the fractional part "
           "of a decimal number from the whole part)\". The writer has no reading of the decimals as one number: no saved "
           "text prints it, and the reader does not read «kaksitoista pilkku kolmesataaneljäkymmentäviisi» as 12.345")
FRACTION = (KOTUS.format("Luvut ja numerot: murtoluvut", MURTO, MURTO, "Ohje lyhyesti") + ": \"Murtoluku ½ "
            "luetaan tavallisesti sanana puoli. Muiden murtolukujen lopussa on -nnes, tai ne ilmaistaan osa-loppuisina "
            "yhdyssanoina:\", \"kolme neljännestä ~ kolme neljäsosaa\"; " + KOTUS.format("Luvut ja numerot: murtoluvut",
            MURTO, MURTO, "Koko ohje") + ": \"(kolmasosa, kuudesosa)\", \"viidennes viidesosa\"; " + KOTUS.format(
            "Luvut ja numerot: murtoluvut", MURTO, MURTO, "Murtolukujen taivuttaminen") + ": \"1/5:aan [yhteen "
            "viidesosaan ~ yhteen viidenteenosaan]\"; " + KOTUS.format("Luvut ja numerot: "
            "desimaaliluvut", DESIM, DESIM, "Koko ohje") + ": \"sekunnin kymmenesosat ja sadasosat\". The writer "
            "writes the -osa words only; the -nnes words are not written. " + WIKT.format("kolmasosa") + ": \"one-third (third part)\", {{fi-p|kolmas-osa}}; " + WIKT.format("neljäsosa")
            + ": \"quarter, fourth, one-fourth (fourth part of something)\", {{fi-p|neljäs-osa}}: the part word is the "
            "ordinal stem and «osa». " + KOTUS_PERUS("Milloin taivutuspääte merkitään peruslukuun?") + ": \"Kun numero "
            "taipuu partitiivissa, sijapääte merkitään näkyviin. Sijapäätteellä on tällaisessa tapauksessa ratkaiseva "
            "merkitystä erottava tehtävä, sillä myös perusmuodossa olevaa numeroa seuraava sana tulee partitiiviin\": "
            "after a count in the nominative the next word is in the partitive, «kaksi kolmasosaa». "
            + WIKT.format("puoli") + ": \"half (consisting of a half; such that two of them make one whole)\". SILVER: "
            "«seitsemäsosa», «kahdeksasosa», «yhdeksäsosa» and «tuhannesosa» follow the pattern of «kolmasosa»; no saved "
            "text prints them")
PART_NOTE = ("A denominator has a word from 3 to 10, for 100 and for 1000. The writer has no rule for any other "
             "denominator and raises UnsupportedFormError, as a compound part word does not read back (\"yksi "
             "yhdestoistaosa\" reads as the cardinal 1). 1/2 is «puoli»; the reader reads «yksi puoli» as two numbers, "
             "so the writer has no other count of «puoli»")

UNITS = ("nolla", "yksi", "kaksi", "kolme", "neljä", "viisi", "kuusi", "seitsemän", "kahdeksan", "yhdeksän")
# 10^exponent, the word after 1, the partitive after a larger count, the ordinal
SCALES = [(6, "miljoona", "miljoonaa", "miljoonas"), (9, "miljardi", "miljardia", "miljardis"),
          (12, "biljoona", "biljoonaa", "biljoonas")]
ORD_UNITS = ("nollas", "ensimmäinen", "toinen", "kolmas", "neljäs", "viides", "kuudes", "seitsemäs", "kahdeksas",
             "yhdeksäs")
STEMS = ("", "", "", "kolmas", "neljäs", "viides", "kuudes", "seitsemäs", "kahdeksas", "yhdeksäs")


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(split):
    gap = " " if split else ""
    rules = [R("-x", "miinus →→", NEGATIVE)]
    rules += [R(i, w, (SPLIT if split else SOLID) if i == 1 else None) for i, w in enumerate(UNITS)]
    rules += [R(10, "kymmenen"), R(11, "→→toista", TEENS)]
    rules += [R(20, "←←kymmentä[→→]"), R(100, "sata[→→]"), R(200, "←←sataa[→→]")]
    rules += [R(1000, f"tuhat[{gap}→→]"), R(2000, f"←←tuhatta[{gap}→→]")]
    for e, one, other, _ in SCALES:
        rules += [R(10 ** e, f"←← {one}[ →→]", SCALE if e == 6 else None), R(2 * 10 ** e, f"←← {other}[ →→]")]
    return "cardinal" + ("-split" if split else ""), rules


def ordinal(name, tail, split):
    """``tail`` is the rule set of the part after a larger part, ``split`` puts a space after the thousands."""
    gap = " " if split else ""
    rest = f"→%{tail}→"
    larger = "←%ordinal-larger←"
    rules = [R("-x", f"miinus →%{name}→", NEGATIVE)]
    rules += [R(i, w, ORDINAL if i == 0 else None) for i, w in enumerate(ORD_UNITS)]
    if name != tail:
        return name, rules[:4] + [R(3, f"=%{tail}=")]
    if name.endswith("-tail"):
        rules[2:4] = [R(1, "yhdes", ORD_21), R(2, "kahdes")]
    rules += [R(10, "kymmenes"), R(11, "yhdestoista"), R(12, "kahdestoista"), R(13, "→→toista")]
    rules += [R(20, f"{larger}kymmenes[{rest}]"), R(100, f"sadas[{rest}]"), R(200, f"{larger}sadas[{rest}]")]
    rules += [R(1000, f"tuhannes[{gap}{rest}]"), R(2000, f"{larger}tuhannes[{gap}{rest}]")]
    for e, _, _, word in SCALES:
        rules += [R(10 ** e, f"{word}[ {rest}]"), R(2 * 10 ** e, f"{larger} {word}[ {rest}]")]
    return name, rules


def ordinal_larger():
    """The count of a larger ordinal part, which ends in «yhdes» or «kahdes»: kahdessadas, kolmaskymmeneskahdes miljoonas."""
    return "ordinal-larger", [R(2, "=%ordinal-tail=")]


def part(category):
    word = "osa" if category == "one" else "osaa"
    rules = [R(v, STEMS[v] + word) for v in range(3, 10)] + [R(10, "kymmenes" + word), R(100, "sadas" + word),
                                                            R(1000, "tuhannes" + word)]
    rules += [R(b, "=%no-part=") for b in (2, 11, 101, 1001)]
    return f"part-{category}", sorted(rules, key=lambda rule: int(rule["value"]))


sets = [cardinal(False), cardinal(True), ordinal("ordinal", "ordinal", False),
        ordinal("ordinal-split", "ordinal-split", True), ordinal("ordinal-yhdes", "ordinal-tail", False),
        ordinal("ordinal-tail", "ordinal-tail", False), ordinal_larger(), part("one"), part("other"), ("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return "A rule set with no rule: a denominator that has no word raises. " + PART_NOTE
    if name.startswith("part"):
        return FRACTION + ". " + PART_NOTE
    if name.startswith("ordinal"):
        return ORDINAL + (". " + ORD_21 if name in ("ordinal-yhdes", "ordinal-tail") else "") + (
            ". " + SPLIT if name.endswith("-split") else "")
    return (SPLIT if name.endswith("-split") else SOLID) + ". " + TEENS + ". " + SCALE


maximum = "9" * 18
block = {
    "source": KOTUS_PERUS("Koko ohje") + "; " + KOTUS_JARJ("Koko ohje") + "; " + CLDR + ". Finnish counts in the long "
              "scale: «miljardi» for 10^9, «biljoona» for 10^12.",
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal-split", "reason": "standard"},
                                  {"ruleset": "cardinal", "reason": "variant_spelling", "source": SOLID}],
                     "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal-split", "reason": "standard"},
                                 {"ruleset": "ordinal", "reason": "variant_spelling", "source": SOLID},
                                 {"ruleset": "ordinal-yhdes", "reason": "variant_spelling", "source": ORD_21}],
                    "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "pilkku", "places": 3, "read": "digits", "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "yksi {denominator}", "named": {}, "words": {"1/2": "puoli"},
                 "denominator": "{cardinal}", "by_count": [{"count": "1", "ruleset": "part-one"},
                                                           {"count": r"\d+", "ruleset": "part-other"}],
                 "source": FRACTION + ". " + PART_NOTE},
}
splice(LEXICON, block, check="--check" in sys.argv)
