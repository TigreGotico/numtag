"""Write the writer block of mwl (cardinals) from the Convenção Ortográfica da Língua Mirandesa, "Numerais", and the
forms of the lexicon.

usage: python scripts/writer_mwl.py mwl [--check]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/mwl.json"
CONV = ("Convenção Ortográfica da Língua Mirandesa (1999), \"Numerais\" (Papers/Languages/Iberian/Mirandese/"
        "convencao_ortografica_lingua_mirandesa_1999.pdf, PDF page 55, read from the page image): \"1 -Un, Ũa\", "
        "\"2 - Dous, Dues\", \"3 - Trés\", \"4 - Quatro\", \"5 - Cinco\", \"6 - Seis\", \"7 - Siête\", \"8 -Uito\", "
        "\"9 - Nuôbe\", \"10 - Dieç\", \"11 - Onze\", \"12 - Doze\", \"13 - Treze\", \"14 - Catorze\", \"15 - Quinze\", "
        "\"16 - Dezasseis\", \"17 - Dezassiête\", \"18 - Dezuito\", \"19 - Dezanuôbe\", \"20 - Binte\", "
        "\"21 - Bint'i un, Bint'i ũa\", \"22 - Bint'i dous, Bint'i dues\", \"23 - Bint'i trés\", \"28 - Bint' uito\", "
        "\"29 - Bint'i nuôbe\", \"30 - Trinta\", \"40 - Quarenta\", \"50 - Cinquenta\", \"60 - Sessenta\", "
        "\"70 - Setenta\", \"80 - Uitenta\", \"90 - Nobenta\", \"100 - Cien\", \"200 - Duziêntos\", "
        "\"300 - Treziêntos\", \"400 - Quatro ciêntos\", \"500 - Cinco ciêntos / Quenhiêntos\", "
        "\"600 - Seis ciêntos\", \"700 - Siête ciêntos\", \"800 - Uito ciêntos\", \"900 - Nuôbe ciêntos\", "
        "\"1 000 - Mil\", \"1 000 000 - Milhon.\"")
ONP = ("ovos-number-parser tests/test_mwl_periphrastic_hundreds.py, whose docstring reads \"Source: reviewed by a native "
       "central-dialect Mirandese speaker (2025-10-12)\": \"ciento i un\", \"dous cientos i trinta i quatro\", "
       "\"mil dous cientos i trinta i quatro\", \"mil cinco cientos\", \"mil duzientos i trinta i quatro\", "
       "\"dous milhones i quinhentos\"")
CONV_DIPHTHONGS = ("Convenção Ortográfica da Língua Mirandesa (1999), \"Grafia dos ditongos\", \"1. Ditongos crescentes "
                   "orais\" (PDF page 18): \"Nas palavras graves e esdrúxulas, estes ditongos são invariavelmente "
                   "marcados por acento circunflexo, tanto em sílaba oral como em nasal. Escreve-se, por conseguinte, "
                   "tiêrra, tiêmpo, puôrta e fuônte (mas cien, nien, mulhier)\"")
ADENDA = ("M. B. Ferreira, \"Resposta a uma recensão crítica\", Revista de Filoloxía Asturiana 3-4 (2003), printed "
          "page 341 (Papers/Languages/Iberian/Mirandese/ferreira_resposta_recensao_convencao_rfa.pdf, PDF page 15): "
          "\"foi criada uma Adenda que eliminava o acento circunflexo dos ditongos iê e uô\", \"hoje, há os que "
          "escrevem -ie e -uo (e que constituem a maioria); há os que escrevem -iê e -uô\". Support: \"Nota dissonante "
          "(II)\" (2002), a blog post attributed to Manuela Barros Ferreira (Papers/Languages/Iberian/Mirandese/"
          "mbf2002_nota_dissonante_II_blogger_mirandes_adenda_circunflexo.html): \"Tem, de facto, uma Adenda, a "
          "primeira, que elimina os acentos circunflexos\", \"escrevendo 'tierra' e 'puorta' em vez de "
          "'tiêrra' e 'puôrta'\". So the block writes "
          "\"siete\", \"nuobe\", \"dezassiete\", \"dezanuobe\", \"bint'i nuobe\", \"duzientos\", \"trezientos\", "
          "\"quenhientos\", \"cientos\" and \"cientas\", as native usage does (frolesmirandesas, \"Bien hais, Ana "
          "Sofie\": \"a las nuobe i meia de la nuite\"). SILVER: the one word \"nuobecientos\" (\"nuobecientas\"), "
          "as \"duzientos\" and \"trezientos\". The 1999 forms with the circumflex (" + CONV_DIPHTHONGS + ") stay in "
          "the lexicon for the reader")
SILVER = ("SILVER: no saved source prints these forms; the lexicon entries cite ovos-number-parser "
          "(tests/test_number_parser_mwl.py: \"zero\", \"dous milhones\", \"mil milhones\", \"un bilion\") and Omniglot, "
          "\"Numbers in Mirandese\"")

UNITS = ("zero un dous trés quatro cinco seis siete uito nuobe dieç onze doze treze catorze quinze dezasseis dezassiete "
         "dezuito dezanuobe binte").split()
TENS = "trinta quarenta cinquenta sessenta setenta uitenta nobenta".split()
HUNDREDS = "duzientos trezientos".split()
TOP = 2
SCALES = {1: ("milhon", "milhones"), 2: ("bilion", "biliones")}


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(name, feminine=False, quenh=False, ua=False):
    """A rule set for the cardinals, and the rule set `join-<name>` for the rest after "mil"."""
    one, two = ("ua" if ua else "ũa", "dues") if feminine else ("un", "dous")
    units = UNITS[:]
    units[1], units[2] = one, two
    if feminine:
        counts = [two] + UNITS[3:10]
        hundreds = [f"{c} cientas" for c in counts[:-1]] + ["nuobecientas"]
    else:
        hundreds = HUNDREDS + ["quatro cientos", "quenhientos" if quenh else "cinco cientos", "seis cientos",
                               "siete cientos", "uito cientos", "nuobecientos"]
    rules = [R("-x", "menos →→")] + [R(i, w) for i, w in enumerate(units)]
    rules += [R(21, "bint'i →→"), R(28, "bint' uito"), R(29, "bint'i nuobe")]
    rules += [R(30 + 10 * i, f"{w}[ i →→]") for i, w in enumerate(TENS)]
    rules += [R(100, "cien"), R(101, "ciento i →→")]
    rules += [R(200 + 100 * i, f"{w}[ i →→]") for i, w in enumerate(hundreds)]
    rules += [R(1000, f"mil[ →%join-{name}→]"), R(2000, f"←%{name}← mil[ →%join-{name}→]")]
    for rank, (sing, plur) in SCALES.items():
        rules += [R(10 ** (6 * rank), f"un {sing}[ i →→]"), R(2 * 10 ** (6 * rank), f"←%{mname(name)}← {plur}[ i →→]")]
    join = [R(1, f"i =%{name}="), R(100, f"=%{name}=")]
    return name, rules, f"join-{name}", join


def mname(name):
    """The masculine rule set that counts a scale noun, as the noun is masculine."""
    return "cardinal-m-quenh" if name.endswith("quenh") else "cardinal-m"


specs = [cardinal("cardinal-m"), cardinal("cardinal-m-quenh", quenh=True),
         cardinal("cardinal-f", feminine=True), cardinal("cardinal-f-ua", feminine=True, ua=True)]
JOIN = ("The rest after \"mil\" takes \"i\" below 100 (\"mil i un\" is SILVER) and none from 100: " + ONP +
        " (\"mil cinco cientos\", \"mil duzientos i trinta i quatro\" have no \"i\" after \"mil\")")
M_SOURCE = (CONV + ". " + ONP + ". The tens and a unit join with \"i\" (\"trinta i quatro\", \"bint'i un\"), and a hundred "
            "and its rest with \"i\" (\"duzientos i trinta i quatro\"). The hundreds 200 to 900 are the printed forms "
            "with no circumflex, 400 to 800 with the count before \"cientos\" and 900 as one word. 100 is \"cien\", and 101 to 199 begin \"ciento i\" "
            "(the native-reviewed \"ciento i un\"; the Convenção prints only \"Cien\"). " + JOIN + ". \"i\" "
            "stands between a scale noun and its rest (\"dous milhones i quinhentos\"; SILVER for a rest that is no "
            "round hundred). The scale nouns are \"milhon\" (Convenção), \"milhones\" and the long scale \"bilion\", "
            "\"biliones\" (SILVER), 10^9 is \"mil milhones\". " + ADENDA + ". " + SILVER)
SOURCES = {
    "cardinal-m": M_SOURCE,
    "cardinal-m-quenh": (M_SOURCE + ". This set writes the second printed form of 500, \"Quenhiêntos\", for the "
                         "hundred, with no circumflex"),
    "cardinal-f": (CONV + ". The feminine of \"un\" is \"ũa\" and of \"dous\" is \"dues\", in the compounds too (21 and 22 "
                   "printed). SILVER: the feminine of a hundred (\"dues cientas\", the count before \"cientas\", \"nuobecientas\") and the "
                   "feminine count before \"mil\" (\"dues mil\") are no printed forms; the lexicon entry cientas and "
                   "ovos-number-parser (\"dous cientas\") give the hundred. A count before a scale noun is masculine, as "
                   "the noun is. " + ADENDA + ". " + JOIN),
    "cardinal-f-ua": (CONV + ". The Convenção, \"Representação da nasalidade\" (PDF page 19): \"Se isso não for "
                      "possível por dificuldades técnicas, admite-se a sua omissão.\" so \"ua\" is \"ũa\" without the "
                      "tilde. The rest is the set cardinal-f, SILVER for the feminine of a hundred and before \"mil\""),
}
rulesets = {}
for name, rules, join_name, join in specs:
    rulesets[name] = {"source": SOURCES[name], "rules": rules}
    rulesets[join_name] = {"source": JOIN, "rules": join}
maximum = "9" * (6 * TOP + 6)
forms = {"cardinal": {"variants": [{"ruleset": "cardinal-m", "reason": "standard"},
                                   {"ruleset": "cardinal-m-quenh", "reason": "variant_spelling"}],
                      "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"},
                                               {"ruleset": "cardinal-m-quenh", "reason": "variant_spelling"}],
                                 "feminine": [{"ruleset": "cardinal-f", "reason": "standard"},
                                              {"ruleset": "cardinal-f-ua", "reason": "variant_spelling"}]},
                      "maximum": maximum}}
block = {
    "source": CONV + ". The block spells the cardinals in the long scale, with the scale nouns of this lexicon "
              "(milhon, bilion) and a count up to 999999 before each.",
    "rulesets": rulesets,
    "forms": forms,
    "decimal": {"word": "bírgula", "places": 3, "read": "number",
                "source": "ovos-number-parser tests/test_number_parser_mwl.py (no review note, a lead): \"un bírgula "
                          "cinco\"; the lexicon entry bírgula. SILVER: the decimals read as one number, as in "
                          "pt-PT, and no saved source reads a decimal part"},
}
splice(LEXICON, block, check="--check" in sys.argv)
