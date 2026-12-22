"""Write the writer block of fy (West Frisian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_fy.py [fy] [--check] [--silver]

CLDR has no RBNF for fy (common/rbnf at unicode-org/cldr c0b65ae has no fy.xml), so every rule comes from the three
Taalportaal pages in Papers/Languages/Germanic/Frisian/. A unit stands before «en» and the ten (ienentweintich); a
hundred and a thousand take their count in one word (twahûndert, seistûzen); miljoen and miljard stand apart
(fjouwer miljoen). An ordinal takes -de below 20 and -ste above, on the last word only. A fraction is a cardinal and
an ordinal (trije fjirde), with the special forms «in heal» and «in kwart».

``--silver`` lists, for each spelling that the writer gives, whether a saved text prints it, and each printed
numeral that the writer never gives. The set PRINTED is the result of that search; the script asserts that it
holds when the saved files are on this machine.
"""
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/fy.json"
PAPERS = "Papers/Languages/Germanic/Frisian/"
VAULT = Path.home() / "Vault/TigreGotico" / PAPERS
FILES = {"cardinal": "taalportaal_fy_cardinal_numbers.txt", "ordinal": "taalportaal_fy_ordinal_numbers.txt",
         "fraction": "taalportaal_fy_fractions.txt"}
GLOSS = ("wiktionary_fy_hundert.html", "wiktionary_fy_ienentweintich.html", "wikivoyage_phrasebook.md")
NO_CLDR = "CLDR has no RBNF for fy: common/rbnf at unicode-org/cldr c0b65ae has no fy.xml"


def saved(file: str) -> str | None:
    path = VAULT / file
    return path.read_text(encoding="utf-8") if path.exists() else None


def wiki_text(file: str) -> str | None:
    """The text layer of a saved fy.wikipedia or WFT page, with the tags and the spaces folded."""
    import html, json
    path = VAULT / file
    if not path.exists():
        return None
    raw = path.read_text(encoding="utf-8")
    if file.endswith(".json"):
        raw = json.loads(raw)["parse"]["text"]["*"]
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def wiki_quote(file: str, text: str) -> str:
    body = wiki_text(file)
    if body is not None:
        assert text in body, (file, text)
    return f'"{text}"'


def quote(kind: str, text: str) -> str:
    """The quote in straight double quotes; where the saved file is on this machine, the text must be in it."""
    body = saved(FILES[kind])
    if body is not None:
        assert text in body, (kind, text)
    return f'"{text}"'


# ---- the search of the saved texts -------------------------------------------------------------------------------

FOLD = str.maketrans("ûúùâàêéèëôòîïü", "uuuaaeeeeooiiu")
# older and Dutch-influenced spellings of the numeral words, folded to the current spelling
OLD = (("tûzend", "tûzen"), ("tuzend", "tuzen"), ("milljoen", "miljoen"), ("milliard", "miljard"))


def variants(token: str) -> set[str]:
    """The spellings that one printed token stands for: an optional part «(s)» or «(en)» both ways, hyphens as a
    compound boundary (joined, and each part alone), and the folded spellings."""
    out = {token}
    while any("(" in t and ")" in t[t.index("("):] for t in out):
        out = {v for t in out
               for v in ((re.sub(r"\(([^)]*)\)", r"\1", t, count=1), re.sub(r"\([^)]*\)", "", t, count=1))
                         if re.search(r"\([^)]*\)", t) else (t,))}
    out = {t.replace("(", "").replace(")", "") for t in out}
    more = set()
    for t in out:
        t = t.strip("-")
        more |= {t, t.replace("-", "")} | set(t.split("-"))
    out = {t for t in more if t}
    for old, new in OLD:
        out |= {t.replace(old, new) for t in out}
    out |= {t.replace("twin", "twein") for t in out}  # the allomorph «twin-» of «tweintich»
    out |= {rest for t in out for rest in _parts(t)}
    return out | {t.translate(FOLD) for t in out}


COUNT = r"(?:ien|twa|trije|fjouwer|fiif|seis|sân|san|acht|njoggen)?(?:hûndert|hundert|tûzen|tuzen)"


def _parts(token: str) -> set[str]:
    """The numerals that stand after a hundred or a thousand in a closed compound: «ienentachtich» in
    «hûndertienentachtich»."""
    found = set()
    while (m := re.match(rf"{COUNT}(.+)", token)):
        token = m.group(1)
        found.add(token)
    return found


