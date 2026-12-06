"""Write the writer block of tr (cardinals and ordinals) from the TDK spelling guide and dictionary, and CLDR RBNF tr.

usage: python scripts/writer_tr.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/tr.json"
TR = "Papers/Languages/Turkic/Turkish/"
TDK = f"TDK, Yazım Kuralları, \"Sayıların Yazılışı\" ({TR}tdk_sayilarin_yazilisi.html)"
CLDR = f"CLDR RBNF tr (unicode-rbnf 2.4.0, {TR}cldr_rbnf_tr_unicode-rbnf-2.4.0.xml)"
GTS = f"TDK Güncel Türkçe Sözlük ({TR}tdk_<word>.json)"
RULE2 = (TDK + ", rule 2: \"Birden fazla kelimeden oluşan sayılar ayrı yazılır: iki yüz, üç yüz altmış beş, bin iki yüz "
         "elli bir vb.\"")
RULE1 = TDK + ", rule 1: \"1 milyar 500 milyon kişi, 3 bin 255 kalem, 8 trilyon 412 milyar\""
UNITS = (GTS + ", sense 1 of each headword: \"Sayıların ilki\" (bir), \"Birden sonra gelen sayının adı\" (iki), \"İkiden "
         "sonra gelen sayının adı\" (üç), \"Üçten sonra gelen sayının adı\" (dört), \"Dörtten sonra gelen sayının adı\" "
         "(beş), \"Beşten sonra gelen sayının adı\" (altı), \"Altıdan sonra gelen sayının adı\" (yedi), \"Yediden sonra "
         "gelen sayının adı\" (sekiz), \"Sekizden sonra gelen sayının adı\" "
         "(dokuz), \"Dokuzdan sonra gelen sayının adı\" (on), \"On dokuzdan sonra gelen sayının adı\" (yirmi), \"Yirmi "
         "dokuzdan sonra gelen sayının adı\" (otuz), \"Otuz dokuzdan sonra gelen sayının adı\" (kırk), \"Kırk dokuzdan "
         "sonra gelen sayının adı\" (elli), \"Elli dokuzdan sonra gelen sayının adı\" (altmış), \"Altmış dokuzdan sonra "
         "gelen sayının adı\" (yetmiş), \"Yetmiş dokuzdan sonra gelen sayının adı\" (seksen), \"Seksen dokuzdan sonra "
         "gelen sayının adı\" (doksan), \"Doksan dokuzdan sonra gelen sayının adı\" (yüz), \"Dokuz yüz doksan dokuzdan "
         "sonra gelen sayının adı\" (bin)")
MILYON = (GTS + ", milyon sense 1: \"Bin kere bin, 1.000.000\". SILVER: no saved source prints \"bir milyon\" as words; "
          + CLDR + ", \"1000000: ←← milyon[ →→];\" gives \"bir milyon\" and the TDK rule 1 puts a count before a scale "
          "word (\"1 milyar 500 milyon kişi\")")
NO_BIR = (GTS + ", bin sense 1: \"Dokuz yüz doksan dokuzdan sonra gelen sayının adı\"; " + RULE2 + "; no TDK example "
          "has \"bir\" before \"bin\" or \"yüz\", and " + CLDR + " has \"100: yüz[ →→];\", \"1000: bin[ →→];\"")
SCALES = (RULE1 + " attests milyar, milyon and trilyon after digits; " + CLDR + ", \"1000000000: ←← milyar[ →→];\", "
          "\"1000000000000: ←← trilyon[ →→];\", \"1000000000000000: ←← katrilyon[ →→];\". No saved TDK entry spells out "
          "milyar, trilyon or katrilyon, so they rest on CLDR and the lexicon entries. CLDR gives no rule for 10^18, the "
          "digits take its place, so the writer stops at 999999999999999999")
CARDINAL = RULE2 + ". " + UNITS + ". " + NO_BIR + ". " + MILYON + ". " + SCALES
HARMONY = (TDK + ", rule 9: \"15., 56., XX.; 15’inci, 56’ncı, XX’nci vb.\": -inci after \"beş\", -ncı after \"altı\", so "
           "the vowel follows the last word and -nci/-ncı follows a vowel; " + TR + "p_kesme.txt: \"8’inci madde, 2’nci "
           "kat\"; " + CLDR + ", %spellout-ordinal, private rule sets inci, nci, inci2 (ıncı), uncu, uncu2 (üncü)")
ORD_HEADWORDS = (GTS + ", sense 1: \"Bir sayısının sıra sıfatı\" (birinci), \"İki sayısının sıra sıfatı\" (ikinci), \"Üç "
                 "sayısının sıra sıfatı, sırada ikinciden sonra gelen\" (üçüncü), \"Dört sayısının sıra sıfatı, sırada "
                 "üçüncüden sonra gelen\" (dördüncü), \"Beş sayısının sıra sıfatı, sırada dördüncüden sonra gelen\" "
                 "(beşinci), \"Altı sayısının sıra sıfatı, sırada beşinciden sonra gelen\" (altıncı), \"On sayısının sıra "
                 "sıfatı, sırada dokuzuncudan sonra gelen\" (onuncu), \"Yirmi sayısının sıra sıfatı, sırada on "
                 "dokuzuncudan sonra gelen\" (yirminci)")
ORDINAL = (ORD_HEADWORDS + ". " + HARMONY + ". The ordinal takes the suffix on the last word and the words before it "
           "stay cardinal (" + RULE2 + "; \"on beşinci\" is rule 9 \"15’inci\"). SILVER: no saved source prints the other "
           "ordinals as words (sıfırıncı, yedinci, sekizinci, dokuzuncu, the tens from otuzuncu, yüzüncü, bininci, "
           "milyonuncu, milyarıncı, trilyonuncu, katrilyonuncu); they follow the four-way harmony of the last word and "
           "agree with " + CLDR + ", %spellout-ordinal")
SUFFIX = HARMONY + ". SILVER: the suffix of a word with no printed ordinal is chosen by the harmony rule"

UNIT_WORDS = "sıfır bir iki üç dört beş altı yedi sekiz dokuz".split()
TENS = {10: "on", 20: "yirmi", 30: "otuz", 40: "kırk", 50: "elli", 60: "altmış", 70: "yetmiş", 80: "seksen", 90: "doksan"}
UNIT_ORD = ("sıfırıncı birinci ikinci üçüncü dördüncü beşinci altıncı yedinci sekizinci dokuzuncu").split()
# word, suffix rule set after the last word (vowel harmony of the word, "nci" after a vowel)
TENS_SUFFIX = {10: "uncu", 20: "nci", 30: "uncu", 40: "inci-back", 50: "nci", 60: "inci-back", 70: "inci", 80: "inci",
               90: "inci-back"}
SCALE_WORDS = [(6, "milyon", "uncu"), (9, "milyar", "inci-back"), (12, "trilyon", "uncu"), (15, "katrilyon", "uncu")]
SUFFIXES = {"inci": "inci", "nci": "nci", "inci-back": "ıncı", "uncu": "uncu", "uncu-front": "üncü"}


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


def cardinal():
    rules = [R("-x", "eksi →→")] + [R(i, w) for i, w in enumerate(UNIT_WORDS)]
    rules += [R(v, f"{w}[ →→]") for v, w in TENS.items()]
    rules += [R(100, "yüz[ →→]", NO_BIR), R(200, "←← yüz[ →→]"), R(1000, "bin[ →→]", NO_BIR), R(2000, "←← bin[ →→]")]
    for exponent, word, _ in SCALE_WORDS:
        rules.append(R(10 ** exponent, f"←← {word}[ →→]", MILYON if exponent == 6 else SCALES))
    return rules


def ordinal():
    rules = [R("-x", "eksi →→")] + [R(i, w) for i, w in enumerate(UNIT_ORD)]
    rules += [R(v, f"{w}→%ordinal-{TENS_SUFFIX[v]}→") for v, w in TENS.items()]
    rules += [R(100, "yüz→%ordinal-uncu-front→"), R(200, "←%cardinal← yüz→%ordinal-uncu-front→"),
              R(1000, "bin→%ordinal-inci→"), R(2000, "←%cardinal← bin→%ordinal-inci→")]
    for exponent, word, suffix in SCALE_WORDS:
        rules.append(R(10 ** exponent, f"←%cardinal← {word}→%ordinal-{suffix}→"))
    return rules


LOC_WORDS = UNIT_WORDS + list(TENS.values()) + ["yüz", "bin"] + [w for _, w, _ in SCALE_WORDS]
BACK, VOICELESS = set("aıou"), set("çfhkpsşt")


def locative(word):
    """-de/-da/-te/-ta: the vowel of the last syllable picks e or a, a voiceless last consonant picks t."""
    vowel = next(c for c in reversed(word) if c in "aeıioöuü")
    return ("t" if word[-1] in VOICELESS else "d") + ("a" if vowel in BACK else "e")


LOCATIVE = (TDK + ", rule 9 gives the suffix of a numeral after an apostrophe, and " + GTS + ", kesir sense 1, example: "
            "\"Yarım, üçte bir, yüzde üç birer kesirdir.\" (üç + te, yüz + de). The suffix follows vowel harmony and "
            "consonant assimilation: -de/-da/-te/-ta. SILVER: the other locative forms have no saved source; the writer "
            "applies the rule to each numeral word")


def locatives():
    rules = [R("-x", "eksi →→")] + [R(i, w + locative(w)) for i, w in enumerate(UNIT_WORDS)]
    rules += [R(v, f"{w}→%locative-{locative(w)}→") for v, w in TENS.items()]
    rules += [R(100, "yüz→%locative-de→"), R(200, "←%cardinal← yüz→%locative-de→"),
              R(1000, "bin→%locative-de→"), R(2000, "←%cardinal← bin→%locative-de→")]
    for exponent, word, _ in SCALE_WORDS:
        rules.append(R(10 ** exponent, f"←%cardinal← {word}→%locative-{locative(word)}→"))
    return rules


rulesets = {"cardinal": {"source": CARDINAL, "rules": cardinal()},
            "ordinal": {"source": ORDINAL, "rules": ordinal()}}
rulesets["locative"] = {"source": LOCATIVE, "rules": locatives()}
for name in ("de", "da", "te", "ta"):
    rulesets[f"locative-{name}"] = {"source": LOCATIVE, "rules": [R(0, name), R(1, " =%locative=")]}
for name in SUFFIXES:
    rulesets[f"ordinal-{name}"] = {"source": SUFFIX, "rules": [R(0, SUFFIXES[name]), R(1, " =%ordinal=")]}
FRACTION = (GTS + ", kesir sense 1, example: \"Yarım, üçte bir, yüzde üç birer kesirdir.\". Yarım (tdk_yarım.json, sense 3): "
            "\"Bir bütünün yarısı olan miktar\". Çeyrek (tdk_çeyrek.json, sense 1): \"Dörtte bir\". Buçuk (tdk_buçuk.json): "
            "\"... ve yarım\", example \"Üç buçuk senedir ben bu sallantıya şahit oldum.\". " + LOCATIVE)
maximum = "9" * 18
block = {
    "source": RULE2 + ". " + CLDR + ". The block counts in the short scale of the lexicon, up to katrilyon. A fraction names the denominator in the locative and then the count.",
    "rulesets": rulesets,
    "forms": {"cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}], "maximum": maximum},
              "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "0", "maximum": maximum}},
    "fraction": {"mixed": False, "limit": 2, "ordinal": False, "named": {}, "ruleset": "locative",
                 "denominator": "{denominator} {numerator}", "single": "{denominator} bir", "words": {"1/2": "yarım"},
                 "mixed_words": {"1/2": "{whole} buçuk"}, "variant_words": {"1/4": ["çeyrek"]}, "source": FRACTION},
    "decimal": {"word": "virgül", "places": 3, "source": CLDR + ", %spellout-cardinal: \"x.x: ←← virgül →→;\", \"-x: eksi →→;\""},
}
splice(LEXICON, block, check="--check" in sys.argv)
