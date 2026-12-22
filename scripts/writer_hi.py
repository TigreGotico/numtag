"""Write the writer block of hi from CLDR RBNF hi and the scale words of the lexicon.

usage: python scripts/writer_hi.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/hi.json"
CLDR = "CLDR RBNF hi (common/rbnf/hi.xml as shipped in unicode-rbnf 2.5.1)"
SCALE = (CLDR + ", %spellout-cardinal: \"100: ←← सौ[ →→];\", \"1000: ←← हज़ार[ →→];\", \"100000: ←← लाख[ →→];\", "
         "\"10000000: ←← करोड़[ →→];\", \"1000000000: ←← अरब[ →→];\", \"100000000000: ←← खरब[ →→];\"")
ORDINAL = (CLDR + ", %spellout-ordinal-masculine: \"1: पहला;\", \"2: दूसरा;\", \"3: तीसरा;\", \"4: चौथा;\", \"5: पाँचवाँ;\", "
           "\"6: छठा;\", \"7: =%spellout-cardinal=वाँ;\". SILVER: the ordinal of 0 (शून्यवाँ), which no saved source gives")
ORDINAL_F = (CLDR + ", %spellout-ordinal-feminine: \"1: पहली;\", \"2: दूसरी;\", \"3: तीसरी;\", \"4: चौथी;\", \"5: पाँचवी;\", "
             "\"6: छठी;\", \"7: =%spellout-cardinal=वी;\"")
KHN = ("Kendriya Hindi Nideshalaya, Devanagari Lipi tatha Hindi Vartani ka Manakikaran (2016) (Papers/Languages/Indo-Aryan/"
       "Hindi/khn-devanagari-vartani-manakikaran-2016.pdf)")
KHN_WORDS = (KHN + ", §5.1 p. 52: \"एक से सौ तक सभी संख्यावाचक शब्दों पर विचार करने के बाद इनका जो मानक रूप स्वीकृत हुआ\": "
             "the list writes पंद्रह, चवालीस, तिरपन, तिरसठ, सतासी, अठासी, इक्यानवे … निन्यानवे; CLDR hi writes पन्द्रह, "
             "चौवालीस, तिरेपन, तिरेसठ, सत्तासी, अट्ठासी, इक्यानबे … निन्यानबे")
KHN_ORDINAL = (KHN + ", §5.2 p. 53: \"पहला दूसरा तीसरा चौथा पाँचवाँ छठा (छठवाँ नहीं) सातवाँ आठवाँ नवाँ दसवाँ\"")
SILVER_FEMININE = ("SILVER: the feminine ordinal ends in -वीं, with the nasal of the masculine -वाँ (" + KHN + ", §3.6.2.3 p. 26); "
                   "CLDR hi writes -वी")
KHN_SCALE = KHN + ", p. 53: \"हज़ार, लाख, करोड़, अरब (सौ करोड़ नहीं), साठ अरब (छह हज़ार करोड़ नहीं) पाँच खरब\""
SILVER_FRACTION = ("SILVER: a fraction reads the numerator, \"बटा\" and the denominator, each a cardinal (\"एक बटा तीन\"); "
                   "no saved source")
GURU = "Guru, Hindi Vyakaran (1927) (Papers/Languages/Indo-Aryan/Hindi/guru-hindi-vyakaran-1927.pdf)"
SCALE_FRACTION = ("scale_words: " + GURU + ", §176 p. 128 (Papers/Languages/Indo-Aryan/Hindi/guru1927_p127-128_fractions_excerpt.md): "
                  "\"सौ, हजार, लाख, इत्यादि संख्याओं में भी अपूर्णांक-बोधक शब्द जोड़े जाते हैं, जैसे, \"सवा सौ\" = 125; ढाई सौ = 250; "
                  "\"साढ़े तीन हजार\" = 3500; \"पौने पाँच लाख\" = 475000\". Bahri, Learners' Hindi-English Dictionary "
                  "(Papers/Languages/Indo-Aryan/Hindi/bahri-lhed-bh_sadhe.html), p. 650: \"~ चार सौ four hundred and fifty; ~ चार "
                  "हज़ार four thousand and five hundred\"; (bahri-lhed-bh_paune.html) p. 405: \"~ तीन सौ two hundred and seventy-five\". "
                  "McGregor, The Oxford Hindi-English Dictionary (Papers/Languages/Indo-Aryan/Hindi/mcgregor-ohed-mc_sava.html), "
                  "p. 995: \"(w. सौ , हज़ार , लाख , करोड़ ) one and a quarter times. ~ हज़ार , twelve hundred and fifty\". "
                  "variant_words: " + GURU + ", §175 p. 127: \"पाव = ¼\". "
                  "SILVER, so not listed: डेढ़ and सवा with a count before a place word, and a count of ten or more before सौ; no saved source")
HAJAR = (GURU + ", §176 p. 128 (Papers/Languages/Indo-Aryan/Hindi/guru1927_p127-128_fractions_excerpt.md): "
         "\"\"साढ़े तीन हजार\" = 3500\", written without the nukta; the other counts of हजार follow the same word")
KHN_FRACTION = (KHN + ", §5.3 p. 53 (rendered page): \"एक चौथाई ¼\", \"आधा ½\", \"पौन ¾\", \"सवा (सवा एक नहीं) 1¼\", "
                "\"डेढ़ (साढ़े एक नहीं) 1½\", \"पौने दो 1¾\", \"सवा दो 2¼\", \"ढाई (साढ़े दो नहीं) 2½\", \"पौने तीन 2¾\", "
                "\"सवा तीन 3¼\", \"साढ़े तीन 3½ आदि।\". " + GURU + ", §175 (आ) p. 128: \"तीन और उससे ऊपर की संख्याओं में "
                "आधे की अधिकता सूचित करने के लिये \"साढ़े\" का उपयोग होता है\"; §174 (अ) p. 127: \"तीसरे हिस्से को "
                "\"तिहाई\" और चौथे हिस्से को \"चौथाई\" भी कहते हैं।\"; §263 p. 226: \"हिंदी मे तीन-चौथाई शब्द संस्कृत के हैं\". "
                "SILVER: \"एक तिहाई\" and \"दो-तिहाई\", which no saved file prints, follow \"एक चौथाई\" and \"तीन-चौथाई\"")

SANSKRIT = (GURU + ", §180 (ई) p. 130 (Papers/Languages/Indo-Aryan/Hindi/guru1927_p130_kramvachak_ordinals_excerpt.md): "
            "\"कभी कभी संस्कृत क्रम-वाचक विशेषणों का भी उपयोग होता है; जैसे प्रथम (पहला), द्वितीय (दूसरा), तृतीय (तीसरा), "
            "चतुर्थ (चौथा), पंचम (पाँचवाँ), षष्ठ (छठा), दशम (दसवाँ)\"; only these values, never a compound, and no "
            "feminine: the Sanskrit -आ feminines are date words")

# 0 to 99: the standard list of KHN, which wins over CLDR where the two differ.
WORDS = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
         "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस "
         "छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस "
         "अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ "
         "चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर "
         "अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सतासी अठासी नवासी नब्बे इक्यानवे बानवे "
         "तिरानवे चौरानवे पचानवे छियानवे सतानवे अठानवे निन्यानवे").split()
# 10^exponent, word: the Indian scale of CLDR hi.
SCALES = [(2, "सौ"), (3, "हज़ार"), (5, "लाख"), (7, "करोड़"), (9, "अरब"), (11, "खरब")]
FIRST = {"masculine": "पहला दूसरा तीसरा चौथा पाँचवाँ छठा".split(), "feminine": "पहली दूसरी तीसरी चौथी पाँचवीं छठी".split()}
END = {"masculine": "वाँ", "feminine": "वीं"}


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


cardinal = [R("-x", "ऋण →→"), *(R(i, w) for i, w in enumerate(WORDS))]
cardinal += [R(10 ** e, f"←← {w}[ →→]", SCALE if e == 2 else None) for e, w in SCALES]
CLDR_WORDS = {"चवालीस": "चौवालीस", "तिरपन": "तिरेपन", "सतासी": "सत्तासी"}
cardinal_cldr = [R(r["value"], CLDR_WORDS.get(r["text"][:-1], r["text"][:-1])) if r["text"][:-1] in CLDR_WORDS else r
                 for r in cardinal]
cardinal_hajar = [R("-x", "ऋण →→"), R(0, "=%cardinal="), R(1000, "←%cardinal← हजार[ →%cardinal→]"),
                  *(R(10 ** e, "←← " + w + "[ →→]") for e, w in SCALES[2:])]


def ordinal(gender):
    rules = [R("-x", "ऋण →→"), R(0, "शून्य" + END[gender])]
    rules += [R(i + 1, w) for i, w in enumerate(FIRST[gender])]
    return rules + [R(7, f"=%cardinal={END[gender]}"), R(9, "न" + END[gender], KHN_ORDINAL if gender == "masculine" else None),
                    R(10, f"=%cardinal={END[gender]}")]


sets = [("cardinal", cardinal), ("cardinal-hajar", cardinal_hajar), ("cardinal-cldr", cardinal_cldr), ("ordinal-m", ordinal("masculine")), ("ordinal-f", ordinal("feminine")),
        ("ordinal-m-sanskrit", [R("-x", "ऋण →→"), R(0, "=%ordinal-m="),
                                *(R(i + 1, w) for i, w in enumerate("प्रथम द्वितीय तृतीय चतुर्थ पंचम षष्ठ".split())),
                                R(7, "=%ordinal-m="), R(10, "दशम"), R(11, "=%ordinal-m=")]),
        ("over", [R(0, "बटा =%cardinal=")])]
SOURCES = {"cardinal": CLDR + ", %spellout-cardinal. " + SCALE + ". " + KHN_WORDS + ". " + KHN_SCALE,
           "cardinal-cldr": KHN_WORDS + ": the cardinal with the CLDR words for 44, 53 and 87",
           "cardinal-hajar": HAJAR + ": the cardinal with हजार for हज़ार",
           "ordinal-m": ORDINAL + ". " + KHN_ORDINAL, "ordinal-f": ORDINAL_F + ". " + SILVER_FEMININE,
           "ordinal-m-sanskrit": SANSKRIT, "over": SILVER_FRACTION}
rulesets = {name: {"source": SOURCES[name], "rules": rules} for name, rules in sets}
maximum = "9" * 18
block = {
    "source": CLDR + ". Hindi counts in the Indian scale: लाख for 10^5, करोड़ for 10^7. " + SCALE + ".",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"},
                                  {"ruleset": "cardinal-hajar", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-cldr", "reason": "variant_spelling"}], "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal-m", "reason": "standard"},
                                 {"ruleset": "ordinal-m-sanskrit", "reason": "variant_spelling"}],
                    "gender": {"masculine": [{"ruleset": "ordinal-m", "reason": "standard"},
                                             {"ruleset": "ordinal-m-sanskrit", "reason": "variant_spelling"}],
                               "feminine": [{"ruleset": "ordinal-f", "reason": "standard"}]},
                    "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "दशमलव", "places": 3, "source": CLDR + ", %spellout-cardinal x.x: \"←← दशमलव →→\"."},
    "fraction": {"mixed": False, "limit": 10, "single": "एक {denominator}", "plural": "", "named": {},
                 "words": {"1/2": "आधा", "1/3": "एक तिहाई", "2/3": "दो-तिहाई", "1/4": "एक चौथाई", "3/4": "पौन",
                           "5/4": "सवा", "3/2": "डेढ़", "5/2": "ढाई"},
                 "mixed_words": {"1/4": "सवा {whole}", "1/2": "साढ़े {whole}", "3/4": "पौने {next}"},
                 "denominator": "बटा {cardinal}", "ruleset": "over", "numerator": "cardinal",
                 "variant_words": {"1/4": ["पाव"]},
                 "scale_words": {"words": ["5/4", "5/2"], "mixed_words": ["1/2", "3/4"]},
                 "source": KHN_FRACTION + ". " + SILVER_FRACTION + ". " + SCALE_FRACTION + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
