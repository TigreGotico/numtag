"""Write the writer block of de, de-CH or de-LI from the Amtliches Regelwerk (Rat für deutsche Rechtschreibung, 2024), CLDR RBNF
de and the scale words of the lexicon. de-CH and de-LI write "ss" for "ß".

usage: python scripts/writer_de.py [de|de-CH|de-LI] [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

variety = next((arg for arg in sys.argv[1:] if not arg.startswith("--")), "de")
LEXICON = Path(__file__).parents[1] / f"numtag/lexicon/{variety}.json"
CLDR = "CLDR RBNF de (common/rbnf/de.xml as shipped in unicode-rbnf 2.5.1)"
RR = "Rat für deutsche Rechtschreibung, Amtliches Regelwerk (2024)"
ONE_WORD = (RR + ", § 36(1.6), p. 61: one word when \"es sich um mehrteilige Kardinalzahlen unter einer Million sowie "
            "allgemein um Ordinalzahlen handelt: dreizehn, siebenhundert, neunzehnhundertneunundachtzig; der siebzehnte "
            "Oktober, der einhundertste Geburtstag, der fünfhunderttausendste Fall, der zweimillionste Besucher\"")
SCALE = (RR + ", § 36(1.6), p. 61: \"Vgl. aber Substantive wie Dutzend, Million, Milliarde, Billion: zwei Dutzend "
         "Hühner, eine Million Teilnehmer, zwei Milliarden fünfhunderttausend Menschen\"")
FRACTION = (RR + ", § 56(6) E5, p. 87: \"In allen übrigen Fällen schreibt man Bruchzahlen auf -tel und -stel entsprechend "
            "§ 55 groß: ein Drittel, das erste Fünftel, neun Zehntel des Umsatzes, um drei Viertel größer\"")
SWISS = (RR + ", § 25 E2, printed p. 48 (Papers/Languages/Germanic/German/rechtschreibrat_amtliches_regelwerk_2024.pdf): "
         "\"Steht der Buchstabe ß nicht zur Verfügung, so schreibt man ss. In der Schweiz und in Liechtenstein kann "
         "immer ss geschrieben werden: Straße – Strasse.\"")
SILVER_ORD = ("Duden online, «millionste» (Papers/Languages/Germanic/German/number-words/duden_millionste.txt): \"mil|li|ons|te, mil|li|ons|ter, "
              "mil|li|ons|tes\", \"Ordinalzahl zu Million\"; «milliardste» (Papers/Languages/Germanic/German/number-words/duden_milliardste.txt): \"Ordinalzahl zu "
              "Milliarde\". SILVER: Duden has no entry for the ordinals of the scale words above (\"billionste\" to "
              "\"trilliardste\"), and an ordinal past a million with a rest keeps one word with the plural scale word "
              "(\"zweimillionenerste\"), by the one-word rule of § 36(1.6); no saved example")
YEAR = ("PONS Rechtschreibwörterbuch, «Jahreszahl» (Papers/Languages/Germanic/German/spoken-date-time/"
        "pons_rechtschreibung_Jahreszahl.txt): \"Während Jahreszahlen von 1100 bis 1999 in Hunderten zusammengefasst "
        "werden (sprich: „neunzehnhundertneunundneunzig“ und nicht: „eintausendneunhundertneunundneunzig“), fasst man "
        "die Jahreszahlen ab 2000 in Tausendern zusammen\". SILVER: the years 100 to 199 and 1000 to 1099 with no "
        "\"ein\" (\"hundertsieben\", \"tausendvierzig\"), by that example and by Duden online, «einhundert» "
        "(Papers/Languages/Germanic/German/spoken-date-time/duden_einhundert.txt), whose meaning is \"hundert\"; "
        "no saved source reads such a year")
SILVER_HALF = ("Duden online, «halb» (Papers/Languages/Germanic/German/number-words/duden_halb_zur_Haelfte_teilweise.txt): \"vier mit ein halb multipliziert\", "
               "\"ein halbes Brot, eine halbe Scheibe Brot\": 1/2 reads \"ein halb\". SILVER: n/2 from 3/2 reads \"Halbe\"; no saved rule")
DUDEN_EIN = ("Duden online, «hundertundein» (Papers/Languages/Germanic/German/duden_hundertundein.html): \"hundertundeinen "
             "Krimi lesen\"; «tausendundein»: \"tausendundeine Idee\", \"Märchen aus Tausendundeiner Nacht\": a final ein "
             "declines before a singular noun")
GRAMMIS = "IDS grammis (Papers/Languages/Germanic/German/)"
SILVER_CASE = (GRAMMIS + ", «Flexion der Adjektive» (grammis_flexion_der_adjektive_3609.html): \"Ordinalzahl-Adjektive "
               "(z. B. der dritte Mann, das fünfte Gebot ) werden regelmäßig stark oder schwach flektiert.\"; the weak and "
               "strong tables of the same page (grammis_schwache_Adjektivflexion.jpg, grammis_starke_Adjektivflexion.jpg): "
               "weak -e in the nominative singular and the accusative of the neuter and feminine, -en elsewhere; strong "
               "-er, -e, -es, -en, -em, and \"Im Genitiv Maskulinum und Neutrum besitzen Adjektive aber immer die Endung -en\". "
               + CLDR + ", %spellout-ordinal-m, -n, -r, -s: \"0: =%spellout-ordinal=m;\"")
ARTICLE = (GRAMMIS + ", «Flexion der Artikel» (grammis_flexion_der_artikel_3608.html, table grammis_Flexion_Artikel.gif): "
           "m. -er/-en/-em/-es, n. -es/-es/-em/-es, f. -e/-e/-er/-er, and \"bei Maskulina im Nominativ und bei Neutra im "
           "Nominativ/Akkusativ endungslos\"")
# The endings of the ordinal by case and gender: after an article, then with no article (strong).
WEAK = {"nominative": dict(masculine="e", feminine="e", neuter="e"),
        "accusative": dict(masculine="en", feminine="e", neuter="e"),
        "dative": dict(masculine="en", feminine="en", neuter="en"),
        "genitive": dict(masculine="en", feminine="en", neuter="en")}
STRONG = {"nominative": dict(masculine="er", feminine="e", neuter="es"),
          "accusative": dict(masculine="en", feminine="e", neuter="es"),
          "dative": dict(masculine="em", feminine="er", neuter="em"),
          "genitive": dict(masculine="en", feminine="er", neuter="en")}
# The cardinal 1 by case and gender, with no article (CLDR %spellout-cardinal-m, -n, -r, -s).
ONE = {"nominative": dict(masculine="ein", feminine="eine", neuter="ein"),
       "accusative": dict(masculine="einen", feminine="eine", neuter="ein"),
       "dative": dict(masculine="einem", feminine="einer", neuter="einem"),
       "genitive": dict(masculine="eines", feminine="einer", neuter="eines")}

UNITS = "null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn " \
        "siebzehn achtzehn neunzehn".split()
TENS = {20: "zwanzig", 30: "dreißig", 40: "vierzig", 50: "fünfzig", 60: "sechzig", 70: "siebzig", 80: "achtzig",
        90: "neunzig"}
FIRST = {1: "ers", 2: "zwei", 3: "drit", 4: "vier", 5: "fünf", 6: "sechs", 7: "sieb", 8: "ach"}
# 10^exponent, ordinal stem, singular, plural: the scale_noun entries of de.json (long scale).
SCALES = [(6, "million", "Million", "Millionen"), (9, "milliard", "Milliarde", "Milliarden"),
          (12, "billion", "Billion", "Billionen"), (15, "billiard", "Billiarde", "Billiarden"),
          (18, "trillion", "Trillion", "Trillionen"), (21, "trilliard", "Trilliarde", "Trilliarden")]


def R(value, text, source=None, radix=None):
    rule = {"value": str(value), "text": text + ";"}
    if radix:
        rule["radix"] = radix
    if source:
        rule["source"] = source
    return rule


def cardinal(name, one):
    """``one`` is "eins" (a bare number), "ein" or "eine" (before a noun); "einundzwanzig" in every case."""
    rules = [R("-x", "minus →→"), R(0, "null"), R(1, one)] + [R(i, w) for i, w in enumerate(UNITS) if i > 1]
    for t, w in TENS.items():
        rules += [R(t, w), R(t + 1, f"→%unit→und{w}")]
    rules += [R(100, "←%unit←hundert[→→]", ONE_WORD), R(1000, "←%cardinal-m←tausend[→→]")]
    for exponent, _, singular, plural in SCALES:
        rules += [R(10 ** exponent, f"eine {singular}[ →→]", SCALE),
                  R(2 * 10 ** exponent, f"←%cardinal-f← {plural}[ →→]")]
    return name, rules


def ordinal(name, end):
    """``end`` is "te" (an ordinal) or "tel" (a fraction word): "dritte", "Drittel"; from 20 "ste" or "stel"."""
    rules = [R("-x", "minus →→"), R(0, "null" + end)] + [R(n, w + end) for n, w in FIRST.items()]
    rules += [R(9, f"=%numbering={end}"), R(20, f"=%numbering=s{end}")]
    rules += [R(100, f"←%unit←hundert→%{name}-tail→", ONE_WORD), R(1000, f"←%cardinal-m←tausend→%{name}-tail→")]
    sets = [(f"{name}-tail", [R(0, "s" + end), R(1, f"=%{name}=")])]
    for exponent, stem, singular, _ in SCALES:
        one = singular.lower()[len(stem):]  # "milliarde": "einmilliardeerste"
        rules += [R(10 ** exponent, f"←%cardinal-m←{stem}→%{name}-{stem}→", SILVER_ORD),
                  R(2 * 10 ** exponent, f"←%cardinal-m←{stem}→%{name}-{stem}s→")]
        sets += [(f"{name}-{stem}", [R(0, "s" + end), R(1, f"{one}=%{name}=")]),
                 (f"{name}-{stem}s", [R(0, "s" + end), R(1, f"en=%{name}=")])]
    return [(name, rules)] + sets


sets = ([cardinal("numbering", "eins"), cardinal("cardinal-m", "ein"), cardinal("cardinal-f", "eine"),
         ("unit", [R(1, "ein")] + [R(i, w) for i, w in enumerate(UNITS[:10]) if i > 1])]
        + [cardinal(f"cardinal-{one}", one) for one in ("einen", "einem", "einer", "eines")]
        + ordinal("ordinal", "te") + ordinal("fraction", "tel")
        + [s for end in ("ten", "ter", "tes", "tem") for s in ordinal(f"ordinal-{end[1:]}", end)])
# A spoken year: no "ein" before "hundert" and "tausend", and 1100 to 1999 in hundreds.
year = [R("-x", "minus →→"), R(0, "=%numbering="), R(100, "hundert[→%numbering→]"), R(200, "=%numbering="),
        R(1000, "tausend[→%numbering→]"), R(1100, "←%numbering←hundert[→%numbering→]", radix=100),
        R(2000, "=%numbering=")]
sets.append(("year", year))
CARDINAL_SET = {"ein": "cardinal-m", "eine": "cardinal-f"}
ORDINAL_SET = {"e": "ordinal", "en": "ordinal-en", "er": "ordinal-er", "es": "ordinal-es", "em": "ordinal-em"}
SOURCES = {
    "numbering": CLDR + ", %spellout-numbering, with the scale words of this lexicon. " + ONE_WORD + ". " + SCALE,
    "cardinal-m": CLDR + ", %spellout-cardinal-masculine: \"ein\" before a masculine or neuter noun",
    "cardinal-f": CLDR + ", %spellout-cardinal-feminine: \"eine\" before a feminine noun",
    "unit": CLDR + ", %spellout-cardinal-masculine: the units before \"und\" and \"hundert\" (\"einundzwanzig\", "
            "\"einhundert\")",
    "ordinal": CLDR + ", %spellout-ordinal, with one word past a million. " + ONE_WORD + ". " + SILVER_ORD,
    "year": YEAR,
    "fraction": FRACTION + ": the ordinal stem with -tel and -stel. " + SILVER_ORD,
}
SOURCES.update({f"cardinal-{one}": CLDR + f", %spellout-cardinal-{one[-1]}: \"1: {one};\". " + DUDEN_EIN + ". " + ARTICLE
                for one in ("einen", "einem", "einer", "eines")})
SOURCES.update({f"ordinal-{end}": SOURCES["ordinal"] + ". " + SILVER_CASE for end in ("en", "er", "es", "em")})
rulesets = {name: {"source": SOURCES.get(name) or "a part of " + name.rsplit("-", 1)[0], "rules": rules}
            for name, rules in sets}
maximum = "9" * 24
block = {
    "source": CLDR + ". German counts in the long scale of this lexicon: \"Milliarde\" for 10^9, \"Billion\" for 10^12.",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "numbering", "reason": "standard"}],
                     "gender": {"masculine": [{"ruleset": "cardinal-m", "reason": "standard"}],
                                "neuter": [{"ruleset": "cardinal-m", "reason": "standard"}],
                                "feminine": [{"ruleset": "cardinal-f", "reason": "standard"}]},
                     "case": {case: {g: [{"ruleset": CARDINAL_SET.get(one, f"cardinal-{one}"), "reason": "standard"}]
                                     for g, one in by.items()} for case, by in ONE.items()},
                     "maximum": maximum},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}],
                    "case": {case: {g: [{"ruleset": ORDINAL_SET[WEAK[case][g]], "reason": "standard"},
                                        {"ruleset": ORDINAL_SET[STRONG[case][g]], "reason": "strong"}]
                                    for g in by} for case, by in WEAK.items()},
                    "minimum": "0", "maximum": maximum},
        "year": {"variants": [{"ruleset": "year", "reason": "standard"}], "maximum": maximum},
    },
    "decimal": {"word": "Komma", "places": 3, "source": CLDR + ", %spellout-numbering x.x: \"←← Komma →→\"."},
    "scientific": {"times": "mal zehn hoch",
                   "source": "Duden online, «hoch» (Papers/Languages/Germanic/German/number-words/duden_hoch_bedeutend_grosz_stattlich.txt): \"Bezeichnung der "
                             "mathematischen Potenz\", \"zwei hoch drei (23)\". SILVER: the whole phrase \"mal zehn "
                             "hoch\" is not printed there."},
    "fraction": {"mixed": False, "limit": 10, "single": "ein {denominator}", "plural": {"halb": "halbe"},
                 "capitalise": True, "words": {"1/2": "ein halb"},
                 "named": {"2": "halb", "100": "hundertstel", "1000": "tausendstel", "1000000": "millionstel"},
                 "denominator": "{cardinal}stel", "ruleset": "fraction", "numerator": "cardinal-m",
                 "variant_words": {"/4": ["{num} viertel"], "/10": ["{num} zehntel"], "/100": ["{num} hundertstel"]},
                 "source": "Rat für deutsche Rechtschreibung, Amtliches Regelwerk (2024), § 56 (6.1) (Papers/Languages/Germanic/German/rechtschreibrat_amtliches_regelwerk_2024.pdf): \"vor Maßangaben (→ § 37 E5): ein zehntel Millimeter, ein viertel Kilogramm, in fünf hundertstel Sekunden, nach drei viertel Stunden\": before a measure the fraction is written small, a variant of the capital form. § 56(6) E5, p. 87" + FRACTION.split("§ 56(6) E5, p. 87", 1)[1] + "; \"in fünf hundertstel Sekunden\" (6.1). " + SILVER_HALF + "."},
}
if variety in ("de-CH", "de-LI"):
    for ruleset in block["rulesets"].values():
        for rule in ruleset["rules"]:
            if "ß" in rule["text"]:
                rule["text"] = rule["text"].replace("ß", "ss")
                rule["source"] = SWISS
splice(LEXICON, block, check="--check" in sys.argv)
