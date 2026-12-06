"""Write the writer block of apc (Levantine Arabic, Syrian and Palestinian cardinals, unvocalised) from the printed grammars.

usage: python scripts/writer_apc.py [apc] [--check]

Three spellings of each number: the standard one, ``phonetic`` (the t of the spoken word in place of the ث of the
etymological script) and ``apart`` (the hundreds as two words). Colloquial Arabic has no case, and the numbers
3 to 19 have one form for both genders, so the block has no gender and no case.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICON = Path(__file__).parents[1] / "numtag/lexicon/apc.json"
AR = "Papers/Languages/Semitic/Arabic/"
H = f"Haddad & Albright, Spoken Arabic of Palestine (1927; {AR}haddad_albright1927_spoken_arabic_of_palestine.pdf, Arabic read from the page images haddad_albright1927_p<page>_*.png)"
D = f"Driver, A Grammar of the Colloquial Arabic of Syria and Palestine (1925; {AR}driver1925_grammar_colloquial_arabic_syria_palestine_djvu.txt, OCR text)"
DLI = f"DLI Arabic Syrian Course, module 2 (1982; {AR}dli1983_syrian_course_module2.pdf, printed page 7, PDF page 13)"
WB = f"English Wikibooks, Levantine Arabic/Numbers (revision 4672979; {AR}wikibooks_levantine_arabic_numbers_rev4672979.wikitext)"
WP = f"English Wikipedia, Levantine Arabic grammar (revision 1368977674; {AR}levantine_arabic_grammar_enwiki_rev1368977674.txt)"
M = f"Maknuune v1.0.1, modern Palestinian ({AR}maknuune-v1.0.1_palestinian_lexicon.tsv)"

SRC_UNITS = (
    DLI + ", \"The SD cardinal numbers from one to 12 are:\": واحد, تنين, تلاتة, اربعة, خمسة, ستة, سبعة, تمانية, تسعة, عشرة, حدعش, تنعش (1 to 12). "
    + H + ", pp. 18-19, unvocalised from the page: 1 واحد, 2 إثنين, 3 ثلاثة, 4 أربعة, 5 خمسة, 6 ستة, 7 سبعة, 8 ثمانية, 9 تسعة, 10 عشرة, 11 إحدعش, 12 إتنعش. "
    + M + ", rows 3403 \"ثَلَاثِة\", 3446 \"ثَمَانْيِة\", 3470 \"اِثْنَين\" (NOUN_NUM) give the etymological ث of 3 and 8 in current Palestinian speech")
SRC_TEENS = (
    H + ", pp. 18-19, unvocalised from the page: 13 ثلاتعش (printed ثلاتَّعش), 14 أربتعش with the note \"or أربعتعش\", 15 خمستعش, 16 ستعش, "
    "17 سبتعش \"or سبعتعش\", 18 تمنتعش, 19 تستعش \"or تسعتعش\". The writer takes the spellings that keep the ع of the ten and of the unit "
    "(the notes of the page; D \"tisʿᵃtáʿš\" for 19 as the citation page prints it); H p. 21 §7: \"The numbers 11 to 19 take the ending "
    "ـر when followed by a noun: ثلاتعشر ولد 13 boys\", so the count before ألف and مليون adds the ر. "
    + WB + ": 13 {{ajp-wikt|تلتّعش}} t(a)lattaʕš, the spelling of the phonetic variant; 14 أربعتش, 15 خمستعش, 16 ستّعش, 17 سبعتعش, 18 تمنتعش, 19 تسعتعش")
SRC_TENS = (
    H + ", p. 19, unvocalised from the page: 20 عشرين, 30 ثلاثين, 40 أربعين, 50 خمسين, 60 ستين, 70 سبعين, 80 ثمانين, 90 تسعين. "
    "The phonetic variant writes 30 تلاتين and 80 تمانين: " + WB + ": \"{{ajp-wikt|تلاتين}} t(a)lātīn\", \"{{ajp-wikt|تمانين}} t(a)mānīn\"; "
    + WP + ": \"{{wikt-lang|apc|تلاتين}} {{translit|apc|talatīn}} (South) / {{translit|apc|tlētīn}} (North)\". "
    "Joint: " + H + ", p. 19: 21 واحد وعشرين, 86 ستة وثمانين, 97 سبعة وتسعين (the unit first, then و and the ten); "
    + D + ": \"In compound numbers the unit comes first, the higher numeral being connected with it by the conjunction wa, wi or u\"")
SRC_HUNDREDS = (
    H + ", p. 19, unvocalised from the page: 100 ميّة, 101 ميّة وواحد, 200 ميتين, 201 ميتين وواحد, 300 ثلاث ميه, 400 أربع ميّة, 500 خمس ميّة. "
    + D + ": \"In compound numbers the higher precedes the lower numeral, which is attached to it by means of the conjunction wa\"; "
    "\"mitén usab'at mkatth ‘207 letters’\"; \"mitéen wthamsin uk'sár ‘two hundred and fifty odd’\"; and the hundreds as one word: "
    "\"hamsmiyih (Syr.) or hdmsmiyih (Pal.)\", \"sittmtyih (Syr.)\", \"sab'mtyih (Syr.)\". "
    + WP + ": \"{{wikt-lang|apc|تلتمية}} {{translit|apc|t(a)lat-miyye}}\"; " + WB + ": \"{{ajp-text|تلت ميّة}} t(a)lat-miyye\". "
    "SILVER: the Arabic script of the hundreds as one word (ثلاثمية, أربعمية, خمسمية, ستمية, سبعمية, تمنمية, تسعمية) is not printed in a saved grammar: "
    "D prints the hundreds as one word in transliteration and H prints the script apart, so the writer joins the unit of H to مية by the word division of D; "
    "the unit of 800 and 900 (تمن, تسع) is SILVER, taken from the attributive forms of " + WB + " (8 تمن, 9 تسع), as H prints no unit before ميّة above 500. The apart spelling is the printed script of H and the variant `apart`")
SRC_THOUSANDS = (
    H + ", p. 19, unvocalised from the page: 1000 ألف, 1001 ألف وواحد, 2000 ألفين, 2202 ألفين وميتين واثنين, 2341 ألفين وثلاث ميّة وواحد وأربعين, "
    "3000 ثلاث آلاف; p. 20: 4000 أربع آلاف, 11000 إحدعشر ألف, 100000 ميّة ألف; "
    "§6 p. 20: \"If a noun should follow a number from three to ten the ة at the end of the number is dropped\", so the unit before آلاف has no ة (عشر for 10 is SILVER). "
    + D + ": \"1,000. ’alf?; 2,000. 'alfén\", \"20,000. “asrin \"alf (Pal) or “rin 'alf (Syr)\", \"100,000. mit alf\", \"200,000. mitén alf\". "
    + WB + ": \"3,000 {{ajp-text|تلت آلاف}} t(a)lat t-ālāf\", \"As {{ajp-smtext|ألف}} ('alf) is technically a noun, the numbers 11,000-999,000 are created with attributive form of the number followed by {{ajp-smtext|ألف}} ('alf, singular)\"; "
    "the phonetic variant writes 3000 تلت آلاف")
SRC_MILLIONS = (
    D + ": \"1,000,000. malyán (Syr), mäilyûn or méülyón (Pal.)\", \"2,000,000. malyinén; 3,000,000. t\"lát m\"láytn\". "
    + M + ", rows 31208 \"مَلْيَون\" (NOUN_NUM:S) and 31209 \"مَلَايِين\" (NOUN_NUM:P). "
    "SILVER: the Arabic script of the dual مليونين; no saved grammar prints it, and the form follows ألفين of " + H + ", p. 19. "
    "SILVER: the unit before ملايين (ثلاث ملايين and the others): no saved source prints its script; it is the unit before آلاف of " + H + ", p. 19 with the plural of " + M + " row 31209, and CLDR RBNF ar has the singular مليون after every count. The unit has no ة, as before آلاف")
SRC_ZERO = (D + " does not print zero; Crow, An Arabic Manual (1901), Syrian dialect, p. 303 \"zero, n. sifr.\" (OCR; " + AR + "crow1901_arabic_manual_syrian_dialect_djvu.txt); "
            + H + ", p. 20 (unvocalised) and " + WB + ": \"{{ajp-wikt|صفر}} ṣifᵉr\" (0); " + M + ", row 17851 \"صِفِر\" (NOUN_NUM, zero)")
SRC_MINUS = ("SILVER: the minus word ناقص is that of the ar block (CLDR RBNF ar \"-x: ناقص >>;\"); no saved Levantine source prints a minus word, "
             "and " + M + " lists ناقص only as an adjective and a noun for a missing part")
SRC_DECIMAL = (M + ", row 24104 \"فَاصْلِة\" (NOUN:FS), gloss \"comma\". SILVER: each digit after the word reads as one cardinal; "
               "no saved source spells the decimals of a Levantine number")

# Styles: standard, phonetic, apart. A style names only the words that differ from the standard.
UNIT = dict(enumerate("صفر واحد تنين تلاتة أربعة خمسة ستة سبعة تمانية تسعة عشرة".split()))
TEEN = {11: "حدعش", 12: "تنعش", 13: "ثلاتعش", 14: "أربعتعش", 15: "خمستعش", 16: "ستعش", 17: "سبعتعش", 18: "تمنتعش", 19: "تسعتعش"}
TEEN_PHONETIC = {13: "تلتعش"}
TENS = dict(zip(range(20, 100, 10), "عشرين ثلاثين أربعين خمسين ستين سبعين ثمانين تسعين".split()))
TENS_PHONETIC = {30: "تلاتين", 80: "تمانين"}
# The unit before a noun: no final ة (H p. 20, section 6).
ATTRIBUTIVE = {3: "ثلاث", 4: "أربع", 5: "خمس", 6: "ست", 7: "سبع", 8: "تمن", 9: "تسع", 10: "عشر"}
ATTRIBUTIVE_PHONETIC = {3: "تلت"}

STYLES = {"": {}, "-phonetic": {"teen": TEEN_PHONETIC, "tens": TENS_PHONETIC, "att": ATTRIBUTIVE_PHONETIC}, "-apart": {}}


def R(value, text, **extra):
    return {"value": str(value), "text": text + ";", **extra}


def build():
    rs = {}
    for style, over in STYLES.items():
        teen = {**TEEN, **over.get("teen", {})}
        tens = {**TENS, **over.get("tens", {})}
        att = {**ATTRIBUTIVE, **over.get("att", {})}
        gap = " " if style == "-apart" else ""
        s = style
        rs[f"unit{s}"] = {"source": SRC_UNITS, "rules": [R(n, UNIT[n]) for n in range(1, 11)]}
        rs[f"unit-attributive{s}"] = {"source": SRC_THOUSANDS, "rules": [R(n, att[n]) for n in range(3, 11)]}
        rs[f"teen{s}"] = {"source": SRC_TEENS, "rules": [R(n, w) for n, w in teen.items()]}
        rs[f"teen-attributive{s}"] = {"source": SRC_TEENS, "rules": [R(n, w + "ر") for n, w in teen.items()]}
        for count in (False, True):
            c = "-count" if count else ""
            rs[f"below-100{c}{s}"] = {"source": SRC_TENS, "rules": [R(1, f"=%unit{s}="), R(11, f"=%teen{'-attributive' if count else ''}{s}=")]
                                      + [R(n, f"[→%unit{s}→ و]{w}") for n, w in tens.items()]}
            rest = f"[ و→%below-100{c}{s}→]"
            hundreds = [R(1, f"=%below-100{c}{s}="), R(100, "مية" + rest), R(200, "ميتين" + rest)]
            hundreds += [R(100 * n, f"{att[n] if n in att else ''}{gap}مية{rest}") for n in range(3, 10)]
            rs[f"below-1000{c}{s}"] = {"source": SRC_HUNDREDS, "rules": hundreds}
        rs[f"cardinal{s}"] = {"source": SRC_ZERO + ". " + SRC_THOUSANDS + ". " + SRC_MILLIONS + ". " + SRC_MINUS, "rules": [
            R("-x", "ناقص →→"), R(0, "صفر"), R(1, f"=%below-1000{s}="),
            R(1000, "ألف[ و→→]"), R(2000, "ألفين[ و→→]"), R(3000, f"←%unit-attributive{s}← آلاف[ و→→]"),
            R(11000, f"←%below-1000-count{s}← ألف[ و→→]", radix=1000),
            R(1000000, "مليون[ و→→]"), R(2000000, "مليونين[ و→→]"), R(3000000, f"←%unit-attributive{s}← ملايين[ و→→]"),
            R(11000000, f"←%below-1000-count{s}← مليون[ و→→]", radix=1000000)]}
    return rs


rulesets = build()
block = {
    "source": "The printed grammars of the Levantine of Syria and Palestine: " + H + "; " + D + "; " + DLI
              + ". The block spells the cardinals 0 to 999999999 unvocalised with the Syrian and Palestinian words (the dialect of apc). "
                "The standard spelling follows the Arabic script of the DLI course for 1 to 12 and of Haddad & Albright elsewhere; "
                "the variant `phonetic` writes the t that the speakers say in 13, 30, 80, 300 and 3000; "
                "the variant `apart` writes the hundreds as two words, as H prints them",
    "rulesets": rulesets,
    "forms": {"cardinal": {"variants": [
        {"ruleset": "cardinal", "reason": "standard"},
        {"ruleset": "cardinal-phonetic", "reason": "variant_spelling", "names": ["phonetic"]},
        {"ruleset": "cardinal-apart", "reason": "variant_spelling", "names": ["apart"]}], "maximum": "999999999"}},
    "fraction": None,
    "decimal": {"word": "فاصلة", "places": 3, "read": "digits", "source": SRC_DECIMAL},
}
splice(LEXICON, block, check="--check" in sys.argv)
