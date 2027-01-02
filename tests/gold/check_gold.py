"""Check every gold file against the format in README.md.

Run: python tests/gold/check_gold.py [file.jsonl ...]
It prints "<file>: N in, N out" per file and exits non-zero when a row fails.
"""
import json
import re
import sys
import unicodedata
from fractions import Fraction
from math import gcd
from pathlib import Path

from numtag import is_canonical_value
from numtag.lexicon import load

GOLD_DIR = Path(__file__).parent
KINDS = {"cardinal", "ordinal", "fraction", "decimal"}
ROW_KEYS = {"text", "mentions", "source"}
MENTION_KEYS = {"start", "end", "value", "kind"}
OPTIONAL_MENTION_KEYS = {"low_confidence", "number_scale", "reasons"}
REASONS = {"article", "homograph"}
SCALES = {"long", "short"}
WHOLE = re.compile(r"-?[0-9]+")
#: the marks that make a value a decimal, per gold file: a digit mark or a word
UNSPACED = {"zh", "ja", "th"}
DECIMAL_MARKS = {"pt-PT": (",", "vírgula", "virgula"), "pt-BR": (",", "vírgula", "virgula"),
                 "en": (".", "point"), "de": (",", "komma"), "nl": (",", "komma"), "fy": (",", "komma"),
                 "da": (",", "komma"), "sv": (",", "komma"), "nb": (",", "komma"), "nn": (",", "komma"),
                 "fi": (",", "pilkku"), "et": (",", "koma"), "hu": (",", "egész"),
                 "tr": (",", "virgül"), "az": (",", "tam", "vergül"),
                 "el": (",", "κόμμα"), "zh": (".", "点", "點"), "th": (".", "จุด"), "ja": (".", "点"), "ko": (".", "점"), "vi": (",", "phẩy"), "lb": (",", "komma"), "ar": (".", "٫", "فاصلة", "فاصل"), "he": (".", "נקודה"),
                 "fa": (".", "٫", "ممیز"), "kab": (",",),
                 "ru": (",", "запятая"), "uk": (",", "кома"), "be": (",", "коска"), "mk": (",", "запирка", "кома"),
                 "bg": (",", "цяло", "цели", "запетая"), "pl": (",", "przecinek"),
                 "cs": (",",), "sk": (",", "celá", "celé", "celých", "čiarka"),
                 "sl": (",", "cela", "celi", "cele", "celih", "vejica"), "hr": (",", "zarez", "cijela", "cijelih", "cijele"),
                 "sr": (",", "zarez", "koma"),
                 "fr-FR": (",", "virgule"), "fr-BE": (",", "virgule"), "fr-CH": (",", "virgule"),
                 "it": (",", "virgola"), "ro": (",", "virgulă", "virgula"), "eu": (",", "koma"),
                 "id": (",", "koma", "titik"), "sq": (",", "presje"), "eo": (",", "komo"), "hi": (".", "दशमलव"), "ne": (".", "दशमलव"),
                 "ms": (".", "perpuluhan"),
                 "es": (",", "coma", "punto"), "gl": (",", "coma"), "ca": (",", "coma"),
                 "ast": (",", "coma", "puntu"), "an": (",", "coma"), "oc": (",", "virgula"),
                 "mwl": (",", "bírgula", "birgula", "ponto"),
                 "lt": (",", "kablelis"), "lv": (",", "komats"), "sw": (".", "nukta"),
                 "mt": (".", "punt"),
                 # CLDR 49.0.0 bn numbers.json: decimal "."; CLDR rbnf bn.xml: "x.x: << দশমিক >>;"
                 "bn": (".", "দশমিক"),
                 # CLDR has no mwr locale, so mwr takes the "." of hi; Lalas, Rājasthānī Sabad Kos: "दसमलव";
                 # दशमलव is the Hindi word
                 "mwr": (".", "दशमलव", "दसमलव")}
