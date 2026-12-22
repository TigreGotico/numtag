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
LATER_SOURCE = ("Samsad Bengali-English Dictionary (DSAL)" + ", p. 106 (Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_atasha.html): \"আটাশ, আঠাশ\"; p. 174 "
                "(samsad_dsal_una_long.html): \"ঊন\"; p. 159 (samsad_dsal_una_short.html): \"উন una alt. spell. of ঊন\"; p. 925 "
                "(samsad_dsal_lakha_coll.html): \"লাখ lākha coll. var. of লক্ষ2\"; p. 371 (samsad_dsal_choddo.html): "
                "\"coll. variants of চৌদ্দ\"; the forms তিপান্ন and ছাপান্ন are in neither dictionary (SILVER); " 
                "p. 461 (samsad_dsal_tirish.html) calls তিরিশ the colloquial form of ত্রিশ; Paschimbanga Bangla Akademi, Akademi Banan Abhidhan (2005; Papers/Languages/Indo-Aryan/Bengali/akademi_banan2005_pdf227_deroshoo_crop300dpi.png, page image): the headword দেড়শো; the count of hundreds with দুইশো is SILVER (CLDR only)")
FUSED_HUNDRED = (CLDR + ", %spellout-cardinal: \"100: <<শো[ >>];\"; Bangla Academy, Adhunik Bangla Abhidhan (2016; "
                 "Papers/Languages/Indo-Aryan/Bengali/ba_adhunik2016_ia_djvu.txt, OCR): \"চারশো /চার্শো/ [বা.] বি. বিণ. "
                 "“চারশত'র কথ্য\"")
