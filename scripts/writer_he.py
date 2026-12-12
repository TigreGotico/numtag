"""Write the writer block of he (Hebrew cardinals, ordinals 1 to 10, decimals, fractions and negatives).

usage: python scripts/writer_he.py [he] [--check]

The count with no noun is the feminine form («אחת», «שתיים», «שלוש»; hewiki, Meir). The masculine form is the gender variant.
The «ו» joins the last part of a number («עשרים ואחת», «מאה ועשרים»); the second variant leaves it out before a round last part, as
CLDR does. An ordinal has its own word from 1 to 10 only. A fraction has a part word for the denominators that the reader reads.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/he.json"
PAPERS = "Papers/Languages/Semitic/Hebrew/"
VAULT = Path.home() / "Vault/TigreGotico" / PAPERS
SOURCES = "knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/he/"
WIKI = Path.home() / "AgentWorkspaces" / SOURCES
CLDR_FILE = ROOT / "scripts/cldr/he.xml"
CLDR = "CLDR RBNF he (common/rbnf/he.xml, unicode-org/cldr c0b65ae; scripts/cldr/he.xml)"
ISSUES = {"ORD2": "782", "NINTH": "783", "THOUSANDTH": "784", "CHELEK": "785", "FIFTH": "786", "ZERO": "787", "DECNUM": "788"}
ACADEMY_F = "hewiki-שיחה_שמות_מספרים-academy-2013-quote.txt"
HEWIKT_TRILLION_F = "hewikt-טריליון-extract.txt"
HEWIKI_F = "hewiki-שם_המספר-rev44323581.txt"
MEIR_F = "meir-2013-ehll-numerals-modern-hebrew.txt"
ENWIKI_F = "enwiki-Hebrew_numerals-rev1380905763.txt"


def fill(text: str) -> str:
    for key, number in ISSUES.items():
        text = text.replace("{" + key + "}", "#" + number)
    return text


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def quote(path: Path, *texts: str) -> str:
    """The texts in straight double quotes, joined with «…»; where the saved file is on this machine, each text must be in it."""
    if path.exists():
        saved = squash(path.read_text(encoding="utf-8"))
        for text in texts:
            assert text in saved, (path.name, text)
    return " «…» ".join(f'"{text}"' for text in texts)


def cldr(*rules: str) -> str:
    text = CLDR_FILE.read_text(encoding="utf-8")
    for rule in rules:
        assert rule in text, rule
    return CLDR + ", " + ", ".join(f'"{rule}"' for rule in rules)


def hewiki(*texts: str) -> str:
    return "Hebrew Wikipedia, «שמות מספרים» (revision 44323581; " + PAPERS + HEWIKI_F + "): " + quote(VAULT / HEWIKI_F, *texts)


def meir(*texts: str) -> str:
    return ("Meir, «Numerals: Modern Hebrew», Encyclopedia of Hebrew Language and Linguistics 2 (Brill 2013, pp. 903-906; " + PAPERS
            + MEIR_F + "): " + quote(VAULT / MEIR_F, *texts))


def enwiki(*texts: str) -> str:
    return "English Wikipedia, «Hebrew numerals» (revision 1380905763; " + PAPERS + ENWIKI_F + "): " + quote(VAULT / ENWIKI_F, *texts)


def wiki(name: str, label: str, *texts: str) -> str:
    return f"{label} ({SOURCES}{name}): " + quote(WIKI / name, *texts)


def normal(text: str) -> str:
    """The text as a search sees it: no tags, niqqud, cantillation, ZWNJ, maqaf, hyphens or «+», one space for each break."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = "".join(c for c in text if not 0x591 <= ord(c) <= 0x5C7 or c == "־")
    text = re.sub("[‌‍‎‏­]", "", text)
    return squash(re.sub("[־+-]", " ", text))


def saved_texts() -> list[str]:
    """The normal text of every saved Hebrew file of this script, and of the CLDR file with its rule marks taken out."""
    texts = [normal(re.sub(r"[<>\[\];:=%/#,.]|\d", " ", CLDR_FILE.read_text(encoding="utf-8")))]
    names = [VAULT / HEWIKI_F, VAULT / MEIR_F, VAULT / ENWIKI_F, VAULT / ACADEMY_F, VAULT / HEWIKT_TRILLION_F, *sorted(WIKI.glob("*.txt"))]
    return texts + [normal(path.read_text(encoding="utf-8")) for path in names if path.exists()]


