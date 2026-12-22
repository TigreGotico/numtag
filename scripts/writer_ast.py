"""Write the writer block of ast (cardinals, ordinals and fractions) from the Normes ortográfiques of the Academia de la Llingua
Asturiana, as far as it names a form, and the forms of the lexicon.

usage: python scripts/writer_ast.py [--check]
"""
import json
import sys
import unicodedata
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

ORDINALS = (GRAMMAR + ": p. 130, 3.2 \"1 primeru -a -o\", \"2 segundu -a -o\", \"3 terceru -a -o\", \"4 cuartu -a -o\", "
            "\"5 quintu -a -o\", \"6 sestu -a -o\", \"7 séptimu -a -o\", \"8 octavu -a -o\", \"9 novenu -a -o, nonu -a -o\", "
            "\"10 décimu -a -o, decenu -a -o\", \"11 decimoprimeru -a -o, oncenu -a -o\", \"12 decimosegundu -a -o, docenu -a -o\", "
            "\"13 decimoterceru -a -o, trecenu -a -o\", \"14 decimocuartu -a -o, catorcenu -a -o\", \"15 decimoquintu -a -o, "
            "quincenu -a -o\", \"16 decimosestu -a -o\", \"17 decimoséptimu -a -o\", \"18 decimoctavu -a -o\", "
            "\"19 decimonovenu -a -o\", \"20 ventésimu -a -o, ventenu\", \"21 ventésimu primeru, ventenu primeru\", "
            "\"30 trentésimu, trentenu\", \"40 cuarentenu -a -o\", \"50 cincuentenu -a -o\", \"60 sesentenu -a -o\", "
            "\"70 setentenu -a -o\", \"80 ochentenu -a -o\", \"90 noventenu -a -o\"; p. 131 \"100 centésimu -a -o, centenu -a -o\", "
            "\"minutu cuarentenu quintu\"; p. 130-131 \"1.000 milésimu -a -o\", \"2.000 dosmilésimu -a -o\", \"3.000 "
            "tresmilésimu -a -o\", \"10.000 diezmilésimu -a -o\", \"20.000 ventimilésimu -a -o\", \"100.000 cienmilésimu "
            "-a -o\", \"1.000.000 millonésimu -a -o\", \"2.000.000 dosmillonésimu -a -o\", \"3.000.000 tresmillonésimu "
            "-a -o\"; p. 131 \"Cuando l'orde numbéricu trespasa'l 10 emplégase, davezu, el correspondiente cardinal\"")
SILVER_ORDINAL = ("SILVER: the Gramática prints no ordinal of a hundred from 200 to 900 (\"doscientésimu\" to "
                  "\"novecientésimu\" follow the cardinal), no other count before a scale ordinal (\"cuatro milésimu\", "
                  "\"cuatro millonésimu\", \"billonésimu\" and the ordinals after it follow the printed \"millonésimu\"), "
                  "no negative ordinal (\"menos\" and the ordinal) and no ordinal that adds parts of 100 or more. "
                  "Each part of a number is an ordinal, as in the printed \"ventésimu primeru\"; \"centésimu "
                  "primeru\" follows it, and each word of a compound takes the gender. The count before a scale ordinal "
                  "is the masculine cardinal. It prints "
                  "\"ventenu\", \"trentésimu\" and \"trentenu\" with no \"-a -o\", so their feminine and neuter follow the "
                  "other words. The feminine has no second word for 10 to 15: \"decena\", \"docena\" and \"quincena\" also "
                  "name a group of that count, so the writer gives only the first word there")
FRACTIONS = (GRAMMAR + ": p. 135, 5.2 \"mediu o metá ~ metada 2\", \"terciu o tercera parte 3\", \"cuartu o cuarta parte 4\", "
             "\"quintu o quinta parte 5\", \"sestu o sesta parte 6\", \"séptimu o séptima parte 7\", \"octavu u octava parte 8\", "
             "\"novenu o novena parte 9\", \"décimu o décima parte 10\", \"onceavu u onceava parte 11\", \"doceavu o doceava "
             "parte 12\", \"treceavu\", \"catorceava parte\", \"quinceavu\", \"dieciseisavu\", \"diecisieteavu\", "
             "\"dieciochoavu\", \"diecinueveavu\", \"ventiavu\", \"ventiunavu\", \"ventidosavu\", \"trentavu o trentava "
             "parte 30\", \"cuarentavu o cuarentava parte 40\", \"centavu o centava parte\", \"milavu o milava parte\", "
             "\"millonavu o millonava parte\"; p. 136 \"Los fraccionarios de 3 n'adelantre úsense davezu precedíos del "
             "numberal un: un terciu, un cuartu, un doceavu\", \"dos quintos del premiu\"")
