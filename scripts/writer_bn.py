"""Write the writer block of bn from the Wiktionary appendix of Bengali numerals, Thompson (2012) and CLDR RBNF bn.

usage: python scripts/writer_bn.py [--check]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/bn.json"
WIKT = ("en.wiktionary, \"Appendix:Bengali numerals\" (oldid 95460450; Papers/Languages/Indo-Aryan/Bengali/"
        "wikt_en_appendix_bengali_numerals.html)")
THOMPSON = ("Thompson, Bengali (LOALL 18, 2012), Appendix II \"Numbers\", pp. 372-374 (Papers/Languages/Indo-Aryan/"
            "Bengali/thompson2012_bengali_loall18_ia_djvu.txt, OCR)")
WORDS_SOURCE = WIKT + ": the Cardinal column, rows 0 to 99, one word each (\"একুশ (ekuś)\" for 21); " + THOMPSON + ": \"21 ekuS\""
SILVER_HUNDRED = ("SILVER: a count of hundreds reads the unit, a space and \"শ\" (\"দুই শ\"). " + WIKT + ", row 100: "
                  "\"একশ (ekoś), শ (śo)\" writes the one word \"একশ\"; " + THOMPSON + ": \"100 zk so\", \"200 du $6\" "
                  "writes two words in roman script and \"du\" for 2. No saved source writes 200 in Bengali script")
SCALE = (THOMPSON + ": \"1000 eek hajar, 100.000 zek lakh\". " + WIKT + ": \"১,০০,০০০\" \"লাখ (lakh)\"; "
         "\"১,০০,০০,০০০\" \"কোটি (kōṭi)\"; \"১,০০,০০,০০,০০০\" \"একশ কোটি (ekoś kōṭi)\"; "
         "\"১০,০০,০০,০০,০০০\" \"হাজার কোটি (hajar kōṭi)\": a count above 99 goes before কোটি")
CLDR = ("CLDR common/rbnf/bn.xml, commit 951424004be6 (Papers/Languages/Indo-Aryan/Bengali/"
        "cldr_rbnf_bn_951424004be6.xml)")
ORDINAL = (WIKT + ": the Ordinal column, rows 1 to 10, \"প্রথম (prothom)\" to \"দশম (dośom)\"; " + THOMPSON
           + ": \"prothom first dvitiyd second trtlyo third céturthd fourth pohcdm fifth sosthd sixth soptom seventh "
             "astom eighth noabom ninth dos6m tenth\". Past 10: " + CLDR + ", %spellout-ordinal: \"10: দশম;\", "
             "\"11: =%spellout-cardinal=তম;\"; " + WIKT + ", row 31, Ordinal: \"একত্রিশতম (ekotriśotom)\", row 58: "
             "\"আটান্নতম (aṭannotom)\", row 100,000: \"লাখতম (lakhtom)\"")
ORDINAL_COUNT = (CLDR + ", %spellout-cardinal: \"100: <<শো[ >>];\": the cardinal before তম writes the hundred as one "
                 "word (\"একশো\"), as the ordinal rule of CLDR does")
LAKKHO = (WIKT + ", row 100,000, Sanskritic cardinal: \"লক্ষ (lokkho)\"; row 1,000,000: \"দশ লক্ষ (doś lokkho)\"; Samsad Bengali-English Dictionary (DSAL), p. 921 "
          "(Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_laksha.html), entry লক্ষ 2: \"one hundred thousand, lakh, lac.\"")
TWENTY = WIKT + ", row 20, Cardinal: \"বিশ (biś), কুড়ি (kuṛi)\"; " + THOMPSON + ": \"20 bis/kuri\""
FUSED_HUNDRED = (CLDR + ", %spellout-cardinal: \"100: <<শো[ >>];\"; Bangla Academy, Adhunik Bangla Abhidhan (2016; "
                 "Papers/Languages/Indo-Aryan/Bengali/ba_adhunik2016_ia_djvu.txt, OCR): \"চারশো /চার্শো/ [বা.] বি. বিণ. "
                 "“চারশত'র কথ্য\"")
SAMSAD = "Samsad Bengali-English Dictionary (DSAL)"
BA = "Bangla Academy, Adhunik Bangla Abhidhan (2016; Papers/Languages/Indo-Aryan/Bengali/ba_adhunik2016_ia_djvu.txt, OCR)"
FRACTION = (BA + ", entry তেভাগা: \"তিন ভাগের এক ভাগ।\"; Thompson, Bengali (LOALL 18, 2012), 9.3.1, p. 345 "
            "(Papers/Languages/Indo-Aryan/Bengali/thompson2012_bengali_loall18_ia_djvu.txt, OCR): \"For all other "
            "fractions use of x parts y parts:\", \"tin. bhager  duibhag\", \"two thirds\". " + BA + ", entry পাদৌন: "
            "\"বিণ. তিন-চতুর্থাংশ।\"; entry পাদ১: \"৪ চার ভাগের এক ভাগ, চতুর্থাংশ\"; entry আধা: \"আধা /আধা/ [বা.] বিণ. "
            "অর্ধ, অর্ধেক। বি. অর্ধাংশ।\". SILVER: তৃতীয়াংশ, which no saved source prints, is তৃতীয় and অংশ as "
            "চতুর্থাংশ is চতুর্থ and অংশ. " + SAMSAD + ", p. 963 (Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_সওয়া.html), "
            "entry সওয়া 2: \"one and one-fourth, one and a quarter. ... সওয়া তিন three and a quarter.\"; p. 1002 "
            "(Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_sare.html), entry সাড়ে: \"including also a half. সাড়ে দশ ten "
            "and a half.\"; p. 668 (Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_paune.html), entry পৌনে: \"three "
            "quarters of, three-fourths ( পৌনে এক দিন ); a quarter to ( পৌনে বারোটা ).\"; p. 515 "
            "(Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_der.html), entry দেড়: \"one and a half (of)\"; p. 106 "
            "(Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_arai.html), entry আড়াই: \"two and a half times.\" "
            "Thompson, Bengali (LOALL 18, 2012), Appendix II \"Numbers\", p. 374 "
            "(Papers/Languages/Indo-Aryan/Bengali/thompson2012_bengali_loall18_ia_djvu.txt, OCR): \"one and a half der\", "
            "\"two and a half arai\".")
MINUS = CLDR + ", %spellout-cardinal: \"-x: ঋণ >>;\""
DECIMAL = (CLDR + ", %spellout-cardinal: \"x.x: << দশমিক >>;\". SILVER: each digit after দশমিক reads as one "
           "cardinal (\"দশমিক নয় সাত\" for .97); no saved Bengali source spells the digits after the mark.")

lexicon = json.loads(LEXICON.read_text(encoding="utf-8"))
UNITS = {e["value"]: e["word"] for e in lexicon["entries"] if e["role"] == "unit" and int(e["value"]) < 100}
WORDS = [UNITS[str(i)] for i in range(100)]
ORDINALS = {}
for e in lexicon["entries"]:
    if e["role"] == "ordinal":
        ORDINALS.setdefault(e["value"], e["word"])
FIRST = "প্রথম দ্বিতীয় তৃতীয় চতুর্থ পঞ্চম ষষ্ঠ সপ্তম অষ্টম নবম দশম".split()
assert [ORDINALS[str(i)] for i in range(2, 11)] == FIRST[1:]
# 10^exponent, word: the Indian scale.
SCALES = [(3, "হাজার"), (5, "লাখ"), (7, "কোটি")]


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


HUNDREDS = {}
for e in lexicon["entries"]:
    if e["role"] == "hundred" and e["word"].endswith("শো"):
        HUNDREDS.setdefault(e["value"], e["word"])
FUSED = [HUNDREDS[str(i * 100)] for i in range(1, 10)]
assert FUSED[1] == "দুইশো"  # CLDR "2: দুই;" with "100: <<শো[ >>];"; দুশো is Thompson's spoken form
SCALE_RULES = [R(10 ** e, f"←← {w}[ →→]") for e, w in SCALES]

cardinal = [R("-x", "ঋণ →→", MINUS), *(R(i, w) for i, w in enumerate(WORDS))]
cardinal[1 + 20] = R(20, "বিশ", TWENTY + ": বিশ first; the rule set cardinal-kuri gives কুড়ি")
cardinal += [R(100, "←%hundreds←[ →→]", FUSED_HUNDRED + ": the hundred is one word; the rule sets cardinal-spaced "
               "and cardinal-spaced-kuri give the spaced form \"তিন শ\"")]
cardinal += SCALE_RULES
hundreds = [R(i, w) for i, w in enumerate(FUSED, 1)]
cardinal_kuri = [R("-x", "ঋণ →→"), R(0, "=%cardinal="), R(20, WORDS[20]), R(21, "=%cardinal="),
                 R(100, "←%hundreds←[ →→]"), *SCALE_RULES]
cardinal_lakkho = [R("-x", "ঋণ →→"), R(0, "=%cardinal="), R(10 ** 5, "←%cardinal← লক্ষ[ →%cardinal→]"),
                   R(10 ** 7, "←← কোটি[ →→]")]
cardinal_spaced = [R("-x", "ঋণ →→"), R(0, "=%cardinal="), R(100, "←← শ[ →→]", SILVER_HUNDRED), *SCALE_RULES]
cardinal_spaced_kuri = [R("-x", "ঋণ →→"), R(0, "=%cardinal-kuri="), R(100, "←← শ[ →→]"), *SCALE_RULES]
ordinal_count = [R(i, w) for i, w in enumerate(WORDS)]
ordinal_count += [R(100, "←←শো[ →→]")]
ordinal_count += [R(10 ** e, f"←← {w}[ →→]") for e, w in SCALES]
ordinal = [R(i + 1, w) for i, w in enumerate(FIRST)] + [R(11, "=%ordinal-count=তম")]

maximum = "9" * 12  # bn.json has no scale word above কোটি
block = {
    "source": WIKT + "; " + THOMPSON + ". Bengali counts in the Indian scale: লাখ for 10^5, কোটি for 10^7.",
    "rulesets": {"cardinal": {"source": WORDS_SOURCE + ". " + FUSED_HUNDRED + ". " + SCALE, "rules": cardinal},
                 "hundreds": {"source": FUSED_HUNDRED + ": the count of hundreds and শো as one word", "rules": hundreds},
                 "cardinal-lakkho": {"source": LAKKHO + ": the cardinal with লক্ষ for লাখ", "rules": cardinal_lakkho},
                 "cardinal-kuri": {"source": TWENTY + ": the cardinal with কুড়ি for 20", "rules": cardinal_kuri},
                 "cardinal-spaced": {"source": SILVER_HUNDRED, "rules": cardinal_spaced},
                 "cardinal-spaced-kuri": {"source": TWENTY + ". " + SILVER_HUNDRED, "rules": cardinal_spaced_kuri},
                 "ordinal": {"source": ORDINAL, "rules": ordinal},
                 "ordinal-count": {"source": ORDINAL_COUNT + ". " + SCALE, "rules": ordinal_count}},
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"},
                                  {"ruleset": "cardinal-lakkho", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-kuri", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-spaced", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-spaced-kuri", "reason": "variant_spelling"}],
                     "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "1", "maximum": maximum},
    },
    "decimal": {"word": "দশমিক", "places": 3, "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 2, "ordinal": False, "joiner": "-", "plural": "", "single": "",
                 "named": {"3": "তৃতীয়াংশ", "4": "চতুর্থাংশ"}, "words": {"1/2": "আধা", "5/4": "সওয়া", "3/2": "দেড়", "5/2": "আড়াই"},
                 "mixed_words": {"1/4": "সওয়া {whole}", "1/2": "সাড়ে {whole}", "3/4": "পৌনে {next}"},
                 "denominator": "{cardinal} ভাগের {numerator} ভাগ", "source": FRACTION},
}
splice(LEXICON, block, check="--check" in sys.argv)