def words(text: str) -> list[str]:
    text = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", text, flags=re.S)
    text = unicodedata.normalize("NFC", text).lower().replace("­", "")
    return re.findall(r"[^\s,.;:!?\"'«»=*+/\[\]{}|]+", text)


def search_set(files) -> dict[str, set[int]] | None:
    """Each spelling that a saved text prints, with the positions where it stands; None without the files."""
    if saved(FILES["cardinal"]) is None:
        return None
    index: dict[str, set[int]] = {}
    base = 0
    for text in filter(None, (saved(f) for f in files)):
        tokens = words(text)
        for i, token in enumerate(tokens):
            for v in variants(token):
                index.setdefault(v, set()).add(base + i)
        base += len(tokens) + 1
    return index


def printed(form: str, index: dict[str, set[int]]) -> bool:
    """Whether a saved text prints the spelling, in any notation that ``variants`` joins: one word, or the same
    words in a row, or the words joined."""
    form = unicodedata.normalize("NFC", form).lower()
    for spelling in {form, form.translate(FOLD)}:
        if spelling.replace(" ", "") in index or (
                " " in spelling and set.intersection(*({p - i for p in index.get(w, ())}
                                                      for i, w in enumerate(spelling.split())))):
            return True
    return False


INDEX = search_set(FILES.values())
INDEX_OTHER = search_set(GLOSS)
INDEX_PAGE = {kind: search_set([file]) for kind, file in FILES.items()}

def silver(*phrases: str) -> str:
    """The phrases in «», after the check that no saved Taalportaal, Wiktionary or Wikivoyage text prints them."""
    for index in (INDEX, INDEX_OTHER):
        if index is not None:
            assert not any(printed(phrase, index) for phrase in phrases), phrases
    return ", ".join(f"«{p}»" for p in phrases)


UNITS = ("nul", "ien", "twa", "trije", "fjouwer", "fiif", "seis", "sân", "acht", "njoggen")
TEENS = ("tsien", "alve", "tolve", "trettjin", "fjirtjin", "fyftjin", "sechstjin", "santjin", "achttjin", "njoggentjin")
TENS = {20: "tweintich", 30: "tritich", 40: "fjirtich", 50: "fyftich", 60: "sechstich", 70: "santich", 80: "tachtich",
        90: "njoggentich"}
# The ordinal of 1 to 19: the printed variants that the reader reads (fyfte, sechste).
ORD_UNITS = ("nulde", "earste", "twadde", "tredde", "fjirde", "fyfte", "sechste", "sânde", "achtste", "njoggende")
ORD_TEENS = ("tsiende", "alfde", "tolfde", "trettjinde", "fjirtjinde", "fyftjinde", "sechstjinde", "santjinde",
             "achttjinde", "njoggentjinde")
# 10^exponent, the scale word
SCALES = [(6, "miljoen"), (9, "miljard"), (12, "biljoen"), (15, "biljard")]


def cardinal_word(n: int) -> str:
    """The spelling of 0 to 99."""
    if n < 10:
        return UNITS[n]
    if n < 20:
        return TEENS[n - 10]
    ten, unit = n // 10 * 10, n % 10
    return TENS[ten] if not unit else UNITS[unit] + "en" + TENS[ten]


def ordinal_word(n: int) -> str:
    """The spelling of the ordinal 1 to 99."""
    if n < 10:
        return ORD_UNITS[n]
    if n < 20:
        return ORD_TEENS[n - 10]
    ten, unit = n // 10 * 10, n % 10
    return (UNITS[unit] + "en" if unit else "") + TENS[ten] + "ste"


# The spellings whose printing is checked: 0 to 99, the hundreds, 1000 to 9000, the ordinals 1 to 99.
CHECKED = ([cardinal_word(n) for n in range(100)] + [UNITS[n] + "hûndert" for n in range(2, 10)]
           + ["hûndert", "tûzen", "miljoen", "miljard", "biljoen", "biljard"] + [UNITS[n] + "tûzen" for n in range(2, 10)]
           + [ordinal_word(n) for n in range(1, 100)] + ["nulde", "hûndertste", "tûzenste", "twahûndertste", "twatûzenste", "miljoenste", "miljardste", "biljoenste", "biljardste",
              "oardel", "oardeheal", "in heal", "ien en in heal", "twa en in heal", "fiif en in heal", "ien alfde", "ien hûndertste", "ien tûzenste"])