SILVER_AVU = ("SILVER: the Gramática prints no -avu word from 23 to 29, for a ten with a unit, or past 40; they follow the "
              "printed words: the cardinal with no accent and no space, a final \"a\" dropped, and \"avu\". The table "
              "prints \"cartorceavu\" next to \"catorceava parte\"; the writer gives \"catorceavu\"")

UNITS = ("cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete "
         "dieciocho diecinueve venti ventiún ventidós ventitrés venticuatro venticinco ventiséis ventisiete ventiocho "
         "ventinueve").split()
TENS = "trenta cuarenta cincuenta sesenta setenta ochenta noventa".split()
HUNDREDS = ("doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos").split()

lex = json.loads(LEXICON.read_text(encoding="utf-8"))
SCALES = {e["rank"]: e["word"] for e in lex["entries"] if e.get("role") == "scale_noun" and e["word"].endswith("ón")}
TOP = next(k for k in range(1, 100) if k + 1 not in SCALES)


def R(value, text, radix=None):
    rule = {"value": str(value), "text": text + ";"}
    if radix:
        rule["radix"] = radix
    return rule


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


ORD_UNITS = ("primeru segundu terceru cuartu quintu sestu séptimu octavu novenu décimu decimoprimeru decimosegundu "
             "decimoterceru decimocuartu decimoquintu decimosestu decimoséptimu decimoctavu decimonovenu").split()
ORD_TENS = "ventésimu trentésimu cuarentenu cincuentenu sesentenu setentenu ochentenu noventenu".split()
ORD_ALT = {9: "nonu", 10: "decenu", 11: "oncenu", 12: "docenu", 13: "trecenu", 14: "catorcenu", 15: "quincenu",
           20: "ventenu", 30: "trentenu", 100: "centenu"}


def ordinal(name, ending, alt=None):
    """The ordinals with the gender `ending`; with `alt`, the second word of 9 to 15, 20, 30 and 100,
    and the rest of a compound reads the rule set `alt` ("ventenu primeru"). The feminine has no second word
    for 10 to 15: "decena", "docena" and "quincena" name a group.
    From 200 each part of the number is an ordinal: "doscientésimu primeru", "milésimu doscientésimu", and a count
    of thousands or of a scale noun stands before the scale ordinal as a cardinal ("cuatro milésimu")."""
    words = {i + 1: w for i, w in enumerate(ORD_UNITS)} | {20 + 10 * i: w for i, w in enumerate(ORD_TENS)}
    words[100] = "centésimu"
    words |= {200 + 100 * i: w[:-2] + "ésimu" for i, w in enumerate(HUNDREDS)}
    if alt:
        words |= {n: w for n, w in ORD_ALT.items() if ending != "a" or not 10 <= n <= 15}
    rest = f"→%{alt}→" if alt else "→→"
    rules = [R("-x", "menos →→")]
    rules += [R(n, w[:-1] + ending + (f"[ {rest}]" if n >= 20 else "")) for n, w in sorted(words.items())]
    scale = f"[ →%{alt or name}→]"
    count = f"←%cardinal-m← milésim{ending}{scale}"
    rules += [R(1000, f"milésim{ending}{scale}"), R(2000, f"dosmilésim{ending}{scale}"),
              R(3000, f"tresmilésim{ending}{scale}"), R(4000, count),
              R(10000, f"diezmilésim{ending}{scale}", radix=1000), R(11000, count, radix=1000),
              R(20000, f"ventimilésim{ending}{scale}", radix=1000), R(21000, count, radix=1000),
              R(100000, f"cienmilésim{ending}{scale}", radix=1000), R(101000, count, radix=1000)]
    for rank in range(1, TOP + 1):
        base = plain(SCALES[rank]) + "ésim"
        rules.append(R(10 ** (6 * rank), f"{base}{ending}{scale}"))
        if rank == 1:
            rules += [R(2 * 10 ** 6, f"dos{base}{ending}{scale}"), R(3 * 10 ** 6, f"tres{base}{ending}{scale}"),
                      R(4 * 10 ** 6, f"←%cardinal-m← {base}{ending}{scale}")]
        else:
            rules.append(R(2 * 10 ** (6 * rank), f"←%cardinal-m← {base}{ending}{scale}"))
    return name, rules


