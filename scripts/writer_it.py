"""Write the writer block of it from CLDR RBNF it, the scale words of the lexicon and the Accademia della Crusca.

usage: python scripts/writer_it.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/it.json"
CLDR = "CLDR RBNF it (common/rbnf/it.xml as shipped in unicode-rbnf 2.5.1)"
CRUSCA_108 = ("Accademia della Crusca, consulenza 1077: \"108: centootto, meno bene centotto\", and \"101: centouno "
              "o, ormai abbastanza raro, centuno\"; Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», ex. 29: "
              "\"centootto [raramente centotto]\"")
ONP = "ovos-number-parser 0.31.5a2 numbers_it.py"
CRUSCA_1077 = "Accademia della Crusca, consulenza 1077"
TRECCANI_FRAZIONARI = ("Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», § 2.3 Frazionari: \"formati da un "
                       "aggettivo numerale cardinale e da un ordinale (un terzo, due quinti, quattro decimi, ecc.)\"")
TRECCANI_ORDINALE = ("Vocabolario Treccani, «ordinale»: the joined form \"è pressoché l'unico per alcuni ordinali per i "
                     "quali l'altro tipo sarebbe sentito come poco eufonico: centesimo decimo, millesimo primo, millesimo "
                     "secondo, millesimo decimo, millesimo undecimo o undicesimo, ecc. (in questi casi la grafia staccata "
                     "è preferita)\". The writer splits these cases only: a round hundred and 10, and \"mille\" and 1, 2, "
                     "10 or 11")
TRECCANI_TRE = ("Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali»: \"I composti di tre vanno accentati\", so a "
                "compound that ends in three ends in \"tré\": \"milletré\", \"duemilatré\"")
CRUSCA_COUNT = (CRUSCA_1077 + ": \"21.000: ventunomila o ventunmila: entrambe le forme vanno bene\", the full form "
                "first; Enciclopedia dell'Italiano (Treccani, 2010-11), «numerali», ex. 24-25: in a compound «uno» "
                "\"può essere apocopato\", so the apocope is optional and the full form is the unmarked one: "
                "\"ventunomila\", \"ventuno milioni\"")

UNITS = ("zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici "
         "sedici diciassette diciotto diciannove").split()
TENS = [("vent", "i"), ("trent", "a"), ("quarant", "a"), ("cinquant", "a"), ("sessant", "a"), ("settant", "a"),
        ("ottant", "a"), ("novant", "a")]
ORDINALS = "zeresimo primo secondo terzo quarto quinto sesto settimo ottavo nono decimo".split()
ORD_TAIL = {1: "unesimo", 2: "duesimo", 3: "treesimo", 4: "quattresimo", 5: "cinquesimo", 6: "seiesimo",
            7: "settesimo", 8: "ottesimo", 9: "novesimo"}
# 10^exponent, singular, plural: the long scale of CLDR it and the scale_noun entries of the lexicon.
SCALES = [(6, "milione", "milioni"), (9, "miliardo", "miliardi"), (12, "bilione", "bilioni"),
          (15, "biliardo", "biliardi"), (18, "trilione", "trilioni"), (24, "quadrilione", "quadrilioni")]


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def tail(name, vowel, one, three, base, cento):
    """The units after a tens stem or "cent": the stem vowel drops before "uno" and "otto" ("ventuno").
    ``cento`` is what "cent" keeps before "uno" and before "ottanta": "o" or ""."""
    rules = [R(0, vowel), R(1, cento[0] * (vowel == "o") + one), R(2, f"{vowel}=%{base}="), R(3, vowel + three),
             R(4, f"{vowel}=%{base}=")]
    if vowel == "o":  # after "cento": "centootto" (Crusca), "centottanta"
        rules += [R(80, f"{cento[1]}=%{base}="), R(90, f"o=%{base}=")]
    else:
        rules += [R(8, f"=%{base}="), R(9, f"{vowel}=%{base}=")]
    return name, rules


def cardinal(name, one, three="tré", cento=("o", ""), count="count-mila", mille_e=False):
    """A cardinal rule set and its tails. ``one`` is "uno", "un" or "una"; "tre" loses its accent before "mila".
    ``count`` names the rule set of the count before "mila"; ``mille_e`` writes "mille e" before 1 to 99 and 100."""
    sets = [tail(f"{name}-{v}", v, one, three, name, cento) for v in "iao"]
    rules = [R("-x", "meno →→")] + [R(i, w) for i, w in enumerate(UNITS)]
    rules[2] = R(1, one)
    rules += [R(20 + 10 * i, f"{stem}→%{name}-{v}→") for i, (stem, v) in enumerate(TENS)]
    rules += [R(100, f"cent→%{name}-o→", CRUSCA_108), R(200, f"←%{name}←cent→%{name}-o→")]
    if three == "tré":
        rules += [R(1000, f"mille[→%{name}-rest→]"), R(2000, f"←%{count}←mila[→%{name}-rest→]")]
        if mille_e:
            rules[-1:-1] = [R(1001, "mille e →→"), R(1100, "mille e cento"), R(1101, f"mille→%{name}-rest→")]
        sets.append((f"{name}-rest", [R(1, f"=%{name}="), R(3, "tré", TRECCANI_TRE), R(4, f"=%{name}=")]))
    for exponent, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"un {singular}[ →→]"),
                  R(2 * 10 ** exponent, f"←%numbering← {plural}[ →→]", CRUSCA_COUNT)]
    return [(name, rules)] + sets


def ordinal(name, e, one_word=False, elide=False):
    """An ordinal rule set and its tails, with the ending ``e``: "o" (masculine) or "a" (feminine).
    ``one_word`` writes 1001 as one word; ``elide`` drops the "o" of "cento" before "ottesimo"."""
    def esim(word):
        return word[:-1] + e
    rules = [R("-x", "meno →→")] + [R(i, esim(w)) for i, w in enumerate(ORDINALS)]
    rules += [R(10 + i, esim(f"{w[:-1]}esimo")) for i, w in enumerate(UNITS[10:]) if i]
    rules += [R(20 + 10 * i, f"{stem}→%{name}-{v}→") for i, (stem, v) in enumerate(TENS)]
    cento = f"{name}-cento" if elide else f"{name}-o"
    rules += [R(100, f"cent→%{cento}→"), R(200, f"←%cardinal-m←cent→%{cento}→"),
              R(1000, f"mill→%{name}-mille→"), R(2000, f"←%count-mila←mil→%{name}-mila→")]
    for exponent, singular, _ in SCALES:
        stem, joined = singular[:-1], f"{name}-scale" if singular.endswith("e") else f"{name}-o"
        rules += [R(10 ** exponent, f"{stem}→%{joined}→"), R(2 * 10 ** exponent, f"←%count-mila←{stem}→%{joined}→")]
    sets = [(name, rules)]
    for v in "iao":
        tails = [R(0, esim("esimo"))] + [R(n, (v if n != 1 and (n != 8 or v == "o") else "") + esim(w)) for n, w in ORD_TAIL.items()]
        tails += [R(10, f"{esim('esimo')} {esim('decimo')}", TRECCANI_ORDINALE), R(11, f"o=%{name}=")] if v == "o" else []
        if v == "o":  # after "cent": "centottantesimo"
            tails += [R(80, f"=%{name}="), R(90, f"o=%{name}=")]
        sets.append((f"{name}-{v}", tails))
    if elide:  # after "cent": "centottesimo"
        sets.append((f"{name}-cento", [R(8, esim("ottesimo")) if r["value"] == "8" else r for r in dict(sets)[f"{name}-o"]]))
    # after "mill": "millesimo", "milleunesimo"; after "mil" of a count of thousands: "duemillesimo", "duemilaunesimo"
    first = R(1, "e" + esim("unesimo")) if one_word else R(1, f"{esim('esimo')} {esim('primo')}", TRECCANI_ORDINALE)
    split = [first, R(2, f"{esim('esimo')} {esim('secondo')}"),
             R(3, "e=%" + name + "-unit="), R(10, f"{esim('esimo')} {esim('decimo')}"),
             R(11, f"{esim('esimo')} {esim('undicesimo')}"), R(12, "e=%" + name + "-unit=")]
    sets.append((f"{name}-mille", [R(0, esim("esimo"))] + split))
    sets.append((f"{name}-scale", [R(0, esim("esimo")), R(1, "e=%" + name + "-unit=")]))
    sets.append((f"{name}-mila", [R(0, esim("lesimo")), R(1, "a=%" + name + "-unit=")]))
    sets.append((f"{name}-unit", [R(n, esim(w)) for n, w in ORD_TAIL.items()] + [R(10, f"=%{name}=")]))
    return sets


sets = (cardinal("numbering", "uno") + cardinal("cardinal-m", "un") + [("cardinal-f", [R("-x", "meno →→"), R(0, "zero"), R(1, "una"), R(2, "=%numbering=")])]
        + cardinal("count-mila", "uno", three="tre") + ordinal("ordinal-m", "o") + ordinal("ordinal-f", "a"))
# second spellings of the cardinal, the most usual first
sets += (cardinal("numbering-centoottanta", "uno", cento=("o", "o"))
         + cardinal("numbering-ventunmila", "uno", count="count-mila-un") + cardinal("count-mila-un", "un", three="tre")
         + cardinal("numbering-mille-e", "uno", mille_e=True) + cardinal("numbering-centuno", "uno", cento=("", ""))
         + ordinal("ordinal-m-milleunesimo", "o", one_word=True) + ordinal("ordinal-f-milleunesima", "a", one_word=True)
         + ordinal("ordinal-m-centottesimo", "o", elide=True) + ordinal("ordinal-f-centottesima", "a", elide=True))
SECOND = ("numbering-centoottanta", "numbering-ventunmila", "numbering-mille-e", "numbering-centuno")
CRUSCA_FILE = CRUSCA_1077 + " (Papers: Languages/Romance/Italian/numerals/crusca_numeri_in_lettere_1077.txt)"
TRECCANI_MILLE = ("Treccani, Vocabolario, «mille» (Papers: Languages/Romance/Italian/numerals/treccani_vocabolario_mille.txt): "
                  "\"milleuno, milledue... millecento (o mille e uno, mille e due, mille e cento), millecentouno\"")
# 11th has two more spellings; each set follows ordinal-m apart from 11
ELEVENTH = ("decimoprimo", "undecimo")
sets += [(f"ordinal-m-{word}", [R("-x", "meno →→"), R(0, "=%ordinal-m="), R(11, word), R(12, "=%ordinal-m=")]) for word in ELEVENTH]
TRECCANI_ORDINALE = ("Treccani, Vocabolario, ordinale (Papers: Languages/Romance/Italian/treccani_vocabolario_ordinale.html): "
                     "«decimo, undicesimo o undecimo o decimoprimo»; «Per singoli ordinali, esistono infine forme "
                     "latineggianti: undecimo, duodecimo, vigesimo».")
ORDINAL_M = [{"ruleset": "ordinal-m", "reason": "standard"}] + [
    {"ruleset": f"ordinal-m-{word}", "reason": "variant_spelling"} for word in ELEVENTH + ("milleunesimo", "centottesimo")]
SOURCES = {
    "numbering": CLDR + ", %spellout-numbering, with the scale words of this lexicon. " + CRUSCA_108,
    "cardinal-m": CLDR + ", %spellout-cardinal-masculine: \"un\" and \"ventun\" before a noun. The standalone form, "
                  "\"uno\" and \"ventuno\", is the numbering rule set (%spellout-numbering), the second spelling",
    "cardinal-f": CLDR + ", %spellout-cardinal-feminine, with \"una\" for a bare 1 only. " + CRUSCA_1077
                  + ": \"In passato era normale femminilizzare anche i composti di uno, mentre oggi questo è meno "
                  "comune\", so 21 is \"ventuno\"",
    "count-mila": CLDR + ", %%msc-no-final: the count before \"mila\" ends in \"tre\" with no accent (\"ventitremila\"). "
                  + CRUSCA_COUNT,
    "ordinal-m": CLDR + ", %spellout-ordinal-masculine (\"2000: ←%spellout-cardinal-masculine←mille→%%ordinal-esimo→\": "
                 "\"duemillesimo\"), with \"centoottesimo\" from the cardinal \"centootto\". " + CRUSCA_108,
    "ordinal-f": CLDR + ", %spellout-ordinal-feminine, with the changes of ordinal-m",
    **{f"ordinal-m-{word}": TRECCANI_ORDINALE for word in ELEVENTH},
    "numbering-centoottanta": CRUSCA_FILE + ": \"180: centottanta o centoottanta. In generale, l'elisione è poco comune "
                              "con uno, otto eundici (centoundici e non *centundici) e più frequente con ottanta.\" The "
                              "second spelling of \"cento\" and 80 to 89",
    "numbering-ventunmila": CRUSCA_FILE + ": \"21.000: ventunomila o ventunmila: entrambe le forme vanno bene.\" The "
                            "second spelling of a count of thousands that ends in one",
    "count-mila-un": CLDR + ", %%msc-no-final, with \"un\" for a last one (\"ventunmila\")",
    "numbering-mille-e": CRUSCA_FILE + ": \"1.001: milleuno o mille e uno.\", \"1.100: millecento o mille e cento.\"; "
                         + TRECCANI_MILLE + ". The second spelling of 1001 to 1100. SILVER: the forms between "
                         "\"mille e due\" and \"mille e cento\" follow the pattern; no saved source prints each one",
    "numbering-centuno": CRUSCA_FILE + ": \"101: centouno o, ormai abbastanza raro, centuno.\" The rare second spelling "
                         "of \"cento\" and one",
    "ordinal-m-milleunesimo": CRUSCA_FILE + ": \"1001: milleunesimo.\" The second spelling of the ordinal of 1001",
    "ordinal-f-milleunesima": "the feminine of ordinal-m-milleunesimo",
    "ordinal-m-centottesimo": CRUSCA_FILE + ": \"108: centootto, meno bene centotto\"; Enciclopedia dell'Italiano "
                              "(Treccani, 2010-11), «numerali», ex. 29: \"centootto [raramente centotto]\". The ordinal "
                              "of the rarer cardinal. en.wiktionary, centotto (Papers/Languages/Romance/Italian/wiktionary_en_centotto.html): \"Ordinal: centoottesimo, centottesimo\". SILVER: no saved grammar prints \"centottesimo\"",
    "ordinal-f-centottesima": "the feminine of ordinal-m-centottesimo",
}
rulesets = {name: {"source": SOURCES.get(name) or "a tail of " + SOURCES[name.rsplit("-", 1)[0]].split(",")[0],
                   "rules": rules} for name, rules in sets}
maximum = "9" * 30
block = {
    "source": CLDR + ". Italian counts in the long scale: \"miliardo\" for 10^9 and \"bilione\" for 10^12.",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "numbering", "reason": "standard"}]
                                 + [{"ruleset": name, "reason": "variant_spelling"} for name in SECOND],
                     "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"},
                                         {"ruleset": "numbering", "reason": "variant_spelling"}],
                                "feminine": [{"ruleset": "cardinal-f", "reason": "standard"}]},
                     "maximum": maximum},
        "ordinal": {"variants": ORDINAL_M,
                    "gender": {"masculine": ORDINAL_M,
                               "feminine": [{"ruleset": "ordinal-f", "reason": "standard"},
                                            {"ruleset": "ordinal-f-milleunesima", "reason": "variant_spelling"},
                                            {"ruleset": "ordinal-f-centottesima", "reason": "variant_spelling"}]},
                    "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "virgola", "places": 3, "variant_read": ["number"],
                "source": CLDR + ", %spellout-numbering x,x: \"←← virgola →→\", which reads each decimal digit, as "
                          + ONP + " does: the first spelling. SILVER: the decimals as one number (\"tre virgola "
                          "quattordici\"), the second spelling; no saved Italian source prints it."},
    "scientific": {"times": "per dieci elevato alla", "source": "Not checked against a grammar: the phrase of " + ONP + ", \"uno per dieci elevato alla sei\"."},
    "fraction": {"mixed": False, "limit": 10, "single": "un {denominator}", "plural": {"o": "i", "a": "e"},
                 "named": dict(zip(map(str, range(2, 11)), ["mezzo"] + ORDINALS[3:])),
                 "denominator": "{cardinal}esimi", "ruleset": "ordinal-m", "numerator": "cardinal-m",
                 "source": TRECCANI_FRAZIONARI + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