def spellings(phrase: str) -> str:
    """A regex for the phrase in every spelling: each «י» and «ו» that is no word start may be missing or doubled, and up to two prefix letters may go before it, unless it starts with «ו»."""
    words = [w[0] + "".join("[יו]{0,2}" if c in "יו" else c for c in w[1:]) for w in phrase.split()]
    prefix = "" if phrase.startswith("ו") else "[הובלמשכ]{0,2}"
    return "(?<![א-ת])" + prefix + " ".join(words) + "(?![א-ת])"


def printed(*phrases: str) -> list[str]:
    """The phrases that a saved text prints in any spelling (full or defective, with a prefix); empty when the saved files are not on this machine."""
    texts = saved_texts()
    if len(texts) < 2:
        return []
    return [p for p in phrases if any(re.search(spellings(p), t) for t in texts)]


def printed_exactly(*phrases: str) -> list[str]:
    """The phrases that a saved text prints in exactly this spelling, as whole words, with or without a prefix letter."""
    texts = saved_texts()
    if len(texts) < 2:
        return []
    return [p for p in phrases if any(re.search("(?<![א-ת])" + ("" if p.startswith("ו") else "[הובלמשכ]{0,2}") + re.escape(p) + "(?![א-ת])", t) for t in texts)]


def silver(*phrases: str) -> str:
    assert not printed(*phrases), printed(*phrases)
    return ", ".join(f"«{p}»" for p in phrases)


U_F = ("אפס", "אחת", "שתיים", "שלוש", "ארבע", "חמש", "שש", "שבע", "שמונה", "תשע", "עשר")
U_M = ("אפס", "אחד", "שניים", "שלושה", "ארבעה", "חמישה", "שישה", "שבעה", "שמונה", "תשעה", "עשרה")
TENS = ("עשרים", "שלושים", "ארבעים", "חמישים", "שישים", "שבעים", "שמונים", "תשעים")
HUNDREDS = ("מאה", "מאתיים", *(f"{U_F[i]} מאות" for i in range(3, 10)))
THOUSANDS = ("אלף", "אלפיים", "שלושת אלפים", "ארבעת אלפים", "חמשת אלפים", "ששת אלפים", "שבעת אלפים", "שמונת אלפים",
             "תשעת אלפים", "עשרת אלפים")
SCALES = [(6, "מיליון"), (9, "מיליארד"), (12, "טריליון"), (15, "קוודריליון")]
MAXIMUM = "9" * 18
ORD_M = ("ראשון", None, "שלישי", "רביעי", "חמישי", "שישי", "שביעי", "שמיני", "תשיעי", "עשירי")
ORD_FEM = ("ראשונה", "שנייה", "שלישית", "רביעית", "חמישית", "שישית", "שביעית", "שמינית", "תשיעית", "עשירית")
PART_ONE = {5: "חמישית", 6: "שישית", 7: "שביעית", 8: "שמינית", 9: "תשיעית", 10: "עשירית", 100: "מאית", 1000: "אלפית"}
PART_MANY = {5: "חמישיות", 6: "שישיות", 7: "שביעיות", 8: "שמיניות", 9: "תשיעיות", 10: "עשיריות", 100: "מאיות"}

COUNT = (hewiki("והצורה הבסיסית שלהם כאשר סופרים היא בנקבה") + "; "
         + meir("native speakers of Hebrew tend to use the (shorter) feminine forms of the numerals, irrespective of the gender of the head noun")
         + "; " + enwiki("the feminine form is used") + "; " + cldr("1: אחת;", "2: שתיים;", "3: שלוש;", "3: שלושה;")
         + ". The feminine form is the default and the masculine form is the gender variant. «שתיים» is printed 3 times without niqqud"
         " (hewiki, English Wiktionary «שני»). «שתים» alone is printed with niqqud only («שְׁתַּיִם» in hewiki, English Wikipedia and English Wiktionary "
         "«שני»); without niqqud the saved texts print «שתים» only as the first word of «שתים עשרה»")
JOIN = (meir("ve- ‘and’, used in numerals consisting of tens and ones", "ve-šaloš ‘ﬁve thousand, six hundred, ﬁfty and three’") + "; "
        + wiki("wikt-מאה.txt", "English Wiktionary, entry «מאה»", "עַד מֵאָה וְעֶשְׂרִים") + "; "
        + cldr("1: ו=%spellout-numbering=;", "20: עשרים;", "100: מאה;")
        + ". The standard spelling puts the «ו» before the last part: Meir prints «ו» before a last unit («חמישים ושלוש»), Wiktionary before a last "
        "ten («מאה ועשרים»). CLDR puts it before a last unit and leaves it out before a round last part («מאה עשרים»); that is the second variant. "
        + hewiki("הישיבה השלוש מאות ועשרים ותשע") + ": a reference title that Hebrew Wikipedia prints puts a «ו» before a ten in the middle of a "
        "number; the writer does not write that spelling")
