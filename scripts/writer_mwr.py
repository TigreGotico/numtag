"""Write the writer block of mwr from Bahal 1964 and Swami, with the cardinals of the lexicon.

usage: python scripts/writer_mwr.py [--check]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/mwr.json"
B = ("Bahal, Kalicharan (1964), Ādhunik Rājasthānī kā Saṃracanātmak Vyākaraṇ "
     "(Papers/Languages/Indo-Aryan/Marwari/bahal1964_adhunik_rajasthani_vyakaran.pdf), read from the page scan")
SW = ("Swami, Narottamdas, Rājasthānī Vyākaraṇ (Papers/Languages/Indo-Aryan/Marwari/swami_narottamdas_rajasthani_"
      "vyakaran_djvu.txt), §100: \"अंक, दो, वीस, सो, हजार, पैलो, दूजो, दसवो, हजारबो\"")
CARDINAL = B + ", §5.2.1, book pp. 55-57: the cardinals 1 to 100, the first form of each row"
GROUPS = (B + ", §5.2.2, book p. 60: \"पूणौ दो सौ\", \"साढौ तीन सौ\": a count before सौ, with no joiner; book p. 57: "
          "\"सौ से ऊपर के गणनामूलक संख्यावाचक भारतीय आर्य भाषाओं की तद्विषयक रचनाओं के अनुरूप निर्मित होते हैं\". "
          "SILVER: \"एक सौ\" for 100, where Bahal's table prints a lone \"सौ\" and Swami a lone \"सो\"; a lone हजार, लाख and किरोड़ with no count, as Swami's \"हजार\"; the order of the groups past "
          "a thousand and the words लाख and किरोड़ (the stems of Bahal's collectives लाखा and किरोड़ां, §5.2.5)")
ORDINAL = (B + ", §5.2.3, book p. 61: \"पैलौ दूजौ~बीजौ तीजौ चौथौ पांचमौ छठौ\"; \"छ से ऊपर के क्रमसूचकों की रचना "
           "गणनामूलकों के साथ -मौ प्रत्यय के योग से होती है\": \"नव नमौ\", \"इगियारै इगियारमौ\". " + SW + ". SILVER: the "
           "forms past 13 and past 100, which only the last word makes an ordinal")

FRACTION = (B + ", §5.2.2, book p. 60 (Papers/Languages/Indo-Aryan/Marwari/bahal_1964_p60_zoom_fractions_poonau.png): "
            "\"पाव ¼\", \"आधौ, साढौ~साढा ½\", \"पूंण~पूंणौ, पूणौ ¾\", \"सवा 1¼\", \"डौड, डौडौ, ड्यैढ 1½\", \"ढाई~अढाई 2½\", "
            "\"सूटौ 3½\", \"ढचौ 4½\"; \"पूणौ, सवा तथा साढौ के योग से अन्य प्रभागक संख्यावाचक भी निर्मित होते हैं\": "
            "\"पूणौ दो 1¾\", \"सवा दो 2¼\", \"साढौ तीन~साढा तीन 3½\". SILVER: \"एक तिहाई\" and \"दो तिहाई\", as the "
            "part word चौथाई of the lexicon; a fraction reads the numerator, \"बटा\" and the denominator, each a cardinal, "
            "and a lone सौ (Bahal's \"100. सौ\") after बटा (\"चौबीस बटा सौ\"); no saved source. variant_words: \"पूंण~पूंणौ, पूणौ ¾\", \"साढौ तीन~साढा तीन 3½\"; \"डोडौ\" and \"डोड\" 1½: the page scan reads them with ौ; \"डोड सौ\" and \"डोडसौ\" are in the OCR of the same book, and SILVER for डोडौ. "
            "SILVER: \"साढौ पाच सौ\" (550) joins साढौ and पाच सौ; the page does not print it. scale_words: \"सवा सौ 125\", \"डोढ सौ 150\", \"पूणौ दो सौ\", \"साढौ तीन सौ\" (book p. 60). SILVER, so not "
            "listed: the other fraction words before a place word, and any fraction word before हजार, लाख or किरोड़; Bahal's \"पूण सौ 75\" uses पूण, which is not the writer's word for ¾")

DECIMAL = ("Lalas, Sitaram (ed.), Rājasthānī Sabad Kos, pt 2-2 (Papers/Languages/Indo-Aryan/Marwari/lalas_rajasthani_"
           "sabad_kos_pt2-2_djvu.txt), OCR text line 10300: \"दसमलव-सं०पु० [सं० दशमलव] वह भिन्न जिस के हर में दश या उत्तका\". "
           "SILVER: each digit after दसमलव reads as one cardinal; no saved Marwari source spells the digits. SILVER: the "
           "variant word दशमलव is the Hindi word (hi.json), which the reader of mwr reads; no Marwari source")

VARIANTS = ("the -वौ (masculine) and -वीं (feminine) ordinals of the class mwr.ord.v of the lexicon, on the same stems "
            "(scripts/ordinal_stems_mwr.py); the feminines of 1 to 4 and 6 are the feminine ordinal entries. SILVER: the "
            "round hundreds and scale words keep -मौ and -बो, as no source prints them with -वौ or -वीं")


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


HINDI_LEXICON = LEXICON.with_name("hi.json")
units = {}
lalas = {}
spellings = {}
for e in json.loads(LEXICON.read_text())["entries"]:
    if e["role"] == "unit":
        units.setdefault(e["value"], e["word"])
        spellings.setdefault(e["value"], []).append(e["word"])
        if e["source"].startswith("Lalas"):
            lalas.setdefault(e["value"], e["word"])
hindi_words = {}
for e in json.loads(HINDI_LEXICON.read_text())["entries"]:
    if e["role"] == "unit":
        hindi_words.setdefault(e["value"], []).append(e["word"])
hindi = {v: next(w for w in words if w in hindi_words.get(v, ())) for v, words in spellings.items()
         if any(w in hindi_words.get(v, ()) for w in words)}
ordinals = {}
feminine = {}
stems = {}
word_stems = {}
for e in json.loads(LEXICON.read_text())["entries"]:
    if e["role"] == "ordinal":
        target = feminine if e.get("gender") == "feminine" else ordinals
        target.setdefault(e["value"], e["word"])
    if e["role"] == "unit" and "stems" in e:
        stems.setdefault(e["value"], next(iter(e["stems"])))
        word_stems[e["word"]] = next(iter(e["stems"]))

SCALES = [(3, "हजार"), (5, "लाख"), (7, "किरोड़")]
cardinal = [R("-x", "ऋण →→")] + [R(n, units[str(n)]) for n in range(100)]
cardinal[2]["source"] = CARDINAL
cardinal += [R(100, "एक सौ[ →→]", GROUPS), R(200, "←← सौ[ →→]")]
for exponent, word in SCALES:
    cardinal += [R(10 ** exponent, f"एक {word}[ →→]"), R(2 * 10 ** exponent, f"←← {word}[ →→]")]

ordinal = [R("-x", "ऋण →→")] + [R(n, ordinals[str(n)]) for n in range(1, 100)]
ordinal += [R(100, "[एक ]सौ→%ordinal-tail→"), R(200, "←%cardinal← सौ→%ordinal-tail→"),
            R(1000, "हजार→%ordinal-group→"), R(2000, "←%cardinal← हजार→%ordinal-group→")]
for exponent, word in SCALES[1:]:
    ordinal += [R(10 ** exponent, f"{word}→%ordinal-tail→"), R(2 * 10 ** exponent, f"←%cardinal← {word}→%ordinal-tail→")]
ordinal[1]["source"] = ORDINAL


def suffixed(name, suffix, own, source=VARIANTS, base=stems):
    """An ordinal rule set that puts ``suffix`` on the stem in ``base`` of each cardinal below 100 that has one."""
    rules = [R("-x", "ऋण →→")] + [R(n, own[str(n)] if str(n) in own else base[str(n)] + suffix) for n in range(1, 100)]
    rules += [R(100, f"[एक ]सौ→%{name}-tail→"), R(200, f"←%cardinal← सौ→%{name}-tail→"),
              R(1000, f"हजार→%{name}-group→"), R(2000, f"←%cardinal← हजार→%{name}-group→")]
    for exponent, word in SCALES[1:]:
        rules += [R(10 ** exponent, f"{word}→%{name}-tail→"), R(2 * 10 ** exponent, f"←%cardinal← {word}→%{name}-tail→")]
    rules[1]["source"] = source
    return {
        name: {"source": source, "rules": rules},
        f"{name}-tail": {"source": "a part of " + name, "rules": [R(0, "मौ"), R(1, f" =%{name}=")]},
        f"{name}-group": {"source": "a part of " + name, "rules": [R(0, "बो"), R(1, f" =%{name}=")]},
    }


LALAS_SET = ("the unit words that Lalas prints (the lexicon entries with a Lalas source, the first of each value); for "
             "the other values, the lexicon spelling that hi.json shares, else Bahal's; करोड़ for 10^7")
HINDI_SET = ("the lexicon spelling of each unit word that hi.json shares (the first in the lexicon), else "
             "Bahal's; करोड़ for 10^7. Each word is a lexicon spelling with its own source")


def family(words):
    """A cardinal rule set with ``words`` for 0 to 99 and करोड़, the lexicon spelling of 10^7 that Hindi shares."""
    rules = [R("-x", "ऋण →→")] + [R(n, words[str(n)]) for n in range(100)]
    rules += [R(100, "एक सौ[ →→]"), R(200, "←← सौ[ →→]")]
    for exponent, word in SCALES:
        word = "करोड़" if exponent == 7 else word
        rules += [R(10 ** exponent, f"एक {word}[ →→]"), R(2 * 10 ** exponent, f"←← {word}[ →→]")]
    return rules


cardinal_lalas = family({v: lalas.get(v, hindi.get(v, w)) for v, w in units.items()})
cardinal_hindi = family({v: hindi.get(v, w) for v, w in units.items()})
# 4, 15, 39 and 88 in the other spellings that the saved Marwari texts print
OTHER = {"4": "च्यार", "15": "पंदरै", "39": "उणचाळीस", "88": "अठ्यासी"}
OTHER_SET = "the set cardinal-hindi with च्यार, पंदरै, उणचाळीस and अठ्यासी for 4, 15, 39 and 88, each a lexicon spelling with its own source"
cardinal_other = family({v: OTHER.get(v, hindi.get(v, w)) for v, w in units.items()})
cardinal_other[1]["source"] = OTHER_SET
cardinal_lalas[1]["source"] = LALAS_SET
cardinal_hindi[1]["source"] = HINDI_SET

OWN = {n: ordinals[n] for n in ("1", "2", "3", "4", "6")}
VO = ("the -वो and -वों ordinals of the class mwr.ord.v of the lexicon. -वो on Bahal's stems: Swami §100 \"दसवो\", and "
      "the page scan of book p. 138 (Papers/Languages/Indo-Aryan/Marwari/swami_nd_pdfp148_bookp138_zoom_vo_dasvo.png): "
      "\"वो —पाचवो, सातवो, दसवो\". SILVER: -वों, on the stems of the rule set cardinal-hindi. The OCR of that Swami line "
      "gives \"दसवों\", but the page prints दसवो; only the OCR of Lalas, Saṅkṣipt (lalas_sanshipt_vol1_djvu.txt, line "
      "92163) prints \"दसवों-देखो दसमौ'\". The own ordinals of 1 to 4 and 6 are the ordinal entries. SILVER: the round "
      "hundreds and scale words keep -मौ and -बो, as no source prints them with -वो or -वों")
hindi_stems = {v: word_stems.get(hindi.get(v), stems.get(v)) for v in stems}

rulesets = {
    "cardinal": {"source": CARDINAL + ". " + GROUPS, "rules": cardinal},
    "cardinal-lalas": {"source": LALAS_SET, "rules": cardinal_lalas},
    "cardinal-hindi": {"source": HINDI_SET, "rules": cardinal_hindi},
    "cardinal-other": {"source": OTHER_SET, "rules": cardinal_other},
    "ordinal": {"source": ORDINAL, "rules": ordinal},
    "ordinal-tail": {"source": "a part of ordinal", "rules": [R(0, "मौ"), R(1, " =%ordinal=")]},
    "ordinal-group": {"source": "a part of ordinal: " + SW + " (\"हजारबो\")", "rules": [R(0, "बो"), R(1, " =%ordinal=")]},
    **suffixed("ordinal-v", "वौ", OWN),
    **suffixed("ordinal-f", "वीं", feminine),
    **suffixed("ordinal-vo", "वो", OWN, VO),
    **suffixed("ordinal-von", "वों", OWN, VO, hindi_stems),
    "over": {"source": FRACTION, "rules": [R(0, "बटा =%cardinal="), R(100, "बटा सौ"), R(101, "बटा =%cardinal=")]},
}
block = {
    "source": CARDINAL + ". Marwari counts in the Indian scale: सौ, हजार, लाख, किरोड़.",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"},
                                  {"ruleset": "cardinal-lalas", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-hindi", "reason": "variant_spelling"},
                                  {"ruleset": "cardinal-other", "reason": "variant_spelling"}],
                    "maximum": "9" * 14},  # a scale word repeated past 10^14 is no reading
        "ordinal": {
            "variants": [{"ruleset": "ordinal", "reason": "standard"}, {"ruleset": "ordinal-v", "reason": "variant_spelling"},
                         {"ruleset": "ordinal-vo", "reason": "variant_spelling"},
                         {"ruleset": "ordinal-von", "reason": "variant_spelling"}],
            "gender": {
                "masculine": [{"ruleset": "ordinal", "reason": "standard"}, {"ruleset": "ordinal-v", "reason": "variant_spelling"},
                              {"ruleset": "ordinal-vo", "reason": "variant_spelling"},
                              {"ruleset": "ordinal-von", "reason": "variant_spelling"}],
                "feminine": [{"ruleset": "ordinal-f", "reason": "standard"}],
            },
            "minimum": "1",
            "maximum": "9" * 14,
        },
    },
    "decimal": {"word": "दसमलव", "variant_word": ["दशमलव"], "places": 3, "source": DECIMAL},
    "fraction": {"mixed": False, "limit": 10, "single": "एक {denominator}", "plural": "", "named": {},
                 "words": {"1/2": "आधौ", "1/3": "एक तिहाई", "2/3": "दो तिहाई", "1/4": "पाव", "3/4": "पूणौ",
                           "5/4": "सवा", "3/2": "डोढ", "5/2": "ढाई", "7/2": "सूटौ", "9/2": "ढचौ"},
                 "mixed_words": {"1/4": "सवा {whole}", "1/2": "साढौ {whole}", "3/4": "पूणौ {next}"},
                 "denominator": "बटा {cardinal}", "ruleset": "over", "numerator": "cardinal",
                 "variant_words": {"3/4": ["पूंणौ", "पूंण"], "3/2": ["डोडौ", "डोड"], "7/2": ["साढौ तीन", "साढा तीन"], "9/2": ["साढौ च्यार", "साढा च्यार"]},
                 "scale_words": {"words": ["5/4", "3/2"], "mixed_words": ["1/2", "3/4"], "places": [2]}, "source": FRACTION},
}
splice(LEXICON, block, check="--check" in sys.argv)
