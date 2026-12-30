"""Split a text into words and digit strings, each with its character offsets."""
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from functools import cache, cached_property
from typing import TYPE_CHECKING

from numtag import digits

if TYPE_CHECKING:
    from numtag.lexicon import Lexicon

_LONE_MARK = re.compile(r"[.,][0-9]+")
# a run of full-width digits, and a "，" in it that could group three of them
_WIDE_RUN = re.compile(r"[０-９]+(?:[，．,.][０-９]+)*")
_WIDE_GROUP = re.compile(r"，[０-９]{3}(?![０-９])")
_EXPONENT = re.compile(r"[eE][+-]?[0-9]+(?![^\W_])")
_TRAILING_MARK = re.compile(r"\D+$")
_WORD = re.compile(r"[^\W\d_]+")
# A soft hyphen (U+00AD) inside a word marks where a line may break; it
# is no break in the word ("huszon\u00adöt").
SOFT_HYPHEN = "\u00ad"
_NEXT_WORD = re.compile(r"\.\s([^\W\d_]+)")
# a day and a month ("31.5"), and the period after them with no digit next
_DAY_MONTH = re.compile(r"(?:0?[1-9]|[12][0-9]|3[01])\.(?:0?[1-9]|1[0-2])")
_DAY_MONTH_END = re.compile(r"\.(?!\d)")
_PREVIOUS_WORD = re.compile(r"([^\W\d_]+)\s+$")
# the space groups before the last group of a number ("10 " in "10 000.")
_GROUPS_BEFORE = re.compile(r"(?<![\d.,])[1-9][0-9]{0,2}(?:\s[0-9]{3})*\s$")


# Apostrophes that a language may keep inside a word ("п'ять"); a word's
# lookup form writes each of them as "'", and the marks that people type for them too.
_APOSTROPHES = str.maketrans({"\u2019": "'", "\u02bc": "'"})
_TYPED_APOSTROPHES = _APOSTROPHES | str.maketrans({"`": "'", "\u00b4": "'"})


# The hyphen-minus and the minus sign that start a signed digit string.
SIGNS = "-\u2212"

# The characters of the Unicode category Sc, as a class of a pattern: "$", "£", "€".
CURRENCY_SIGNS = (r"$\u00a2-\u00a5\u058f\u060b\u07fe\u07ff\u09f2\u09f3\u09fb\u0af1\u0bf9\u0e3f\u17db"
                  r"\u20a0-\u20c0\ua838\ufdfc\ufe69\uff04\uffe0\uffe1\uffe5\uffe6\U00011fdd-\U00011fe0\U0001e2ff\U0001ecb0")

# A lone point starts a number after a currency sign, "$.50" or "$-.50", but not after a price: "5€.50". A comma there
# can stand between two prices: de "5 €,6 €".
_AFTER_CURRENCY = (rf"(?:(?<=[{CURRENCY_SIGNS}])(?<!\d[{CURRENCY_SIGNS}])"
                   rf"|(?<=[{CURRENCY_SIGNS}][{SIGNS}])(?<!\d[{CURRENCY_SIGNS}][{SIGNS}]))")

# The slash of a digit fraction, and the fraction slash of "1\u20442".
SLASHES = ("/", "\u2044")

#: The numerator and the denominator of each fraction character ("½", "⅔").
FRACTION_CHARACTERS = {chr(code): tuple(unicodedata.normalize("NFKC", chr(code)).split("\u2044"))
                       for code in (*range(0xBC, 0xBF), *range(0x2150, 0x215F))}


def fold(word: str) -> str:
    """The form a lexicon looks a word up by."""
    return word.casefold().translate(_TYPED_APOSTROPHES)


# Directional marks and embedding controls: no letter, so a script that sets
# them aside reads each as a space ("‏٣" is "٣").
_BIDI_SPACES = {ord(c): " " for c in "؜‎‏‪‫‬‭‮⁦⁧⁨⁩"}


@cache
def _combining_marks() -> str:
    """A character class body with every combining mark of the Basic Multilingual Plane."""
    ranges: list[list[int]] = []
    for code in range(0x300, 0x10000):
        if unicodedata.category(chr(code)).startswith("M"):
            if ranges and ranges[-1][1] == code - 1:
                ranges[-1][1] = code
            else:
                ranges.append([code, code])
    return "".join(f"{chr(a)}-{chr(b)}" if a != b else chr(a) for a, b in ranges)


@dataclass(frozen=True)
class Script:
    """How a language's script is read. The defaults read text as pt and en do."""
    # Combining marks (harakat, niqqud, tonos, dots below) belong to the word
    # they follow and are ignored when a word is looked up. With "unmarked",
    # only a word written with no mark at all is read without its marks: in
    # el "εκτός" (except) stays apart from "έκτος" (sixth), while "εικοσι"
    # typed without accents still reads as "είκοσι".
    fold_marks: bool | str = False
    # Marks that are part of a letter and stay when the other marks go: the
    # hamza of ar "أ", which sets "وأحد" (and eleven) apart from "واحد" (one).
    kept_marks: str = ""
    # Letters that read as another letter for lookup ("ي" as "ی" in fa).
    letter_folds: tuple[tuple[str, str], ...] = ()
    # Characters that stand inside a word: the zero-width non-joiner of fa.
    word_chars: str = ""
    # Bidi controls read as spaces.
    bidi_controls: bool = False
    # Native digits and digit marks, each with the ASCII digit or the
    # locale's own mark it reads as ("٣" as "3", "٫" as ".").
    native_digits: tuple[tuple[str, str], ...] = ()
    # A prefix glued to a number word that is the joiner ("و" in "وعشرون").
    joiner_prefixes: tuple[str, ...] = ()
    # A prefix glued to a number word that is no part of the number: an
    # article or a preposition ("ال" in "الثالث", "ב" in "בשלושה"). The longest stands first.
    clitic_prefixes: tuple[str, ...] = ()
    # The fewest letters a word keeps after a one-letter clitic prefix comes off.
    clitic_min_rest: int = 1

    def fold(self, word: str) -> str:
        """The lookup form of a word in a text."""
        return self._fold(word, strip=self.fold_marks is True)

    def lexicon_forms(self, word: str) -> set[str]:
        """The lookup forms of a lexicon word: with "unmarked", the word as
        written and the word without its marks."""
        return {self.fold(word), self._fold(word, strip=bool(self.fold_marks))}

    def _fold(self, word: str, strip: bool) -> str:
        word = word.casefold()
        if strip:
            word = "".join(c for c in unicodedata.normalize("NFD", word)
                           if c in self.kept_marks or not unicodedata.category(c).startswith("M"))
        if self.fold_marks:
            word = unicodedata.normalize("NFC", word)
        for old, new in self.letter_folds:
            word = word.replace(old, new)
        for char in self.word_chars:
            word = word.replace(char, "")
        return word

    @cached_property
    def digit_table(self) -> dict[int, str]:
        return {ord(native): ascii_ for native, ascii_ in self.native_digits}


DEFAULT_SCRIPT = Script()


def _silent_wide_run(run: re.Match) -> str:
    """Blank a full-width run that gives no number (structural): a grouped number or a
    list ("１，２３４"), a negative ("－５", but not the range "５－１０") or a percentage."""
    before, after = run.string[:run.start()], run.string[run.end():]
    signed = before.endswith(("－", "−", "-")) and not before[-2:-1].isdigit()
    if signed or after.startswith(("％", "%")) or _WIDE_GROUP.search(run[0]):
        return "、" * len(run[0])
    return run[0]