SILVER_JOIN = ("SILVER: no saved text prints " + silver("ומאה", "ומאתיים", "ושלוש מאות", "אלף ומאה", "אלף ואחת", "מיליון ואחד", "מיליון ואחת",
                                                         "מיליון ואלף", "ושלושים", "ועשרה", "מאה ועשרה")
               + "; the standard spelling puts the «ו» there by the printed «מאה ועשרים»")
TEENS = (cldr("11: אחת עשרה;", "12: שתים עשרה;", "13: >> עשרה;", "11: אחד עשר;", "12: שניים עשר;", "13: >> עשר;") + "; "
         + hewiki("אחת עשרה, שתים עשרה, שלוש עשרה") + "; " + meir("שנים עשר", "שלושה עשר")
         + ". The masculine 12 is «שנים עשר» (Meir) and «שניים עשר» (CLDR; the second variant)")
assert printed_exactly("שישה עשר") == [] and len(printed("שישה עשר")) in (0, 1)
assert printed_exactly("חמישה עשר") in ([], ["חמישה עשר"])
SILVER_TEEN = ("SILVER: no saved text prints the full spelling «שישה עשר»; it follows «שלושה עשר» and «שבעה עשר». "
               "The defective spelling «ששה עשר» is printed: " + meir("ששה עשר") + "; "
               + enwiki("(shishah-'asar) שִׁשָּׁה-עָשָׂר") + "; " + wiki("wikt-ששה.txt", "English Wiktionary, entry «ששה»", "defective spelling of שישה")
               + ". «חמישה עשר» is printed with the prefix «ה» and the defective «חמשה עשר» without it: "
               + hewiki("שם המספר בזכר ומיודע = החמישה עשר", "חֲמִשָּׁה עָשָׂר אֶלֶף חיילות") + "; " + meir("חמשה עשר") + "; "
               + enwiki("(ḥamishah-'asar) חֲמִשָּׁה-עָשָׂר") + "; "
               + wiki("wikt-חמשה.txt", "English Wiktionary, entry «חמשה»", "defective spelling of חֲמִישָּׁה"))
HUNDREDS_SRC = (cldr("100: מאה[ >%%and-feminine>];", "200: מאתיים[ >%%and-feminine>];", "300: <%spellout-numbering< מאות[ >%%and-feminine>];",
                     "300: שלוש מאות;") + "; " + hewiki("שלוש מאות", "ארבע מאות אלף")
                + ". The hundreds have one form for both genders: CLDR «300: שלוש מאות;» is in both the masculine and the feminine rule set")
THOUSANDS_SRC = (cldr("1000: אלף[ >%%and-feminine>];", "2000: אלפיים[ >%%and-feminine>];", "3000: <%%thousands< אלפים[ >%%and-feminine>];",
                      "8: שמונת;", "11000/1000: <%%spellout-numbering-m< אלף[ >%%and-feminine>];") + "; "
                 + hewiki("שלושת אלפים, ארבעת אלפים, עשרת אלפים", "אחד עשר אלף, עשרים אלף... ('אלף' ביחיד)") + "; " + meir("חמשת אלפים")
                 + ". The count before «אלף» from 11 on is the masculine cardinal")
assert printed_exactly("מאתיים אלף") == [] and len(printed("מאתיים אלף")) in (0, 1)
SILVER_THOUSAND = ("SILVER: of the counts from 11 to 999 before «אלף», a saved text prints «אחד עשר», «חמשה עשר» (the defective spelling of «חמישה עשר»), "
                   "«עשרים», «מאה», «מאתים» (the defective spelling of «מאתיים»), «ארבע מאות», «שש מאות» and «תשע מאות» only: "
                   + hewiki("חֲמִשָּׁה עָשָׂר אֶלֶף חיילות") + "; " + wiki("hewikt-אלף.txt", "Hebrew Wiktionary, entry «אלף»", "מָאתַיִם אֶלֶף רַגְלִי")
                   + "; every other count follows the CLDR rule, and no saved text prints «מאתיים אלף» in the full spelling. No saved text prints "
                   + silver("שמונת אלפים", "ששת אלפים", "שבעת אלפים", "תשעת אלפים", "שניים עשר אלף", "ושניים") + "")