# The spellings of CHECKED that a saved text prints. ``python scripts/writer_fy.py --silver`` computes them.
PRINTED = frozenset("""
acht achtste achttjin alfde alve biljoen earste fiif fiif fiifentweintich fjirde fjirtich fjirtichste fjirtjin
fjirtjinde fjouwer fjouwerentritich fjouwerhûndert fyfte fyftich fyftichste fyftjin fyftjinde hûndert hûndertste ien
ienentachtich ienentritich ienentweintich ienentweintichste miljard miljardste miljoen miljoenste njoggen njoggende
njoggentich njoggentichste njoggentjin nul nulde oardeheal oardel santich santichste santjin santjinde sechste
sechstich sechstichste sechstjin seis seishûndert seistûzen sân sânde tachtich tachtichste tolfde tolve tredde
trettjin trettjinde trije trijeensechstich trijehûndert tritich tritichste tsien tsiende twa twa twadde twaentritich
twaentweintich tweintich tweintichste tûzen tûzenste
""".split()) | {"in heal", "twa en in heal", "fiif en in heal"}
# Those printed in no Taalportaal page but in the Wiktionary or Wikivoyage copies of the library.
PRINTED_OTHER = frozenset("""
trijeentweintich twahûndert twatûzen
""".split())
PRINTED_IN = {
    "cardinal": frozenset("""
    acht achttjin alve biljoen earste fiif fiifentweintich fjirtich fjirtjin fjouwer fjouwerentritich fjouwerhûndert
    fyftich fyftjin hûndert ien ienentritich ienentweintich miljard miljoen njoggen njoggentich njoggentjin santich
    santjin sechstich sechstjin seis seishûndert seistûzen sân tachtich tolve trettjin trije trijeensechstich trijehûndert
    tritich tsien twa twaentritich twaentweintich tweintich tweintichste tûzen
""".split()),
    "ordinal": frozenset("""
    acht achtste alfde earste fiif fjirde fjirtich fjirtichste fjirtjin fjirtjinde fjouwer fyfte fyftich fyftichste
    fyftjin fyftjinde hûndert hûndertste ien ienentweintich ienentweintichste miljard miljardste miljoen miljoenste
    njoggen njoggende njoggentich njoggentichste nul nulde santich santichste santjin santjinde sechste sechstich
    sechstichste seis sân sânde tachtich tachtichste tolfde tredde trettjin trettjinde trije tritich tritichste tsien
    tsiende twa twadde tweintich tweintichste tûzen tûzenste
""".split()),
    "fraction": {"in heal", "twa en in heal", "fiif en in heal"} | frozenset("""
    acht achtste fiif fiif fjirde fjouwer fjouwerentritich ien ienentachtich nul oardeheal oardel sân sânde trije twa twa
""".split()),
}
if INDEX is not None and "--silver" not in sys.argv:
    FOUND = {form for form in CHECKED if printed(form, INDEX)}
    assert FOUND == PRINTED, ("PRINTED is stale", sorted(FOUND ^ PRINTED))
    OTHER = {form for form in CHECKED if form not in FOUND and printed(form, INDEX_OTHER)}
    assert OTHER == PRINTED_OTHER, ("PRINTED_OTHER is stale", sorted(OTHER ^ PRINTED_OTHER))
    for kind, index in INDEX_PAGE.items():
        assert {form for form in CHECKED if printed(form, index)} == PRINTED_IN[kind], ("PRINTED_IN is stale", kind)


def say(n: int, ordinal: bool = False) -> str:
    return ordinal_word(n) if ordinal else cardinal_word(n)


# ---- sources -----------------------------------------------------------------------------------------------------