def token_pattern(lexicon: "Lexicon") -> re.Pattern:
    """The pattern of a digit string or a word. A digit string keeps its group and decimal marks ("1.000.000,5"). A
    minus sign or a lone mark belongs to it only at the start of a word ("-5",
    ".5" and "-.5", not "5-7" or "...5"), and a lone point after a currency sign
    too ("$.5"). The pattern takes digits of every script,
    so that a run with a digit the language does not read ("٣", "１２") is
    found whole and then dropped. A soft hyphen between letters stays in
    the word, and so does an apostrophe of ``word_apostrophes`` ("п'ять"). A group mark
    other than "." and "," ("1'234'567" in Switzerland) also stands between
    digits, before a group of exactly three, and so do the other forms of it
    in ``group_mark_forms`` ("1’234"). After any other run ("9'58", "2’3") the
    digits are two numbers. The modifier apostrophe (U+02BC) counts as a
    letter in Unicode; in a language with compounds it is an apostrophe that ends a word, as in
    "bintʼi un". A fraction character stands alone or behind digits, with its sign ("2½", "-½"). Behind a letter ("n½")
    it is a letter of the word, except in a text with no spaces and after a joiner prefix alone ("و½")."""
    script, group_mark, group_forms = lexicon.script, lexicon.group_mark, lexicon.group_mark_forms
    marks = ".," + "".join(re.escape(n) for n, a in script.native_digits if not a.isdigit())
    groups = "".join(map(re.escape, group_mark + group_forms))
    joins = SOFT_HYPHEN + "".join(re.escape(a) for a in sorted(lexicon.word_apostrophes))
    fractions = "".join(FRACTION_CHARACTERS)
    fraction = rf"(?:(?<![^\s(\[])[{SIGNS}])?[{fractions}]"
    letter = r"[^\W\d_ʼ]" if lexicon.compounds else r"[^\W\d_]"
    if lexicon.word_spaces:
        after = "".join(rf"|(?<=(?<!{letter}){re.escape(prefix)})" for prefix in script.joiner_prefixes)
        fraction = rf"(?:(?<!{letter}){after}){fraction}"
    else:
        letter = rf"[^\W\d_{fractions}]"
    if script.fold_marks or script.word_chars:
        inner = (_combining_marks() if script.fold_marks else "") + re.escape(script.word_chars)
        word = rf"{letter}(?:{letter}|[{inner}]|[{joins}]{letter})*"
    else:
        word = rf"{letter}+(?:[{joins}]{letter}+)*"
    if script.joiner_prefixes:
        word = rf"(?:{'|'.join(map(re.escape, script.joiner_prefixes))})(?=[{fractions}])|{word}"
    if group_mark.isspace():
        # a space joins a group of three digits, or a group that no slash
        # and digit follow: "5 1/2" is 5 and 1/2, not "5 1" and 2
        joined = rf"[{marks}]\d+|{re.escape(group_mark)}(?:\d{{3}}(?!\d)|\d+(?!\d|[{''.join(SLASHES)}]\d))"
    else:
        joined = rf"[{marks}]\d+" if group_mark in ".," else rf"[{marks}]\d+|[{groups}]\d{{3}}(?!\d)"
    run = r"\d+"
    if group_forms:
        # another form of the mark joins only groups of three after one to three digits: "1’234", not "9’58" or a list,
        # "5،7،100"
        zeros = "0" + "".join(n for n, a in script.native_digits if a == "0")
        run = rf"(?:(?<!\d[{groups}])[^\D{zeros}]\d{{0,2}}(?:[{groups}]\d{{3}})+(?!\d)|\d+)"
    return re.compile(rf"(?P<digits>(?:(?<![^\s(\[])(?:[{SIGNS}][{marks}]?|[{marks}])|{_AFTER_CURRENCY}\.)?{run}(?:{joined})*)"
                      rf"|(?P<fraction>{fraction})|(?P<word>{word})")


@cache
def _ascii_digits(group_mark: str = ".") -> re.Pattern:
    """A digit string in 0-9 with its marks, and the group mark between digits."""
    inner = ".," + (re.escape(group_mark) if group_mark not in ".," else "")
    return re.compile(rf"(?:[{SIGNS}][.,]?|[.,])?[0-9]+(?:[{inner}][0-9]+)*")


@dataclass(frozen=True)
class Token:
    text: str
    start: int
    end: int
    is_digits: bool
    # Text between the previous token and this one.
    gap: str = ""
    # Ordinal suffix glued to a digit string ("º" in "1.º", "st" in "21st").
    suffix: str = ""
    # The lookup form when it is not the case-folded text: the folded word
    # without its clitic prefix, or a digit string in ASCII digits.
    key: str | None = field(default=None, compare=False)
    # Glued to the previous token: the word after a joiner prefix.
    attached: bool = False
    # Read without a clitic prefix: a preposition or an article opens a
    # number and never stands inside one ("خمسة بالمائة" is two numbers).
    clitic: bool = False
    # The clitic prefix that was read off, in lookup form, also after a joiner prefix.
    prefix: str = ""
    # A part of a compound word after its first part, with no space before
    # it ("kymmentä" in "kaksikymmentä", "zwanzig" in "einundzwanzig").
    glued: bool = False
    # The lower-case form where the language folds case in its own way.
    folded: str = ""
    # A digit string next to a percent or currency sign.
    measured: bool = False
    # The side of the percent or currency sign that belongs to a digit string: "before", "after" or "" for none.
    sign: str = ""
    # A digit string that a period makes an ordinal ("3" in "am 3. Mai").
    period_ordinal: bool = False
    # A piece of a word that the tokenizer split ("venti" and "tré" in
    # "ventitré"): a lexicon entry marked as a part reads only here.
    part: bool = False
    # A hyphenated noun, which gives no token, stands next to this token
    # with only a space between: "guarda-chuva" after "um".
    noun_before: bool = False
    noun_after: bool = False

    @cached_property
    def norm(self) -> str:
        if self.key is not None:
            return self.key
        return self.folded or fold(self.text)

    @cached_property
    def is_fraction(self) -> bool:
        """A fraction character, with or without its sign: "½"."""
        return self.text.lstrip(SIGNS) in FRACTION_CHARACTERS

    @property
    def latin(self) -> str:
        """A digit string in ASCII digits and the locale's marks."""
        return self.text if self.key is None else self.key

    @property
    def digits(self) -> str:
        """A digit string without its ordinal suffix and the mark before it."""
        latin = self.latin
        if not self.suffix or not latin.endswith(self.suffix):
            return latin
        return _TRAILING_MARK.sub("", latin[:len(latin) - len(self.suffix)])

    def links_to_previous(self) -> bool:
        """True when this token can continue a number that the previous
        token is part of: only a space or a hyphen lies between them, or the
        token is glued to a joiner prefix or to the part of a compound word
        before it. A word with a clitic prefix and no joiner prefix links to
        nothing before it."""
        if self.attached or self.glued:
            return True
        return not self.clitic and (self.gap == "-" or (self.gap != "" and self.gap.isspace()))