SCALE_SRC = (cldr("1000000: מיליון[ >%%and-feminine>];", "2000000: שני מיליון[ >%%and-feminine>];",
                  "3000000: <%%spellout-numbering-m< מיליון[ >%%and-feminine>];", "1000000000: מיליארד[ >%%and-feminine>];",
                  "1000000000000: ביליון[ >%%and-feminine>];", "1000000000000000: טריליון[ >%%and-feminine>];") + "; "
             + hewiki("בישראל ובעברית נהוגה כיום שיטה המבוססת על השיטה האמריקאית בהבדל אחד", "עד פברואר 2013 הייתה נהוגה פורמלית השיטה האירופית",
                      "לכן הוחלט לא להשתמש יותר במונח", "ביליון (2), טריליון (3), קוודריליון (4), קווינטיליון (5)",
                      "יש 15 אפסים לפי השיטה האמריקנית") + "; "
             + "Hebrew Wikipedia talk page «שיחה:שמות מספרים», 11 February 2013, a quote of the Academy announcement (" + PAPERS
             + "hewiki-שיחה_שמות_מספרים-academy-2013-quote.txt): "
             + quote(VAULT / "hewiki-שיחה_שמות_מספרים-academy-2013-quote.txt", "ההחלטה אושרה במליאת האקדמיה", "לפיכך אלו הם המספרים הגדולים הרשמיים",
                     "טְרִילְיוֹן (1012), קְוַדְרִילְיוֹן (1015), קְוִינְטִילְיוֹן (1018)") + "; "
             + wiki("hewiki-טריליון.txt", "Hebrew Wikipedia, «טריליון»", "טריליון (1,000,000,000,000) הוא מספר טבעי השווה לאלף מיליארדים") + "; "
             + wiki("hewiki-ביליון.txt", "Hebrew Wikipedia, «ביליון»", "מיליארד (1,000,000,000) הוא מספר טבעי השווה לאלף מיליונים")
             + ". Hebrew counts in the American scale with one change, «מיליארד» for 10^9: 10^12 is «טריליון», 10^15 is «קוודריליון» and 10^18 is "
             "«קווינטיליון». CLDR gives «ביליון» as 10^12 and «טריליון» as 10^15; that is the European scale that the Academy of the Hebrew Language "
             "left in February 2013, so the writer writes «טריליון» and «קוודריליון» and writes no «ביליון» (the reader still reads it as 10^12). "
             "The cardinal form stops at 10^18 - 1: this limit is the writer's own, and it is no fact about Hebrew")
SILVER_SCALE = ("SILVER: of the counts from 3 to 999 before «מיליון», a saved text prints «עשרה», «מאה» and «מאה וחמישים» only, and no saved text "
                "prints a count before «מיליארד», «טריליון» or «קוודריליון» in words; CLDR prints «שני מיליון», «שני מיליארד» and «שני ביליון» as "
                "rules; every other count follows the rule «3000000: <%%spellout-numbering-m< מיליון». No saved text prints "
                + silver("שני קוודריליון", "שלושה טריליון", "שלושה קוודריליון", "אלף טריליון") + "; CLDR prints «שני טריליון» for 2 x 10^15, where its «טריליון» is 10^15, so the printed pattern is the count form of the scale word, with no saved text for 10^12 or 10^15 in this writer's words")
NEGATIVE = cldr("-x: מינוס >>;") + ". Only CLDR gives the negative word; no saved text prints a negative number in words"
DECIMAL = (cldr("x.x: << נקודה >>;") + ". Only CLDR gives the decimal word and the reading by digits; no saved text prints a decimal number in words. "
           "CLDR reads the whole part and each digit after the word with the count form of the gender: «שלוש נקודה אפס חמש». The call decimals=\"number\" "
           "reads the decimals as one number. The reader reads «שלוש נקודה עשרים וחמש» as 3.25 but reads «שלוש נקודה חמש מאות שישים ושמונה» "
           "as two numbers ({DECNUM}), so the default reading is by digits")
ORD_SRC = (cldr("1: ראשון;", "3: שלישי;", "5: חמישי;", "10: עשירי;", "1: ראשונה;", "3: שלישית;", "10: עשירית;") + "; "
           + enwiki("Note: For ordinal numbers greater than 10, cardinal numbers are used instead.") + "; "
           + hewiki("פרק ראשון, פרק שני, קבוצה ראשונה וקבוצה שנייה", "כאשר משתמשים במספר סודר מ־11 ומעלה, חוזרים להשתמש במספר היסודי ביידוע")
           + ". The default is the masculine; the feminine is the gender variant")
ORD_F = ("«שנייה» is printed without niqqud in hewiki and in English Wiktionary «שני» and «שנייה»; «שניה» is printed with niqqud "
         "(«שְׁנִיָּה» in English Wikipedia and English Wiktionary «שני») and without niqqud once, as the title of English Wiktionary «שניה»; " + cldr("2: שניה;")
         + ". CLDR gives the short spelling «שניה»: the standard feminine 2 is «שנייה» and the variant is «שניה»")