CARD = "Taalportaal, «Cardinal numbers» (Dyk, de Vries, Weening 2015; " + PAPERS + "taalportaal_fy_cardinal_numbers.txt)"
ORD = "Taalportaal, «Ordinal numbers» (Dyk, Weening 2015; " + PAPERS + "taalportaal_fy_ordinal_numbers.txt)"
FRAC = "Taalportaal, «Fractions» (Dyk, Weening; " + PAPERS + "taalportaal_fy_fractions.txt)"
TABLE = quote("cardinal", "Table 2 1 ien 12 tolve (tolf) 30 tritich 2 twa 13 trettjin 40 fjirtich 3 trije 14 fjirtjin 50 fyftich "
              "4 fjouwer 15 fyftjin 60 sechtich 5 fiif 16 sechtjin 70 santich 6 seis 17 santjin 80 tachtich 7 sân 18 achttjin "
              "90 njoggentich 8 acht 19 njoggentjin 100 hûndert 9 njoggen 20 tweintich 1000 tûzen 10 tsien 21 ienentweintich "
              "1.000.000 miljoen 11 alve (âlf) 22 twaentweintich 1.000.000.000 miljard")
TWIN = quote("cardinal", "It has an allomorph twein- or twin- in tweintich/twintich twenty")
S_ALLOMORPH = quote("cardinal", "sech(s)- in sech(s)tjin sixteen and sech(s)tich sixty")
EN_BELOW = quote("cardinal", "In numbers below 100, the conjunction element is obligatory: ienentweintich twenty-one vs "
                 "*ientwintich twenty-one")
EN_ABOVE = quote("cardinal", "The conjunction element en can be omitted in numbers above 100.")
MULTIPLE = quote("cardinal", "trijehûndert 3*100 three hundred , seistûzen 6*1000 six thousand , fjouwerentritich-miljoen "
                 "34*1000000 thirty four million")
APART = quote("cardinal", "c. fjouwer miljoen / miljard boeken four million / billion books")
ALONE = quote("cardinal", "Hûndert one-hundred and tûzen thousand are different from miljoen million and miljard billion , "
                          "in that they can be used without a preceding numeral (a), where miljoen and miljard cannot (b) "
                          "and (c)")
SPACED = quote("cardinal", "tûzen fjouwerhûndert ienentweintich thousand four.hundred one.and.twenty")
NUM363 = quote("cardinal", "the number 363 is trijehûnderttrije-en-sechtich (3*100)+(3+60)")
BILJARD = quote("cardinal", "The bound morphemes -oen -on and -ard -ard are used with milj- mill- , etc. to build internationalisms like miljoen "
                "million , miljard billion and biljoen ten to the power twelve")
BILJOEN = quote("cardinal", "miljoen million , miljard billion and biljoen ten to the power twelve")
ORD_TABLE = quote("ordinal", "Table 1 0 nul-de 10 tsien-de 50 fyftich-ste 1 earste 11 alf-de 60 sech(s)tich-ste 2 twad-de 12 "
                  "tolf-de 70 santich-ste 3 tred-de 13 trett(s)jin-de 80 tachtich-ste 4 fjir-de 14 fjirt(s)jin-de 90 "
                  "njoggentich-ste 5 fiif-de 15 fyftjin-de 100 hûndert-ste 6 sech(s)-de 20 twintich-ste 1000 tûzen-ste 7 "
                  "sân-de 21 ienentwintich-ste 1.000.000 miljoen-ste 8 acht-ste 30 tritich-ste 1.000.000.000 miljard-ste 9 "
                  "njoggen-de 40 fjirtich-ste")
ORD_SUFFIX = quote("ordinal", "Ordinals above the number 19 all take the suffix -ste . The suffix -de occurs on the ordinals "
                   "below 20 when the cardinal number ends in a voiced segment, as in san-de seventh , njoggen-de ninth , "
                   "fjirtjin-de fourteenth .")
ORD_VARIANTS = quote("ordinal", "fiifde fifth (also fyfte and fyfste ), sechde sixth (also: sechsde/sechste sixth ), alfde "
                     "eleventh (also: alfte/alfste eleventh ) and tolfde twelfth")
ORD_LAST = quote("ordinal", "Ordinals for complex numerals are created by using the ordinal form of the last numeral only. For "
                 "example: hûndert-fjirtich-ste 140th vs. *hûnderste-fjirtich .")
ORD_FIRST = quote("ordinal", "Irregular forms of ordinals such as earste first recur in the ordinals for complex numerals ( "
                  "hûndert en earste one hundred first , not *hûndert en iende )")
FRACTION = quote("fraction", "Frisian simple fractions are formations consisting of a definite cardinal and a definite ordinal "
                 ", such as trije fjirde three fourth three quarters . There are special forms for heal half half and in "
                 "kwart a quarter a quarter (but also in fjirde a fourth a quarter ).")