def tokenize(text: str, lexicon: "Lexicon") -> list[Token]:
    """The words and digit strings of ``text``; punctuation only shows in gaps."""
    script = lexicon.script
    scan = text.translate(_BIDI_SPACES) if script.bidi_controls else text
    tokens = _words_and_digits(text, _WIDE_RUN.sub(_silent_wide_run, scan), lexicon)
    if lexicon.compounds:
        tokens = _join_compounds(text, tokens, lexicon.compounds)
    if not lexicon.word_spaces:
        tokens = _split_unspaced(tokens, lexicon)
    if script.joiner_prefixes or script.clitic_prefixes:
        tokens = _split_prefixes(tokens, lexicon)
    if lexicon.phrases:
        tokens = _merge_phrases(text, tokens, lexicon.phrases)
    tokens = _drop_compound_nouns(text, _note_quoted_nouns(tokens, lexicon), lexicon)
    return _link_apostrophes(_note_elisions(tokens), lexicon)


def _words_and_digits(text: str, scan: str, lexicon: "Lexicon") -> list[Token]:
    """The tokens of ``scan``, which is ``text`` with a space or a mark in the place of each character that is not read.

    These give no token, so the words around them do not link: an abbreviation ("dez." in "3 dez. 2025"), a digit string
    with a digit that the script does not read or glued to the end of a word ("mp3"), a number in E notation, and a case
    ending glued to digits ("5-öt", "5'te")."""
    tokens: list[Token] = []
    read = 0  # the end of the last token, or of the characters read after it that give none
    matches = list(lexicon.token_pattern.finditer(scan))
    for index, match in enumerate(matches):
        start, end = match.span()
        if start < read:  # the suffix or the exponent of the digits before it
            continue
        previous = tokens[-1] if tokens else None
        if match.lastgroup == "digits":
            token, read = _digit_token(text, scan, matches, index, read, previous, lexicon)
            if token:
                tokens.append(token)
        elif match.lastgroup == "fraction":
            tokens.append(Token(text[start:end], start, end, False, scan[read:start]))
            read = end
        elif previous and previous.is_digits and not previous.suffix and scan[read:start] == "-" \
                and match.group().casefold() in lexicon.digit_endings:
            if index + 1 < len(matches) and matches[index + 1].lastgroup != "digits":
                read = end  # "30-stu tysięcy" is 30 thousand, and "5-ciu 200" is two numbers
        elif previous and (previous.is_digits or previous.is_fraction) and not previous.suffix and (
                scale := _short_scale(text, match, tokens, scan[read:start], lexicon)):
            tokens.append(scale)
            read = min(end, scale.end)  # the crowns stay in the gap: sv "2 tkr två gånger"
        elif previous and previous.is_digits and not previous.suffix and read == start and not lexicon.digit_scale_words \
                and (scale := _full_scale(text, start, end, previous, lexicon)):
            tokens.append(scale)
            read = end
        elif match.group().casefold() not in lexicon.abbreviations or not _abbreviated(scan, end):
            gap = scan[read:start]
            if previous and (previous.is_digits or previous.is_fraction) and not previous.suffix and previous.end == read \
                    and gap in lexicon.digit_suffix_marks:
                if gap == "" and (scales := _digit_scales(match, lexicon)):
                    tokens += scales
                    read = scales[-1].end
            else:
                tokens += _word_tokens(text, start, end, gap, previous, lexicon)
                read = end
    return tokens


def _digit_token(text: str, scan: str, matches: list[re.Match], index: int, read: int, previous: Token | None,
                 lexicon: "Lexicon") -> tuple[Token | None, int]:
    """The token of a digit string, with its ordinal suffix, or None where the digits are no number; and the end of the
    characters that are read."""
    run = matches[index].group()
    start, end = matches[index].span()
    latin = _latin_digits(run, lexicon)
    if latin is None:
        return None, read
    unsigned = latin.lstrip(SIGNS)
    if unsigned[0] in ".," and not (unsigned[0] in lexicon.lone_decimal_marks and _LONE_MARK.fullmatch(unsigned)):
        cut = len(latin) - len(unsigned) + 1
        start += cut
        latin = latin[cut:]
    gap = scan[read:start]
    glued = previous is not None and gap == "" and not previous.is_digits
    if glued and not _links_digits(previous, lexicon):
        return None, end
    if exponent := _EXPONENT.match(scan, end):
        return None, exponent.end()  # "1e5" and "2.5e-3" are numbers in E notation, no 1 and no 1st
    counts = _is_count_ending(scan, matches, index, latin, lexicon)
    suffix = "" if counts else _ordinal_suffix(scan, matches, index, latin, lexicon)
    if suffix:
        suffix_end = matches[index + 1].end()
        latin += text[end:suffix_end]
        end = suffix_end
    elif lexicon.dot_ordinal and _dot_ordinal(text, end, lexicon.date_months):
        suffix = "."  # the period stays outside the span, as punctuation
    period = not suffix and (
        lexicon.period_ordinals and run.isdigit() and _period_ordinal(text, start, end, lexicon)
        or lexicon.decimal_mark != "." and _DAY_MONTH.fullmatch(latin) is not None
        and _DAY_MONTH_END.match(text, end) is not None)
    word = text[start:end]
    token = Token(word, start, end, True, gap, suffix, attached=glued, period_ordinal=period,
                  key=None if latin == word and lexicon.script == DEFAULT_SCRIPT else latin,
                  measured=_measured(text, start, end), sign=_sign_side(text, start, end, previous, lexicon))
    return token, matches[index + 1].end() if counts else end


def _is_count_ending(scan: str, matches: list[re.Match], index: int, latin: str, lexicon: "Lexicon") -> bool:
    """True when the word behind the digit string ``latin`` is the case ending of a count, and no ordinal suffix: a scale
    word that needs a count follows ("2-х миллионов"). "В 90-х миллионы людей" has a plural that needs none."""
    if not lexicon.count_endings or index + 2 >= len(matches):
        return False
    end, scale = matches[index + 1].end(), matches[index + 2]
    if not scan[end:scale.start()].isspace() \
            or not (latin + scan[matches[index].end():end]).casefold().endswith(lexicon.count_endings):
        return False
    word = scale.group().casefold()
    dotted = word + scan[scale.end():scale.end() + 1]
    return word in lexicon.scale_abbreviations or dotted in lexicon.scale_abbreviations or any(
        e.role in ("scale_numeral", "scale_noun") and e.plural and not e.after_year for e in lexicon.readings.get(word, ()))


def _latin_digits(run: str, lexicon: "Lexicon") -> str | None:
    """A digit string in ASCII digits and the marks of the language, or None when it holds a digit that is not read.
    Another form of the group mark reads as the mark: "1’234" is "1'234"."""
    table = lexicon.script.digit_table
    latin = run.translate(table)
    for form in lexicon.group_mark_forms:
        latin = latin.replace(form, lexicon.group_mark)
    return latin if _ascii_digits(lexicon.group_mark).fullmatch(latin) and _one_digit_script(run, table) else None


def _links_digits(word: Token, lexicon: "Lexicon") -> bool:
    """True when digits glued to the end of ``word`` are a number: after a joiner prefix alone ("و500" is "و" and "500"),
    in a text with no spaces, or after a scale word ("1만5천")."""
    script = lexicon.script
    if not lexicon.word_spaces or lexicon.digit_scale_words and word.attached:
        return True
    prefix = script.fold(word.text)
    return prefix in script.joiner_prefixes or (
        # "fl-1964" is an article with its hyphen, and "IT-3" a code
        word.text[-1] in script.word_chars and prefix in script.clitic_prefixes
        and not (len(word.text) > 2 and word.text.isupper()))