ORD_CAP = (hewiki("כאשר משתמשים במספר סודר מ־11 ומעלה, חוזרים להשתמש במספר היסודי ביידוע", "שם המספר בזכר ומיודע = החמישה עשר") + "; "
           + enwiki("Note: For ordinal numbers greater than 10, cardinal numbers are used instead.")
           + ". An ordinal of 11 or more is the cardinal of the gender, with the article «ה» before its first word («העשרים ואחד», «המאה», "
           "«החמישה עשר»); the variant is the bare cardinal. The reader reads both as the cardinal, as the sources say that the cardinal serves as the "
           "ordinal there. The ordinal form goes to 10^18 - 1, the cardinal form of this writer. SILVER: no saved text prints the article before "
           "a number of two or more words other than «החמישה עשר»; its place before the first word only follows the printed «החמישה עשר». No saved text prints "
           + silver("האחד עשר") + "")
ORD2 = ("The masculine ordinal 2 is «שני» (CLDR «2: שני;»). The reader reads «שני» and «השני» as the cardinal 2 ({ORD2}), so the writer raises "
        "UnsupportedFormError for the masculine ordinal 2 (the writer's own limit); the feminine «שנייה» reads back")
FRACTION_SRC = (hewiki("כאשר המכנה מעל 2 וקטן מ־5, יבואו המונה והמכנה בזכר כגון רבע, שני רבעים, שלושה רבעים, שני שלישים וכו'.",
                       "כאשר המכנה מעל 4, יבוא המונה והמכנה בנקבה כמו חמישית, שלוש חמישיות.",
                       "שלושה חדרים וחצי או שלושה וחצי חדרים",
                       "כאשר המכנה מעל 10, יבואו המונה והמכנה בנקבה כמו במספר הסתמי. למשל: \"שְתֵּים עֶשְׂרֵה חלקי שֵׁשׁ עֶשְׂרֵה\"") + "; " + enwiki("shney (m.) and shtey (f.) when followed by the noun they count")
                + ". The count of a fraction over 3 or 4 is masculine, and the count of a fraction over 5 to 10, 100 and 1000 is feminine. 1/2 is «חצי», "
                "1/3 is «שליש» and 1/4 is «רבע»; A fraction over a denominator above 10 is the feminine "
                "numerator, «חלקי» and the feminine denominator («אחת חלקי אחת עשרה»); the writer keeps the part words «מאית» and «אלפית» for 1/100 "
                "and 1/1000, which hewikt prints. A half after a whole part is the whole count and «וחצי»: the whole part takes the count form of the "
                "gender of the call, feminine by default («שלוש וחצי», «אחת עשרה וחצי»), and masculine for gender=\"masculine\" («שלושה וחצי»). The "
                "masculine count of «שלושה חדרים וחצי» comes from its masculine noun «חדרים»")
SILVER_HALF = ("SILVER: no saved text prints a whole part above 10 before «וחצי»: " + silver("אחת עשרה וחצי", "אחד עשר וחצי", "עשרים ושלוש וחצי",
                                                                                   "עשרים ואחת וחצי", "מאה וחצי", "אחת וחצי", "שתיים וחצי", "ארבע וחצי", "עשר וחצי", "עשרה וחצי") + "; the whole of 1000 or more is left out, "
               "as «אלף וחצי» reads 1500")
SILVER_OVER = ("SILVER: no saved text prints a denominator of 11 to 15 or of 17 to 99 after «חלקי»: " + silver("אחת חלקי אחת עשרה", "שלוש חלקי אחת עשרה",
                                                                                                          "אחת חלקי עשרים", "שבע חלקי אלף"))
SILVER_FRACTION = ("SILVER: no saved text prints a counted part other than «שני שלישים», «שני רבעים», «שלושה רבעים» and «שלוש חמישיות»: the "
                   "counts of 2 to 10 over 3 and 4 and of 1 to 10 over 5 to 8, 9, 10, 100 and 1000 follow the printed pattern, and the count «אחת» "
                   "before a part word («אחת חמישית») is no printed spelling; the counts of 11 and more over 3 and 4, a masculine cardinal before the part word, "
                   "follow the same pattern and no saved text prints one: " + silver("שלושים ושניים שלישים", "ארבעים ושלושה רבעים")
                   + "; no saved text prints "
                   + silver(*[f"{U_M[n]} וחצי" for n in (1, 2, 4, 5, 6, 7, 8, 9, 10)]) + ", the other masculine halves (7/2 is «שלושה וחצי»)")