FRACTION_ANY = quote("fraction", "ien sânde one seventh 1/7 , twa sechsde two sixth 2/6 . In fractions, only one word order is "
                     "possible, viz., cardinal before ordinal")
FRACTION_MIXED = quote("fraction", "trije-en-fiif-achtste three and five eighth 3 5/8 , twa en in heal two and a half 2 and 1/2")
FRACTION_PLURAL = quote("fraction", "Twa fjirde part two fourth part Two fourth part")
DECIMAL = (quote("fraction", "twa komma sân two comma seven two point seven (= 2.7)") + "; "
           + quote("fraction", "fjouwerentritich komma ien acht ien four.and.thirty comma one eight one thirty-four point "
                   "onehundred and eighty-one (= 34.181)") + "; "
           + quote("fraction", "An idiom built on this construction schema is nul komma nul zero comma zero zero, nothing"))
HALF_AFTER = quote("fraction", "The fraction phrase en in heal and a half also follows a cardinal with the higher value, as in fiif en in heal "
                   "five and a half five and a half .")
OARDEL = quote("fraction", "There is only one form that is still fully current, as it is completely lexicalized: oardel/oardeheal otherhalf "
               "one and a half , where oar other is an alternative for two , and -de is de common ordinal suffix. Oardel one and a half is "
               "the more common form")
SILVER_NEGATIVE = ("SILVER: no saved text prints a negative number; «min» is the word of the lexicon entry, and the reader "
                   "reads it")


PAGES = {"cardinal": CARD, "ordinal": ORD, "fraction": FRAC}


SI_PAGE = "fy.wikipedia, «SI-foarheaksel» (revision 917879; " + PAPERS + "fywiki_SI-foarheaksel_rev917879.json; wiki tier)"
WFT_OARDEL = "Wurdboek fan de Fryske taal, «oardel» (" + PAPERS + "wft_69135_oardel.html; primary)"
WFT_HUNDERT = ("Wurdboek fan de Fryske taal, «hûndert» (" + PAPERS + "wft_41818_hundert.html; primary) prints the bare «hûndert» and no «ienhûndert»: "
               + wiki_quote("wft_41818_hundert.html", "Hûndert om ien") + "; the writer keeps «hûndert»")
WFT_TUZEN = ("Wurdboek fan de Fryske taal, «tûzen» (" + PAPERS + "wft_108178_tuzen.html; primary) prints the bare «tûzen» and no «ientûzen»: "
             + wiki_quote("wft_108178_tuzen.html", "Tûzen en ien") + "; the writer keeps «tûzen»")
WFT_HEAL = "Wurdboek fan de Fryske taal, «heal» (" + PAPERS + "wft_37681_heal.html; primary)"
WIKI_2007 = "fy.wikipedia, «2007» (revision 1189991; " + PAPERS + "fywiki_2007_rev1189991.json; wiki tier)"
OARDEL_WFT = WFT_OARDEL + ": " + wiki_quote("wft_69135_oardel.html", "Oardel is samengetrokken uit oardeheal")
HALF_WFT = (WFT_HEAL + ": " + wiki_quote("wft_37681_heal.html", "twa en in heal jier") + "; " + WIKI_2007 + ": "
            + wiki_quote("fywiki_2007_rev1189991.json", "acht en in heal jier"))
# Spellings that no Taalportaal page prints and a saved fy.wikipedia page does.
WIKI_PRINTED = {
    "biljard": SI_PAGE + ": " + wiki_quote("fywiki_SI-foarheaksel_rev917879.json", "biljard 1 000 000 000 000 000"),
    "miljoenste": SI_PAGE + ": " + wiki_quote("fywiki_SI-foarheaksel_rev917879.json", "miljoenste 0,000 001"),
    "miljardste": SI_PAGE + ": " + wiki_quote("fywiki_SI-foarheaksel_rev917879.json", "miljardste 0,000 000 001"),
    "biljoenste": SI_PAGE + ": " + wiki_quote("fywiki_SI-foarheaksel_rev917879.json", "biljoenste 0,000 000 000 001"),
    "biljardste": SI_PAGE + ": " + wiki_quote("fywiki_SI-foarheaksel_rev917879.json", "biljardste 0,000 000 000 000 001"),
}


