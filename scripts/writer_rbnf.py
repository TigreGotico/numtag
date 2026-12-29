"""Write the writer block of each language of TABLE from its CLDR RBNF rules, scripts/cldr/<lang>.xml.

usage: python scripts/writer_rbnf.py [LANG ...] [--check]

With no LANG, the script writes every language of TABLE. A language with no reader lexicon gets a writer-only
lexicon, numtag/lexicon/<lang>.json: format_version, the settings scale, decimal_mark and group_mark, and the
writer block. A language with a reader lexicon gets its writer block spliced in.

The block holds the rule sets that the forms reach, with no decimal rule (x.x), no other special rule and no digit
fallback (a rule with "#"). The conversion follows ICU4J RuleBasedNumberFormat:
- A rule text that starts with an apostrophe keeps the text after it, with its spaces.
- The private rule set "%%name" is the rule set "name".
- A rule with two substitutions whose base value is not an even multiple of its divisor rolls back: a number that is an
  even multiple of the divisor reads with the rule before it. That rule text is the "round" text of the rule, so the
  rule before it has no substitution or the same divisor.
- The maximum of a form is one less than the base value of the first digit fallback that its rule sets reach.
- A rule that writes digits ("=0=", "=#,##0=") is no number rule, and nor is a rule whose text is "ERROR", which CLDR puts
  where no call reaches. A radix such as "1,000" reads as 1000, as ICU reads it.
A lexicon of SCRIPTS extends a language of TABLE and holds the block of that language in another script.
The block has no fraction reading: CLDR RBNF has no fraction rules. Each entry of TABLE names the rule set of each form, the scale with its reason, and the choices that the XML does
not give, each with its source.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import render, splice  # noqa: E402
from rbnf_be_is_mk_ta import ENTRIES, PLURALS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from numtag.lexicon import FORMAT_VERSION  # noqa: E402

XML = Path(__file__).parent / "cldr"
LEXICONS = ROOT / "numtag" / "lexicon"
ICU = ("ICU4J 79 API documentation, class com.ibm.icu.text.RuleBasedNumberFormat "
       "(Papers/Reference/Standards/icu4j79_RuleBasedNumberFormat.html)")
ROLLBACK = (ICU + ": \"If that rule has two substitutions, its base value is not an even multiple of its divisor, and the "
            "number is an even multiple of the rule's divisor, use the rule that precedes it in the rule list.\"")
APOSTROPHE = (ICU + ": \"If a rule body begins with an apostrophe, the apostrophe is ignored, but all text after it becomes "
              "significant (this is how you can have a rule's rule text begin with whitespace).\"")
RADIX = ("ICU4J NFRule.parseRuleDescriptor (Papers/Reference/Standards/icu4j_77bd4455_NFRule.java) reads the radix "
         "after \"/\" with the loop of the base value: \"accumulate digits in val, skip punctuation\", so the radix "
         "\"{radix}\" is the number without its commas")
SYMBOLS = ("Unicode CLDR release-44, common/main/{lang}.xml, <symbols numberSystem=\"latn\"> "
           "(Papers/Reference/Standards/cldr44_main_number_symbols.json)")
ROOT_SYMBOLS = "common/main/root.xml, <symbols numberSystem=\"latn\">: \"{root}\""
# The marks of each language: (decimal, group), as common/main/<lang>.xml gives them; "↑↑↑" inherits root.
MARKS = {"root": (".", ","), "af": (",", "\xa0"), "be": (",", "\xa0"), "is": (",", "."), "mk": (",", "."),
         "ta": ("↑↑↑", "↑↑↑"), "am": ("↑↑↑", "↑↑↑"), "cy": ("↑↑↑", "↑↑↑"), "fil": ("↑↑↑", "↑↑↑"),
         "ga": ("↑↑↑", "↑↑↑"), "hy": (",", "\xa0"),
         "ka": (",", "\xa0"), "kk": (",", "\xa0"), "km": ("↑↑↑", "↑↑↑"), "lo": (",", "."), "my": ("↑↑↑", "↑↑↑"),
         "th": ("↑↑↑", "↑↑↑")}
MARK_ATTRIBUTES = {"my": ' draft="contributed"'}

LAO_FILE = "Papers/Languages/Tai-Kadai/Lao/wiktionary_lao_number_words.json"
LAO = f"en.wiktionary ({LAO_FILE})"
LAO_MODULE = f"en.wiktionary, Module:number list/data/lo ({LAO_FILE})"
NO_SCALE = "the rule sets name no word for 10^9 or 10^12 of their own, so the scale changes no value"
SR_PLURAL = PLURALS.format(lang="sr", locales="bs hr sh sr", rules=(
    "\"one\": \"v = 0 and i % 10 = 1 and i % 100 != 11\", \"few\": \"v = 0 and i % 10 = 2..4 and i % 100 != 12..14\", "
    "other for the rest"))
SR_HUNDREDTH = ("The rule \"{rule}→%%ordti→;\" writes «{rule}ти» for the round hundred. Wiktionary (en), \"trista\" "
                "(knowledge/wiki/audits/numtag/lexicons/sr/pages/wikt-trista.txt): \"tristoti (“three hundredth”)\": the "
                "ordinal of a round hundred adds -ти to the form in -сто, as the rule 400 does, so the round text is «{word}». "
                "The sr reader reads «{word}» with this source")
LT_PLURAL = PLURALS.format(lang="lt", locales="lt", rules=(
    "\"one\": \"n % 10 = 1 and n % 100 != 11..19\", \"few\": \"n % 10 = 2..9 and n % 100 != 11..19\", other for the rest; "
    "\"many\" is \"f != 0\", no whole number"))
LT_DECIMAL = ("CLDR 48 lt.xml reads the decimals as a fraction, \"x.x: [←← ir ]→%%fractions-feminine→;\", which the writer "
              "block has no reading for. The rule is the one of CLDR RBNF lt.xml (CLDR version 44), "
              "%spellout-cardinal-masculine \"x.x: ←← kablelis →→;\". VLKK, through the number guide of Visaginas "
              "(knowledge/wiki/audits/numtag/lexicons/lt/pages/visaginas-skaiciu-atmintine.txt): \"Dešimtainės ir "
              "šimtainės skaičiaus dalys skiriamos kableliais\"")
LT_SCALE = ("a scale word from 10^6 takes the plural category of its count: \"1000000: <%spellout-cardinal-masculine< "
            "$(cardinal,one{milijonas}few{milijonai}other{milijonų})$[ >>];\", and the same for milijardas, trilijonas and "
            "kvadrilijonas. ICU 78 (knowledge/wiki/audits/numtag/lexicons/lt/pages/icu78-lt-renderings.txt): \"2000000 du "
            "milijonai\", \"10000000 dešimt milijonų\". VLKK, through the number guide of Visaginas "
            "(knowledge/wiki/audits/numtag/lexicons/lt/pages/visaginas-skaiciu-atmintine.txt): \"3 milijonai\". "
            "The lt.xml of unicode-rbnf 2.5.2 writes the genitive plural after every count from 2: «du milijonų»")
LV_PAGES = "Papers/Languages/Baltic/Latvian/numerals"
LV_PLURAL = PLURALS.format(lang="lv", locales="lv prg", rules=(
    "\"one\": \"n % 10 = 1 and n % 100 != 11\", other for the rest; \"zero\", \"n % 10 = 0 or n % 100 = 11..19\", has the "
    "form of other in the rules of lv.xml"))
LV_SCALE = ("a scale noun after a count that ends in one is singular. Krauze-Krūze and Kacare 1999, «Morfoloģija», Latviešu "
            f"valoda vidusskolai, page \"Skaitļa vārdi\" ({LV_PAGES}/ailab_vidusskolai_morfol_skaitlav.txt): \"Aiz skaitļa "
            "vārda, kas beidzas ar viens, seko lietvārds vienskaitlī.\", with the example \"Man ir 21 gads.\" Tēzaurs.lv, "
            f"\"tūkstotis\" ({LV_PAGES}/tezaurs_tūkstotis.txt): \"Nom. tūkstotis tūkstoši\". CLDR RBNF lv.xml writes the "
            "plural after every count from 2: «divdesmit viens tūkstoši»")
LV_TRILLION = (f"Tēzaurs.lv, \"triljons\" ({LV_PAGES}/tezaurs_triljons.txt): \"Skaitlis, ciparu kopa 1 000 000 000 000.\" "
               f"Tēzaurs.lv, \"biljons\" ({LV_PAGES}/tezaurs_biljons.txt) marks «biljons» as \"sarunvaloda\" and gives it "
               "two values, \"Tūkstoš miljonu\" and \"Tūkstoš miljardu\", the second with the synonym «triljons»")
LV_QUADRILLION = (f"Tēzaurs.lv, \"kvadriljons\" ({LV_PAGES}/tezaurs_kvadriljons.txt): \"Skaitlis, ko raksta ar sešpadsmit cipariem "
                  "(1 000 000 000 000 000; miljons miljardu; tūkstotis triljonu) krievu, franču, amerikāņu skaitīšanas "
                  f"sistēmā.\" Tēzaurs.lv has two words «biljards», and none is 10^15: the game ({LV_PAGES}/tezaurs_biljards.txt), and "
                  f"\"novecojis Dažreiz tā sauc triljonu.\" ({LV_PAGES}/tezaurs_biljards2.txt), an obsolete word for 10^12")
MT_ATTRIBUTIVE = ("the forms before a noun: CLDR RBNF mt.xml has them in the public rule sets %spellout-cardinal-masculine and "
                  "%spellout-cardinal-feminine (\"2: żewġ;\", \"11: ħdax-il;\", \"100: mitt;\"), and the counting forms in the "
                  "private rule sets that %spellout-numbering reads (\"2: tnejn;\", \"11: ħdax;\", \"100: mija[ u →→];\")")
MT_LAWS = "Papers/Languages/Semitic/Maltese/laws_of_malta_number_forms.txt"
MT_LIST = "Wiktionary (en), Module:number list/data/mt (Papers/Languages/Semitic/Maltese/wiktionary_maltese_number_list.json)"
MT_TENS = ("the unit before a ten is the counting form, also before a noun and before «elf». Laws of Malta, chapter 68, article 6: "
           "«tmienja u erbgħin siegħa»; chapter 386: «sitta u erbgħin elf». Ten chapters hold 433 such numbers and none with the "
           f"form before a noun ({MT_LAWS}). {MT_LIST} gives an attributive form to 2 to 19 and to no number from 20 to 99")
MT_HUNDREDS = (f"{MT_LIST}: 'numbers[300] = {{ cardinal = \"tliet mija\", attr_cardinal = \"[[tliet]] [[mitt]]\", }}', and the same "
               "for 400 to 900. Laws of Malta, chapter 9: «ħames mitt euro», «ħames mitt elf»; ten chapters hold 68 «mitt» and no "
               f"«mija» directly before a noun, «elf» or «miljun» ({MT_LAWS})")
WELSH = "Papers/Languages/Celtic/Welsh/"
CY_GPC = f"Geiriadur Prifysgol Cymru ({WELSH}gpc_numerals/)"
CY_GRAMMAR = f"J. Morris Jones, A Welsh Grammar (1913), § 154 i (1), p. 258 ({WELSH}morris_jones1913_welsh_grammar_djvu.txt)"
CY_STYLE = ("Arddulliadur Gwasanaeth Cyfieithu Llywodraeth Cymru, 2026 "
            f"({WELSH}llywodraeth_cymru2026_arddulliadur_gwasanaeth_cyfieithu.txt)")
CY_COURSE = ("Mathemateg bob dydd 1, section 1.3, Open University "
             f"({WELSH}openlearn_mathemateg_bob_dydd_1_3_rhifau_mawr.txt)")
CY_TEN = (f"a bare 10 is «deg»: {CY_STYLE}, «ffigurau, rhifau a rhifolion»: \"rhowch y rhifau ‘un’ i ‘deg’ mewn geiriau\"; "
          f"{CY_GPC}, «deg»: \"Un yn fwy na naw neu’n llai nag un ar ddeg\"")
CY_HUNDRED = (f"a bare 100 is «cant»: {CY_GRAMMAR}: \"100, cant, cann\"; {CY_GPC}, «cant»: \"Deg o ddegau neu bum ugain\"")
CY_VIGESIMAL = (f"the vigesimal numbers. {CY_GRAMMAR}: \"11, un ar ddeg\", \"18, deunaw\", \"21, un ar hugain\", \"30, deg ar "
                "hugain\", \"31, un ar ddeg ar hugain\", \"40, deugain\", \"41, un a deugain or deugain ac un\", \"60, trigain\", "
                f"\"80, pedwar ugain\". {CY_GPC}, «ugain»: \"‘un (dau … pymtheg) ar hugain’\"; «deg»: \"deg ar hugain, deg a "
                "deugain, deg a thrigain, deg a phedwar ugain\"; «deuddeg»: \"deuddeg ar hugain, deuddeg a deugain, deuddeg a "
                "thrigain\"; «deunaw»: \"‘deunaw ar hugain’, ‘deunaw a phedwar ugain’\"; «hanner»: \"hanner cant: fifty\", "
                "where the grammar has \"50, deg a deugain\"")
CY_WHOLE = f"{CY_VIGESIMAL}. The sources give whole numbers only, so a number with decimals has the default form"
CY_HUNDREDS = (f"{CY_COURSE}: \"un cant a chwech\", \"dau gant a dau ddeg wyth\", \"pedwar cant ac wyth deg saith\", \"pum cant ac "
               "un\", \"chwe chant a phum deg pum\", \"Saith cant a chwe deg pum\", \"wyth cant ac wyth deg saith\", \"naw cant a "
               "deg\". J. Morris Jones, § 154 iii (3), p. 260: \"376, tri chant\". The CLDR rules write «dau cant dau ddeg wyth», "
               "with no conjunction and no mutation")
CY_AND = (f"the conjunction is «ac» before a vowel and before «wyth», and «a» with the aspirate mutation of c, p and t before the "
          f"other words. {CY_COURSE}: \"ac un\", \"ac wyth deg saith\", \"a phum deg pum\", \"a chwech\", \"a dau ddeg wyth\". "
          f"{CY_STYLE}: \"dwy fil a thri ar hugain\", \"mil naw cant a phedwar ugain\", \"ac ugain\"")
CY_VIGESIMAL_HUNDREDS = (
    f"{CY_AND}. {CY_GRAMMAR}: \"101, cant ac un\". {CY_GPC}, «cant»: \"cant a deuddeg o bwysi\" (112); «saith»: \"cant a ’thri ar "
    "ddec a daugain\" (153, from 1567); «pump»: \"chwech cant a phumb ar hugain\" (625, from 1693). SILVER: the other numbers from 110 "
    f"to 199 follow the rule of 101. {CY_GRAMMAR} prints \"120, chwech ugain, chweugain\" and \"140, saith ugain, etc.\", {CY_GPC}, «ugain», lists "
    "«wyth ugain» (160) and «naw ugain» (180), and no source that was read prints 150")
GA_GRAMMAR = ("Gramadach na Gaeilge: An Caighdeán Oifigiúil (Seirbhís Thithe an Oireachtais, 2017; "
              "Papers/Languages/Celtic/Irish/caighdean_oifigiuil2017_gramadach_na_gaeilge.pdf)")
GA_COUNT = (f"{GA_GRAMMAR}, § 9.2.2 (a), p. 143: «céad», «míle», «milliún» and «billiún» are nouns, and a number from 2 to 19 "
            "before one is a number before a noun: \"ceithre chéad; dhá chéad míle; naoi milliún déag; dhá bhilliún; ocht "
            "mbilliún\"")
GA_MUTATION = (f"{GA_COUNT}. § 9.3.1 (h) and (i), p. 145: aon, dhá, trí, ceithre, cúig and sé lenite the noun, and seacht, "
               "ocht, naoi and deich eclipse it")
GA_LARGE = (f"{GA_GRAMMAR}, § 9.2.3 (b), p. 144, the system of the counting numbers: \"úsáidtear an mhaoluimhir móide an "
            "t-ainmfhocal lom (céad, míle, etc.) gan chlaochlú, e.g., 24,000 – fiche a ceathair míle\"; table 9E: \"74,048 "
            "seachtó a ceathair míle, daichead a hocht\", \"116,104 céad a sé déag míle, céad a ceathair\"; § 9.2.2 (b): "
            "\"fiche míle; tríocha milliún\". The CLDR rules write «fiche is ceithre mhíle» for 24000, which the grammar does not "
            "print")
GA_SEPARATOR = (f"{GA_GRAMMAR}, table 9D, p. 143: \"1,001 míle a haon\" and \"1,126 míle, céad fiche a sé\"; table 9E, p. 144: "
                "\"74,048 seachtó a ceathair míle, daichead a hocht\"; table 9Z, p. 166, for 1/3,234,567: \"an trí mhilliún, dhá "
                "chéad tríocha is ceithre mhíle, cúig chéad seasca seachtú cuid\", with a comma after «milliún» too. SILVER: a "
                "last part below 20 has no comma and one from 20 has it, a limit that these examples show and no page states. "
                "§ 9.6.4, p. 167, prints 500,043 with no comma: \"cúig chéad míle daichead a trí\"")
SW_WIKI = "Wikipedia ya Kiswahili, page «{page}» (Papers/Languages/Niger-Congo/Bantu/Swahili/swwiki_{file}.wikitext)"
SW_REST = ("from 1001 to 9999 a last part below 100 and a hundred with nothing after it follow «na». A hundred with a rest keeps the "
           "comma of the CLDR rule \"1000: elfu ←←[, →→];\". " + SW_WIKI.format(page="Ugaidi Kusini kwa Sahara", file="Ugaidi_Kusini_kwa_Sahara") + ": \"elfu mbili na sita "
           "(2006)\", \"elfu mbili na kumi na moja (2011)\". " + SW_WIKI.format(page="Elfu", file="Elfu")
           + ": \"Elfu moja na moja|1001\"")
SW_HUNDRED = ("«na» before a hundred with nothing after it. The evidence is a teaching book and Wikipedia, and no grammar. Simba and "
              "others 1994, Kiswahili Book for Peace Corps Tanzania, ERIC ED402737 (Papers/Languages/Niger-Congo/Bantu/Swahili/"
              "simba1994_kiswahili_book_peace_corps_tanzania_ERIC_ED402737.pdf), PDF page 68 (printed 60): \"shilingi elfu "
              "moja na mia moja\" for prices that add up to 1100; PDF page 256 (printed 256): \"elfu sita na mia tano\". "
              + SW_WIKI.format(page="Elfu moja na mia moja", file="Elfu_moja_na_mia_moja") + ", on 1100. "
              + SW_WIKI.format(page="UNAMIR", file="UNAMIR") + ": \"wanajeshi elfu nne na mia tano\", \"elfu mbili na mia tano\"")
SW_FROM_10000 = ("the CLDR rule 1000 with its comma: \"elfu kumi na moja\" is 11000, so «na» cannot stand before a last part of 1 "
                 "to 9 there")


def cy_and(gender: str, two: str, three: str, four: str) -> tuple:
    """The part of 1 to 99 after a hundred, with its conjunction."""
    units = f"=%spellout-cardinal-{gender}=;"
    return CY_AND, [("1", f"' ac {units}"), ("2", f"' a {two};"), ("3", f"' a {three};"), ("4", f"' a {four};"), ("5", "' a phump;"),
                    ("6", f"' a {units}"), ("8", f"' ac {units}"), ("9", f"' a {units}"), ("11", f"' ac {units}"),
                    ("20", f"' a {units}"), ("30", f"' a thri deg[ →%spellout-cardinal-{gender}→];"),
                    ("40", f"' a phedwar deg[ →%spellout-cardinal-{gender}→];"),
                    ("50", f"' a phum deg[ →%spellout-cardinal-{gender}→];"), ("60", f"' a {units}"), ("80", f"' ac {units}"),
                    ("90", f"' a {units}")]


def cy_hundreds(part: str, one: str) -> list[tuple]:
    """The rules from 100 to 999; ``one`` is the hundred of 101 to 199."""
    words = [one, "dau gant", "tri chant", "pedwar cant", "pum cant", "chwe chant", "saith cant", "wyth cant", "naw cant"]
    return [(str(100 * n), f"{word}[→%%{part}→];") for n, word in enumerate(words, 1)] + [("1000", "=#,##0=;")]


ENTRY_KEYS = {"cldr", "file", "cardinal", "ordinal", "gender", "scale", "replace", "onp_words", "round", "maximum", "plural",
              "ordinal_gender", "year", "decimal_text", "rulesets", "note"}
# lang: CLDR version of the XML (None, with "file", where no CLDR release has its rules), the rule set of each form
# ("ordinal" None where the XML has no spellout-ordinal), the cardinal rule sets of each gender (a name, or
# (name, variant name, source[, "whole_only"]) for a later variant), the ordinal rule sets of each
# gender ("ordinal_gender"), the rule set of a year ("year") where it is not the cardinal, the scale and its reason (writer-only lexicons), word replacements
# {CLDR word: (word, source)}, the words where ovos-number-parser differs ("onp_words": (pattern, source)), a "round" text
# for a rule {(rule set, base value): (text, source)}, the plural categories of a "$(cardinal,...)$" rule, "rulesets"
# {name: (source, [(base value, text[, radix[, source]])])}, and notes on the conversion. The rules of "rulesets" are a rule
# set that the XML lacks, or replace the rules of an XML rule set from their first base value on; a "=#,##0=;" rule at the
# end stops the rule set there. With None as the source, each rule has its own and replaces or joins one rule of the XML.
TABLE = {
    "af": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("long", "«miljard» is 10^9 and «biljoen» 10^12, the long scale")},
    "am": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("short", "«ቢሊዮን» is 10^9 and «ቲሪሊዮን» 10^12, the short scale")},
    "cy": {"cldr": 47, "cardinal": "spellout-cardinal-masculine", "ordinal": None,
           "scale": ("short", "«biliwn» is 10^9 and «triliwn» 10^12, the short scale"),
           "gender": {"masculine": ["spellout-cardinal-masculine", ("vigesimal", "vigesimal", CY_WHOLE, "whole_only")],
                      "feminine": ["spellout-cardinal-feminine"]},
           "rulesets": {"vigesimal": (CY_VIGESIMAL, [
               ("-x", "minws →→;"), ("0", "=%spellout-cardinal-masculine=;"), ("11", "un ar ddeg;"), ("12", "deuddeg;"),
               ("13", "tri ar ddeg;"), ("14", "pedwar ar ddeg;"), ("15", "pymtheg;"), ("16", "un ar bymtheg;"),
               ("17", "dau ar bymtheg;"), ("18", "deunaw;"), ("19", "pedwar ar bymtheg;"), ("20", "ugain;"),
               ("21", "→→ ar hugain;", "20"),
               ("40", "deugain;"), ("41", "→→ a deugain;", "20"), ("50", "hanner cant;"), ("51", "→→ a deugain;", "20"),
               ("60", "trigain;"), ("61", "→→ a thrigain;", "20"), ("80", "pedwar ugain;"),
               ("81", "→→ a phedwar ugain;", "20"), *cy_hundreds("and-vigesimal", "cant")]),
               "and-vigesimal": (CY_VIGESIMAL_HUNDREDS, [
                   ("1", "' ac un;"), ("2", "' a dau;"), ("3", "' a thri;"), ("4", "' a phedwar;"), ("5", "' a phump;"),
                   ("6", "' a =%vigesimal=;"), ("8", "' ac wyth;"), ("9", "' a =%vigesimal=;"), ("11", "' ac un ar ddeg;"),
                   ("12", "' a deuddeg;"), ("13", "' a thri ar ddeg;"), ("14", "' a phedwar ar ddeg;"), ("15", "' a phymtheg;"),
                   ("16", "' ac un ar bymtheg;"), ("17", "' a =%vigesimal=;"), ("19", "' a phedwar ar bymtheg;"),
                   ("20", "' ac ugain;"), ("21", "→→ ar hugain;", "20"), ("40", "' a deugain;"), ("41", "→→ a deugain;", "20"),
                   ("50", "' a hanner cant;"), ("51", "→→ a deugain;", "20"), ("60", "' a thrigain;"),
                   ("61", "→→ a thrigain;", "20"), ("80", "' a phedwar ugain;"), ("81", "→→ a phedwar ugain;", "20")]),
               "spellout-cardinal-masculine": (CY_HUNDREDS, cy_hundreds("and-masculine", "un cant")),
               "spellout-cardinal-feminine": (CY_HUNDREDS, cy_hundreds("and-feminine", "un cant")),
               "and-masculine": cy_and("masculine", "dau", "thri", "phedwar"),
               "and-feminine": cy_and("feminine", "dwy", "thair", "phedair"),
               "spellout-cardinal-masculine-before-consonant": ("the tens read 3 to 9 only", [("10", "=#,##0=;")])},
           "round": {(f"spellout-cardinal-{gender}", value): (text, why) for gender in ("feminine", "masculine")
                     for value, text, why in (("10", "deg;", CY_TEN), ("100", "cant;", CY_HUNDRED))},
           "maximum": {"cardinal": ("999", f"{CY_GRAMMAR} prints \"1000, mil\", \"2000, dwyfil\" and \"3000, teirmil or tair mil\", "
                                    "where the CLDR rules write «un mil», «dau mil» and «tri mil». The cardinal stops at 999")},
           "note": ("The cardinal with no gender is the masculine, as %spellout-numbering reads it: "
                    f"\"0: =%spellout-cardinal-masculine=;\". It is the decimal system. {CY_STYLE} prints \"a dau ddeg un\", "
                    f"\"wyth deg\", \"un deg saith\" and \"dau ddeg pwynt un pump\"; {CY_COURSE} prints \"chwe deg pum mil\", "
                    f"\"phum deg\" and \"naw deg pedwar\"; {CY_GPC} prints \"pedwar deg: forty\". The zero is «dim»: {CY_GPC}, "
                    "«dim»: \"y ffigur sy’n cynrychioli diddim, dimnod, sero\", and the Arddulliadur reads 1900 as \"un naw dim "
                    "dim\". The forms before a noun (pum, chwe, can, deng) are no part of the block. The XML has no ordinal rule "
                    "set")},
    "eo": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "maximum": {
               "cardinal": ("999999999999999", "The rule 1000000000000000 writes «biliardo», a word that the eo reader does "
                            "not read (tests/test_grammar_eo.py, test_biliardo_is_no_esperanto_number, after PMEG 23.2). "
                            "The cardinal stops at 10^15 - 1"),
               "ordinal": ("999999999999999", "The ordinal reads %spellout-cardinal, so it stops at 10^15 - 1 as the "
                           "cardinal does")}},
    "fil": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
            "scale": ("short", "«bilyón» is 10^9 and «trilyón» 10^12, the short scale")},
    "ga": {"cldr": 47, "cardinal": "spellout-numbering", "ordinal": None,
           "scale": ("short", "«billiún» is 10^9 and «trilliún» 10^12, the short scale"),
           "replace": {"a náid": ("náid", GA_GRAMMAR + ", § 9.2.1 (a), p. 142: \"Cuirtear an mhír a roimh uimhreacha ó 1–19\", "
                                  "and table 9A: \"0–10 náid/neamhní, a haon, a dó, a trí\": the zero takes no particle"),
                       "pointe": ("ponc", GA_GRAMMAR + ", § 9.7 (a), p. 168: \"1.7 – a haon ponc a seacht; 22.4 – fiche a dó "
                                  "ponc a ceathair; 84.22 – ochtó a ceathair ponc a dó a dó\"")},
           "rulesets": {
               "spellout-numbering": (GA_SEPARATOR, [
                   ("1000", "←%%thousands←[→%%last-part→];"), ("1000000", "←%%millions←[→%%last-part→];"),
                   ("1000000000", "←%%billions←[→%%last-part→];"), ("1000000000000", "=#,##0=;")]),
               "last-part": (GA_SEPARATOR, [("1", "' =%spellout-numbering=;"), ("20", "', =%spellout-numbering=;")]),
               "spellout-cardinal-prefixpart": ("the calls read 2 to 19 only", [("20", "=#,##0=;")]),
               "thousands": (f"{GA_MUTATION}. Table 9E, p. 144: \"13,452 trí mhíle dhéag, ceithre chéad caoga a dó\". From 20: "
                             f"{GA_LARGE}", [
                   ("1", "míle;"), ("2", "=%%spellout-cardinal-prefixpart= =%%thousand=;"),
                   ("11", "=%%spellout-cardinal-prefixpart= =%%thousand= dhéag;"), ("20", "=%spellout-numbering= míle;")]),
               "millions": (f"{GA_MUTATION}. Table 9C, p. 143: \"5,000,000 cúig mhilliún\". From 20: {GA_LARGE}", [
                   ("1", "milliún;"), ("2", "=%%spellout-cardinal-prefixpart= =%%million=;"),
                   ("11", "=%%spellout-cardinal-prefixpart= =%%million= déag;"), ("20", "=%spellout-numbering= milliún;")]),
               "billions": (f"{GA_MUTATION}. Table 9C, p. 143: \"17,000,000,000 seacht mbilliún déag\". The CLDR rules write "
                            f"«billiún» with no mutation. From 20: {GA_LARGE}", [
                   ("1", "billiún;"), ("2", "=%%spellout-cardinal-prefixpart= =%%billion=;"),
                   ("11", "=%%spellout-cardinal-prefixpart= =%%billion= déag;"), ("20", "=%spellout-numbering= billiún;")]),
               "billion": (GA_MUTATION, [("1", "bhilliún;"), ("7", "mbilliún;"), ("11", "→→;")])},
           "maximum": {"cardinal": ("999999999999", GA_GRAMMAR + ", § 9.2.2, p. 143, names céad, míle, milliún and billiún, "
                                    "and no word above them, so the cardinal stops at 10^12 - 1")},
           "note": ("The rule set is the counting form, the number with no noun: " + GA_GRAMMAR + ", § 9.2, p. 142: \"Tugtar "
                    "maoluimhir ar uimhir a úsáidtear i gcomhaireamh lom\", \"a haon; a trí déag\". Tables 9A, 9B and 9D print "
                    "the same words as the CLDR rules from 1 to 999. From 10000 to 19999 the grammar prints two systems, and the "
                    "block has the one of CLDR, \"trí mhíle dhéag\" and not \"trí déag míle\". The numbers before a noun (dhá, "
                    "ceithre) are no part of the block. The XML has no ordinal rule set")},
    "hy": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": None,
           "scale": ("long", "«միլիար» is 10^9 and «բիլիօն» 10^12, the long scale")},
    "ka": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": None,
           "scale": ("long", "«მილიარდ» is 10^9 and «ბილიონ» 10^12, the long scale")},
    "kk": {"cldr": 45, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "scale": ("short", "«миллиард» is 10^9 and «триллион» 10^12, the short scale")},
    "km": {"cldr": 44, "cardinal": "spellout-numbering", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE),
           "note": ("The cardinal form reads %spellout-numbering: %spellout-cardinal is \"0: =%spellout-numbering=;\" "
                    "alone, with no -x rule and no x.x rule.")},
    "lo": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE),
           "replace": {
               "ศูนย์": ("ສູນ", LAO + ", «ສູນ», Etymology 3, Numeral: \"# [[zero]].\"; " + LAO_MODULE
                         + ": 'numbers[0] = { cardinal = \"ສູນ\", }'"),
               "ลบ": ("ລົບ", f"lo.wikipedia, «ຈຳນວນຖ້ວນ» ({LAO_FILE}): \"[[ຈຳນວນທຳມະຊາດ]]ລົບ ([[−1]], −2, −3, "
                      "...)\": the negative numbers are the natural numbers with «ລົບ»"),
               "จุด": ("ຈຸດ", LAO + ", «ຈຸດ»: \"# [[point]] (location, position)\", the derived term "
                       "\"ຈຸດທົດສະນິຍົມ<t:[[decimal point]]>\""),
               "ร้อย": ("ຮ້ອຍ", LAO + ", «ຮ້ອຍ», Numeral: \"# [[hundred]]\"; " + LAO_MODULE
                        + ": 'numbers[100] = { cardinal = { \"ຮ້ອຍ\", \"ຮ້ອຽ\" } }'"),
               "พัน": ("ພັນ", LAO + ", «ພັນ», Numeral: \"# [[thousand]]\"; " + LAO_MODULE
                       + ": 'numbers[1000] = { cardinal = { \"ພັນ\" } }'"),
               "หมื่น": ("ໝື່ນ", LAO + ", «ໝື່ນ», Numeral: \"# {{cln|lo|cardinal numbers}} [[ten thousand]]\""),
               "แสน": ("ແສນ", LAO + ", «ແສນ», Numeral: \"# {{cln|lo|cardinal numbers}} [[hundred thousand]]\""),
               "ล้าน": ("ລ້ານ", LAO + ", «ລ້ານ», Etymology 1, Number: \"# [[million]]\""),
               "ที่": ("ທີ່", LAO_MODULE + ": 'num.ordinal = { \"ທີ່\" .. (num.cardinal[1] or num.cardinal) }'"),
           },
           "note": ("CLDR lo.xml writes the zero, the minus word, the decimal word, the words of 100 to 10^6 and the "
                    "ordinal prefix in the Thai script (ศูนย์, ลบ, จุด, ร้อย, พัน, หมื่น, แสน, ล้าน, ที่). The writer "
                    "replaces each with the Lao word; the source of each replacement is in the rule set source.")},
    "lt": {"cldr": 48, "cardinal": "spellout-cardinal-masculine", "ordinal": None,
           "gender": {"masculine": ["spellout-cardinal-masculine"], "feminine": ["spellout-cardinal-feminine"]},
           "replace": {"mīnus": ("minus", "Wiktionary (en), \"minus\" (knowledge/wiki/audits/numtag/lexicons/lt/pages/"
                                 "wikt-minus.txt): Lithuanian, \"Preposition\", \"minus\". The minus word of "
                                 "numtag/lexicon/lt.json is this dictionary form: Lithuanian spelling has no long i")},
           "decimal_text": ("←← kablelis →→;", LT_DECIMAL),
           "onp_words": (r"\b(milijon|milijard|trilijon|kvadrilijon)(?:as|ai|ų)\b", LT_SCALE),
           "plural": [{"category": "one", "mod10": [1], "not_mod100": list(range(11, 20)), "source": LT_PLURAL},
                      {"category": "few", "mod10": list(range(2, 10)), "not_mod100": list(range(11, 20)),
                       "source": LT_PLURAL}],
           "note": ("The cardinal with no gender is the masculine, as %spellout-numbering reads it: "
                    "\"0: =%spellout-cardinal-masculine=;\". The XML has no ordinal rule set.")},
    "lv": {"cldr": 47, "cardinal": "spellout-cardinal-masculine", "ordinal": None,
           "gender": {"masculine": ["spellout-cardinal-masculine"], "feminine": ["spellout-cardinal-feminine"]},
           "replace": {"tūkstoši": ("$(cardinal,one{tūkstotis}other{tūkstoši})$", LV_SCALE),
                       "miljoni": ("$(cardinal,one{miljons}other{miljoni})$", LV_SCALE),
                       "miljardi": ("$(cardinal,one{miljards}other{miljardi})$", LV_SCALE),
                       "biljoni": ("$(cardinal,one{triljons}other{triljoni})$", LV_TRILLION),
                       "biljons": ("triljons", LV_TRILLION),
                       "biljardi": ("$(cardinal,one{kvadriljons}other{kvadriljoni})$", LV_QUADRILLION),
                       "biljards": ("kvadriljons", LV_QUADRILLION)},
           "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": LV_PLURAL}],
           "note": ("The cardinal with no gender is the masculine, as %spellout-numbering reads it: "
                    "\"0: =%spellout-cardinal-masculine=;\". The XML has no ordinal rule set.")},
    "mt": {"cldr": 44, "cardinal": "spellout-cardinal-type-b-masculine", "ordinal": None,
           "gender": {"masculine": ["spellout-cardinal-type-b-masculine",
                                    ("spellout-cardinal-masculine", "attributive", MT_ATTRIBUTIVE, "whole_only")],
                      "feminine": ["spellout-cardinal-type-b-feminine",
                                   ("spellout-cardinal-feminine", "attributive", MT_ATTRIBUTIVE, "whole_only")]},
           "replace": {f"→%spellout-cardinal-{gender}→ u ]": (f"→%spellout-cardinal-type-b-{gender}→ u ]", MT_TENS)
                       for gender in ("masculine", "feminine")},
           "round": {(f"spellout-cardinal-{gender}", "300"): ("←%spellout-cardinal-masculine← mitt;", MT_HUNDREDS)
                     for gender in ("masculine", "feminine")},
           "note": ("The cardinal with no gender is the counting form that %spellout-numbering reads: "
                    "\"0: =%%spellout-cardinal-type-b-masculine=;\". The forms before a noun are the later variant of each "
                    "gender, with the name attributive. The rule 0 of %%thousands, \"ERROR-=0=\", writes digits, and "
                    "no rule reaches it: the rule 3000 reads a quotient from 3 to 10. The XML has no ordinal rule set.")},
    "my": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE)},
    "sq": {"cldr": 44, "cardinal": "spellout-cardinal-masculine", "ordinal": None,
           "gender": {"masculine": ["spellout-cardinal-masculine"], "feminine": ["spellout-cardinal-feminine"]},
           "note": ("The cardinal with no gender is the masculine, as %spellout-numbering reads it: "
                    "\"0: =%spellout-cardinal-masculine=;\". The XML has no ordinal rule set.")},
    "sr": {"cldr": None, "file": ("unicode_rbnf 2.5.2, unicode_rbnf/rbnf/sr.xml; the $(cardinal,...)$ rules of this "
                                  "file are in no CLDR release from 44 to 49"),
           "cardinal": "spellout-cardinal-masculine", "ordinal": "spellout-ordinal",
           "gender": {"masculine": ["spellout-cardinal-masculine"], "feminine": ["spellout-cardinal-feminine"],
                      "neuter": ["spellout-cardinal-neuter"]},
           "maximum": {"ordinal": ("999", "the rule set has no rule from 1000: its last rule, "
                                          "\"400: ←%spellout-cardinal-feminine←сто→%%ordti→;\", reads 1000 as «десетстоти», "
                                          "a quotient of 10 before «сто». The ordinal stops at 999")},
           "round": {(name, value): (f"{word};", SR_HUNDREDTH.format(rule=rule, word=word))
                     for name, value, rule, word in (("spellout-ordinal", "200", "двеста", "двестоти"),
                                                      ("spellout-ordinal", "300", "триста", "тристоти"))},
           "plural": [{"category": "one", "mod10": [1], "not_mod100": [11], "source": SR_PLURAL},
                      {"category": "few", "mod10": [2, 3, 4], "not_mod100": [12, 13, 14], "source": SR_PLURAL}],
           "note": ("The cardinal with no gender is the masculine, as %spellout-numbering reads it: "
                    "\"0: =%spellout-cardinal-masculine=;\".")},
    "sw": {"cldr": 47, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal",
           "rulesets": {
               "spellout-cardinal": (None, [("1000", "elfu ←←[→%%thousand-rest→];", None, SW_REST),
                                            ("10000", "elfu ←←[, →→];", "1000", SW_FROM_10000)]),
               "thousand-rest": ("Not a CLDR rule set. It holds the text between the thousands and the rest of a number", [
                   ("1", "' na =%spellout-cardinal=;"),
                   *(rule for n in range(100, 1000, 100) for rule in (
                       (str(n), "' na =%spellout-cardinal=;", None, SW_HUNDRED),
                       (str(n + 1), "', =%spellout-cardinal=;")))])},
           "onp_words": (r"(elfu (?:moja|mbili|tatu|nne|tano|sita|saba|nane|tisa))(?:,| na) (?!mia \w+ na )", SW_REST + ". " + SW_HUNDRED),
           "note": ("%spellout-ordinal writes \"wa =%spellout-cardinal=;\" from 3: the ordinal holds the particle «wa», which "
                    "is the form for a noun of the class of «mtu». The writer gets no noun, so it writes no other "
                    "class")},
    "th": {"cldr": 44, "cardinal": "spellout-cardinal", "ordinal": "spellout-ordinal", "scale": ("short", NO_SCALE)},
    **ENTRIES,
}

SR_LATIN = dict(zip("абвгдђежзијклљмнњопрстћуфхцчџш",
                    "a b v g d đ e ž z i j k l lj m n nj o p r s t ć u f h c č dž š".split(), strict=True))
SR_LATIN_SOURCE = ("Wikipedia (en), \"Serbian Cyrillic alphabet\", oldid 1380570209 "
                   "(Papers/Languages/Slavic/Serbo-Croatian/wikipedia_en_serbian_cyrillic_alphabet.wikitext): \"Serbian "
                   "Cyrillic and Gaj’s Latin alphabet have a one-to-one correspondence. The Latin digraphs Lj, Nj, and Dž "
                   "are treated as single letters\", with the Latin letter of each Cyrillic letter in its table")
# A lexicon that extends a language of TABLE and writes its block in another script: (language, letters, source).
SCRIPTS = {"sr-Latn": ("sr", SR_LATIN, SR_LATIN_SOURCE)}


def cldr_name(lang: str) -> str:
    if TABLE[lang]["cldr"] is None:
        return f"CLDR RBNF {lang}.xml ({TABLE[lang]['file']})"
    return f"CLDR RBNF {lang}.xml (CLDR version {TABLE[lang]['cldr']})"


def read_xml(lang: str) -> dict[str, list[dict]]:
    """Each rule set of the XML: its rules as {"value", "text"} and "radix" where the rule has one."""
    root = ET.parse(XML / f"{lang}.xml").getroot()
    grouping = next(g for g in root.iter("rulesetGrouping") if g.get("type") == "SpelloutRules")
    return {rs.get("type"): [{"value": r.get("value"), "text": r.text or "", **({"radix": r.get("radix")} if r.get("radix") else {})}
                             for r in rs.iter("rbnfrule")] for rs in grouping.iter("ruleset")}


def rule_sets(lang: str) -> dict[str, list[dict]]:
    """The rule sets of the XML with the "rulesets" of TABLE."""
    out = read_xml(lang)
    for name, (why, rules) in TABLE[lang].get("rulesets", {}).items():
        new = [{key: part for key, part in zip(("value", "text", "radix", "source"), rule) if part} for rule in rules]
        own = {rule["value"] for rule in new}
        kept = [rule for rule in out.get(name, []) if rule["value"] not in own
                and (why is None or base_value(rule) < base_value(new[0]))]
        out[name] = sorted(kept + new, key=base_value)
    return out


def base_value(rule: dict) -> int:
    """-1 for a special rule such as "-x"."""
    return int(rule["value"]) if rule["value"].isdigit() else -1


def writes_digits(text: str) -> bool:
    return "#" in text or re.search(r"=0[0,.]*=", text) is not None


def calls(text: str) -> set[str]:
    return set(re.findall(r"%%?([\w-]+)", text))


def is_number_rule(rule: dict) -> bool:
    return rule["value"].isdigit() and not writes_digits(rule["text"]) and rule["text"] != "ERROR;"


def reached(xml: dict, start: list[str]) -> list[str]:
    """The rule sets that ``start`` reaches through its number rules and its -x rule, in XML order."""
    seen, todo = set(), list(start)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        for rule in xml[name]:
            if is_number_rule(rule) or rule["value"] == "-x":
                todo += sorted(calls(rule["text"]))
    return [name for name in xml if name in seen]


def convert_text(lang: str, text: str) -> str:
    if text.startswith("'"):
        text = text[1:]
    text = re.sub(r"%%?([\w-]+)", r"%\1", text)
    for old, (new, _) in TABLE[lang].get("replace", {}).items():
        text = text.replace(old, new)
    return text


def radix(rule: dict) -> int:
    return int(re.sub(r"[\s,.]", "", rule.get("radix", "10")))


def divisor(rule: dict) -> int:
    radix_, base, value = radix(rule), int(rule["value"]), 1
    while value * radix_ <= base:
        value *= radix_
    return value


def rolls_back(numbers: list[dict], k: int) -> bool:
    """Whether a number that the rule k reads can roll back: the rule has a quotient and a remainder, its base value
    is no even multiple of its divisor, and an even multiple lies below the base value of the next rule."""
    rule, d = numbers[k], divisor(numbers[k])
    base = int(rule["value"])
    if not k or "←" not in rule["text"] or "→" not in rule["text"] or not base % d:
        return False
    first = base + d - base % d
    return k + 1 == len(numbers) or first < int(numbers[k + 1]["value"])


def convert_rules(lang: str, name: str, rules: list[dict]) -> list[dict]:
    """The number rules and the -x rule, converted; a rule that rolls back gets the text of the rule before it as "round",
    and a rule of the "round" table gets the text of the table."""
    kept = [rule for rule in rules if rule["value"] == "-x" or is_number_rule(rule)]
    numbers = [rule for rule in kept if rule["value"] != "-x"]
    out = []
    for rule in kept:
        new = {"value": rule["value"], "text": convert_text(lang, rule["text"])}
        if "radix" in rule:
            new["radix"] = radix(rule)
        sources = [rule["source"][0].upper() + rule["source"][1:] + "."] if "source" in rule else []
        if rule["text"].startswith("'"):
            sources.append(APOSTROPHE)
        if "radix" in rule and str(new["radix"]) != rule["radix"]:
            sources.append(RADIX.format(radix=rule["radix"]))
        if rule["value"] != "-x" and rolls_back(numbers, numbers.index(rule)):
            before = numbers[numbers.index(rule) - 1]
            if ("←" in before["text"] or "→" in before["text"]) and divisor(before) != divisor(rule):
                sys.exit(f"{lang}: the rule {rule['value']} rolls back to a rule with another divisor")
            new["round"] = convert_text(lang, before["text"])
            sources.append(ROLLBACK)
        if (name, rule["value"]) in TABLE[lang].get("round", {}):
            new["round"], why = TABLE[lang]["round"][name, rule["value"]]
            sources.append(why + ".")
        if sources:
            new["source"] = " ".join(sources)
        out.append(new)
    return out


def maximum(xml: dict, names: list[str]) -> str:
    """One less than the smallest digit fallback base among the rule sets."""
    bases = [int(rule["value"]) for name in names for rule in xml[name] if rule["value"].isdigit() and "#" in rule["text"]]
    if not bases:
        sys.exit(f"no digit fallback in {names}: the maximum of the form is unknown")
    return str(min(bases) - 1)


def scale_rule_texts(xml: dict, cardinal: str) -> str:
    texts = [f"\"{rule['value']}: {rule['text']}\"" for rule in xml[cardinal]
             if rule["value"] in ("1000000000", "1000000000000")]
    return ", ".join(texts)


def decimal_block(lang: str, xml: dict, cardinal: str) -> dict:
    rule = next((r for r in xml[cardinal] if r["value"] == "x.x"), None)
    where = f"{cldr_name(lang)}, %{cardinal}"
    if "decimal_text" in TABLE[lang]:
        text, why = TABLE[lang]["decimal_text"]
        rule, where = {"value": "x.x", "text": text}, f"{where}: {why}"
    if by_place := re.fullmatch(r"←← (\S+) →%%(\S+)→;", rule["text"]) if rule else None:
        word, name = by_place.groups()
        rows = [(r["value"], re.fullmatch(rf"(.+) ←%{cardinal}←;", r["text"])) for r in xml[name]]
        places = [match.group(1) for k, (value, match) in enumerate(rows, 1) if match and value == "1" + "0" * k]
        return {"word": word, "place_words": places, "places": 3, "read": "number", "source": (
            f"{where} \"x.x: {rule['text']}\" and %{name} \"10: {xml[name][0]['text']}\", \"100: {xml[name][1]['text']}\": the whole "
            "part, the word, the word of the power of ten and the decimals as one count.")}
    match = re.fullmatch(r"←←([\s\u200b]*)(\S+?)([\s\u200b]*)→→→?;", rule["text"]) if rule else None
    if not match:
        sys.exit(f"{lang}: the x.x rule {rule and rule['text']!r} is not «←← word →→»")
    word = convert_text(lang, match.group(2))
    source = (f"{where} \"x.x: {rule['text']}\": the whole part, the word, then each decimal digit. The writer "
              "puts a space between the parts")
    if word != match.group(2):
        source += f"; «{match.group(2)}» is «{word}»: {TABLE[lang]['replace'][match.group(2)][1]}"
    if " " not in match.group(1) + match.group(3):
        source += "; the rule joins them with " + ("U+200B" if "\u200b" in rule["text"] else "no space")
    return {"word": word, "places": 3, "read": "digits", "source": source + "."}


def variant(lang: str, spec) -> dict:
    """A variant of a form from a rule set name, or from (name, variant name, source[, "whole_only"]) for a later variant."""
    name, *named = (spec,) if isinstance(spec, str) else spec
    out = {"ruleset": name, "reason": "standard", "source": f"{cldr_name(lang)}, %{name}"}
    if named:
        out["names"] = [named[0]]
        if "whole_only" in named:
            out["whole_only"] = True
        out["source"] = named[1] if name in TABLE[lang].get("rulesets", {}) else f"{out['source']}: {named[1]}"
    return out


def form(lang: str, xml: dict, kind: str, genders: dict | None = None) -> dict:
    """The form ``kind`` of TABLE; with ``genders``, the variants of each gender, and the variants of the gender
    whose first rule set is the rule set of the form as the default. A maximum of TABLE replaces the computed one."""
    name, genders = TABLE[lang][kind], genders or {}
    default = next((specs for specs in genders.values() if variant(lang, specs[0])["ruleset"] == name), [name])
    out = {"variants": [variant(lang, spec) for spec in default]}
    if genders:
        out["gender"] = {gender: [variant(lang, spec) for spec in specs] for gender, specs in genders.items()}
    names = {item["ruleset"] for items in [out["variants"], *out.get("gender", {}).values()] for item in items}
    out["maximum"] = maximum(xml, reached(xml, sorted(names)))
    if kind in TABLE[lang].get("maximum", {}):
        out["maximum"], reason = TABLE[lang]["maximum"][kind]
        out["variants"][0]["source"] += f". {reason}"
    return out


def block(lang: str) -> dict:
    entry = TABLE[lang]
    if unknown := sorted(entry.keys() - ENTRY_KEYS):
        sys.exit(f"{lang}: unknown key {', '.join(unknown)} in TABLE")
    xml, cldr, own = rule_sets(lang), read_xml(lang), entry.get("rulesets", {})
    roots = [entry["cardinal"]] + [entry[key] for key in ("ordinal", "year") if entry.get(key)] + [
        variant(lang, spec)["ruleset"] for key in ("gender", "ordinal_gender")
        for specs in entry.get(key, {}).values() for spec in specs]
    names = reached(xml, roots)
    if unread := sorted({*own, *(name for name, _ in entry.get("round", {}))} - {*names}):
        sys.exit(f"{lang}: no rule reads the rule set {', '.join(unread)} of TABLE")
    if bare := [f"{name} {rule[0]}" for name, (why, rules) in own.items() if why is None for rule in rules
               if not any(rule[3:])]:
        sys.exit(f"{lang}: no source for the rule {', '.join(bare)} of TABLE")
    rulesets = {}
    for name in names:
        source = f"{cldr_name(lang)}, %{name}, without the decimal rule, the special rules and the digit fallback"
        words = [(old, new, why) for old, (new, why) in entry.get("replace", {}).items()
                 if any(old in rule["text"] for rule in xml[name])]
        if name in own:
            why, rules = own[name]
            changed = (f". The rules from {rules[0][0]} on: {why}" if why
                       else "; the rules with a source of their own replace or join the CLDR rules")
            source = source + changed if name in cldr else why
        if words:
            source += ". " + "; ".join(f"«{old}» is «{new}»: {why}" for old, new, why in words)
        rulesets[name] = {"source": source, "rules": convert_rules(lang, name, xml[name])}
    forms = {"cardinal": form(lang, xml, "cardinal", entry.get("gender"))}
    if entry["ordinal"]:
        forms["ordinal"] = form(lang, xml, "ordinal", entry.get("ordinal_gender"))
    if "year" in entry:
        forms["year"] = form(lang, xml, "year")
    note = f". {entry['note'].rstrip('.')}" if "note" in entry else ""
    out = {"source": f"{cldr_name(lang)} (scripts/cldr/{lang}.xml){note}. CLDR RBNF has no fraction rules, so the "
                     "block has no fraction reading", "rulesets": rulesets, "forms": forms}
    if "plural" in entry:
        out["plural"] = entry["plural"]
    return out | {"decimal": decimal_block(lang, xml, entry["cardinal"]), "fraction": None}


def script_block(lang: str) -> dict:
    """The block of the base language with each letter of its words in the script of ``lang``. A source keeps the letters
    of the XML that it quotes."""
    base, letters, source = SCRIPTS[lang]
    table, out = str.maketrans(letters), block(base)
    for spec in out["rulesets"].values():
        for rule in spec["rules"]:
            rule.update({key: rule[key].translate(table) for key in ("text", "round") if key in rule})
    out["decimal"]["word"] = out["decimal"]["word"].translate(table)
    out["source"] = f"The writer block of numtag/lexicon/{base}.json with each letter in the script of {lang}. {source}. " + out["source"]
    return out


def settings(lang: str) -> dict:
    entry, xml = TABLE[lang], read_xml(lang)
    value, reason = entry["scale"]
    rules = scale_rule_texts(xml, entry["cardinal"])
    out = {"scale": {"value": value, "source": f"{cldr_name(lang)}, %{entry['cardinal']}"
                     + (f" {rules}: {reason}." if rules else f": {reason}.")}}
    attribute = MARK_ATTRIBUTES.get(lang, "")
    for key, k, tag in (("decimal_mark", 0, "decimal"), ("group_mark", 1, "group")):
        mark = MARKS[lang][k]
        quote = f"\"<{tag}{attribute}>{mark}</{tag}>\""
        if mark == "↑↑↑":
            mark = MARKS["root"][k]
            quote += " inherits root, " + ROOT_SYMBOLS.format(root=f"<{tag}>{mark}</{tag}>")
        out[key] = {"value": mark, "source": SYMBOLS.format(lang=lang) + ": " + quote}
    return out


def write(lang: str, check: bool) -> None:
    path = LEXICONS / f"{lang}.json"
    data = script_block(lang) if lang in SCRIPTS else block(lang)
    if path.exists() and "words" in json.loads(path.read_text(encoding="utf-8")):
        splice(path, data, check=check)
        return
    top = {"extends": SCRIPTS[lang][0]} if lang in SCRIPTS else {"settings": settings(lang)}
    head = json.dumps({"format_version": FORMAT_VERSION, **top}, ensure_ascii=False, indent=2)
    head = head.replace('{\n      "value"', '{"value"').replace('",\n      "source"', '", "source"').replace('"\n    }', '"}')
    text = render(head + "\n", data)
    assert json.loads(text)["writer"] == data
    if check:
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            sys.exit(f"{path}: the lexicon differs from the generator")
        return
    path.write_text(text, encoding="utf-8")


def main() -> None:
    check = "--check" in sys.argv
    langs = [arg for arg in sys.argv[1:] if not arg.startswith("--")] or sorted([*TABLE, *SCRIPTS])
    for lang in langs:
        write(lang, check)
    print(f"{len(langs)} languages in, {len(langs)} lexicons {'checked' if check else 'written'}")


if __name__ == "__main__":
    main()