def _short_scale(text: str, match: re.Match, tokens: list[Token], gap: str, lexicon: "Lexicon") -> Token | None:
    """The token of a short scale word right behind the digits that end ``tokens`` ("3 Mio.", "$3bn"), read as the scale
    word that it names. The token holds the period of the lexicon word, and the period ends the run."""
    start, end = match.span()
    # "€15m2" is a price for a square metre
    if gap and not (len(gap) == 1 and gap.isspace()) or text[end:end + 1].isdigit():
        return None
    key = fold(lexicon.script.fold(match.group()))
    crowns = key.endswith(_CROWNS) and key not in lexicon.scale_abbreviations and key + "." not in lexicon.scale_abbreviations
    if crowns:  # sv "2 tkr", "2 mnkr": the token is the scale word, and the crowns stay outside
        end -= len(_CROWNS)
        key = key[:-len(_CROWNS)]
    dotted = lexicon.scale_abbreviations.get(key + ".", ()) if text[end:end + 1] == "." else ()
    forms = (*dotted, *lexicon.scale_abbreviations.get(key, ()))
    if not forms:
        return None
    fraction = tokens[-1].gap in SLASHES
    # "£15/2m" and "£1/2m" are prices for a length
    if fraction and (len(key) == 1 and not crowns or len(tokens) > 2 and tokens[-2].gap in SLASHES or not proper_fraction(text, *tokens[-2:])):
        return None
    # the sign of a fraction stands before its numerator, and the sign of "$2½bn" before the whole number
    mixed = tokens[-1].is_fraction and len(tokens) > 1 and tokens[-2].is_digits and tokens[-1].gap.strip() == ""
    number = tokens[:-1] if fraction or mixed else tokens
    # a single letter after a sign touches the digits, "£3m", not "£3 m", but for the capital of "$5 M"
    before = (gap == "" or len(key) > 1 or _CAPITAL_M.match(text, start) is not None) and priced_before(text, number, lexicon)
    for form in forms:
        goes_down = len(key) > 1 and _smaller_after(text, end, form, lexicon)
        stop = end + (form.word.endswith(".") or goes_down and text[end] == ".")
        written = text[start:stop]
        priced = before or crowns or goes_down or _priced_after(text, stop, lexicon)
        lower_after = text[stop:stop + 1].isspace() and text[stop + 1:stop + 2].islower()
        # es "30 m €" is no sure million: a single letter in lower case never stands for the capital "M" of the source
        if priced and (len(key) > 1 or form.word.islower() or not written.islower()) \
                or (not form.beside_currency or form.before_lower_case and lower_after) \
                and (written == form.word or written.islower() and form.word.islower()):
            return Token(written, start, stop, False, gap, key=form.named, attached=gap == "")
    return None


def _smaller_after(text: str, end: int, form: "ScaleAbbreviation", lexicon: "Lexicon") -> bool:
    """A number with a smaller short scale word follows the one that ends at ``end``: ru "3 млн. 200 тыс."."""
    after = _SHORT_AFTER.match(text, end)
    if after is None:
        return False
    key = fold(after.group(1))
    exponent = lexicon.readings[form.named][0].exponent
    return any(lexicon.readings[small.named][0].exponent < exponent
               for word in (key, key + ".") for small in lexicon.scale_abbreviations.get(word, ()) if len(key) > 1)


def _full_scale(text: str, start: int, end: int, previous: Token, lexicon: "Lexicon") -> Token | None:
    """The token of a full scale word glued to the digits before it ("70mila"), read as with a space."""
    words = _word_tokens(text, start, end, "", previous, lexicon)
    if len(words) == 1 and words[0].norm in lexicon.scale_words and not text[end:end + 1].isdigit():
        return replace(words[0], attached=True)
    return None


# Four digits from 1001 to 2099. "1/1000" is a thousandth.
_YEAR = re.compile(r"(?!1000)(?:1[0-9]|20)[0-9][0-9]")


def proper_fraction(text: str, top: Token, bottom: Token) -> bool:
    """The terms around a slash are a fraction below one. A leading zero is a date ("03/04"), and a sign that is no part
    of the numerator joins it to the text before ("5-1/2"). Before the fraction slash, two digits can be a mixed number
    that lost its form: NFKC writes "1¹⁄₆₄" as "11⁄64". A year behind "/" is no denominator: "2011/2012", "nr 3/2011"."""
    terms = top.latin.lstrip(SIGNS), bottom.latin
    if _YEAR.fullmatch(terms[1]) if bottom.gap == "/" else len(terms[0]) > 1:
        return False
    return all(t.isdigit() and t[0] != "0" for t in terms) and digits.compare(*terms) < 0 \
        and not text.endswith(tuple(SIGNS), 0, top.start)


def _digit_scales(match: re.Match, lexicon: "Lexicon") -> list[Token]:
    """The scale words, of one letter each, that a word glued to digits starts with: "만" in "3만원". Each one is a token
    that links to the digits, and the rest of the word is dropped."""
    scales = lexicon.digit_scale_words and lexicon.digit_scale_pattern.match(match.group())
    return [Token(char, k, k + 1, False, "", attached=True, part=True)
            for k, char in enumerate(scales.group(), match.start())] if scales else []


def _ordinal_suffix(scan: str, matches: list[re.Match], index: int, latin: str, lexicon: "Lexicon") -> str:
    """The ordinal suffix that the word after the digit string ``latin`` is, or "". A mark may stand between them
    ("" in "21st", "." in "1.º", ":" in "3:e"), and a suffix listed with a hyphen ("-lea") takes one ("2-lea")."""
    if index + 1 == len(matches) or matches[index + 1].lastgroup != "word":
        return ""
    word = matches[index + 1].group()
    between = scan[matches[index].end():matches[index + 1].start()]
    found = [word] if between in lexicon.ordinal_suffix_marks or between in lexicon.digit_suffix_marks else []
    if between == "-":
        found.append("-" + word)
    return next((s for s in found if s.casefold() in lexicon.ordinal_suffixes and lexicon.ordinal_suffix_fits(s, latin)), "")


def _word_tokens(text: str, start: int, end: int, gap: str, previous: Token | None, lexicon: "Lexicon") -> list[Token]:
    """The token of the word from ``start`` to ``end``, or one token for each of its parts."""
    script, number_words = lexicon.script, lexicon.number_words
    word = text[start:end]
    letters = word.replace(SOFT_HYPHEN, "")
    if lexicon.dotted_i:  # Turkic: "I" is "ı" and "İ" is "i"
        folded = letters.replace("I", "ı").replace("İ", "i").casefold()
    else:
        folded = fold(letters)
        if folded == word.casefold():
            folded = ""
    lookup = folded or word.casefold()

    # the offset of each letter: a soft hyphen in the word is no letter
    offsets = [start + k for k, char in enumerate(word) if char != SOFT_HYPHEN] if SOFT_HYPHEN in word else range(start, end)

    def span(a: int, b: int) -> tuple[str, int, int]:
        """The text of the letters from ``a`` to ``b`` with its offsets."""
        first, last = offsets[a], offsets[b - 1] + 1
        return text[first:last], first, last

    if lexicon.compound_parts and lookup not in lexicon.compound_parts and lookup not in number_words:
        source = folded if lexicon.dotted_i else letters.translate(_TYPED_APOSTROPHES)
        if len(source) == len(letters) and (parts := _split_compound(source, lexicon.compound_word)):
            return [Token(*span(a, b), False, "" if n else gap, glued=n > 0, folded=source[a:b].casefold(), part=True,
                          key=None if script == DEFAULT_SCRIPT else script.fold(span(a, b)[0]))
                    for n, (a, b) in enumerate(parts)]
    split = []
    if lexicon.compound_at_word_chars and any(mark in letters for mark in script.word_chars) \
            and script.fold(letters) not in number_words:
        split = _split_at_marks(letters, lexicon)
    if not split and lexicon.denominator_suffixes and len(lookup) == len(letters):
        split = _split_fused(lookup, lexicon)
        # a suffix word of the lexicon splits only after a number word, into a cardinal as it is written:
        # "cento onceavos" is 111 parts, "un millonavu" is the word of the lexicon
        if lookup in number_words and not (previous and gap.isspace() and previous.norm in number_words
                                           and all(lookup[a:b] == norm for a, b, norm in split[:-1])):
            split = []
    if split:
        # each part reads as a word of its own: the gap is a space, the span is the part
        return [Token(*span(a, b), False, " " if n else gap, folded=norm) for n, (a, b, norm) in enumerate(split)]
    return [Token(word, start, end, False, gap, key=None if script == DEFAULT_SCRIPT else script.fold(letters),
                  folded=folded)]