#: The words after the whole part that stand before a decimal and also before a common fraction, and the last words that
#: make the number a decimal: a power of ten. In Czech the power of ten can be left out.
#: cs: Internetová jazyková příručka: "nula/žádná celá pět (desetin)", and the denominators of cs.json.
#: gl: Xunta, Matemáticas, unidade 8, sec. 1.1: "dezaseis unidades e setecentas vinte e cinco milésimas"; RAG, Normas,
#: 16.4 Partitivos: "centésimo, -a", "milésimo, -a", "millonésimo, -a".
#: pl: the denominators of pl.json, which are the ordinals of CLDR rbnf pl.xml.
#: ru: Rozental (1985), § 45, item 3: "три целых и шесть седьмых"; CLDR rbnf ru.xml, and the denominators of ru.json.
#: be: verbum.by, "цэлы": "Лік, які складаецца з адзінак", and the denominators of be.json.
#: uk: CLDR rbnf uk.xml: "$(cardinal,one{ціла}other{цілих})$ >%%fractions-feminine>", and the denominators of uk.json.
WHOLE_PART = {
    "be": ({"цэлых", "цэлая", "цэлай", "цэлыя"}, r"(дзясят|сот|(дзесяці|ста)?(тысяч|(мі|бі|тры)ль(ён|ярд))н)(ая|ай|ую|ыя|ых|ым|ымі)"),
    "cs": ({"celá", "celé", "celých"}, r"(deset|set|(deseti|sta)?(tisíc|miliont|miliardt))in(a|ě|u|ou|y|ám|ách|ami)?"
                                       r"|(?!\w+in(a|ě|u|ou|y|ám|ách|ami)?$|půl$|čtvrt[ěií]?$)\w+"),
    "gl": ({"unidade", "unidades"}, r"(décim|centésim|(dez|cen)?(mil|(mi|bi|tri)llon)ésim)[oa]s?"),
    "pl": ({"całych", "cała", "całe"}, r"(dziesiąt|setn|(dziesięcio|stu)?(tysięczn|(mili|bili)onow|miliardow))(a|e|ej|ą|ych|ym|ymi)"),
    "ru": ({"целых", "целая", "целой"}, r"(десят|сот|(десяти|сто)?(тысяч|(м|б|тр|квадр)илли(он|ард))н)(ая|ой|ую|ые|ых|ым|ыми)"),
    "uk": ({"цілих", "ціла", "цілої"}, r"(десят|сот|(десяти|сто)?(тисяч|(мі|бі|три|квадри)ль(йон|ярд))н)(а|ої|у|ій|ою|і|их|им|ими)")}


def _is_edge_noise(ch: str) -> bool:
    return ch.isspace() or unicodedata.category(ch)[0] in "PSZ"


def _same_run(a: str, b: str) -> bool:
    return a.isalpha() and b.isalpha() or a.isdigit() and b.isdigit()


def _has_finite_decimal(denominator: int) -> bool:
    for p in (2, 5):
        while denominator % p == 0:
            denominator //= p
    return denominator == 1


#: the one-letter prefixes written joined to the next word
PREFIXES = {"ar": "وفبلك", "he": "והבלמכש"}


def _is_lexicon_word(text: str, start: int, lang: str) -> bool:
    """The whole word from ``start`` is a word of the lexicon: "واحد" is not "و" and "احد"."""
    end = start + 1
    while end < len(text) and _same_run(text[end - 1], text[end]):
        end += 1
    lexicon = load(lang)
    return lexicon.script.fold(text[start:end]) in lexicon.number_words


def _has_decimal_mark(span: str, lang: str) -> bool:
    # \w leaves out the vowel signs of Bengali and Devanagari, so a word is what stands between the marks
    words = re.findall(r"[^\s.,٫'’\u200c-]+|[.,٫]", span.lower())
    if any(mark in words for mark in DECIMAL_MARKS[lang]):
        return True
    whole_part, power_of_ten = WHOLE_PART.get(lang, ((), ""))
    return any(word in words for word in whole_part) and bool(re.fullmatch(power_of_ten, words[-1]))


def check_value(value, kind) -> None:
    assert isinstance(value, str) and is_canonical_value(value), f"value {value!r} is not canonical"
    assert kind in KINDS, f"kind {kind!r} is not one of {sorted(KINDS)}"
    whole = bool(WHOLE.fullmatch(value))
    if kind in ("cardinal", "ordinal"):
        assert whole, f"a {kind} has a whole value, not {value!r}"
    else:
        assert not whole, f"a {kind} value {value!r} is whole, so its kind is cardinal"
    if kind == "decimal":
        assert "." in value, f"a decimal value is written with a point, not {value!r}"
    if "/" in value:
        num, den = (abs(int(part)) for part in value.split("/"))
        assert gcd(num, den) == 1, f"fraction {value!r} is not in lowest terms"
        assert not _has_finite_decimal(den), f"fraction {value!r} has a finite decimal form, {Fraction(value)}"


