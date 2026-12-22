"""Write the writer block of ne from CLDR 47 RBNF ne.

usage: python scripts/writer_ne.py [--check]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/ne.json"
CLDR = ("CLDR 47 RBNF ne (unicode-org/cldr release-47, commit 2ef784e3a4168bc2a43cd1b5b9839b6636f5899c, "
        "common/rbnf/ne.xml)")
# %spellout-numbering, 0 to 99: one word each.
WORDS = ("शुन्य एक दुई तिन चार पाँच छ सात आठ नौ दस एघार बाह्र तेह्र चौध पन्ध्र सोह्र सत्र अठार उन्नाइस बिस एक्काइस बाइस "
         "तेइस चौबिस पच्चिस छब्बिस सत्ताइस अट्ठाइस उनन्तिस तिस एकतिस बत्तिस तेत्तिस चौँतिस पैँतिस छत्तिस सैँतिस अठतिस "
         "उनन्चालिस चालिस एकचालिस बयालिस त्रिचालिस चवालिस पैँतालिस छयालिस सतचालिस अठचालिस उनन्चास पचास एकाउन्न बाउन्न "
         "त्रिपन्न चवन्न पचपन्न छपन्न सन्ताउन्न अन्ठाउन्न उनन्साठी साठी एकसट्ठी बयसट्ठी त्रिसट्ठी चौसट्ठी पैँसट्ठी छयसट्ठी "
         "सतसट्ठी अठसट्ठी उनन्सत्तरी सत्तरी एकहत्तर बहत्तर त्रिहत्तर चौहत्तर पचहत्तर छयहत्तर सतहत्तर अठहत्तर उनासी असी "
         "एकासी बयासी त्रियासी चौरासी पचासी छयासी सतासी अठासी उनान्नब्बे नब्बे एकानब्बे बयानब्बे त्रियानब्बे चौरानब्बे "
         "पन्चानब्बे छयानब्बे सन्तानब्बे अन्ठानब्बे उनान्सय").split()
# 10^exponent, word: the Indian scale of CLDR ne.
SCALES = [(2, "सय"), (3, "हजार"), (5, "लाख"), (7, "करोड"), (9, "अरब"), (11, "खरब"), (13, "शंख")]
FIRST = {"masculine": "पहिलो दोस्रो तेस्रो चौथो पाँचौँ छैटौँ सातौँ आठौँ नवौँ दशौँ एघारौँ बाह्रौँ".split(),
         "feminine": "पहिली दोस्री तेस्री चौथी पाँचवी".split()}
SCALE = CLDR + ", %spellout-numbering: " + ", ".join(f"\"{10 ** e}: ←← {w}[ →→];\"" for e, w in SCALES)
ORDINAL = (CLDR + ", %spellout-ordinal-masculine: \"1: पहिलो;\" … \"12: बाह्रौँ;\", \"13: =%spellout-numbering=ौँ;\", "
           "\"60: =%spellout-numbering=औँ;\", \"71: =%spellout-numbering=ौँ;\", \"80: =%spellout-numbering=औँ;\", "
           "\"99: =%spellout-numbering=ौँ;\", \"100: ←%spellout-numbering← सय→%%consonant-suffix→;\"")
SILVER_79 = ("SILVER: the 71 rule joins the vowel sign ौ to उनासी (79), which ends in a vowel sign; 79 takes the full vowel "
             "औ, as the 80 rule does")
SUFFIX = (CLDR + ", %%consonant-suffix: \"0: ौँ;\", \"1: ' =%spellout-numbering=ौँ;\", \"2: ' दुयौँ;\", "
          "\"3: ' =%spellout-numbering=ौँ;\", \"5: ' =%spellout-ordinal-masculine=;\"")
ORDINAL_F = (CLDR + ", %spellout-ordinal-feminine: \"1: पहिली;\", \"2: दोस्री;\", \"3: तेस्री;\", \"4: चौथी;\", "
             "\"5: पाँचवी;\", \"6: =%spellout-ordinal-masculine=;\"")
ROBERTS = ("Roberts et al., Lessons in Nepali (1966), ERIC ED143237, book p. 142: \"paune eghāra a quarter to eleven\", "
           "\"sawā eghāra a quarter after eleven\", \"sāḍhe eghāra\" (half past eleven)")
TURNER = ("Turner, A Comparative and Etymological Dictionary of the Nepali Language (1931): सवा p. 593 \"More by one "
          "quarter, plus one quarter (e.g. s˚ cār four and a quarter)\"; आधा p. 35 \"Half\"")
SILVER_FRACTION = ("SILVER: डेढ (1½) and अढाई (2½), as hi डेढ़ and अढ़ाई, and a fraction as the denominator, भागको, the "
                   "numerator and भाग (\"चार भागको एक भाग\"); no saved source. SILVER: पौने एक for ¾; Roberts (1966) p. 142 attests paune "
                   "before a number of 2 or more only")


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def scale_rules(tail):
    return [R(10 ** e, f"←%cardinal← {w}{tail}", SCALE if e == 2 else None) for e, w in SCALES]


cardinal = [R("-x", "ऋणात्मक →→"), *(R(i, w) for i, w in enumerate(WORDS))]
cardinal += [R(10 ** e, f"←← {w}[ →→]", SCALE if e == 2 else None) for e, w in SCALES]
ordinal_m = [R("-x", "ऋणात्मक →→"), R(0, "शुन्यौँ")] + [R(i + 1, w) for i, w in enumerate(FIRST["masculine"])]
ordinal_m += [R(13, "=%cardinal=ौँ"), R(60, "=%cardinal=औँ"), R(71, "=%cardinal=ौँ"), R(79, "उनासीऔँ", SILVER_79),
              R(80, "=%cardinal=औँ"), R(99, "=%cardinal=ौँ")] + scale_rules("→%suffix→")
suffix = [R(0, "ौँ"), R(1, " =%cardinal=ौँ"), R(2, " दुयौँ"), R(3, " =%cardinal=ौँ"), R(5, " =%ordinal-m=")]
ordinal_f = [R("-x", "ऋणात्मक →→"), R(0, "शुन्यौँ")] + [R(i + 1, w) for i, w in enumerate(FIRST["feminine"])]
ordinal_f += [R(6, "=%ordinal-m=")]

SOURCES = {"cardinal": CLDR + ", %spellout-numbering. " + SCALE, "ordinal-m": ORDINAL + ". " + SILVER_79,
           "suffix": SUFFIX, "ordinal-f": ORDINAL_F}
sets = [("cardinal", cardinal), ("ordinal-m", ordinal_m), ("suffix", suffix), ("ordinal-f", ordinal_f)]
rulesets = {name: {"source": SOURCES[name], "rules": rules} for name, rules in sets}
maximum = "9" * 15  # CLDR ne spells no number from 10^15
block = {
    "source": CLDR + ". Nepali counts in the Indian scale: लाख for 10^5, करोड for 10^7. " + SCALE + ".",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}], "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal-m", "reason": "standard"}],
                    "gender": {"masculine": [{"ruleset": "ordinal-m", "reason": "standard"}],
                               "feminine": [{"ruleset": "ordinal-f", "reason": "standard"}]},
                    "minimum": "0", "maximum": maximum},
    },
    "decimal": {"word": "दशमलव", "places": 3, "source": CLDR + ", %spellout-numbering x.x: \"←← दशमलव →→\"."},
    "fraction": {"mixed": False, "limit": 2, "ordinal": False, "single": "", "plural": "", "named": {},
                 "words": {"1/2": "आधा", "5/4": "सवा", "3/2": "डेढ", "5/2": "अढाई"},
                 "mixed_words": {"1/4": "सवा {whole}", "1/2": "साढे {whole}", "3/4": "पौने {next}"},
                 "denominator": "{cardinal} भागको {numerator} भाग",
                 "source": ROBERTS + ". " + TURNER + ". " + SILVER_FRACTION + "."},
}
assert len(WORDS) == 100 and not any(re.search(r"\s", w) for w in WORDS)
splice(LEXICON, block, check="--check" in sys.argv)