def _split_at_marks(letters: str, lexicon: "Lexicon") -> list[tuple[int, int, str]]:
    """(start, end, word) of each piece between the ``word_chars`` of the script, when each piece is a number word, with or
    without a joiner before it ("ویکم" is "و" and "یکم"); else []. The longest listed run is one piece: "یک‌صد"."""
    fold, number_words = lexicon.script.fold, lexicon.number_words
    pieces = [m.span() for m in re.finditer(f"[^{re.escape(lexicon.script.word_chars)}]+", letters)]
    folded = [fold(letters[a:b]) for a, b in pieces]
    found, k = [], 0
    while k < len(pieces):
        a, b = pieces[k]
        last, run = None, ""
        for n in range(k, len(pieces)):  # a run longer than the longest number word is none
            run += folded[n]
            if len(run) > lexicon.longest_number_word:
                break
            if run in number_words:
                last = n + 1
        if last:
            b = pieces[last - 1][1]
            found.append((a, b, "".join(folded[k:last])))
            k = last
            continue
        word = letters[a:b]
        joiner = next((j for j in lexicon.joiners if word.startswith(j) and fold(word[len(j):]) in number_words), None)
        if joiner is None:
            return []
        found += [(a, a + len(joiner), joiner), (a + len(joiner), b, fold(word[len(joiner):]))]
        k += 1
    return found if len(found) > 1 else []


def _link_apostrophes(tokens: list[Token], lexicon: "Lexicon") -> list[Token]:
    """An apostrophe that ends a number word that the lexicon lists with it
    ("seba'") does not part it from the next word."""
    found = list(tokens)
    for k in range(1, len(tokens)):
        gap = tokens[k].gap.translate(_APOSTROPHES)
        if gap[:1] == "'" and gap[1:].isspace() \
                and lexicon.script.fold(tokens[k - 1].text + "'") in lexicon.number_words:
            found[k] = replace(tokens[k], gap=gap[1:])
    return found


def _measured(text: str, start: int, end: int) -> bool:
    """A percent sign follows the digits, or a currency sign stands beside them."""
    before, after = text[:start].rstrip()[-1:], text[end:].lstrip()[:1]
    return after != "" and after in _PERCENT or _is_currency(after) or _is_currency(before)


_PERCENT = "%٪‰"
_SIGN_AFTER = re.compile(r"(\s*)(\S)(\s*)(\d?)")


def _sign_side(text: str, start: int, end: int, previous: Token | None, lexicon: "Lexicon") -> str:
    """The side of the sign that belongs to the digits, "before" or "after", or "" for none. A sign belongs to one number:
    to the one that it touches, "11.30 $5" and "11.30 %50"; and else to the one in front, "5 € 20.00 Uhr"."""
    sign = text[:start].rstrip()[-1:]
    between = text[previous.end if previous else 0:start].strip()
    if _is_currency(sign):
        touches = not text[start - 1].isspace() and text[:start - 1][-1:].isspace()
        counted = previous is not None and between == sign and (
            previous.sign == "after" if previous.is_digits else previous.norm in lexicon.readings and not touches)
        if not counted:
            return "before"
    after = _SIGN_AFTER.match(text, end)
    if after is None or not (after[2] in _PERCENT or _is_currency(after[2])):
        return ""
    # right after a clock word the digits are a time, and the sign is of the next digits: "um 11.30 € 5"
    clocked = previous is not None and previous.norm in lexicon.clock_before and _is_currency(after[2])
    of_next = after[4] and after[1] and (clocked or not after[3])
    return "" if of_next else "after"


# The ISO 4217 codes of the most traded currencies and of the languages of the lexicons, without the codes that are also
# a word in capitals ("TRY", "ALL", "MAD", "ILS").
_CODES = ("USD|EUR|GBP|JPY|CHF|CAD|AUD|NZD|CNY|INR|BRL|RUB|UAH|PLN|CZK|HUF|RON|BGN|RSD|SEK|NOK|DKK|ISK|AZN|KRW|MXN|ZAR|SGD|HKD"
          "|IDR|AED|SAR|QAR|KWD|EGP|IRR|PKR|BDT|THB|VND|KES|TZS|NGN|ARS|CLP|COP|XOF|XAF")
_CODE_BEFORE = re.compile(rf"(?<!\w)(?:{_CODES})\s$")
# The crowns: "kr" (Språkrådet, "2 mnkr = två miljoner kronor") and "Kč", "korun" (ÚJČ, "10 mil. korun")
_CROWNS = "kr"
# "3.4m euros", fr "432M dollars", pt-BR "4,35 bi de euros". "Euro 5", "Euro 2020" and "5 K Euro-6 truck" are no price.
_NAMES = "euros?|dollars?|pounds?|d[oó]lares|reais|libras|francs|yens?"
_CODE_AFTER = re.compile(rf"\s?(?!Euro-\d)(?:{_CODES}|{_CROWNS}|Kč|korun|(?i:(?:de\s|d['’])?(?:{_NAMES})))(?!\w)(?!\s?[.,]?\d)")
# "Euro title" of "100m Euro title"
_TWO_WORDS = re.compile(r"\s?([^\W\d_]+)\s([^\W\d_]+)")
# the million of "$5 M", but not the first letter of "$5 M&Ms" and "$5 M & S voucher", nor the size of "$20 M/L" and "$20 M/2XL"
_CAPITAL_M = re.compile(r"M(?![\w&'’-]|\s&\s?(?:X{0,3}[SL]|Ms?|A)(?!\w)|/(?:X{0,3}[SL]|[2-9]XL)(?!\w))")
# "200 тыс." in "3 млн. 200 тыс."
_SHORT_AFTER = re.compile(r"\.?\s\d{1,3}(?:[.,]\d+)?\s?([^\W\d_]+)")


def _priced_after(text: str, end: int, lexicon: "Lexicon") -> bool:
    """A currency sign, code or name stands at ``end``: "€" after "3 M". A sign after a space may be the sign of the next number:
    "a 4K € 300 TV", "a 3m £.50 cable"."""
    if _CODE_AFTER.match(text, end):
        words = _TWO_WORDS.match(text, end)
        return words is None or f"{words[1]} {words[2].casefold()}" not in lexicon.names_with_currency
    if not text[end:end + 1].isspace():
        return _is_currency(text[end:end + 1])
    return _is_currency(text[end + 1:end + 2]) and not text[end + 2:end + 5].lstrip(" .,")[:1].isdigit()


