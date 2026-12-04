"""Write the writer block of eu from the norms of Euskaltzaindia and the scale words of the lexicon.

usage: python scripts/writer_eu.py [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/eu.json"
PAPERS = "Papers/Languages/Iberian/Basque/"
N7 = f"Euskaltzaindia, 7. araua, «Zenbakien idazkeraz» ({PAPERS}euskaltzaindia_araua07_zenbakien_idazkera.pdf)"
N18 = f"Euskaltzaindia, 18. araua, «Ordinalen eta banatzaileen idazkera» ({PAPERS}euskaltzaindia_araua18_ordinalak.pdf)"
N203 = f"Euskaltzaindia, 203. araua, EBO (VI), «Zenbakizko adierazpenak» ({PAPERS}euskaltzaindia_araua203_gramatika_arauak.pdf)"
TABLE = (N7 + ": \"18 hemezortzi (hamazortzi)\", \"21 hogeita bat\", \"30 hogeita hamar\", \"60 hirurogei (hiruretan hogei)\", "
         "\"101 ehun eta bat\", \"1000 mila\"; the writer uses the first form")
ETA = (N7 + ": \"Mila zenbakitik gora eta kenduko da ondoren datozen ehunekoetan ere agertzen bada: mila eta berrehun, "
       "baina mila berrehun eta bi\"; " + N203 + ": \"1 200 000 milioi bat eta berrehun mila\", \"1 647 413 milioi bat "
       "seiehun eta berrogeita zazpi mila laurehun eta hamahiru\", \"60 200 001 hirurogei milioi berrehun mila eta bat\". "
       "\"eta\" stands before the rest when the rest has no \"eta\" of its own: one group below 100 or a round hundred")
SCALE = (N203 + ": \"1 000 000 milioi bat\", \"2 700 000 bi milioi eta zazpiehun mila\", \"1 000 000 000 mila milioi / miliar "
         "bat\", \"1012 bilioi bat\", \"1018 trilioi bat\"; \"Euskaraz, eskala luzea erabiltzen da\"; the writer uses the first form")
MINUS = N203 + ": \"Zeinu negatiboa minus irakurtzen da. Zenbaki negatiboak honela irakurtzen dira: −15: minus hamabost\""
ORDINAL = (N203 + ": \"ordinalak eratzeko, -garren atzizkia atxikitzen zaio zenbatzaile kardinalari\"; the table \"0. "
           "zerogarren 1. lehen/lehenengo\", \"5. bosgarren\", \"21. hogeita batgarren\", \"101. ehun eta batgarren\", \"1001. mila "
           "eta batgarren\", \"1 000 000. milioigarren\"; " + N18 + ": \"hogeita batgarren, hirurogeita batgarren. Hala ere, "
           "bosgarren, hogeita bosgarren\"")
SILVER_ORD = ("SILVER: a count of milioi and a rest after a scale word follow the cardinal (\"bi milioigarren\", \"milioi bat eta "
              "batgarren\"); no saved example")
FRACTION = (N203 + ": \"1/3 heren23 heren bat\", \"1/21 hogeita baten hogeita baten bat\", \"1/1 000 000 milioiren milioiren "
            "bat\"; \"2/3: bi heren\", \"7/60: zazpi hirurogeiren 2/100: bi ehunen\"; \"Izendatzailea hitz bat baino gehiagokoa "
            "denean, … zenbakitzailea esaten da lehenik, kardinal modura; ondoren, zati hitza gehitzen da\" (\"13/47 hamahiru "
            "zati berrogeita zazpi\"); \"3/2 = hiru erdi\"")
SILVER_FRACTION = "SILVER: a part of more than one word other than \"hogeita baten\" takes the ending on its last word"
DECIMAL = N203 + ": \"0,27: zero koma hogeita zazpi edo zero koma bi zazpi\"; the writer uses the first form"

N35 = f"Euskaltzaindia, 35. araua, «Orduak nola esan» ({PAPERS}euskaltzaindia_araua35_orduak_nola_esan.pdf)"
EBE_HOURS = f"Euskaltzaindia, EBE, «Orduak nola esan» ({PAPERS}euskaltzaindia_ebe_orduak_nola_esan.md)"
CASE_ENDINGS = (N203 + ", p. 38: \"Zenbatzailea bokalez edo kontsonantez bukatzen den hartu behar da kontuan, kontsonantez bukatzen "
                "bada -e- epentetikoa jarri behar delako. 25ean hogeita bostean; 17an hamazazpian; 12tik hamabitik; 100etik "
                "ehunetik\"; p. 38: \"urriaren hamaikan\", \"a + a = a\", \"a + e = e\"; p. 37: \"batean, biko, bostentzat, seitik, "
                "zortzira, zazpia, hamarrek, bederatziri\"; p. 55: \"zortzietan\", \"zortzietatik\", \"zortzietara\", \"hamaikak\", "
                "\"hamaiketan\"; p. 56: \"hirurak eta bostean\", \"bostetik\", \"bostera\"; p. 66: \"mila bederatziehun eta "
                "laurogeita hiruko martxoaren zazpia\"; p. 67: \"irailaren hamaikako\"; " + N35 + ", p. 183: \"Seiak eta "
                "bostean\", \"Hamarrak eta hamarrean\", \"Laurak eta hogeian\"; p. 185: \"hirurak eta hemezortzian\". The singular "
                "definite genitive \"-aren\" (\"hamabostaren\") follows the pattern of \"ehun eta hamaikaren\" (203. araua, p. 39) "
                "and is SILVER as a form")
R_RULE = (N203 + ", p. 39: \"Hiru eta lau zenbatzaileak, behinola, hirur eta laur izan ziren, eta pluralean amaierako erre hori "
          "atxikitzen dute kasu-markak hartzen dituztenean. Honela: hirurak, hirurek, hirurei, hiruretan, hiruretako, "
          "hiruretatik, hiruretara, hiruren\"; \"laurak, laurek, laurei, lauretan, lauretako, lauretatik, lauretara, "
          "lauren\"; p. 40: \"Salbuespen bakarrak hiru eta lau dira; hau da, hamahiru eta hamalau, hogeita hiru eta hogeita "
          "lau eta gainerakoek ez dute erre hori atxikitzen. (egokia) Muga hamahiruetatik hogeita lauetara itxita egongo da\"; "
          + EBE_HOURS + ": \"*hiruak, *hiruetan | hirurak, hiruretan\", \"*lauak, *lauetan | laurak, lauretan\"")
ONE_RULE = (N35 + ", p. 182: \"Ordu bata da\"; p. 185: \"ordu batean\"; " + N203 + ", p. 54: \"13:00etan (eguerdiko) ordu/oren "
            "batean\", \"13:00etatik ordu/oren batetik\", \"13:00etara ordu/oren batera\"; p. 55: \"21:00ak (gaueko) hogeita "
            "batak\": a bare one stays singular, the one of a compound is plural")
HOURS = (N203 + ", pp. 54-55: \"04:00ak (goizeko) laurak\", \"05:00etan (goizeko) bostetan\", \"11:00etara (goizeko) "
         "hamaiketara\", \"12:00etatik (eguerdiko) hamabietatik\", \"14:00etan ordu bietan\", \"20:00etatik (arrats[ald]eko/"
         "gaueko) zortzietatik\", \"21:00etan (gaueko) bederatzietan\"; " + N35 + ", p. 185: \"Orduak honela ematen dira: ordu "
         "bata, ordu biak, hirurak, laurak, bostak, seiak, zazpiak\"; p. 184: \"Hamabostetan\"")
LIMIT = ("A declined numeral is written below one million; the rule set has no rule for a larger number, so the call "
         "raises ValueError")

UNITS = ("zero bat bi hiru lau bost sei zazpi zortzi bederatzi hamar hamaika hamabi hamahiru hamalau hamabost hamasei "
         "hamazazpi hemezortzi hemeretzi").split()
TWENTIES = {20: "hogei", 40: "berrogei", 60: "hirurogei", 80: "laurogei"}
HUNDREDS = "_ ehun berrehun hirurehun laurehun bostehun seiehun zazpiehun zortziehun bederatziehun".split()
# 10^exponent, word: the scale_noun entries of eu.json (long scale); 10^9 is "mila milioi".
SCALES = [(6, "milioi"), (12, "bilioi"), (18, "trilioi")]
MAXIMUM = "9" * 24


def R(value, text, source=None, radix=None):
    rule = {"value": str(value), "text": text + ";"}
    if radix:
        rule["radix"] = radix
    if source:
        rule["source"] = source
    return rule


# A rest with no "eta" of its own: one non-zero group of three digits that is below 100 or a round hundred.
SIMPLE = sorted({s * 1000 ** j for j in range(8) for s in [*range(1, 100), *range(100, 1000, 100)]})


def rest(name, before, after):
    """The words after a hundred or a scale word: ``before`` and the call for a rest with no "eta", ``after`` else."""
    rules = []
    for v in SIMPLE:
        rules.append(R(v, before))
        if v + 1 not in SIMPLE:
            rules.append(R(v + 1, after))
    return name, rules


def cardinal():
    rules = [R("-x", "minus →→", MINUS)] + [R(i, w) for i, w in enumerate(UNITS)]
    rules[1]["source"] = TABLE
    rules += [r for t, w in TWENTIES.items() for r in (R(t, w), R(t + 1, f"{w}ta →→", radix=20))]
    rules += [R(h * 100, f"{w}[ →%and→]", ETA if h == 1 else None) for h, w in enumerate(HUNDREDS) if h]
    rules += [R(1000, "mila[ →%and→]"), R(2000, "←← mila[ →%and→]")]
    for exponent, word in SCALES:
        rules += [R(10 ** exponent, f"{word} bat[ →%and→]", SCALE if exponent == 6 else None),
                  R(2 * 10 ** exponent, f"←← {word}[ →%and→]")]
    return "cardinal", rules


def ordinal(name, one):
    """``one`` is "lehen" alone or "batgarren" at the end of a compound ("hogeita batgarren")."""
    stem = {1: one, 5: "bosgarren", 15: "hamabosgarren"}
    rules = [R(i, stem.get(i) or w + "garren") for i, w in enumerate(UNITS)]
    rules += [r for t, w in TWENTIES.items() for r in (R(t, w + "garren"), R(t + 1, f"{w}ta →%ordinal-compound→", radix=20))]
    rules += [R(h * 100, f"{w}→%{name}-and→") for h, w in enumerate(HUNDREDS) if h]
    rules += [R(1000, f"mila→%{name}-and→"), R(2000, f"←%cardinal← mila→%{name}-and→")]
    for exponent, word in SCALES:
        rules += [R(10 ** exponent, f"{word}→%{name}-one→"), R(2 * 10 ** exponent, f"←%cardinal← {word}→%{name}-and→")]
    last = "ordinal-compound"
    sets = [(name, rules)]
    for suffix, lead in (("and", " "), ("one", " bat ")):
        tail = rest(f"{name}-{suffix}", f"{lead}eta =%{last}=", f"{lead}=%{last}=")
        sets.append((tail[0], [R(0, "garren")] + tail[1]))
    return sets


def denominator():
    """The word of a part: the cardinal with -(r)en on its last word ("bosten", "hogeiren", "hogeita baten")."""
    end = {1: "baten", 5: "bosten", 10: "hamarren", 15: "hamabosten"}
    rules = [R(i, end.get(i) or w + "ren") for i, w in enumerate(UNITS) if i]
    rules += [r for t, w in TWENTIES.items() for r in (R(t, w + "ren"), R(t + 1, f"{w}ta →%denominator→", radix=20))]
    rules += [R(h * 100, f"{w}→%denominator-and→") for h, w in enumerate(HUNDREDS) if h]
    rules += [R(1000, "mila→%denominator-and-a→"), R(2000, "←%cardinal← mila→%denominator-and-a→")]
    for exponent, word in SCALES:
        rules += [R(10 ** exponent, f"{word}→%denominator-and-a→"),
                  R(2 * 10 ** exponent, f"←%cardinal← {word}→%denominator-and-a→")]
    sets = [("denominator", rules)]
    for suffix, zero in (("and", "en"), ("and-a", "ren")):
        tail = rest(f"denominator-{suffix}", " eta =%denominator=", " =%denominator=")
        sets.append((tail[0], [R(0, zero)] + tail[1]))
    return sets


# The cases of a definite numeral: the Arauak give the singular for the date and the minutes, the plural for the hours.
CASES = ["absolutive", "inessive", "ablative", "allative", "genitive", "locative-genitive"]
SUFFIX = {  # by the last letter of the stem, one suffix for each case
    "vowel": ["a", "an", "tik", "ra", "aren", "ko"],
    "consonant": ["a", "ean", "etik", "era", "aren", "eko"],
    "a": ["", "n", "tik", "ra", "ren", "ko"],
}
PLURAL = ["ak", "etan", "etatik", "etara", "en", "etako"]  # after a vowel or a consonant; a final "a" drops before it
LIMIT_NAME = "below-1000000"


def suffix(stem, case, plural):
    if plural:
        return PLURAL[CASES.index(case)]
    kind = "a" if stem.endswith("a") else "vowel" if stem[-1] in "eiou" else "consonant"
    return SUFFIX[kind][CASES.index(case)]


def declined(stem, case, plural):
    """The definite form of a cardinal word in a case."""
    return (stem.removesuffix("a") if plural else stem) + suffix(stem, case, plural)


def case_rules(case, plural):
    """The rule sets of one case of a definite numeral from 1 to 999 999, in the singular or the plural.

    The ending stands on the last word. In the plural, a bare 3 and 4 take -r- and a bare 1 stays singular; the same
    numbers at the end of a compound do not."""
    name = case + ("-plural" if plural else "")
    compound = name + "-compound" if plural else name
    stems = {1: "bat", 10: "hamarr", **{i: w for i, w in enumerate(UNITS) if i not in (1, 10)}}
    stems_r = {**stems, 3: "hirur", 4: "laur"}

    def units(bare):
        rules = []
        for i in range(1, 20):
            if bare and plural:
                source = {1: ONE_RULE, 3: R_RULE, 4: R_RULE}.get(i)
                rules.append(R(i, declined(stems_r[i], case, i != 1), source))
            else:
                rules.append(R(i, declined(stems[i], case, plural)))
        return rules

    def main(set_name, bare):
        rules = units(bare)
        for t, w in TWENTIES.items():
            rules += [R(t, declined(w, case, plural)), R(t + 1, f"{w}ta →%{compound}→", radix=20)]
        rules += [R(h * 100, f"{w}→%{name}-hundred→") for h, w in enumerate(HUNDREDS) if h]
        mila = "mil" if plural else "mila"
        rules += [R(1000, f"{mila}→%{name}-thousand→"), R(2000, f"←%cardinal← {mila}→%{name}-thousand→"),
                  R(10 ** 6, f"=%{LIMIT_NAME}=")]
        return set_name, rules

    eta, plain = f" eta =%{compound}=", f" =%{compound}="
    hundred = [R(0, suffix("ehun", case, plural)), R(1, eta)]
    lead = "a" if plural else ""  # the plural of "mila" drops its "a" only at the end of the number
    thousand = [R(0, suffix("mila", case, plural)), R(1, lead + eta)]
    for h in range(1, 10):
        thousand += [R(h * 100, lead + eta), R(h * 100 + 1, lead + plain)]
    sets = [main(name, True)] + ([main(compound, False)] if plural else [])
    return sets + [(f"{name}-hundred", hundred), (f"{name}-thousand", thousand)]


def declined_sets():
    sets = [(LIMIT_NAME, [R(10 ** 25, "")])]
    for case in CASES:
        for plural in (False, True):
            sets += case_rules(case, plural)
    return sets


sets = [cardinal(), rest("and", "eta =%cardinal=", "=%cardinal="), *ordinal("ordinal", "lehen"),
        *ordinal("ordinal-compound", "batgarren"), *denominator(), *declined_sets()]
SOURCES = {
    "cardinal": TABLE + ". " + ETA + ". " + SCALE,
    "and": ETA,
    "ordinal": ORDINAL + ". " + SILVER_ORD,
    "ordinal-compound": ORDINAL + ": \"batgarren\" at the end of a compound",
    "denominator": FRACTION + ". " + SILVER_FRACTION,
    LIMIT_NAME: LIMIT,
}


def source_of(name):
    if name in SOURCES:
        return SOURCES[name]
    if name.split("-")[0] in CASES or name.startswith("locative"):
        return CASE_ENDINGS + ("; " + HOURS + "; " + ONE_RULE + "; " + R_RULE if "plural" in name else "")
    return "a part of " + name.split("-")[0]


rulesets = {name: {"source": source_of(name), "rules": rules} for name, rules in sets}
CASE_FORM = {case + number: [{"ruleset": case + number, "reason": "standard"}]
             for case in CASES for number in ("", "-plural")}
block = {
    "source": N7 + "; " + N203 + ". Basque counts in the long scale of this lexicon. " + SCALE + ".",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}], "case": CASE_FORM, "maximum": MAXIMUM},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "0", "maximum": MAXIMUM},
    },
    "decimal": {"word": "koma", "places": 3, "read": "number", "source": DECIMAL + "."},
    "scientific": {"times": "bider hamar ber", "source": N203 + ": \"1018 trilioi bat / milioi bat bilioi / hamar ber "
                                                       "hemezortzi\"; \"bider\" for times is SILVER."},
    "fraction": {"mixed": False, "limit": 10, "single": "{denominator} bat", "plural": "",
                 "named": {"2": "erdi", "3": "heren", "4": "laurden"}, "denominator": "{numerator} zati {cardinal}",
                 "ruleset": "denominator", "numerator": "cardinal", "source": FRACTION + ". " + SILVER_FRACTION + "."},
}
splice(LEXICON, block, check="--check" in sys.argv)