def where(form: str, pattern: str, kind: str = "cardinal") -> str:
    """The source of one spelling: the Taalportaal page that prints it (the page of ``kind`` first), else the pattern
    that it follows."""
    for page in sorted(PAGES, key=lambda k: k != kind):
        if form in PRINTED_IN[page]:
            return f"{PAGES[page]} prints «{form}»"
    if form in WIKI_PRINTED:
        return WIKI_PRINTED[form]
    if form in PRINTED_OTHER:
        return f"«{form}» is printed in the Wikivoyage or Wiktionary copy of the library; {pattern}"
    return f"SILVER: no saved text prints «{form}»; {pattern}"


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = source
    return rule


# ---- rule sets ---------------------------------------------------------------------------------------------------

def cardinal_rules():
    rules = [R("-x", "min →→", SILVER_NEGATIVE)]
    for n in range(100):
        word = cardinal_word(n)
        if n < 21 or n % 10 == 0:
            source = where(word, "the word of Table 2, with «(s)» of «sech(s)tich» and «sech(s)tjin» written «s»" if n in (16, 60) else "Table 2")
            if n in (16, 60):
                source = where(word, "Table 2 prints «sechtjin» and «sechtich», the allomorphy text «sech(s)tjin» and «sech(s)tich»") \
                    + ": " + S_ALLOMORPH
            elif n == 0:
                source = where(word, "the zero of the idiom «nul komma nul»", "fraction")
            elif n == 1:
                source = TABLE
        else:
            source = where(word, "a unit, «en» and the ten, as «ienentweintich»") + "; " + EN_BELOW
            if n == 81:
                source = (FRAC + " prints «hûndertienentachtich», which holds «ienentachtich»: " + quote(
                    "fraction", "fjouwerentritich komma hûndertienentachtich four.and.thirty comma hundred.one.and.eighty")
                          + "; " + EN_BELOW)
        rules.append(R(n, word, source))
    rules += [R(100, "hûndert[→→]", ALONE + "; " + WFT_HUNDERT + "; " + EN_ABOVE + ": the writer leaves «en» out, as «hûndertienentachtich» does ("
                + quote("fraction", "fjouwerentritich komma hûndertienentachtich") + ")"),
              R(200, "←←hûndert[→→]", MULTIPLE + "; " + NUM363 + ": a hundred is joined to its rest"),
              R(1000, "tûzen[ →→]", ALONE + "; " + WFT_TUZEN + "; " + SPACED + "; the rest after «tûzen» stands apart, as in the printed example. The printed example also spaces «fjouwerhûndert» "
                "from «ienentweintich»; the writer joins a hundred and its rest, as in " + NUM363),
              R(2000, "←←tûzen[ →→]", MULTIPLE + "; SILVER: no saved text prints a count of more than one word before «tûzen»; "
                "the count is joined to it, as «seistûzen»")]
    for exponent, word in SCALES:
        source = APART + "; " + BILJOEN if exponent == 12 else APART
        if exponent == 15:
            source = where("biljard", "") + "; " + BILJARD + ": «bilj-» and «-ard» are the bound morphemes of «biljard»"
        rules.append(R(10 ** exponent, f"←← {word}[ →→]", source if exponent != 6 else APART + "; " + ALONE + ": «miljoen» has its count, «ien miljoen»"))
    return rules