PART_NOTE = ("The part word is written for the denominators that the reader reads as a part. Hebrew Wikipedia prints «חלקי» for a denominator above 10 "
             "({CHELEK}); the reader reads «חלקי» between two cardinals as the sign of a fraction. Hebrew Wikipedia prints the plural spelling «תשיעיות» in the digit sense only (the 9s of a decimal expansion): "
             + wiki("hewiki-שבר_עשרוני.txt", "Hebrew Wikipedia, «שבר עשרוני»", "אינסוף תשיעיות בסופו") + ". SILVER: no saved text prints a count of ninths as a fraction: "
             + silver("שתי תשיעיות", "שלוש תשיעיות") + "; the writer forms the plural of «תשיעית» as the plural of the other part words, and the reader reads it. The reader reads no plural of "
             "«אלפית» ({THOUSANDTH}); «שבע חלקי אלף» stands for it. A number over 1 with a rest below its denominator is the whole count, «ו» and the rest "
             "(«שלוש ושני שלישים» is 11/3, «אחת ותשיעית» is 10/9), as «שלושה וחצי» is the printed mixed number; the whole takes the gender of the call. After a whole that ends in 0 a count of the rest joins the whole («עשרים ושני שלישים» reads 22/3), so "
             "the rests of two parts or more are left out there and the fraction reads as the part words, or raises UnsupportedFormError over 3 or 4. "
             "SILVER: no saved text prints " + silver("שלוש ושני שלישים", "אחת ותשיעית", "אחת ושליש", "שתיים ורבע", "אחת ושתי חמישיות", "שתיים ושלוש תשיעיות")
             + ". A whole of 1000 or more before a half is refused: the reader reads «חמשת אלפים וחצי» as 5500, so 10001/2 has no unambiguous words. "
             + SILVER_HALF + ". " + SILVER_OVER + ". The bare «חמישית» of Hebrew Wikipedia reads as the ordinal 5 ({FIFTH}), so 1/5 is «אחת חמישית». «אפס חמישיות» reads as the cardinal 0 only ({ZERO}), so the writer writes no fraction with the count 0")

SILVER_FRACTION_CHECK = [f"{U_F[n]} {PART_MANY[d]}" for d in PART_MANY for n in range(3, 11)] + [f"שתי {w}" for w in PART_MANY.values()] + [f"אחת {w}" for w in PART_ONE.values()]
# The loose search also finds other words that differ in «י» or «ו» only («מאות» for «מאיות», «עשרית» for «עשיריות»); each hit below was read in its text.
LOOSE_HITS = {"שמונה שמיניות", "שש עשיריות", "שלוש מאיות", "ארבע מאיות", "חמש מאיות", "שש מאיות", "שבע מאיות", "שמונה מאיות", "תשע מאיות", "שתי שביעיות"}
assert printed_exactly(*SILVER_FRACTION_CHECK) in ([], ["שלוש חמישיות"]), printed_exactly(*SILVER_FRACTION_CHECK)
assert set(printed(*SILVER_FRACTION_CHECK)) <= LOOSE_HITS | {"שלוש חמישיות"}, printed(*SILVER_FRACTION_CHECK)


def R(value, text, source=None, radix=None):
    rule = {"value": str(value), "text": text + ";"}
    if radix:
        rule["radix"] = radix
    if source:
        rule["source"] = fill(source)
    return rule


def cardinal(gender, cldr_style):
    """The top rule set of a gender; ``cldr_style`` leaves out the ו before a round last part, as CLDR does."""
    g = gender
    suffix = "-cldr" if cldr_style else ""
    me, join, count = f"cardinal-{g}{suffix}", f"and-{g}{suffix}", f"cardinal-m{suffix}"
    units = U_F if g == "f" else U_M
    rules = [R("-x", "מינוס →→", NEGATIVE)]
    rules += [R(i, w, COUNT if i == 1 else None) for i, w in enumerate(units)]
    twelve_m = "שניים עשר" if cldr_style else "שנים עשר"
    rules += [R(11, "אחת עשרה" if g == "f" else "אחד עשר", TEENS + ". " + SILVER_TEEN),
              R(12, "שתים עשרה" if g == "f" else twelve_m),
              R(13, f"→%unit-{g}→ " + ("עשרה" if g == "f" else "עשר"))]
    rules += [R(20 + 10 * i, f"{w}[ →%{join}→]", JOIN + ". " + SILVER_JOIN if i == 0 else None) for i, w in enumerate(TENS)]
    rules += [R(100 * (i + 1), f"{w}[ →%{join}→]", HUNDREDS_SRC if i == 0 else None) for i, w in enumerate(HUNDREDS)]
    rules += [R(1000 * (i + 1), f"{w}[ →%{join}→]", THOUSANDS_SRC + ". " + SILVER_THOUSAND if i == 0 else None, radix=1000)
              for i, w in enumerate(THOUSANDS)]
    rules += [R(11000, f"←%{count}← אלף[ →%{join}→]", radix=1000)]
    for e, w in SCALES:
        rules += [R(10 ** e, f"{w}[ →%{join}→]", SCALE_SRC + ". " + SILVER_SCALE if e == 6 else None),
                  R(2 * 10 ** e, f"שני {w}[ →%{join}→]"), R(3 * 10 ** e, f"←%{count}← {w}[ →%{join}→]")]
    return me, rules