def priced_before(text: str, tokens: list[Token], lexicon: "Lexicon") -> bool:
    """A currency sign or code stands before the digits that end ``tokens``: "£" before "3m", "USD" before "3m". Between two
    numbers, one with a space after it belongs to the first number: "5M€ 3m cable", "five € 3m cable", "5 USD 3m cable".
    The sign of a range stands before its first number: "€3-5m", "€3m-5m". A dash with spaces ends the price ("€30 - 5m
    cable"), and so does a smaller number after one with no scale word ("€30-5m cable")."""
    digits, before = tokens[-1], tokens[:-1]
    if before and digits.gap in ("-", "–", "—"):
        first = before if before[-1].is_digits else before[:-1]
        return bool(first) and first[-1].is_digits and priced_before(text, first, lexicon) \
            and (first is not before or _rises(first[-1], digits, lexicon))
    if _CODE_BEFORE.search(text[max(0, digits.start - 5):digits.start]):
        return len(before) < 2 or not _is_number(before[-2], lexicon)
    sign = text[max(0, digits.start - 2):digits.start].strip()[-1:]
    if not _is_currency(sign):
        return False
    if not before or digits.gap.strip() != sign:
        return True
    return not _is_number(before[-1], lexicon) or digits.gap[0].isspace() and not digits.gap[-1].isspace()


def _rises(first: Token, second: Token, lexicon: "Lexicon") -> bool:
    """True when the value of the digits goes up: "3-5", "1,5-2"."""
    (low, _, low_fraction), (high, _, high_fraction) = (t.latin.partition(lexicon.decimal_mark) for t in (first, second))
    order = digits.compare(*("".join(c for c in whole if c.isdigit()) for whole in (low, high)))
    return order < 0 or order == 0 and low_fraction.rstrip("0") < high_fraction.rstrip("0")


def _is_number(token: Token, lexicon: "Lexicon") -> bool:
    return token.is_digits or token.norm in lexicon.readings and token.norm not in lexicon.articles


def _is_currency(char: str) -> bool:
    return char != "" and unicodedata.category(char) == "Sc"


# A key suffix that no lexicon word holds, so the piece reads as a word.
WORD_ONLY = "\0"


def _split_unspaced(tokens: list[Token], lexicon: "Lexicon") -> list[Token]:
    """Each word cut into the longest number word or unspaced word at each
    letter, or the letter alone where none starts. An unspaced word right after
    a number word is not cut where it starts with a number word, so "万一" stays out of "一万一千", and neither is
    a cued word whose first matching cue says "number". A cued number word
    with no "number" cue reads as a word.
    Each piece after the
    first links to the one before it, and a word with no gap before it links
    to the token before it."""
    number_words, unspaced, cues = lexicon.number_words, lexicon.unspaced_words, lexicon.unspaced_cues
    script, longest = lexicon.script, lexicon.longest_unspaced_word
    found: list[Token] = []

    def cut_whole(key: str, word: str, end: int, index: int, linked: bool) -> bool:
        before = script.fold(word[:end - len(key)])
        rest = script.fold(word[end:])
        if not rest and index + 1 < len(tokens) and tokens[index + 1].gap == "" and not tokens[index + 1].is_digits:
            rest = script.fold(tokens[index + 1].text)
        # across a space a cue sees the word before only for a word that ends there: "一 百", not "五 百姓"
        prev = found[-1].norm if found and (linked or spaced and not rest) else None
        # a scale word counts a digit string of any length, so its cue sees the last digit: "10兆", "1.5兆"
        counted = linked and bool(found) and found[-1].is_digits and any(e.role == "scale_numeral" for e in lexicon.readings.get(key, ()))
        if counted:
            prev = prev[-1]
            if not rest and index + 1 < len(tokens) and tokens[index + 1].gap == "":
                rest = tokens[index + 1].norm  # "1京2000兆"
                if index + 2 < len(tokens) and tokens[index + 2].gap == "":
                    rest += script.fold(tokens[index + 2].text)
        for cue in cues.get(key, ()):
            # a cue of two letters or more is the end of the text before the word: "分之" before "百"
            if ((cue.prev is None or prev in cue.prev or any(len(w) > 1 and before.endswith(w) for w in cue.prev))
                    and (cue.next is None or any(_starts(rest, w) for w in cue.next)
                         # "@end": the numeral and this word are the whole text
                         or "@end" in cue.next and not rest and len(tokens) == 1 + counted and all(c in cue.prev for c in before))):
                return cue.then != "number"
        return True

    for index, token in enumerate(tokens):
        if token.is_digits or token.is_fraction:
            found.append(token)
            continue
        word, k, after_number = token.text, 0, False
        spaced = token.gap.isspace()
        linked = token.attached or (token.gap == "" and bool(found))
        while k < len(word):
            size = next((n for n in range(min(longest, len(word) - k), 1, -1)
                         if (key := script.fold(word[k:k + n])) in number_words
                         or (key in unspaced and (not after_number or key not in cues and key[0] not in number_words)
                             and cut_whole(key, word, k + n, index, linked or k > 0))), 1)
            piece = word[k:k + size]
            key = script.fold(piece)
            after_number = key in number_words
            if key in lexicon.cued_numbers and cut_whole(key, word, k + size, index, linked or k > 0):
                key, after_number = key + WORD_ONLY, False
            found.append(Token(piece, token.start + k, token.start + k + size, False,
                               token.gap if k == 0 else "", key=key, attached=linked or k > 0))
            k += size
    return found


def _starts(text: str, cue) -> bool:
    """``text`` starts with the cue word, or, for a cue ``(members, word)``,
    with one or more members and then the word."""
    if isinstance(cue, str):
        return text.startswith(cue)
    members, word = cue
    k = 0
    while step := next((len(m) for m in members if m and text.startswith(m, k)), 0):
        k += step
        if text.startswith(word, k):
            return True
    return False


def _note_elisions(tokens: list[Token]) -> list[Token]:
    """A word with an apostrophe and a word right after it is elided before
    that word, its noun: it "un'ora" is "una ora". A space may follow the
    apostrophe ("un' altra")."""
    return [replace(token, noun_after=True)
            if k + 1 < len(tokens) and tokens[k + 1].gap.translate(_APOSTROPHES).rstrip() == "'"
            and not tokens[k + 1].is_digits else token
            for k, token in enumerate(tokens)]


# A quotation mark after a space opens, and one before a space closes: "um «site» novo", "um « site »".
_OPENING_QUOTE = re.compile(r"""\s+["'“”„‟‘’‚«»‹›]+\s?""")
_CLOSING_QUOTE = re.compile(r"""\s?["'“”„‟‘’‚«»‹›]+\s+""")


def _note_quoted_nouns(tokens: list[Token], lexicon: "Lexicon") -> list[Token]:
    """An article beside a word in quotation marks stands next to its noun: "um «site»", eu "«liburu» bat"."""
    noted = list(tokens)
    for k, token in enumerate(tokens[1:], 1):
        if _OPENING_QUOTE.fullmatch(token.gap) and tokens[k - 1].norm in lexicon.articles:
            noted[k - 1] = replace(noted[k - 1], noun_after=True)
        if _CLOSING_QUOTE.fullmatch(token.gap) and token.norm in lexicon.articles:
            noted[k] = replace(noted[k], noun_before=True)
    return noted


