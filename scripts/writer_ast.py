"""Write the writer block of ast (cardinals) from the Normes ortográfiques of the Academia de la Llingua
Asturiana, as far as it names a form, and the forms of the lexicon.

usage: python scripts/writer_ast.py [--check]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/ast.json"
ALLA = ("Academia de la Llingua Asturiana, Normes ortográfiques, 8.ª edición (Papers/Languages/Iberian/Asturian/"
        "Normes-Ortografiques-8a-edicion-FINAL-3.pdf), 2.7.1 (p. 80)")
ALLA_FORMS = (ALLA + ": 2.7.1.1 \"un ~ unu (una), dos, tres, cuatro, cinco, seis ~ seyes, siete, ocho, nueve\"; \"diez, once, "
              "doce ~ dolce, trece ~ trelce, catorce, quince, dieciséis ~ selce, diecisiete, dieciocho, diecinueve\"; "
              "\"venti, trenta, cuarenta, cincuenta, sesenta, setenta, ochenta, noventa\"; \"cien ~ cientu, doscientos -es, "
              "trescientos -es, cuatrocientos -es, quinientos -es ~ cincocientos -es, seiscientos -es, setecientos -es, "
              "ochocientos -es, novecientos -es\"; \"mil, millón\"")
ALLA_JOIN = (ALLA + ": 2.7.1.2 \"Les combinaciones de venti + unidá escríbense xuntes y ensin conxunción: ventiún, ventidós, "
             "ventitrés, venticuatro, venticinco, ventiséis, ventisiete, ventiocho\" (the index lists \"ventinueve: 2.7.1.2\"); "
             "\"les combinaciones d'otres decenes + unidá escríbense xebraes y con conxunción: trenta y un, trenta y dos, "
             "cuarenta y tres, cincuenta y cuatro, sesenta y cinco\"; 2.7.1.3 \"cientu un, cientu venti, mil doscientes, "
             "mil novecientos noventa y ocho\"; 2.7.1.4 \"dos mil, cinco mil, venti mil\"")
GRAMMAR = ("Academia de la Llingua Asturiana, Gramática de la llingua asturiana, 3.ª edición, 2001 (Papers/Languages/Iberian/"
           "Asturian/alla_gramatica_llingua_asturiana_3ed_2001.pdf)")
ALLA_GRAMMAR = (GRAMMAR + ": p. 127 \"0 cero\"; p. 128 \"1.000.000 un millón\", \"2.000.000 dos millones\", \"1.000.000.000.000 "
                "un billón\"; p. 129 \"Mentanto que la unidá un una estrema xéneru, cuando s'amiesta a una decena yá non, de "
                "manera que s'emplega siempre la mesma forma pa masculín y pa femenín. Exemplos: ventiún homes, ventiún "
                "muyeres, … trenta y un gües, trenta y un vaques\", so 21, 31 and 101 have one form in both genders and only "
                "the bare 1 has \"una\"; \"101 cientu un\"")
SILVER = ("SILVER: the Gramática prints no count before mil in the feminine, so \"doscientes mil\" and \"ventiún mil\" "
          "before mil follow the rule that the count agrees with the noun; the Gramática prints \"200.000 doscientos mil\" "
          "in the masculine only")

UNITS = ("cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete "
         "dieciocho diecinueve venti ventiún ventidós ventitrés venticuatro venticinco ventiséis ventisiete ventiocho "
         "ventinueve").split()
TENS = "trenta cuarenta cincuenta sesenta setenta ochenta noventa".split()
HUNDREDS = ("doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos").split()

lex = json.loads(LEXICON.read_text(encoding="utf-8"))
SCALES = {e["rank"]: e["word"] for e in lex["entries"] if e.get("role") == "scale_noun" and e["word"].endswith("ón")}
TOP = next(k for k in range(1, 100) if k + 1 not in SCALES)


def R(value, text):
    return {"value": str(value), "text": text + ";"}


def cardinal(name, feminine, alt=None, bare_una=False, tail=None):
    """The rule set `name`; with `alt`, the copy that differs from the rule set `alt` only in the bare 1.
    A feminine rule set has "una" only when `bare_una`; a rest after a ten, a hundred or mil reads the set `tail`."""
    units = UNITS[:]
    hundreds = HUNDREDS
    if feminine:
        units[1] = "una" if bare_una else "un"
        hundreds = [w[:-2] + "es" for w in HUNDREDS]
    before_mil = "%cardinal-f-tail" if feminine else "%cardinal-m"
    rules = [R("-x", "menos →→")] + [R(i, w) for i, w in enumerate(units)]
    rules += [R(30 + 10 * i, f"{w}[ y →→]") for i, w in enumerate(TENS)]
    rules += [R(100, "cien"), R(101, "cientu →→")]
    rules += [R(200 + 100 * i, f"{w}[ →→]") for i, w in enumerate(hundreds)]
    rules += [R(1000, "mil[ →→]"), R(2000, f"←{before_mil}← mil[ →→]")]
    for rank in range(1, TOP + 1):
        word = SCALES[rank]
        rules += [R(10 ** (6 * rank), f"un {word}[ →→]"),
                  R(2 * 10 ** (6 * rank), f"←%cardinal-m← {word[:-2]}ones[ →→]")]
    if tail:
        rules = [r if r["value"] == "-x" else {**r, "text": r["text"].replace("→→", f"→%{tail}→")} for r in rules]
    if alt:
        rules = [{**r, "text": r["text"].replace("→→", f"→%{alt}→")} for r in rules]
        for r in rules:
            if r["value"] == "1":
                r["text"] = "unu;"
    return name, rules


sets = [cardinal("cardinal-m", False), cardinal("cardinal-f", True, bare_una=True, tail="cardinal-f-tail"),
        cardinal("cardinal-f-tail", True), cardinal("cardinal-m-alt", False, "cardinal-m")]
SOURCES = {
    "cardinal-m": ALLA_FORMS + ". " + ALLA_JOIN + ". The scale nouns are the lexicon's long scale: \"millón\", "
                  "\"billón\", plural \"-ones\", so 10^9 is \"mil millones\". The count before a scale noun is "
                  "masculine, as the noun is. A bare number and a number before a masculine noun are the same form "
                  "(\"trenta y un\"). " + ALLA_GRAMMAR + ". " + SILVER,
    "cardinal-m-alt": ALLA + ", 2.7.1.1: \"un ~ unu (una)\": a second spelling of the bare 1. The Normes print no compound with "
                      "\"unu\" (\"ventiún\", \"trenta y un\"), so only the bare 1 takes it. The bare \"cientu\" is no second spelling "
                      "of 100: the reader keeps it bound, and the Normes (1.4.2.2) give it the value of a noun.",
    "cardinal-f-tail": "The feminine of \"cardinal-f\" with \"un\" for 1: " + ALLA_GRAMMAR + ".",
    "cardinal-f": ALLA_FORMS + " (\"-es\" ends the hundreds in the feminine: \"mil doscientes\"). " + ALLA_JOIN + ". " + ALLA_GRAMMAR + ". " + SILVER,
}
MASCULINE = [{"ruleset": "cardinal-m", "reason": "standard"}, {"ruleset": "cardinal-m-alt", "reason": "variant_spelling"}]
FEMININE = [{"ruleset": "cardinal-f", "reason": "standard"}]
maximum = "9" * (6 * TOP + 6)
forms = {"cardinal": {"variants": MASCULINE,
                      "gender": {"masculine": MASCULINE, "feminine": FEMININE},
                      "maximum": maximum}}
block = {
    "source": ALLA + ", and the forms of this lexicon. The block spells the cardinals in the long scale: the scale "
              "nouns of this lexicon, 10^(6 × rank), and a count up to 999999 before each.",
    "rulesets": {name: {"source": SOURCES[name], "rules": rules} for name, rules in sets},
    "forms": forms,
    "decimal": {"word": "con", "places": 3, "read": "digits",
                "source": GRAMMAR + ", p. 241, 4.5.2 a): \"Úsase na espresión de númberos decimales: dos con siete, cuatro "
                          "con cinco.\" SILVER: each decimal digit is read on its own"},
}
splice(LEXICON, block, check="--check" in sys.argv)
