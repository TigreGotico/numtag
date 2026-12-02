"""Write the writer block of an (cardinals) from the AAL orthography, as far as it names a form, and the forms of
the lexicon.

usage: python scripts/writer_an.py [--check]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/an.json"
AAL = "Academia Aragonesa de la Lengua, Ortografía de l'aragonés (Papers/Languages/Iberian/Aragonese/ortografia_aragones.pdf)"
AAL_74 = (AAL + ", 7.4: \"Los numeros comprendius entre lo zero y lo trenta: tres, once, decinueu, vintitrés\"; \"Los demás "
          "numeros s'escriben con mas d'una parola y sin guions: trenta y uno, ciento diez, cuaranta mil, mil cincocientos\"")
AAL_UNITS = AAL + ": \"cuaranta y cuatro trallos\" (7.4), \"Lo capítol siete\" (p. 52), \"de 8 (de ueito)\" (2.6), \"uitanta\" (1.2), \"vintiun\" (3.4)"
SILVER = ("SILVER: no saved source names this form; the lexicon entry cites Omniglot, \"Numbers in Aragonese\", or "
          "Wikipedia (an), \"Cardinals en aragonés\"")
STEMS = (AAL + ", 7.4 (PDF p. 19): \"oncecientos, docecientos, trececientos, catorcecientos, quincecientos y sececientos\", "
         "which imply the stems doce, trece, catorce and quince (PARTIAL: no bare numeral is quoted); quince is also in Omniglot")
OMNIGLOT = ("Omniglot, \"Numbers in Aragonese\" (learner tier) is the only source of deciueito (18), decisiete (17), "
            "sixanta (60), novanta (90) and the hundreds docientos to noucientos")
SILVER_FEMININE = "SILVER: the feminine ends in -as, as in \"una\" (lexicon entry docientas); no saved source writes it"

UNITS = ("zero uno dos tres cuatro cinco seis siete ueito nueu diez once doce trece catorce quince deciséis decisiete "
         "deciueito decinueu vinte vintiuno vintidós vintitrés vinticuatro vinticinco vintiséis vintisiete vintiueito "
         "vintinueu").split()
TENS = "trenta cuaranta cincuanta sixanta setanta uitanta novanta".split()
HUNDREDS = "docientos trecientos cuatrocientos cincocientos seicientos sietecientos uitcientos noucientos".split()

lex = json.loads(LEXICON.read_text(encoding="utf-8"))
SCALES = {e["rank"]: e["word"] for e in lex["entries"] if e.get("role") == "scale_noun" and e["word"].endswith("ón")}
TOP = next(k for k in range(1, 100) if k + 1 not in SCALES)


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(name, gender):
    """%numbering reads a bare number ("uno"), %cardinal-m and %cardinal-f a number before a noun."""
    units = UNITS[:]
    if gender == "m":
        units[1], units[21] = "un", "vintiun"
    elif gender == "f":
        units[1], units[21] = "una", "vintiuna"
    hundreds = HUNDREDS if gender != "f" else [w[:-2] + "as" for w in HUNDREDS]
    before_mil = "%cardinal-f" if gender == "f" else "%cardinal-m"
    rules = [R("-x", "menos →→")] + [R(i, w) for i, w in enumerate(units)]
    rules += [R(30 + 10 * i, f"{w}[ y →→]") for i, w in enumerate(TENS)]
    rules += [R(100, "cient"), R(101, "ciento →→")]
    rules += [R(200 + 100 * i, f"{w}[ →→]") for i, w in enumerate(hundreds)]
    rules += [R(1000, "mil[ →→]"), R(2000, f"←{before_mil}← mil[ →→]")]
    for rank in range(1, TOP + 1):
        word = SCALES[rank]
        rules += [R(10 ** (6 * rank), f"un {word}[ →→]"),
                  R(2 * 10 ** (6 * rank), f"←%cardinal-m← {word[:-2]}ons[ →→]")]
    return name, rules


UNO = ("AAL 7.4 writes \"trenta y uno\", so a bare number ends in \"uno\"; before a noun the numeral is \"un\" "
       "(lexicon entries un, una, vintiun: AAL 3.4 \"vintiun\"). SILVER: \"un\" before a noun, \"una\" and \"vintiuna\" are "
       "lexicon entries with no quoted usage")
sets = [cardinal("numbering", None), cardinal("cardinal-m", "m"), cardinal("cardinal-f", "f")]
SOURCES = {
    "numbering": AAL_74 + ". " + AAL_UNITS + ". " + UNO + ". The tens, hundreds and teens follow the lexicon: AAL "
                 "1.2.17 lists \"cient\" among the apocopated forms, so a bare 100 is \"cient\" and 101 to 199 are "
                 "\"ciento\" and the rest (\"ciento diez\", 7.4). No joiner stands after a hundred or between two "
                 "groups, and \"y\" joins a ten and a unit from 31 (\"trenta y uno\"). The count before \"mil\" is "
                 "the masculine form, and the scale nouns are the lexicon's long scale: \"millón\", \"billón\", "
                 "\"trillón\", plural \"-ons\" (AAL: \"35 millons\"), so 10^9 is \"mil millons\". " + STEMS + ". " + OMNIGLOT + ". " + SILVER,
    "cardinal-m": AAL_74 + ". " + UNO + ". " + STEMS + ". " + OMNIGLOT + ". " + SILVER,
    "cardinal-f": AAL_74 + ". " + SILVER_FEMININE + ". " + OMNIGLOT + ". The count before \"mil\" takes the feminine, as in Spanish (SILVER) "
                  "and the count before a scale noun is masculine, as the noun is",
}
maximum = "9" * (6 * TOP + 6)
forms = {"cardinal": {"variants": [{"ruleset": "numbering", "reason": "standard"}],
                      "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"}],
                                 "feminine": [{"ruleset": "cardinal-f", "reason": "standard"}]},
                      "maximum": maximum}}
block = {
    "source": AAL + ", 7.4 and the forms of this lexicon. The block spells the cardinals in the long scale: the "
              "scale nouns of this lexicon, 10^(6 × rank), and a count up to 999999 before each.",
    "rulesets": {name: {"source": SOURCES[name], "rules": rules} for name, rules in sets},
    "forms": forms,
    "decimal": {"word": "coma", "places": 3, "read": "digits",
                "source": AAL + ", 8.2: \"Tamién se fa servir la coma en expresions numericas ta deseparar los decimals "
                          "d'os enters\". SILVER: each decimal digit is read on its own"},
}
splice(LEXICON, block, check="--check" in sys.argv)