def _merge_phrases(text: str, tokens: list[Token], phrases: frozenset[tuple[str, ...]]) -> list[Token]:
    """The tokens with the words of each phrase made one token, longest
    phrase first, when only spaces or hyphens lie between the words."""
    longest = max(len(p) for p in phrases)
    merged: list[Token] = []
    i = 0
    while i < len(tokens):
        for size in range(min(longest, len(tokens) - i), 1, -1):
            words = tokens[i:i + size]
            if (tuple(t.norm for t in words) in phrases and not any(t.is_digits or t.part for t in words)
                    and all(t.links_to_previous() for t in words[1:])):
                first, last = words[0], words[-1]
                merged.append(replace(first, text=text[first.start:last.end], end=last.end,
                                      key="-".join(t.norm for t in words)))
                i += size
                break
        else:
            merged.append(tokens[i])
            i += 1
    return merged


def _one_digit_script(run: str, table: dict[int, str]) -> bool:
    """True when the digits of ``run`` are all ASCII or all native."""
    digits = [c for c in run if c.isdigit()]
    return all(c in "0123456789" for c in digits) or all(ord(c) in table for c in digits)


def strip_clitic(key: str, lexicon: "Lexicon") -> str | None:
    """The number word left when a clitic prefix comes off ``key``."""
    for prefix in lexicon.script.clitic_prefixes:
        rest = key[len(prefix):]
        if key.startswith(prefix) and (len(prefix) > 1 or len(rest) >= lexicon.script.clitic_min_rest) \
                and rest in lexicon.number_words:
            return rest
    return None


def _prefix_of(word: str, stripped: str | None) -> str:
    return "" if stripped is None or stripped == word else word[:len(word) - len(stripped)]


def _split_prefixes(tokens: list[Token], lexicon: "Lexicon") -> list[Token]:
    """Each word that is no number word but holds one after a prefix: a
    joiner prefix becomes a joiner token of its own, with the rest of the
    word glued to it ("وعشرون" is "و" and "عشرون"); a clitic prefix stays in
    the text of the word and leaves its lookup ("الثالث" reads "ثالث")."""
    found: list[Token] = []
    for token in tokens:
        if token.is_digits or token.norm in lexicon.number_words:
            found.append(token)
            continue
        split = _joiner_split(token, lexicon)
        if split:
            joiner, rest = split
            stripped = rest.norm if rest.norm in lexicon.number_words else strip_clitic(rest.norm, lexicon)
            found += [joiner, replace(rest, key=stripped, prefix=_prefix_of(rest.norm, stripped))]
            continue
        stripped = strip_clitic(token.norm, lexicon)
        found.append(token if stripped is None else replace(token, key=stripped, clitic=True,
                                                            prefix=_prefix_of(token.norm, stripped)))
    return found


def _joiner_cuts(word: str, script: Script) -> list[int]:
    """The places in ``word`` where a joiner prefix can end, the last first: not past the letters of the longest prefix,
    and never in front of a mark. A character that folds to nothing, such as the Arabic tatweel, adds no letter, so of the
    cuts behind the same letter only the last counts."""
    longest = max((len(unicodedata.normalize("NFD", prefix)) for prefix in script.joiner_prefixes), default=0)
    letters, cuts = 0, {}
    for cut in range(1, len(word)):
        letters += script.fold(word[cut - 1]) != ""
        if letters > longest:
            break
        if not unicodedata.category(word[cut]).startswith("M"):
            cuts[letters] = cut
    return list(cuts.values())[::-1]


def _joiner_split(token: Token, lexicon: "Lexicon") -> tuple[Token, Token] | None:
    """The joiner prefix and the rest of ``token`` when the rest is a number
    word, with or without a clitic prefix. The marks on the prefix letter go
    with the prefix ("وَ")."""
    script = lexicon.script
    for cut in _joiner_cuts(token.text, script):
        head, rest = token.text[:cut], token.text[cut:]
        if script.fold(head) not in script.joiner_prefixes:
            continue
        key = script.fold(rest)
        if key in lexicon.number_words or strip_clitic(key, lexicon):
            middle = token.start + cut
            return (replace(token, text=head, end=middle, key=script.fold(head)),
                    Token(rest, middle, token.end, False, "", key=key, attached=True))
    return None


@dataclass(frozen=True)
class CompoundWord:
    """How a word splits: ``key`` folds each part before the lookup in ``parts``, an ``inner`` part ("und") stands at
    neither end, and a ``last`` part only at the end. With ``shared_letter``, a part that ends in a double letter shares
    its last letter with the next part ("ettusen" is "ett" and "tusen"), so the two parts overlap by one letter."""
    parts: frozenset[str]
    inner: frozenset[str]
    last: frozenset[str] = frozenset()
    shared_letter: bool = False
    key: Callable[[str], str] = str.casefold

    @cached_property
    def longest(self) -> int:
        return max(map(len, self.parts), default=0)


def _split_compound(word: str, compound: CompoundWord) -> list[tuple[int, int]]:
    """The offsets of the fewest parts that ``word`` splits into; [] when it splits in no way. Among splits with as many
    parts, the one with the longest last part wins."""
    # best[k]: the count of the fewest parts that cover word[:k], where the parts before the last one end, and the start of
    # the last one
    best: dict[int, tuple[int, int, int]] = {0: (0, 0, 0)}
    for covered in range(len(word)):
        if covered not in best:
            continue
        starts = [covered]
        if compound.shared_letter and covered >= 2 and word[covered - 1] == word[covered - 2]:
            starts.append(covered - 1)
        for start in starts:
            for end in range(min(len(word), start + compound.longest), covered, -1):
                part = compound.key(word[start:end])
                if part not in compound.parts or (part in compound.inner and (start == 0 or end == len(word))) \
                        or (part in compound.last and end < len(word)):
                    continue
                count = best[covered][0] + 1
                if end not in best or count < best[end][0]:
                    best[end] = count, covered, start
    if len(word) not in best or best[len(word)][0] < 2:
        return []
    found, end = [], len(word)
    while end:
        _, covered, start = best[end]
        found.append((start, end))
        end = covered
    return found[::-1]


def _split_fused(word: str, lexicon: "Lexicon") -> list[tuple[int, int, str]]:
    """(start, end, word) of each part of a cardinal with a denominator suffix in one word: "treintaidosavos"
    is "treinta", "y", "dos" and the suffix "avos". The cardinal may lose its acute accent ("veintidosavos"), and
    ``denominator_suffix_joiner`` holds the letters of the joiner inside the word. The suffix may share its first letter
    with the cardinal ("cuarentavos")."""
    cardinals, joiner = lexicon.unaccented_number_words, lexicon.denominator_suffix_joiner
    for suffix in sorted(lexicon.denominator_suffixes, key=len, reverse=True):
        stem = word[:-len(suffix)]
        if not stem or not word.endswith(suffix):
            continue
        for cardinal in (stem, stem + suffix[0]):
            split = [(0, len(cardinal))] if cardinal in cardinals else _split_compound(cardinal, lexicon.fused_cardinal)
            if split:
                return [(a, min(b, len(stem)), min(lexicon.joiners) if cardinal[a:b] == joiner else cardinals[cardinal[a:b]])
                        for a, b in split] + [(len(stem), len(word), SUFFIX_MARK + suffix)]
    return []