def joined(gender, cldr_style):
    """The rest of a number after its first part, with the ו before its last part."""
    g = gender
    suffix = "-cldr" if cldr_style else ""
    me, top = f"and-{g}{suffix}", f"cardinal-{g}{suffix}"
    count = "and-m-cldr" if cldr_style else "cardinal-m"

    def part(base, text, radix=None):
        return R(base, f"[{text} →%{me}→|{text if cldr_style else 'ו' + text}]", radix=radix)

    rules = [R(1, f"ו=%{top}=", JOIN)]
    rules += [part(20 + 10 * i, w) for i, w in enumerate(TENS)]
    rules += [part(100 * (i + 1), w) for i, w in enumerate(HUNDREDS)]
    for i, w in enumerate(THOUSANDS):
        if cldr_style and i >= 2:
            rules.append(R(1000 * (i + 1), f"[ו{w} →%{me}→|ו{w}]", radix=1000))
        else:
            rules.append(part(1000 * (i + 1), w, 1000))
    word = "" if cldr_style else "ו"
    rules.append(R(11000, f"[{'' if cldr_style else ''}←%{count}← אלף →%{me}→|{word}←%{count}← אלף]", radix=1000))
    for e, w in SCALES:
        rules += [part(10 ** e, w), part(2 * 10 ** e, f"שני {w}"),
                  R(3 * 10 ** e, f"[←%{count}← {w} →%{me}→|{word}←%{count}← {w}]")]
    return me, rules


def unit(gender):
    units = U_F if gender == "f" else U_M
    return f"unit-{gender}", [R(i, w) for i, w in enumerate(units[:10])]


def ordinal(name, words, first_source, above):
    """Ordinals 1 to 10 have words; 11 and up is the cardinal ``above`` with the article «ה» or none."""
    rules = [R(i + 1, w if w else "=%no-rule=", first_source if i == 0 else (ORD2 if w is None else None)) for i, w in enumerate(words)]
    return name, rules + [R(11, above)]


def part_set(name, ok, source):
    """The part word of each denominator in ``ok``; every other denominator above 10 reads «חלקי» and its feminine cardinal."""
    rules = [R(0, "=%no-rule=", source)]
    last = None
    for d in [*range(1, 1001), 1001]:
        want = ok.get(d) or ("חלקי =%cardinal-f=" if d > 10 else "=%no-rule=")
        if want != last:
            rules.append(R(d, want))
            last = want
    return name, rules


def fraction_words():
    words = {"1/2": "חצי", "1/3": "שליש", "1/4": "רבע", "2/3": "שני שלישים", "2/4": "שני רבעים"}
    for d, name in ((3, "שלישים"), (4, "רבעים")):
        for n in range(3, 11):
            if n < d or n % d == 0:  # a proper fraction or a whole number of parts; any other count over 3 or 4 is a mixed number
                words[f"{n}/{d}"] = f"{U_M[n]} {name}"
    words |= {f"2/{d}": f"שתי {w}" for d, w in PART_MANY.items()}
    return words


def part_text(rest: int, d: int) -> str:
    """The fraction word of a rest of ``rest`` parts of 1/d, after the «ו» of a mixed number."""
    if rest == 1:
        return {3: "שליש", 4: "רבע"}.get(d) or PART_ONE[d]
    if d in (3, 4):
        return {2: "שני"}.get(rest, U_M[rest]) + " " + {3: "שלישים", 4: "רבעים"}[d]
    return ("שתי" if rest == 2 else U_F[rest]) + " " + PART_MANY[d]


def mixed_words():
    """A number over 1 with a rest of 1 to d - 1 parts: the whole count, «ו» and the rest («שלוש ושני שלישים» is 11/3)."""
    words = {"1/2": "{whole} וחצי"}
    words |= {f"{r}/{d}": "{whole} ו" + part_text(r, d) for d in range(3, 11) for r in range(1, d)}
    return words