SAMSAD = "Samsad Bengali-English Dictionary (DSAL)"
BA = "Bangla Academy, Adhunik Bangla Abhidhan (2016; Papers/Languages/Indo-Aryan/Bengali/ba_adhunik2016_ia_djvu.txt, OCR)"
FRACTION = (BA + ", entry তেভাগা: \"তিন ভাগের এক ভাগ।\"; Thompson, Bengali (LOALL 18, 2012), 9.3.1, p. 345 "
            "(Papers/Languages/Indo-Aryan/Bengali/thompson2012_bengali_loall18_ia_djvu.txt, OCR): \"For all other "
            "fractions use of x parts y parts:\", \"tin. bhager  duibhag\", \"two thirds\". " + BA + ", entry পাদৌন: "
            "\"বিণ. তিন-চতুর্থাংশ।\"; entry পাদ১: \"৪ চার ভাগের এক ভাগ, চতুর্থাংশ\"; entry আধা: \"আধা /আধা/ [বা.] বিণ. "
            "অর্ধ, অর্ধেক। বি. অর্ধাংশ।\". definitions (OCR lines 81991, 83165): \"একভাগ, এক-তৃতীয়াংশ ।\" and \"উৎপাদিত ফসলের দুই_তৃতীয়াংশের "
            "দাবি\". " + SAMSAD + ", p. 963 (Papers/Languages/Indo-Aryan/Bengali/samsad_dsal_সওয়া.html), "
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
DECIMAL = (CLDR + ", %spellout-cardinal: \"x.x: << দশমিক >>;\". Each digit after দশমিক reads as one "
           "cardinal (\"দশমিক নয় সাত\" for .97): ICU4J 79 RuleBasedNumberFormat class doc, fraction rule (Papers/Reference/"
           "Standards/icu4j79_RuleBasedNumberFormat.html): \"The fractional part is formatted as a series of single-digit "
           "numbers\"; " + BA + ", entry দশমিক: \"দশমিক /দশোমিক/ [বা.] বি. কোনো রাশির দশমাংশের গণনাপদ্ধতিবিশেষ\".")

lexicon = json.loads(LEXICON.read_text(encoding="utf-8"))
UNITS = {}
for e in lexicon["entries"]:
    if e["role"] == "unit" and int(e["value"]) < 100:
        UNITS.setdefault(e["value"], []).append(e["word"])
# The later spellings, each with its word before it in WORDS: all together in one rule set.
LATER = {14: "চৌদ্দ", 19: "ঊনিশ", 28: "আঠাশ", 29: "ঊনত্রিশ", 39: "ঊনচল্লিশ", 49: "ঊনপঞ্চাশ", 53: "তিপান্ন", 56: "ছাপান্ন",
         30: "তিরিশ", 59: "ঊনষাট", 69: "ঊনসত্তর", 79: "ঊনআশি", 89: "ঊননব্বই"}
WORDS = [[w for w in UNITS[str(i)] if w != LATER.get(i)][-1] for i in range(100)]
WORDS[29] = UNITS["29"][0]  # উনত্রিশ (Bangla Academy, CLDR) before উনতিরিশ (Wiktionary only)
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
assert FUSED[1] == "দুইশো"  # CLDR "2: দুই;" with "100: <<শো[ >>];"
FUSED_LATER = FUSED
FUSED = ["দুশো" if w == "দুইশো" else w for w in FUSED]  # Akademi Banan Abhidhan 2005, headword দুশো
SCALE_RULES = [R(10 ** e, f"←← {w}[ →→]") for e, w in SCALES]

cardinal = [R("-x", "ঋণ →→", MINUS), *(R(i, w) for i, w in enumerate(WORDS))]
cardinal[1 + 20] = R(20, "বিশ", TWENTY + ": বিশ first; the rule set cardinal-kuri gives কুড়ি")
cardinal += [R(100, "←%hundreds←[ →→]", FUSED_HUNDRED + ": the hundred is one word, never the spaced \"তিন শ\"; "
               "Wiktionary, row 100, writes \"একশ\" as one word")]
cardinal += SCALE_RULES
hundreds = [R(i, w) for i, w in enumerate(FUSED, 1)]
hundreds_later = [R(i, w) for i, w in enumerate(FUSED_LATER, 1)]
cardinal_kuri = [R("-x", "ঋণ →→"), R(0, "=%cardinal="), R(20, WORDS[20]), R(21, "=%cardinal="),
                 R(100, "←%hundreds←[ →→]"), *SCALE_RULES]
LATER_SCALES = [(e, "লক্ষ" if e == 5 else w) for e, w in SCALES]
cardinal_later = [R("-x", "ঋণ →→"), *(R(i, LATER.get(i, "বিশ" if i == 20 else w)) for i, w in enumerate(WORDS)),
                  R(100, "←%hundreds-later←[ →→]"), R(150, "দেড়শো"), R(151, "←%hundreds-later←[ →→]"),
                  *(R(10 ** e, f"←← {w}[ →→]") for e, w in LATER_SCALES)]
cardinal_lakkho = [R("-x", "ঋণ →→"), R(0, "=%cardinal="), R(10 ** 5, "←%cardinal← লক্ষ[ →%cardinal→]"),
                   R(10 ** 7, "←← কোটি[ →→]")]
ordinal_count = [R(i, w) for i, w in enumerate(WORDS)]
ordinal_count += [R(100, "←%hundreds←[ →→]")]
ordinal_count += [R(10 ** e, f"←← {w}[ →→]") for e, w in SCALES]
ordinal_count_kuri = list(ordinal_count)
ordinal_count[20] = R(20, "বিশ", TWENTY + ": বিশ first, as in the cardinal")
first = [R(i + 1, w) for i, w in enumerate(FIRST)]
ordinal = [*first, R(11, "=%ordinal-count=তম")]
ordinal_kuri = [*first, R(11, "=%ordinal-count-kuri=তম")]
ordinal_lakkho = [*first, R(11, "=%ordinal-count=তম"), R(10 ** 5, "=%cardinal-lakkho=তম"), R(10 ** 7, "=%ordinal-count=তম")]
du_sho = [R("-x", "ঋণ →→"), R(0, "=%cardinal="), R(200, "দু শ[ →%cardinal→]"), R(300, "=%cardinal=")]

maximum = "9" * 12  # bn.json has no scale word above কোটি
block = {
    "source": WIKT + "; " + THOMPSON + ". Bengali counts in the Indian scale: লাখ for 10^5, কোটি for 10^7.",
    "rulesets": {"cardinal": {"source": WORDS_SOURCE + ". " + FUSED_HUNDRED + ". " + SCALE, "rules": cardinal},
                 "hundreds": {"source": FUSED_HUNDRED + ": the count of hundreds and শো as one word; Paschimbanga Bangla Akademi, Akademi Banan Abhidhan (2005; Papers/Languages/Indo-Aryan/Bengali/akademi_banan2005_pdf225_dusho_crop300dpi.png, page image): the headword দুশো for 200", "rules": hundreds},
                 "hundreds-later": {"source": FUSED_HUNDRED + ": the count of hundreds with the CLDR word দুইশো", "rules": hundreds_later},
                 "cardinal-lakkho": {"source": LAKKHO + ": the cardinal with লক্ষ for লাখ", "rules": cardinal_lakkho},
                 "cardinal-later": {"source": LATER_SOURCE + ": the cardinal with every later spelling together", "rules": cardinal_later},
                 "cardinal-kuri": {"source": TWENTY + ": the cardinal with কুড়ি for 20", "rules": cardinal_kuri},
                 "ordinal": {"source": ORDINAL, "rules": ordinal},
                 "ordinal-count": {"source": ORDINAL_COUNT + ". " + SCALE, "rules": ordinal_count},
                 "ordinal-kuri": {"source": TWENTY + ": the ordinal with কুড়ি for 20", "rules": ordinal_kuri},
                 "ordinal-count-kuri": {"source": ORDINAL_COUNT + ". " + TWENTY, "rules": ordinal_count_kuri},
                 "ordinal-lakkho": {"source": LAKKHO + "; " + WIKT + ", row 100,000, Ordinal: লক্ষতম", "rules": ordinal_lakkho},
                 "cardinal-du-sho": {"source": THOMPSON + ": \"200 du $6\" (du so), in roman script only: the spaced Bengali spelling দু শ is SILVER", "rules": du_sho}},
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"},
                                  {"ruleset": "cardinal-lakkho", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-kuri", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-later", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-du-sho", "reason": "variant_spelling"}],
                     "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"},
                                 {"ruleset": "ordinal-kuri", "reason": "variant_spelling"},
                                 {"ruleset": "ordinal-lakkho", "reason": "variant_spelling"}], "minimum": "1", "maximum": maximum},
    },
    "decimal": {"word": "দশমিক", "places": 3, "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 2, "ordinal": False, "joiner": "-", "plural": "", "single": "",
                 "named": {"3": "তৃতীয়াংশ", "4": "চতুর্থাংশ"}, "words": {"1/2": "আধা", "5/4": "সওয়া", "3/2": "দেড়", "5/2": "আড়াই"},
                 "mixed_words": {"1/4": "সওয়া {whole}", "1/2": "সাড়ে {whole}", "3/4": "পৌনে {next}"},
                 "denominator": "{cardinal} ভাগের {numerator} ভাগ", "source": FRACTION},
}
splice(LEXICON, block, check="--check" in sys.argv)