def _period_ordinal(text: str, start: int, end: int, lexicon: "Lexicon") -> bool:
    """True when a period, one space and a word follow the digits from
    ``start`` to ``end``, and a cue shows the period marks an ordinal: "am
    3. Mai", "17. mai", not "i 1905. Dette" or "3." at a text end. The number
    starts at its first space group ("der 10 000. Besucher")."""
    after = _NEXT_WORD.match(text, end)
    if after is None:
        return False
    word = after.group(1)
    if lexicon.space_groups and (groups := _GROUPS_BEFORE.search(text, max(0, start - 64), start)):
        start = groups.start()
    if sum(c.isdigit() for c in text[start:end]) <= lexicon.period_ordinal_free_digits or (
            lexicon.period_ordinal_lowercase and word[0].islower()):
        return True
    before = _PREVIOUS_WORD.search(text, max(0, start - 64), start)
    return before is not None and before.group(1).casefold() in lexicon.period_ordinal_before


# Before the lookup form of a denominator suffix cut from its word: no free word starts with it.
SUFFIX_MARK = "-"
# The marks that may stand between the words of a compound. A hyphen and a
# space stand for each other ("dètz-e-sèt", "dètz e sèt"); a space next to an
# apostrophe is part of it ("bint' uito"); each apostrophe sign stands for the
# straight one; a period and each dot sign stand for the middle dot
# ("mil.lèsim", "mil•lèsim").
COMPOUND_MARK = re.compile(r"\s*['’‘ʼ]\s*|[·•∙⋅‧.-]|\s+")
_MARK_CLASS = {"-": "-", "'": "'", "’": "'", "‘": "'", "ʼ": "'",
               "·": "·", "•": "·", "∙": "·", "⋅": "·", "‧": "·", ".": "·"}
# A dot sign between two letters is inside one word, as a hyphen is
# ("mil·límetres").
_WORD_DOTS = frozenset("·•∙⋅‧")


def _mark(gap: str) -> str | None:
    if gap and gap.isspace():
        return "-"
    mark = _MARK_CLASS.get(gap.strip())
    return mark if mark == "'" or gap == gap.strip() else None


def compound_parts(word: str) -> tuple[tuple[str, ...], tuple[str | None, ...]]:
    """The words of a compound and the class of each mark between them."""
    parts = COMPOUND_MARK.split(word.casefold())
    marks = tuple(_mark(m) for m in COMPOUND_MARK.findall(word))
    return tuple(parts), marks


@cache
def _shapes(compounds: frozenset[str]) -> list[tuple[tuple[str, ...], tuple[str | None, ...], str]]:
    """(words, marks, key) of each compound, the longest first."""
    return sorted((compound_parts(c) + (c.casefold(),) for c in compounds), key=lambda shape: -len(shape[0]))


def _join_compounds(text: str, tokens: list[Token], compounds: frozenset[str]) -> list[Token]:
    """The tokens with the words of each listed compound joined into one
    token, the longest compound first."""
    shapes = _shapes(compounds)
    joined: list[Token] = []
    i = 0
    while i < len(tokens):
        for parts, marks, key in shapes:
            run = tokens[i:i + len(parts)]
            if (len(run) == len(parts) and all(not t.is_digits for t in run)
                    and tuple(t.norm for t in run) == parts
                    and tuple(_mark(t.gap) for t in run[1:]) == marks):
                joined.append(Token(text[run[0].start:run[-1].end], run[0].start, run[-1].end,
                                    False, run[0].gap, key=key, glued=run[0].glued))
                i += len(parts)
                break
        else:
            joined.append(tokens[i])
            i += 1
    return joined


def _drop_compound_nouns(text: str, tokens: list[Token], lexicon: "Lexicon") -> list[Token]:
    """The tokens without the words of each compound joined by hyphens or
    dot signs that holds a word outside ``number_words`` ("segunda-feira", "mil·límetres"). The token after a dropped word gets the
    text since the last kept token as its gap, so it links to nothing. A
    kept word with only a space between it and the compound notes the noun
    beside it, for an article ("um guarda-chuva", "liburu-denda bat"). A unit
    right after a half is no such word: "une demi-heure" is half an hour."""
    half_units = lexicon.half_units if lexicon.half_unit_hyphen else ()
    dropped = set()
    start = 0
    for i in range(1, len(tokens) + 1):
        if i < len(tokens) and (tokens[i].gap == "-" or tokens[i].gap in _WORD_DOTS or tokens[i].glued):
            continue
        compound = tokens[start:i]
        if len(compound) > 1 and any(not t.is_digits and not t.is_fraction and t.norm not in lexicon.number_words
                                     and not (k > start and t.norm in half_units and tokens[k - 1].norm in lexicon.half_words)
                                     for k, t in enumerate(compound, start)):
            # A million or more behind digits stays: "a $3bn-plus deal", de "10 Millionen-Euro-Projekt". A thousand starts
            # other words, ca "40 mil·límetres" and fr "2 mille-feuilles", so only its letter stays: "$3k-a-month". A year
            # counts no million: "in 2008 million-dollar homes".
            dropped.update(k for k in range(start, i) if not tokens[k].is_digits and not tokens[k].is_fraction
                           and not (k == start and k and (tokens[k - 1].is_digits or tokens[k - 1].is_fraction)
                                    and not (tokens[k].gap and _YEAR.fullmatch(tokens[k - 1].latin))
                                    and any(e.role in ("scale_noun", "scale_numeral") and (e.exponent >= 6 or len(tokens[k].text) == 1)
                                            for e in lexicon.readings.get(tokens[k].norm, ()))))
        start = i
    kept: list[Token] = []
    origins: list[int] = []
    for i, token in enumerate(tokens):
        if i in dropped:
            # the first word of a compound, a space after a kept word
            if origins and origins[-1] == i - 1 and token.gap.isspace():
                kept[-1] = replace(kept[-1], noun_after=True)
            continue
        if i and i - 1 in dropped:
            token = replace(token, gap=text[kept[-1].end if kept else 0:token.start],
                            noun_before=token.gap.isspace())
        kept.append(token)
        origins.append(i)
    return kept


def _dot_ordinal(text: str, end: int, date_months: frozenset[str]) -> bool:
    """True when a period, a space and a lower-case word or a digit follow
    the digit string that ends at ``end``, and the word is no month of
    ``date_months``: a full name, with or without a case ending
    ("januárban"), or an abbreviation listed with its period ("jan.")."""
    if not text.startswith(".", end):
        return False
    rest = text[end + 1:]
    stripped = rest.lstrip()
    if not stripped or len(stripped) == len(rest) or not (stripped[0].islower() or stripped[0].isdigit()):
        return False
    word = _WORD.match(stripped)
    if not word:
        return True
    name = word.group().casefold()
    if stripped.startswith(".", word.end()) and name + "." in date_months:
        return False  # an abbreviated month ("2008. febr. 3.")
    return not any(name.startswith(month) for month in date_months if not month.endswith("."))


def _abbreviated(text: str, end: int) -> bool:
    """True when a period follows the word that ends at ``end`` and no
    sentence end does: after the period comes a digit, a lower-case word or
    more punctuation, not a capital or the end of the text."""
    if not text.startswith(".", end):
        return False
    rest = text[end + 1:].lstrip()
    return bool(rest) and not rest[0].isupper()