def ordinal_rules(inner=False):
    rules = [R(0, ORD_UNITS[0], where("nulde", "the cardinal «nul» and «-de»", "ordinal"))]
    for n in range(1, 100):
        word = ordinal_word(n)
        pattern = "the ordinal ending of the cardinal; " + ORD_SUFFIX
        if 22 <= n <= 29:
            pattern += ("; Table 1 prints «ienentwintich-ste» for 21, the form with the allomorph «twin-» of "
                        "«tweintich» (numtag issue 790)")
        if n == 21:
            source = (ORD_TABLE + ": «ienentwintich-ste»; " + TWIN + ". The writer spells the allomorph «twin-» as «twein-» "
                      "as the cardinal does: the reader reads no «twintich» (numtag issue 790)")
        else:
            source = where(word, pattern, "ordinal") if n > 1 else ORD_TABLE + "; " + ORD_FIRST
        rules.append(R(n, word, source))
    rules += [R(100, "hûndert→%ordinal-hundred→", ORD_TABLE + "; " + ORD_LAST),
              R(200, "←%cardinal←hûndert→%ordinal-hundred→", "SILVER: no saved text prints «twahûndertste»; " + ORD_LAST),
              R(1000, "tûzen→%ordinal-thousand→", ORD_TABLE),
              R(2000, "←%cardinal←tûzen→%ordinal-thousand→", "SILVER: no saved text prints «twatûzenste»; " + ORD_LAST)]
    for exponent, word in SCALES:
        pattern = "the ending «-ste» on the scale word; " + ORD_LAST
        source = where(word + "ste", pattern, "ordinal")
        count = "SILVER: no saved text prints a count of 2 or more before «" + word + "ste»; " + ORD_LAST
        if inner:  # after a larger scale word the count of 1 stays: «ien miljard ien miljoenste»; without it «ien miljard miljoenste» reads 10^15
            rules.append(R(10 ** exponent, f"←%cardinal← {word}→%ordinal-scale→",
                           "SILVER: no saved text prints a count before «" + word + "ste» after a larger scale word (" + silver("ien miljard ien miljoenste")
                           + "); the count of 1 stays because «ien miljard miljoenste» reads 10^15 (the writer's own rule)"))
        else:
            rules += [R(10 ** exponent, f"[ien ]{word}→%ordinal-scale→", source),
                      R(2 * 10 ** exponent, f"←%cardinal← {word}→%ordinal-scale→", count)]
    return rules


ordinal_source = (ORD_TABLE + "; " + ORD_SUFFIX + "; " + ORD_VARIANTS + ": the writer gives «fyfte» and «sechste», the "
                  "variants that the reader reads. " + ORD_LAST + " SILVER: no saved text prints «hûndertearste»; the text prints «hûndert en earste» ("
                  + ORD_FIRST + "), and the writer leaves «en» out as the cardinal does (" + EN_ABOVE + ")")
ordinal_hundred = [R(0, "ste"), R(1, "=%ordinal=")]
ordinal_thousand = [R(0, "ste"), R(1, " =%ordinal=")]
ordinal_scale = [R(0, "ste"), R(1, " =%ordinal-inner=")]
rulesets = {
    "cardinal": {"source": NO_CLDR + ". " + TABLE + "; " + EN_BELOW + "; " + MULTIPLE + "; " + APART, "rules": cardinal_rules()},
    "ordinal": {"source": NO_CLDR + ". " + ordinal_source, "rules": ordinal_rules()},
    "ordinal-hundred": {"source": ORD_LAST + " A part of «ordinal»", "rules": ordinal_hundred},
    "ordinal-thousand": {"source": ORD_LAST + " A part of «ordinal»", "rules": ordinal_thousand},
    "ordinal-scale": {"source": ORD_LAST + " A part of «ordinal»: the rest after a scale word", "rules": ordinal_scale},
    "ordinal-inner": {"source": ORD_LAST + " A part of «ordinal»: the rest after a scale word keeps the count of one before a smaller scale word", "rules": ordinal_rules(inner=True)},
}
# A denominator has a part word from 3 to 99: the ordinal of the denominator. The reader reads a count of 2 or more before «hûndertste» or
# «tûzenste» as the ordinal of a hundred or a thousand («twa hûndertste» is 200), so those two words follow the count 1 only.
# The count of 2 has no word, so any other denominator raises UnsupportedFormError.
part = [rule for rule in ordinal_rules() if rule["value"] != "-x" and 3 <= int(rule["value"]) <= 99]
part_one = ([R(2, "=%no-part=")] + part + [R(100, "hûndertste", "SILVER: no saved text prints «ien hûndertste»; " + ORD_TABLE),
                                          R(101, "=%no-part="), R(1000, "tûzenste", "SILVER: no saved text prints «ien tûzenste»; " + ORD_TABLE), R(1001, "=%no-part=")])