def variant_words():
    """The count over 3 or 4 of the earlier writer, after the mixed number: «ארבעה שלישים» is 4/3."""
    return {f"{n}/{d}": [f"{U_M[n]} {name}"] for d, name in ((3, "שלישים"), (4, "רבעים")) for n in range(4, 11) if n > d and n % d}


sets = [cardinal("f", False), cardinal("f", True), cardinal("m", False), cardinal("m", True),
        joined("f", False), joined("f", True), joined("m", False), joined("m", True), unit("f"), unit("m"),
        ordinal("ordinal-m", ORD_M, ORD_SRC + ". " + ORD_CAP, "ה=%cardinal-m="),
        ordinal("ordinal-f", ORD_FEM, ORD_SRC + ". " + ORD_F + ". " + ORD_CAP, "ה=%cardinal-f="),
        ordinal("ordinal-f-cldr", ORD_FEM[:1] + ("שניה",) + ORD_FEM[2:], ORD_SRC + ". " + ORD_F + ". " + ORD_CAP, "ה=%cardinal-f="),
        ordinal("ordinal-m-bare", ORD_M, ORD_SRC + ". " + ORD_CAP, "=%cardinal-m="),
        ordinal("ordinal-f-bare", ORD_FEM, ORD_SRC + ". " + ORD_F + ". " + ORD_CAP, "=%cardinal-f="),
        part_set("part-one", PART_ONE, FRACTION_SRC + ". " + SILVER_FRACTION + ". " + PART_NOTE),
        part_set("part-many", PART_MANY | {3: "שלישים", 4: "רבעים"}, FRACTION_SRC + ". " + SILVER_FRACTION + ". " + PART_NOTE), ("no-rule", [])]


def variants(*names, source=None):
    return [{"ruleset": n, "reason": "standard" if i == 0 else "variant_spelling", **({"source": fill(source)} if i and source else {})}
            for i, n in enumerate(names)]


def ruleset_source(name):
    if name == "no-rule":
        return fill("A rule set with no rule: a number that has no word raises UnsupportedFormError. " + ORD2 + ". " + PART_NOTE)
    if name.startswith("ordinal"):
        return fill(ORD_SRC + ". " + ORD_CAP + ". " + ORD2)
    if name.startswith("part"):
        return fill(FRACTION_SRC + ". " + SILVER_FRACTION + ". " + PART_NOTE)
    if name.startswith("unit"):
        return fill(COUNT)
    style = " The second variant leaves the «ו» out before a round last part, as CLDR does." if name.endswith("cldr") else ""
    return fill(COUNT + ". " + JOIN + ". " + SILVER_JOIN + ". " + TEENS + ". " + SILVER_TEEN + ". " + HUNDREDS_SRC + ". " + THOUSANDS_SRC
                + ". " + SILVER_THOUSAND + ". " + SCALE_SRC + ". " + SILVER_SCALE + "." + style)


block = {
    "source": fill(COUNT + "; " + CLDR),
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": variants("cardinal-f", "cardinal-f-cldr", source=JOIN),
                     "gender": {"feminine": variants("cardinal-f", "cardinal-f-cldr", source=JOIN),
                                "masculine": variants("cardinal-m", "cardinal-m-cldr", source=JOIN)},
                     "maximum": MAXIMUM},
        "ordinal": {"variants": variants("ordinal-m", "ordinal-m-bare", source=ORD_CAP),
                    "gender": {"masculine": variants("ordinal-m", "ordinal-m-bare", source=ORD_CAP),
                               "feminine": variants("ordinal-f", "ordinal-f-cldr", "ordinal-f-bare", source=ORD_F + ". " + ORD_CAP)},
                    "minimum": "1", "maximum": MAXIMUM},
    },
    "decimal": {"word": "נקודה", "places": 3, "read": "digits", "source": fill(DECIMAL)},
    "fraction": {"mixed": False, "limit": 10, "single": "{denominator}", "named": {}, "words": fraction_words(),
                 "mixed_words": mixed_words(), "mixed_words_not_after": {k: ".*0" for k in mixed_words() if k != "1/2" and not k.startswith("1/")},
                 "variant_words": variant_words(), "mixed_words_below": "1000", "numerator": "cardinal-f", "numerator_by_denominator": {"3": "cardinal-m", "4": "cardinal-m"},
                 "denominator": "{cardinal}",
                 "by_count": [{"count": "0", "ruleset": "no-rule"}, {"count": "1", "ruleset": "part-one"}, {"count": r"\d+", "ruleset": "part-many"}],
                 "source": fill(FRACTION_SRC + ". " + SILVER_FRACTION + ". " + PART_NOTE)},
}
splice(LEXICON, block, check="--check" in sys.argv)
