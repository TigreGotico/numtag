"""Write the writer block of mwl (cardinals, the ordinals 1 to 10 and fractions) from the Convenção Ortográfica da Língua
Mirandesa, "Numerais", the lesson "Ls numarales" of Amadeu Ferreira, Vasconcellos 1900 §190 and the forms of the lexicon.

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
          "primeira, que elimina os acentos circunflexos\". So the block writes "
          "\"siete\", \"nuobe\", \"dezassiete\", \"dezanuobe\", \"bint'i nuobe\", \"duzientos\", \"trezientos\", "
          "\"quenhientos\", \"cientos\" and \"cientas\", as native usage does (frolesmirandesas, \"Bien hais, Ana "
          "Sofie\": \"a las nuobe i meia de la nuite\"). SILVER: the one word \"nuobecientos\" (\"nuobecientas\"), "
          "as \"duzientos\" and \"trezientos\". The 1999 forms with the circumflex (" + CONV_DIPHTHONGS + ") stay in "
          "the lexicon for the reader")
CORPUS = ("occurrences counted with `git grep -o -i <form>` in TigreGotico/pt2mirandese at commit "
          "8fd8c5f8862fc77f32a316abc2d80148e1b48f0a, over gold/wikipedia_backtranslated.tsv and "
          "gold/wikipedia_mined.tsv together")
ONE_WORD_SOURCE = ("SILVER: the hundreds 400 to 900 are one word (\"quatrocientos\", \"quenhientos\", \"seicientos\", "
                   "\"sietecientos\", \"uitocientos\", \"nuobecientos\"), as \"duzientos\" and \"trezientos\". No printed "
                   "rule gives it; the basis is the " + CORPUS + ": \"duzientos\" 36 against 0 for \"dous cientos\", "
                   "\"trezientos\" 26 against 2 for \"trés cientos\", \"quatrocientos\" 8 against 1 for \"quatro cientos\", "
                   "\"quenhientos\" 13 against 0 for \"cinco cientos\", \"seicientos\" 7 against 0 for \"seis cientos\", "
                   "\"sietecientos\" 4 against 0 for \"siete cientos\", \"uitocientos\" 1 against 0 for \"uito cientos\", "
                   "\"nuobecientos\" 7 against 1 for \"nuobe cientos\". The two-word forms (\"quatro cientos\", "
                   "\"quatro ciêntos\") stay in the lexicon for the reader")
FEMININE_SOURCE = ("SILVER: the feminine hundreds are one word, \"duzientas\", \"trezientas\" and \"quatrocientas\" to "
                   "\"nuobecientas\": unattested in the corpora checked; by analogy with duzientos, trezientos and "
                   "nuobecientas. The " + CORPUS + " give 0 for \"duzientas\", \"trezientas\", \"dues cientas\" and "
                   "\"trés cientas\". \"dues cientas\" and \"trés cientas\" stay in the lexicon for the reader")
SILVER = ("SILVER: no saved source prints these forms; the lexicon entries cite ovos-number-parser "
          "(tests/test_number_parser_mwl.py: \"zero\", \"dous milhones\", \"mil milhones\", \"un bilion\") and Omniglot, "
          "\"Numbers in Mirandese\"")
FERREIRA = ("Amadeu Ferreira, \"Ls numarales\", lesson of the curso de lhéngua i cultura mirandesa de l SAL (2008), "
            "sendim.net/gramatica/numarales (Papers/Languages/Iberian/Mirandese/sendim_gramatica/numarales.md)")
F_ORD = (FERREIRA + ", II.1: \"Ls numarales ourdinales son mui pouco ousados an mirandés [...], a nun ser ls purmeiros "
         "dieç númaros. Tratando-se dun númaro ourdinal mais grande do que dieç son ousados ls numarales cardinales cula "
         "mesma funcion\"; \"purmeiro / prumeiro / primeiro\", \"segundo\", \"treceiro / terceiro\", \"quarto\", "
         "\"quinto\", \"sesto\", \"sétimo / sétemo\", \"uitabo / outabo\", \"nono, nobeno\", \"décimo / dezeno\"; "
         "II.1.iv: \"Ls numarales ourdinales barían an género i númaro\": \"purmeiro, purmeira, purmeiros, purmeiras\", "
         "\"terceiro, terceira, terceiros, terceiras\"")
F_FRAC = (FERREIRA + ", IV: \"Tirando metade, meio i tércio, ls numarales fracionários formán-se acrecentando la "
          "palabra parte al númaro ourdinal\": \"metade, meio\", \"tércio\", \"quarta, quarta parte\", \"quinto, quinta "
          "parte\", \"sesto, sesta parte\", \"sétimo, sétima parte\", \"uitabo/outabo, uitaba parte\", \"nono/nobeno, "
          "nona/nobena parte\", \"décimo, décima parte\", \"onzena parte\", \"dozena parte\", \"trezena parte\", "
          "\"bintena parte\"; \"trés quartas partes son para mi i ua quarta parte ye para el\"")
VASC = ("J. Leite de Vasconcellos, Estudos de Philologia Mirandesa, vol. 1 (1900), §190 \"Numeraes ordinaes\", printed "
        "page 351 (Papers/Languages/Iberian/Mirandese/tg_vasconcelos1900_v1_pdfp375_printed351_ordinaes.png, read from "
        "the page image): \"prumeiro\", \"segundo\", \"treceiro, terceiro\", \"quarto\", \"quinto\", \"sétimo ou sétemo\", "
        "\"uitabo\", \"nono\"; footnote 2: \"Las uitabas de l Natal\"; \"O povo faz pouco uso dos ordinaes.\"")
WIKI_NUMERAL = ("mwl.wikipedia \"Numeral\" rev 106936 and \"Númaro decimal\" rev 98952 (Papers/Languages/Iberian/"
                "Mirandese/ordinals-fractions/mwl_wikipedia_numeral_numaro-decimal_wikitext.txt)")
WIKI_ABOS = ("mwl.wikipedia \"Netuno (planeta)\" (knowledge/wiki/audits/numtag/issue-fixes/168/mwl-wp-netuno.wikitext): "
             "\"solamente un zenuobe abos a de Júpiter\": a cardinal and \"abos\" name a part over more than 10")

UNITS = ("zero un dous trés quatro cinco seis siete uito nuobe dieç onze doze treze catorze quinze dezasseis dezassiete "
         "dezuito dezanuobe binte").split()
TENS = "trinta quarenta cinquenta sessenta setenta uitenta nobenta".split()
HUNDREDS = "duzientos trezientos".split()
ONE_WORD = "quatrocientos quenhientos seicientos sietecientos uitocientos nuobecientos".split()
TOP = 2
SCALES = {1: ("milhon", "milhones"), 2: ("bilion", "biliones")}


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal(name, feminine=False, ua=False):
    """A rule set for the cardinals, and the rule set `join-<name>` for the rest after "mil"."""
    one, two = ("ua" if ua else "ũa", "dues") if feminine else ("un", "dous")
    units = UNITS[:]
    units[1], units[2] = one, two
    hundreds = HUNDREDS + ONE_WORD
    if feminine:
        hundreds = [w[:-2] + "as" for w in HUNDREDS + ONE_WORD]
    rules = [R("-x", "menos →→")] + [R(i, w) for i, w in enumerate(units)]
    rules += [R(21, "bint'i →→"), R(28, "bint' uito"), R(29, "bint'i nuobe")]
    rules += [R(30 + 10 * i, f"{w}[ i →→]") for i, w in enumerate(TENS)]
    rules += [R(100, "cien"), R(101, "ciento i →→")]
    rules += [R(200 + 100 * i, f"{w}[ i →→]") for i, w in enumerate(hundreds)]
    rules += [R(1000, f"mil[ →%join-{name}→]"), R(2000, f"←%{name}← mil[ →%join-{name}→]")]
    for rank, (sing, plur) in SCALES.items():
        rules += [R(10 ** (6 * rank), f"un {sing}[ i →→]"), R(2 * 10 ** (6 * rank), f"←%cardinal-m← {plur}[ i →→]")]
    join = [R(1, f"i =%{name}="), R(100, f"=%{name}=")]
    return name, rules, f"join-{name}", join


specs = [cardinal("cardinal-m"),
         cardinal("cardinal-f", feminine=True), cardinal("cardinal-f-ua", feminine=True, ua=True)]
JOIN = ("The rest after \"mil\" takes \"i\" below 100 (\"mil i un\" is SILVER) and none from 100: " + ONP +
        " (\"mil cinco cientos\", \"mil duzientos i trinta i quatro\" have no \"i\" after \"mil\")")
M_SOURCE = (CONV + ". " + ONP + ". The tens and a unit join with \"i\" (\"trinta i quatro\", \"bint'i un\"), and a hundred "
            "and its rest with \"i\" (\"duzientos i trinta i quatro\"). The hundreds 200 to 900 are the printed forms "
            "with no circumflex. " + ONE_WORD_SOURCE + ". 100 is \"cien\", and 101 to 199 begin \"ciento i\" "
            "(the native-reviewed \"ciento i un\"; the Convenção prints only \"Cien\"). " + JOIN + ". \"i\" "
            "stands between a scale noun and its rest (\"dous milhones i quinhentos\"; SILVER for a rest that is no "
            "round hundred). The scale nouns are \"milhon\" (Convenção), \"milhones\" and the long scale \"bilion\", "
            "\"biliones\" (SILVER), 10^9 is \"mil milhones\". " + ADENDA + ". " + SILVER)
SOURCES = {
    "cardinal-m": M_SOURCE,
    "cardinal-f": (CONV + ". The feminine of \"un\" is \"ũa\" and of \"dous\" is \"dues\", in the compounds too (21 and 22 "
                   "printed). " + FEMININE_SOURCE + ". SILVER: the feminine count before \"mil\" (\"dues mil\") is no printed "
                   "form. A count before a scale noun is masculine, as "
                   "the noun is. " + ADENDA + ". " + ONE_WORD_SOURCE + ". " + JOIN),
    "cardinal-f-ua": (CONV + ". The Convenção, \"Representação da nasalidade\" (PDF page 19): \"Se isso não for "
                      "possível por dificuldades técnicas, admite-se a sua omissão.\" so \"ua\" is \"ũa\" without the "
                      "tilde. The rest is the set cardinal-f, SILVER for the feminine of a hundred and before \"mil\""),
}
rulesets = {}
for name, rules, join_name, join in specs:
    rulesets[name] = {"source": SOURCES[name], "rules": rules}
    rulesets[join_name] = {"source": JOIN, "rules": join}
ORDINALS = {
    "ordinal-m": ("purmeiro segundo terceiro quarto quinto sesto sétimo uitabo nono décimo",
                  F_ORD + "; " + VASC + ". Past ten the cardinal stands in place of the ordinal, so the set stops at 10. "
                  "The standard set takes \"purmeiro\", the form of the lexicon entry purmeira (Convenção example "
                  "\"Acude a la purmeira fila\"), and \"terceiro\", which II.1.iv inflects"),
    "ordinal-m-alt": ("prumeiro segundo treceiro quarto quinto sesto sétemo outabo nobeno dezeno",
                      F_ORD + "; " + VASC + ": the second form of each pair of the lesson, and the form of the "
                      "standard set where the lesson gives one form"),
    "ordinal-f": ("purmeira segunda terceira quarta quinta sesta sétima uitaba nona décima",
                  F_ORD + "; " + F_FRAC + "; " + VASC + ": the feminine \"purmeira\", \"terceira\" (II.1.iv), \"quarta\", "
                  "\"quinta\", \"sesta\", \"sétima\", \"uitaba\", \"nona\", \"décima\" (IV), \"uitabas\" (§190, note 2). "
                  "SILVER: \"segunda\" in this function; II.1.v prints it as a weekday"),
}
for name, (words, source) in ORDINALS.items():
    rulesets[name] = {"source": source, "rules": [R(i, w) for i, w in enumerate(words.split(), 1)]}
maximum = "9" * (6 * TOP + 6)
ORDINAL = {"masculine": [{"ruleset": "ordinal-m", "reason": "standard"},
                         {"ruleset": "ordinal-m-alt", "reason": "variant_spelling"}],
           "feminine": [{"ruleset": "ordinal-f", "reason": "standard"}]}
forms = {"cardinal": {"variants": [{"ruleset": "cardinal-m", "reason": "standard"}],
                      "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"}],
                                 "feminine": [{"ruleset": "cardinal-f", "reason": "standard"},
                                              {"ruleset": "cardinal-f-ua", "reason": "variant_spelling"}]},
                      "maximum": maximum},
         "ordinal": {"variants": ORDINAL["masculine"], "gender": ORDINAL, "minimum": "1", "maximum": "10"}}
block = {
    "source": CONV + ". The block spells the cardinals in the long scale, with the scale nouns of this lexicon "
              "(milhon, bilion) and a count up to 999999 before each.",
    "rulesets": rulesets,
    "forms": forms,
    "decimal": {"word": "bírgula", "places": 3, "read": "number",
                "source": WIKI_NUMERAL + ": \"usa-se ua bírgula\", \"12,34563 ten 5 casas decimales\"; "
                          "ovos-number-parser tests/test_number_parser_mwl.py (no review note, a lead): \"un bírgula "
                          "cinco\"; the lexicon entry bírgula. SILVER: the decimals read as one number, as in "
                          "pt-PT, and no saved source reads a decimal part aloud"},
    "fraction": {"mixed": False, "limit": 10, "single": "un {denominator}", "plural": "s",
                 "named": {"2": "meio", "3": "tércio", "4": "quarto", "5": "quinto", "6": "sesto", "7": "sétimo",
                           "8": "uitabo", "9": "nono", "10": "décimo"},
                 "denominator": "{cardinal} abos", "ordinal": False, "numerator": "cardinal-m",
                 "variant_words": {"1/2": ["meio"], "1/4": ["ua quarta parte"], "3/4": ["trés quartas partes"]},
                 "source": F_FRAC + ". " + WIKI_NUMERAL + ": \"nun quarto\", \"meio\". A part over more than 10 is the "
                           "cardinal and \"abos\": " + WIKI_ABOS + ". Past ten the cardinal usually takes the place of the ordinal (II.1.i), so the writer makes no "
                           "ordinal part word above 10; the reader also reads the part words of IV.i. SILVER: \"un meio\" for 1/2 alone, as pt-PT \"um meio\""},
}
splice(LEXICON, block, check="--check" in sys.argv)