part = [R(2, "=%no-part=")] + part + [R(100, "=%no-part=")]
PART_SOURCE = (FRACTION + "; " + FRACTION_ANY + ": the part word is the ordinal of the denominator, with no plural (" + FRACTION_PLURAL + "). "
               "fy.wikipedia, «Arrival (film)» (revision 1228751; " + PAPERS + "fywiki_Arrival_film_rev1228751.json; wiki tier) prints "
               + wiki_quote("fywiki_Arrival_film_rev1228751.json", "ien tolfde part") + ". SILVER: no other saved text prints a part word above «achtste» "
               "(«ien alfde», «trije tweintichste», «ien hûndertste»); the denominators are 3 to 99, and 100 and 1000 after the count 1 only. "
               "The reader reads «tweintich tredde» as an ordinal (numtag issue 796), so the numerators are 1 to 19, and «nul» before a part word as an ordinal "
               "(numtag issue 797). The reader reads no other denominator as a part word, so the writer has no rule for it and raises UnsupportedFormError. "
               "1/2 is «in heal» and 1/4 is «in kwart»; the writer has no other count of «heal»")
rulesets["part"] = {"source": PART_SOURCE, "rules": part}
rulesets["part-one"] = {"source": PART_SOURCE, "rules": part_one}
rulesets["no-part"] = {"source": "A rule set with no rule: a denominator that has no word raises", "rules": []}

block = {
    "source": NO_CLDR + ". " + TABLE + ". West Frisian counts in the long scale of this lexicon: miljard is 10^9 and biljoen "
              "10^12 (" + BILJOEN + "). The writer ends below 10^18: «biljard» is 10^15 and is printed on the wiki tier only (fy.wikipedia); no Taalportaal or WFT text prints it (" + WIKI_PRINTED["biljard"] + ").",
    "rulesets": rulesets,
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"}], "maximum": "9" * 18},
        "ordinal": {"variants": [{"ruleset": "ordinal", "reason": "standard"}], "minimum": "0", "maximum": "9" * 18},
    },
    "decimal": {"word": "komma", "places": 3, "read": "digits", "source": DECIMAL + ". The writer reads each decimal digit "
                "(the form «ien acht ien»); the printed form «komma hûndertienentachtich» is the reading with decimals=\"number\", whose spelling of 200 or "
                "more does not read back (numtag issue 795)."},
    "fraction": {"mixed": False, "limit": 10, "single": "ien {denominator}", "named": {},
                 "words": {"1/2": "in heal", "1/4": "in kwart", "3/2": "oardel"}, "denominator": "{cardinal}",
                 "variant_words": {"3/2": ["oardeheal", "ien en in heal"]}, "mixed_words": {"1/2": "{whole} en in heal"}, "mixed_words_below": "1" + "0" * 18, "mixed_words_not_after": {"1/2": ".*000000"},
                 "by_count": [{"count": "1", "ruleset": "part-one"}, {"count": r"[2-9]|1\d", "ruleset": "part"}, {"count": r"\d+", "ruleset": "no-part"}],
                 "source": FRACTION + "; " + FRACTION_ANY + "; " + FRACTION_MIXED + "; " + HALF_AFTER + "; " + HALF_WFT + "; " + OARDEL + "; " + OARDEL_WFT + ". An odd half is the whole count, «en» "
                           "and «in heal» («twa en in heal» is 5/2); 3/2 is «oardel», then «oardeheal» (printed) and «ien en in heal». SILVER: no saved text prints «ien en in heal» "
                           "(the page prints «en in heal» after the counts 2 and 5, and the form of 1.5 as «oardel»), and none prints a whole of 100 or more before «en in heal». The reader reads «ien miljoen en in heal» as 1500000, so a whole that ends in six zeros "
                           "has no words and the call raises UnsupportedFormError. "
                           "The writer gives no other mixed number: a fraction above 1 reads the numerator and the part word («njoggen achtste» for 9/8). "
                           "The denominators are 3 to 99, and the numerators 1 to 19, the limits of the reader (numtag issues 796 and 797), and the writer's own."},
}
if "--silver" in sys.argv:
    print("PRINTED =", sorted(f for f in CHECKED if printed(f, INDEX)))
    print("PRINTED_OTHER =", sorted(f for f in CHECKED if not printed(f, INDEX) and printed(f, INDEX_OTHER)))
    for kind, index in INDEX_PAGE.items():
        print("IN", kind, sorted(f for f in CHECKED if printed(f, index)))
    print("NOT PRINTED", len([f for f in CHECKED if not printed(f, INDEX)]), "of", len(CHECKED))
    sys.exit()
splice(LEXICON, block, check="--check" in sys.argv)