def check_row(row, lang: str = "") -> None:
    """Raise AssertionError when one parsed row breaks the format."""
    assert isinstance(row, dict), "a row is a JSON object"
    assert set(row) == ROW_KEYS, f"row keys {sorted(row)} are not {sorted(ROW_KEYS)}"
    text, mentions, source = row["text"], row["mentions"], row["source"]
    assert isinstance(text, str) and text.strip(), "text is a non-empty string"
    assert isinstance(source, str) and source.strip(), "source is a non-empty string"
    assert isinstance(mentions, list), "mentions is a list"
    previous_end = 0
    for m in mentions:
        assert isinstance(m, dict), "a mention is a JSON object"
        keys = set(m)
        assert MENTION_KEYS <= keys <= MENTION_KEYS | OPTIONAL_MENTION_KEYS, f"mention keys {sorted(keys)}"
        start, end = m["start"], m["end"]
        assert type(start) is int and type(end) is int, "start and end are integers"
        assert 0 <= start < end <= len(text), f"span ({start}, {end}) does not fit the text"
        assert start >= previous_end, f"mention at {start} overlaps or precedes the one ending at {previous_end}"
        previous_end = end
        span = text[start:end]
        first = span[0]
        if first in "-−" and m["value"].startswith("-") and len(span) > 1:
            first = span[1]
        assert not _is_edge_noise(first), f"span {span!r} starts with space, punctuation or a symbol"
        assert not _is_edge_noise(span[-1]), f"span {span!r} ends with space, punctuation or a symbol"
        # a unit may touch digits ("3,5kg"); a letter run or a digit run may not go on,
        # except in scripts that write no spaces between words
        unspaced = lang in UNSPACED and not span[0].isdigit()
        unspaced_end = lang in UNSPACED and not span[-1].isdigit()
        # a one-letter prefix that the language writes joined to the word stands before a span
        prefixed = start and text[start - 1] in PREFIXES.get(lang, "") \
            and (start == 1 or not _same_run(text[start - 2], text[start - 1])) \
            and not _is_lexicon_word(text, start - 1, lang)
        assert unspaced or start == 0 or prefixed or not _same_run(text[start - 1], span[0]), \
            f"span {span!r} starts inside a word"
        assert unspaced_end or end == len(text) or not _same_run(span[-1], text[end]), f"span {span!r} ends inside a word"
        assert not (span[-1].isdigit() and text[end:end + 1] in (",", ".")
                    and text[end + 1:end + 2].isdigit()), f"span {span!r} stops before a digit mark"
        assert not (span[0].isdigit() and start >= 2 and text[start - 1] in (",", ".")
                    and text[start - 2].isdigit()), f"span {span!r} starts after a digit mark"
        check_value(m["value"], m["kind"])
        if lang in DECIMAL_MARKS and m["kind"] in ("decimal", "fraction"):
            assert _has_decimal_mark(span, lang) == (m["kind"] == "decimal"), \
                f"span {span!r} is {m['kind']}, but a decimal is exactly the kind with a decimal mark"
        if "low_confidence" in m:
            assert m["low_confidence"] is True, "low_confidence is present only as true"
        if "reasons" in m or "low_confidence" in m:
            assert m.get("low_confidence") is True and "reasons" in m, "low_confidence and reasons go together"
            assert isinstance(m["reasons"], list) and m["reasons"] and set(m["reasons"]) <= REASONS, \
                f"reasons {m['reasons']!r} is not a non-empty list from {sorted(REASONS)}"
        if "number_scale" in m:
            assert m["number_scale"] in SCALES, f"number_scale {m['number_scale']!r} is not one of {sorted(SCALES)}"


def check_file(path: Path) -> tuple[int, list[str]]:
    """Return the number of lines read and one message per failing line."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if path.stem not in DECIMAL_MARKS:
        return len(lines), [f"{path.name}: no decimal marks are known for {path.stem!r}; add them to DECIMAL_MARKS"]
    errors, seen = [], {}
    for number, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
            check_row(row, path.stem)
            assert row["text"] not in seen, f"text repeats line {seen.get(row['text'])}"
            seen[row["text"]] = number
        except (ValueError, AssertionError) as exc:
            errors.append(f"{path.name}:{number}: {exc}")
    return len(lines), errors


def main(paths: list[str]) -> int:
    files = [Path(p) for p in paths] or sorted(GOLD_DIR.glob("*.jsonl"))
    failed = False
    for path in files:
        n_in, errors = check_file(path)
        n_out = n_in - len(errors) if path.stem in DECIMAL_MARKS else 0
        print(f"{path.name}: {n_in} in, {n_out} out")
        for error in errors:
            print("  " + error)
        failed = failed or bool(errors)
    return 1 if failed or not files else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
