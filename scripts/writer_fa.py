"""Write the writer block of fa (Persian cardinals, ordinals, decimals and fractions).

usage: python scripts/writer_fa.py [fa] [--check]

The parts of a number are written apart and joined with «و»: بیست و یک, هزار و دویست و شصت و سه (Academy, rule 10).
100 is «صد» and 1000 is «هزار»; the variant counts the one: «یکصد», «یک هزار». A scale word has its count:
یک میلیون. An ordinal puts the suffix on the last part: بیست و یکم, and «سی‌ام» has a half-space. 1 is «اول»; inside a number it is
«یکم». A fraction is the count and the ordinal: سه چهارم. 1/2 is «نیم». A decimal reads each digit after «ممیز»; the variant is the whole part, «و» and the part word: سه و چهارده صدم.
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

ROOT = Path(__file__).parents[1]
LEXICON = ROOT / "numtag/lexicon/fa.json"
PAPERS = "Papers/Languages/Iranian/Persian/"
VAULT = Path.home() / "Vault/TigreGotico" / PAPERS
SOURCES = "knowledge/wiki/audits/numtag/lang-ports/el-ar-he-fa-kab/sources/fa/"
WIKI = Path.home() / "AgentWorkspaces" / SOURCES
SCALE_NAMES = Path.home() / "AgentWorkspaces/knowledge/wiki/audits/numtag/follow-up-prs/scale-names/sources"
CLDR_FILE = ROOT / "scripts/cldr/fa.xml"
CLDR = "CLDR RBNF fa (common/rbnf/fa.xml, unicode-org/cldr c0b65ae; scripts/cldr/fa.xml)"
Z = "‌"


def quote(path: Path, text: str) -> str:
    """The quote in straight double quotes; where the saved file is on this machine, the text must be in it."""
    if path.exists():
        assert text in path.read_text(encoding="utf-8"), (path.name, text)
    return f'"{text}"'


def page_quote(path: Path, text: str) -> str:
    """The quote of the visible text of a saved HTML page, with the tags dropped and the white space joined."""
    if path.exists():
        visible = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", path.read_text(encoding="utf-8"))).split())
        assert text in visible, (path.name, text)
    return f'"{text}"'


def cldr(*rules: str) -> str:
    text = CLDR_FILE.read_text(encoding="utf-8")
    for rule in rules:
        assert rule in text, rule
    return CLDR + ", %spellout-cardinal " + ", ".join(f'"{rule}"' for rule in rules)


ACAD_F, MACE_F = "farhangestan-dastur-khat-farsi-1402", "mace2003_persian-grammar-reference-revision"
ACAD = ("Farhangestan (Academy of Persian Language and Literature), «Dastur-e khatt-e farsi» (2022; " + PAPERS + ACAD_F
        + ".pdf, text " + ACAD_F + ".txt; the text has no half-spaces), rule 10, {}: ")
MACE = "Mace, Persian Grammar (RoutledgeCurzon, 2003; " + PAPERS + MACE_F + ".pdf, OCR text " + MACE_F + ".txt), {}: "


def acad(page: str, *texts: str) -> str:
    return ACAD.format(page) + "; ".join(quote(VAULT / (ACAD_F + ".txt"), t) for t in texts)


def mace(page: str, *texts: str) -> str:
    return MACE.format(page) + "; ".join(quote(VAULT / (MACE_F + ".txt"), t) for t in texts)


def wikt(entry: str, *texts: str) -> str:
    return ("English Wiktionary, entry «" + entry + "», Persian section (" + SOURCES + "wikt-" + entry + ".txt): "
            + "; ".join(quote(WIKI / f"wikt-{entry}.txt", t) for t in texts))


def fawiki(*texts: str) -> str:
    return ("Persian Wikipedia, «عدد» (" + SOURCES + "fawiki-عدد.txt): " + "; ".join(quote(WIKI / "fawiki-عدد.txt", t) for t in texts))


COMPOUND = (acad("p. 65", "بیست و یک ،نود و پنج ،یکصد و پنجاه و نه ،هزار و دویست و شصت و سه") + "; "
            + mace("p. 171", "Compound numbers run from greatest to smallest") + "; "
            + cldr("20: بیست[ و >>];", "100: صد[ و >>];", "1000: << هزار[ و >>];") + ". The Academy writes the parts of a number with «و» with a full space")
APART = ("The Academy joins the parts of a number with no «و» with a half-space or none: " + acad("p. 65", "دوهزار ،یازدههزار", "یکمیلیون ،صدمیلیارد")
         + ". CLDR writes them with a space. The reader does not read the joined form (numtag issue {JOINED}), so the writer writes the space")
HUNDREDS_SRC = (mace("p. 170", "devist", "pansad") + "; " + cldr("200: دویست[ و >>];", "300: سیصد[ و >>];", "500: پانصد[ و >>];",
                                                          "600: ششصد[ و >>];", "900: نهصد[ و >>];")
            + "; " + acad("p. 65", "یکصد ،چهارصد ،ششصد ،هفتصد ،هشتصد") + ": «نهصد» is the exception of the Academy; "
            + acad("p. 65", "نگارش اعداد یکصد ،ششصد ،هفتصد و هشتصد بهصورت پیوسته نیز رایج است"))
ONE = (mace("p. 171", "yek ‘one’ only when ‘one’ is") + "; " + acad("p. 65", "یکصد ،چهارصد") + "; "
       + cldr("1000: << هزار[ و >>];") + ": a variant counts the one, «یکصد», «یک هزار». Mace prints «hezar» for 1000 with no «yek»")
TEENS = (wikt("شانزده", "شانزده") + "; " + wikt("پانزده", "پانزده") + "; " + wikt("هفده", "هفده") + "; " + wikt("هجده", "هجده") + "; "
         + cldr("15: پانزده;", "16: شانزده;", "17: هفده;", "18: هجده;"))
PETA = SCALE_NAMES / "fa-wp-peta.wikitext"
NAMES_TABLE = SCALE_NAMES / "fa-wp-template-nam-adad-bozorg.wikitext"
TRILYARD = SCALE_NAMES / "fa-wp-trilyard.wikitext"
NAMES_PATH = "knowledge/wiki/audits/numtag/follow-up-prs/scale-names/sources/"


def table_row(power: str, long: str, short: str = "") -> str:
    """The row of a power of ten in the saved table of Persian Wikipedia, «الگو:نام اعداد بزرگ»: its long-scale name and, when given, its short-scale name."""
    if NAMES_TABLE.exists():
        name = r"(\[\[([^]|]*\|)?)?{}(\]\])?"
        cells = rf"<td>۱۰<sup>{power}</sup></td>\s*<td>{name.format(short) if short else '[^<]*'}</td>\s*<td>{name.format(long)}</td>"
        assert re.search(cells, NAMES_TABLE.read_text(encoding="utf-8")), (power, short, long)
    shorts = f"short scale «{short}», " if short else ""
    return f"row of 10^{power}: {shorts}long scale «{long}»"


NAMES_BOOK = SCALE_NAMES / "fa-wp-nam-adad-bozorg.wikitext"
AMBIGUOUS = ("Persian Wikipedia, «نام اعداد بزرگ» (" + NAMES_PATH + "fa-wp-nam-adad-bozorg.wikitext): "
             + quote(NAMES_BOOK, "برای بیان اعداد بزرگ از مقیاس بزرگ استفاده می‌شود") + "; "
             + quote(NAMES_BOOK, "۶۰۰ سپتیلیون (کوادریلیون)") + ". Persian usage names large numbers in the long scale, and the page prints "
             "«کوادریلیون» for the long-scale 10^24, so the name of 10^15 is ambiguous between the scales. The short-scale reading, 10^15, "
             "is the choice of the writer and follows the scale setting of the lexicon")
QUADRILLION = ("Persian Wikipedia, «پتا» (" + NAMES_PATH + "fa-wp-peta.wikitext): " + quote(PETA, "۱۰<sup>۱۵</sup> که این عدد [[کادریلیون]] نام دارد")
               + "; Persian Wikipedia, «الگو:نام اعداد بزرگ» (" + NAMES_PATH + "fa-wp-template-nam-adad-bozorg.wikitext), "
               + table_row("۱۵", "بیلیارد", "کادریلیون") + "; " + table_row("۲۴", "کادریلیون")
               + ". «کادریلیون» names 10^15 in the short scale, the scale of the lexicon, and 10^24 in the long scale. " + AMBIGUOUS)
TRILYARD_SRC = ("Persian Wikipedia, «تریلیارد» (" + NAMES_PATH + "fa-wp-trilyard.wikitext): "
                + quote(TRILYARD, "برابر با یک [[میلیون]] [[بیلیارد (عدد)|بیلیارد]] یعنی ۱۰ به توان ۲۱ است") + "; "
                + "Persian Wikipedia, «الگو:نام اعداد بزرگ», " + table_row("۲۱", "تریلیارد")
                + ". «تریلیارد» names 10^21, so it is no word for 10^15, and the writer does not write it")
SCALE = (cldr("1000000: << میلیون[ و >>];", "1000000000: << میلیارد[ و >>];", "1000000000000: << هزار میلیارد[ و >>];")
         + ": a scale word has its count, «یک میلیون»; 10^12 is «هزار میلیارد», and CLDR has no rule from 10^18 on. "
         + mace("p. 171", "yek ‘one’ only when ‘one’ is") + ": Mace prints «melyun» for 1000000 with no «yek», and the reader "
         "does not read a bare «میلیون», so the writer follows CLDR. No saved text prints «هزار میلیارد»; only the CLDR rule gives it. "
         "From 10^15 CLDR puts a count of thousands before «هزار میلیارد» («هزار هزار میلیارد»). The reader does not read that "
         "as one number (numtag issue {BIG}), so the writer names 10^15 with «کادریلیون» and a count of 1 to 999. "
         + QUADRILLION + ". " + TRILYARD_SRC + ". English Wiktionary, Module:number list/data/fa "
         "(" + NAMES_PATH + "en-wikt-module-number_list-data-fa.lua), has no entry above 1000000")


NEGATIVE = cldr("-x: منفی >>;")
ORDINAL = (acad("p. 66", "اعداد ترتیبی :اجزای اعداد ترتیبی با فاصلۀ کامل از یکدیگر نوشته میشود", "بیست و سوم ،سی و یکمین ،یکصد و چهل و چهارم ،دوهزار و ششصدمین")
           + "; " + mace("p. 172", "first three ordinal numbers are irregular:", "avval first", "dovvom second", "sevvom third")
           + "; " + acad("p. 59", "سیام ،سیامی") + ": «سی‌ام» has a half-space; " + wikt("سی", "Ordinal : سی‌ام ( siom )") + "; "
           + wikt("یکم", "Compound numbers, however, are always formed with یکم") + "; "
           + wikt("یکم", 'اول ( awwal / avval ) is the standard word for "first" in modern Persian') + "; "
           + "Virastaran, «عددنویسی» (" + PAPERS + "virastaran-adadnevisi.html): " + quote(VAULT / "virastaran-adadnevisi.html", "سی\u200cوششمین")
           + "; Virastaran, «قوانین دستورخط» (" + PAPERS + "virastaran-khat-dastur-summary.html): "
           + quote(VAULT / "virastaran-khat-dastur-summary.html", "دویست\u200cوسی\u200cوششمین")
           + "; " + mace("p. 173", "cahdrdahomin hafteye sal", "in dahomin ast"))
TRILLION = ("Persian Wikipedia, «تریلیون» (knowledge/wiki/audits/numtag/follow-up-prs/scale-names/sources/fa-wp-trilyun.wikitext): "
            + quote(SCALE_NAMES / "fa-wp-trilyun.wikitext", "۱٬۰۰۰٬۰۰۰٬۰۰۰٬۰۰۰، یعنی یک میلیون میلیون یا 10¹² (ده تا توان دوازدهم)، همان‌طور که در مقیاس کوتاه تعریف شده‌است")
            + "; Persian Wikipedia, «عدد» (" + SOURCES + "fawiki-عدد.txt): " + quote(WIKI / "fawiki-عدد.txt", "(۱ تریلیون = ۱۰ ۱۲ = ۱٬۰۰۰٬۰۰۰٬۰۰۰٬۰۰۰)")
            + ". Both «هزار میلیارد» (CLDR) and «تریلیون» name 10^12 in print; the CLDR spell-out rule is the first form and «تریلیون» is a variant. "
            "the same article also prints, for the long definition of «تریلیون» and «میلیارد» elsewhere: "
            + quote(SCALE_NAMES / "fa-wp-trilyun.wikitext", "10¹² (ده به توان دوازده)")
            + "; fa.wiktionary «تریلیون» cites Moin for 10^18, the long-scale sense, which the lexicon reads with scale=long")
SILVER_CARD = ("SILVER: no saved text prints «هزار میلیارد» or «یک هزار»; the CLDR rules give them. No saved text prints a count before "
               "«کادریلیون» («یک کادریلیون», «دو کادریلیون»); the count follows the printed «میلیون» and «تریلیون» with a count, and the "
               "«کادریلیون» spelling is printed only for 10^15; " + AMBIGUOUS)
SILVER_ORD = ("SILVER: no saved text prints the hundreds «دویستم», «سیصدم», «پانصدم», «ششصدم», «هفتصدم», «هشتصدم», «نهصدم», "
              "«هزارمین», or the -مین form of «چهارم», «هفتم», «هشتم», «یازدهم», «دوازدهم», «سیزدهم», «پانزدهم», «شانزدهم», «هفدهم», "
              "«هجدهم», «نوزدهم», «بیستم», «چهلم», «هشتادم», «چهارصدم»; each follows the printed pattern. «پنجاه‌ام» with a "
              "half-space is no spelling of the writer, which writes «پنجاهم»")
ORD_RANGE = ("The ordinal of a round thousand with a count above 1 ends in «هزارمین»: «دو هزارم» is the fraction 2/1000 (the reader reads it "
             "so, numtag issue {THOUSAND}), while «دو هزارمین» and «دو میلیونم» read as the ordinal. «اولین» is no spelling of the writer: the "
             "reader does not read it (numtag issue {FIRST}). SILVER: no saved text prints an ordinal of a round thousand, a million or a "
             "milliard; each follows the printed pattern of the cardinal and the suffix, and «میلیاردم», «میلیاردمین» and «میلیونمین» "
             "follow «میلیونم» (en.wiktionary «میلیونم»). SILVER: no saved text prints «کادریلیونم» or «کادریلیونمین»; they follow «میلیونم»")
ZERO = ("Persian Wikipedia, «صفر» (" + PAPERS + "fawiki_sefr_zero.html): "
        + page_quote(VAULT / "fawiki_sefr_zero.html", "اصلی صفر ترتیبی صفرمین") + ". No dictionary prints «صفرم» (abadis.ir finds no "
        "entry); the -م form is the pattern of the other ordinals (en.wiktionary «ـم»: \"-th ; creates ordinal numbers\"), so it is a variant")
DECIMAL = (cldr("x.x: << ممیز >>;") + ": the first form is the decimal word «ممیز», then each decimal digit. "
           + fawiki("هر رقم سمت راست ممیز دارای ارزش مکانی") + ". Gama, «ارزش مکانی اعداد اعشاری» (" + PAPERS + "gama_3401_arzesh_makani_ashari.html): "
           + page_quote(VAULT / "gama_3401_arzesh_makani_ashari.html", "پنج ممیز هفتاد و چهار") + "; "
           + page_quote(VAULT / "gama_3401_arzesh_makani_ashari.html", "با توجه به ارزش مکانی، به صورت صحیح\u200cتر \"پنج و هفتاد و چهار صدم\" خواند")
           + "; the same page reads 12.345 as a sum: "
           + page_quote(VAULT / "gama_3401_arzesh_makani_ashari.html", "دوازده و سه\u200cدهم و چهارصدم و پنج\u200cهزارم است")
           + ". Faradars, «اعداد اعشاری» (" + PAPERS + "faradars_adad_ashari.html): "
           + page_quote(VAULT / "faradars_adad_ashari.html", "این عدد را به صورت «دو و سی\u200cوپنج صدم» می\u200cخوانیم")
           + ". The variant reads the whole part, «و», the decimals as one number and the part word, as these two pages do for two places; "
           "the pages write «سی\u200cوپنج» joined, the writer writes spaces (numtag issue {JOINED}). The variant is left out where it would not "
           "read back: for more than 3 decimals, and where the whole part ends in a ten from 20 to 90 and the numerator is below 10, or in a "
           "round hundred and the numerator is below 100, because «و» then joins the numerator to the whole part («بیست و پنج دهم» reads as 2.5); "
           "and where the numerator is 100 to 900 in whole hundreds over «هزارم» and the whole part is 0 or ends in a million, because «صد هزارم» is the "
           "ordinal 100000th. The part word of 10 to 1000 is the ordinal of the power. A half is «نیم» and «و نیم» ("
           + mace("p. 174", "do sal o nim two and a half years") + "), given as variants below one million: after a scale word the reader reads «میلیون و نیم» as 1.5 million. "
           "The Gama sum above prints a one-place part word after «و» («سه\u200cدهم»). SILVER: no saved text prints a three-place numerator "
           "as one number («پانصد و شصت و هشت هزارم»; Gama prints the sum of three fractions); the pages above print two places")
SCIENTIFIC = ("Persian Wikipedia, «نماد علمی» (" + PAPERS + "fawiki_nemad_elmi.html): "
              + page_quote(VAULT / "fawiki_nemad_elmi.html", "(آ ضربدر ۱۰ به توان ب) نوشته می\u200cشوند")
              + ": the words are «ضربدر», the base and «به توان»; the writer says the base as the word «ده», as Persian Wikipedia, «تریلیون» does: "
              + quote(SCALE_NAMES / "fa-wp-trilyun.wikitext", "10¹² (ده به توان دوازده)")
              + ". The page «نماد علمی» prints the base as the digits «۱۰». The reader does not read the exponent phrase, so a "
              "scientific spelling reads back as separate numbers")
FRACTION = (acad("p. 66", "اعداد کسری :اجزای اعداد کسری با نیمفاصله /بیفاصله نوشته میشود", "یکچهارم ،دوپنجم ،چهارششم ،هفتدهم") + "; "
            + mace("p. 174", "Ordinal numbers (9/3 above) from", "do sal o nim two and a half years") + "; "
            + fawiki("یک‌دوم برابر ۰٫۵، یک‌پنجم برابر ۰٫۲، یک‌دهم برابر ۰٫۱ و یک‌پنجاهم برابر ۰٫۰۲ است")
            + ". The part word is the ordinal and the count is the cardinal: «سه چهارم». The Academy writes them joined; "
            "the reader does not read the joined form (numtag issue {JOINED}), so the writer writes a space. 1/2 is «نیم», and a "
            "rest of 1/2 is «و نیم» («یک و نیم»)")
PART_NOTE = ("The fa writer has a part word for the denominators 2 to 10, 100 and 1000, the denominators that the reader reads as a part. "
             "Persian has more («پنجاهم»: fawiki «یک‌پنجاهم»), but the reader reads no other, so the writer has no rule for any other "
             "denominator and raises UnsupportedFormError. The writer has no rule for the count 0: «صفر سوم» does not read back (numtag issue {ZERO})")

UNITS = ("صفر", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه")
TEENS_W = ("ده", "یازده", "دوازده", "سیزده", "چهارده", "پانزده", "شانزده", "هفده", "هجده", "نوزده")
TENS = ("بیست", "سی", "چهل", "پنجاه", "شصت", "هفتاد", "هشتاد", "نود")
HUNDREDS = ("صد", "دویست", "سیصد", "چهارصد", "پانصد", "ششصد", "هفتصد", "هشتصد", "نهصد")
SCALES = [(6, "میلیون"), (9, "میلیارد"), (12, "هزار میلیارد"), (15, "کادریلیون")]
ISSUES = {"JOINED": "780", "BIG": "777", "THOUSAND": "776", "FIRST": "779", "ZERO": "778"}


def fill(text: str) -> str:
    for key, number in ISSUES.items():
        text = text.replace("{" + key + "}", "#" + number)
    return text


def R(value, text, source=None):
    rule = {"value": str(value), "text": text + ";"}
    if source:
        rule["source"] = fill(source)
    return rule


def cardinal(counted, trillion=False):
    rules = [R("-x", "منفی →→", NEGATIVE)]
    rules += [R(i, w, COMPOUND if i == 1 else None) for i, w in enumerate(UNITS)]
    rules += [R(10 + i, w, TEENS if i == 5 else None) for i, w in enumerate(TEENS_W)]
    rules += [R(20 + 10 * i, w + "[ و →→]") for i, w in enumerate(TENS)]
    for i, w in enumerate(HUNDREDS):
        text = ("یکصد" if counted and i == 0 else w) + "[ و →→]"
        rules.append(R(100 * (i + 1), text, (ONE if counted else HUNDREDS_SRC) if i == 0 else None))
    rules += [R(1000, ("←← " if counted else "") + "هزار[ و →→]", ONE if counted else None), R(2000, "←← هزار[ و →→]", APART)]
    rules += [R(10 ** e, f"←← {'تریلیون' if trillion and e == 12 else w}[ و →→]",
                SCALE if e == 6 else TRILLION if trillion and e == 12 else QUADRILLION if e == 15 else None) for e, w in SCALES]
    return "cardinal-trillion" if trillion else "cardinal-one" if counted else "cardinal", rules


def ordinal(name, suffix, rest=False):
    """The ordinal rule set. After a joiner (``rest``), a scale ordinal keeps the count of one: the reader reads
    «یک میلیارد و میلیونم» as 10^15, and «یک میلیارد و یک میلیونم» as 1001000000."""
    tail = f"→%{name}-rest→"
    one = "یک " if rest else ""
    rules = [R(0, "صفر" + suffix, ZERO), R(1, "یک" + suffix, ORDINAL), R(2, "دو" + suffix), R(3, "سو" + suffix)]
    rules += [R(i, UNITS[i] + suffix) for i in range(4, 10)]
    rules += [R(10 + i, w + suffix) for i, w in enumerate(TEENS_W)]
    for i, w in enumerate(TENS):
        end = (Z + "ا" + suffix) if w == "سی" else suffix
        rules.append(R(20 + 10 * i, f"[{w} و {tail}|{w}{end}]"))
    rules += [R(100 * (i + 1), f"[{w} و {tail}|{w}{suffix}]") for i, w in enumerate(HUNDREDS)]
    rules += [R(1000, f"[هزار و {tail}|هزار{suffix}]"), R(2000, f"←%cardinal← [هزار و {tail}|هزارمین]")]
    for exponent, word in SCALES:
        rules += [R(10 ** exponent, f"[یک {word} و {tail}|{one}{word}{suffix}]"),
                  R(2 * 10 ** exponent, f"←%cardinal← [{word} و {tail}|{word}{suffix}]")]
    return name + ("-rest" if rest else ""), rules


def first():
    return "ordinal-first", [R(0, "=%ordinal-min="), R(1, "اول"), R(2, "=%ordinal=")]


PART = (*range(2, 11), 100, 1000)
DECIMAL_PART = ((10, "=%ordinal="), (100, "=%ordinal="), (1000, "=%ordinal="), (10 ** 4, "ده هزارم"), (10 ** 5, "صد هزارم"),
                (10 ** 6, "میلیونم"), (10 ** 7, "=%no-part="))


def decimal_part():
    return "decimal-part", [R(value, text) for value, text in DECIMAL_PART]


def part():
    rules = [R(v, "=%ordinal=") for v in PART] + [R(g, "=%no-part=") for g in (0, 11, 101, 1001)]
    return "part", sorted(rules, key=lambda rule: int(rule["value"]))


sets = [cardinal(False), cardinal(True), cardinal(False, True), first(),
        ordinal("ordinal", "م"), ordinal("ordinal", "م", True), ordinal("ordinal-min", "مین"), ordinal("ordinal-min", "مین", True),
        part(), decimal_part(), ("no-part", [])]


def ruleset_source(name):
    if name == "no-part":
        return fill("A rule set with no rule: a denominator that has no word raises. " + PART_NOTE)
    if name == "part":
        return fill(FRACTION + ". " + PART_NOTE)
    if name == "decimal-part":
        return fill(DECIMAL)
    if name.startswith("ordinal"):
        return fill(ORDINAL + ". " + SILVER_ORD + ". " + ORD_RANGE)
    return fill(COMPOUND + ". " + HUNDREDS_SRC + ". " + TEENS + ". " + SILVER_CARD + ". " + SCALE + ". " + APART
                + (". " + ONE if name.endswith("one") else ""))


block = {
    "source": fill(COMPOUND + "; " + CLDR),
    "rulesets": {name: {"source": ruleset_source(name), "rules": rules} for name, rules in sets},
    "forms": {
        "cardinal": {"variants": [{"ruleset": "cardinal", "reason": "standard"},
                                  {"ruleset": "cardinal-one", "reason": "variant_spelling", "source": fill(ONE)},
                                  {"ruleset": "cardinal-trillion", "reason": "variant_spelling", "source": fill(TRILLION)}],
                     "maximum": "9" * 18},
        "ordinal": {"variants": [{"ruleset": "ordinal-first", "reason": "standard"},
                                 {"ruleset": "ordinal", "reason": "variant_spelling", "source": fill(ORDINAL)},
                                 {"ruleset": "ordinal-min", "reason": "variant_spelling", "source": fill(ORDINAL)}],
                    "minimum": "0", "maximum": "9" * 18},
    },
    "decimal": {"word": "ممیز", "places": 3, "read": "digits", "variant_read": ["fraction"],
                "by_case": {"nominative": {"numerator": "cardinal", "one": "decimal-part", "other": "decimal-part", "whole": {"zero": "", "one": "و", "other": "و"}}},
                "fraction_limit": {"places": 3, "unless": [{"whole": "[2-9]0$", "numerator_below": "10"},
                                                           {"whole": "[1-9]00$", "numerator_below": "100"},
                                                           {"whole": "^0$|0{6}$", "numerator": "^[1-9]00$"}]},
                "source": fill(DECIMAL)},
    "scientific": {"times": "ضربدر ده به توان", "source": fill(SCIENTIFIC)},
    "fraction": {"mixed": False, "limit": 10, "single": "یک {denominator}", "named": {}, "words": {"1/2": "نیم"},
                 "mixed_words": {"1/2": "{whole} و نیم"}, "mixed_words_below": "1" + "0" * 6, "denominator": "{cardinal}",
                 "by_count": [{"count": r"\d+", "ruleset": "part"}], "source": fill(FRACTION + ". " + PART_NOTE)},
}
splice(LEXICON, block, check="--check" in sys.argv)