def plain(word):
    """The word with no written accent, as it reads inside an -avu word: "dieciséis" in "dieciseisavu"."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if unicodedata.category(c) != "Mn")


def fused():
    """The masculine cardinal with no accent and no space, before "mil" or "millón" in an -avu word."""
    rules = [R(i, plain(w)) for i, w in enumerate(UNITS)]
    rules += [R(30 + 10 * i, f"{w}[i→→]") for i, w in enumerate(TENS)]
    rules += [R(100, "cien"), R(101, "cientu→→")]
    rules += [R(200 + 100 * i, f"{w}[→→]") for i, w in enumerate(HUNDREDS)]
    rules += [R(1000, "mil[→→]"), R(2000, "←←mil[→→]")]
    return "fused", rules


def avu():
    """The denominator past ten: the fused cardinal and "avu" ("ventidosavu", "trentavu"); 2 to 10 and 100 are named."""
    def end(word):
        return plain(word).removesuffix("a") + "avu"
    rules = [R(i, end(w)) for i, w in enumerate(UNITS) if i]  # a rest of 1 to 10 stands after "cientu" or "mil"
    for i, w in enumerate(TENS):
        rules += [R(30 + 10 * i, end(w)), R(31 + 10 * i, f"{w}i→→")]
    rules += [R(100, "centavu"), R(101, "cientu→→")]
    for i, w in enumerate(HUNDREDS):
        rules += [R(200 + 100 * i, end(w)), R(201 + 100 * i, f"{w}→→")]
    rules += [R(1000, "milavu"), R(1001, "mil→→"), R(2000, "←%fused←mil→%avu-rest→"),
              R(10 ** 6, "millonavu"), R(10 ** 6 + 1, "millon→→"), R(2 * 10 ** 6, "←%fused←millon→%avu-rest→")]
    return "avu", rules


sets = [cardinal("cardinal-m", False), cardinal("cardinal-f", True, bare_una=True, tail="cardinal-f-tail"),
        cardinal("cardinal-f-tail", True), cardinal("cardinal-m-alt", False, "cardinal-m"),
        *(ordinal(f"ordinal-{g}", e) for g, e in (("m", "u"), ("f", "a"), ("n", "o"))),
        *(ordinal(f"ordinal-{g}-alt", e, f"ordinal-{g}") for g, e in (("m", "u"), ("f", "a"), ("n", "o"))),
        fused(), avu(), ("avu-rest", [R(0, "avu"), R(1, "=%avu=")])]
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
    **{f"ordinal-{g}": ORDINALS + ". " + SILVER_ORDINAL for g in "mfn"},
    **{f"ordinal-{g}-alt": ORDINALS + ": the second word of 9 to 15, 20, 30 and 100. " + SILVER_ORDINAL for g in "mfn"},
    "fused": FRACTIONS + ": the count inside an -avu word has no accent and no space (\"dieciseisavu\", \"ventidosavu\")",
    "avu": FRACTIONS + ". " + SILVER_AVU,
    "avu-rest": "the rest of an -avu word after a count of thousands or millions",
}
MASCULINE = [{"ruleset": "cardinal-m", "reason": "standard"}, {"ruleset": "cardinal-m-alt", "reason": "variant_spelling"}]
FEMININE = [{"ruleset": "cardinal-f", "reason": "standard"}]
maximum = "9" * (6 * TOP + 6)
ORDINAL = {g: [{"ruleset": f"ordinal-{g[0]}", "reason": "standard"},
                {"ruleset": f"ordinal-{g[0]}-alt", "reason": "variant_spelling"}] for g in ("masculine", "feminine", "neuter")}
forms = {"cardinal": {"variants": MASCULINE,
                      "gender": {"masculine": MASCULINE, "feminine": FEMININE},
                      "maximum": maximum},
         "ordinal": {"variants": ORDINAL["masculine"], "gender": ORDINAL, "minimum": "1", "maximum": maximum}}
NAMED = dict(zip(map(str, range(2, 11)), "mediu terciu cuartu quintu sestu séptimu octavu novenu décimu".split()))
NAMED["100"] = "centavu"
block = {
    "source": ALLA + ", and the forms of this lexicon. The block spells the cardinals in the long scale: the scale "
              "nouns of this lexicon, 10^(6 × rank), and a count up to 999999 before each.",
    "rulesets": {name: {"source": SOURCES[name], "rules": rules} for name, rules in sets},
    "forms": forms,
    "decimal": {"word": "con", "places": 3, "read": "digits",
                "source": GRAMMAR + ", p. 241, 4.5.2 a): \"Úsase na espresión de númberos decimales: dos con siete, cuatro "
                          "con cinco.\" SILVER: each decimal digit is read on its own"},
    "fraction": {"mixed": False, "limit": 10, "single": "un {denominator}", "plural": {"u": "os"}, "named": NAMED,
                 "words": {"1/2": "mediu"}, "denominator": "{cardinal}avos", "ruleset": "avu", "numerator": "cardinal-m",
                 "source": FRACTIONS + ". " + SILVER_AVU},
}
splice(LEXICON, block, check="--check" in sys.argv)
