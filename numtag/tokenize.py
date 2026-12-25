"""Split a text into words and digit strings, each with its character offsets."""
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from functools import cache, cached_property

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
# lookup form writes each of them as "'".
_APOSTROPHES = str.maketrans({"\u2019": "'", "\u02bc": "'"})


# The hyphen-minus and the minus sign that start a signed digit string.
SIGNS = "-\u2212"


def fold(word: str) -> str:
    """The form a lexicon looks a word up by."""
    return word.casefold().translate(_APOSTROPHES)


@dataclass(frozen=True)
class PeriodCues:
    """What makes a period after digits an ordinal mark rather than a
    sentence end: a word before the digits ("zum 1000. Mal"), with
    ``lowercase`` any lower-case word after the period ("17. mai"), and a
    number of at most ``free_digits`` digits with no cue ("3. Platz", where
    every noun takes a capital). With ``space_groups``, the number starts at
    its first space group ("der 10 000. Besucher")."""
    before: frozenset[str] = frozenset()
    lowercase: bool = False
    free_digits: int = 0
    space_groups: bool = False


# Directional marks and embedding controls: no letter, so a script that sets
# them aside reads each as a space ("‏٣" is "٣").
BIDI_CONTROLS = "؜‎‏‪‫‬‭‮⁦⁧⁨⁩"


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
    # article or a preposition ("ال" in "الثالث", "ב" in "בשלושה").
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

    @property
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


@cache
def _token_pattern(script: Script, apostrophes: frozenset[str] = frozenset(), group_mark: str = ".",
                   apostrophe_ends_word: bool = False, group_forms: str = "") -> re.Pattern:
    """A digit string keeps its group and decimal marks ("1.000.000,5"). A
    minus sign or a lone mark belongs to it only at the start of a word ("-5",
    ".5" and "-.5", not "5-7" or "...5"). The pattern takes digits of every script,
    so that a run with a digit the language does not read ("٣", "１２") is
    found whole and then dropped. A soft hyphen between letters stays in
    the word, and so does one of ``apostrophes`` ("п'ять"). A group mark
    other than "." and "," ("1'234'567" in Switzerland) also stands between
    digits, before a group of exactly three, and so do the other forms of it
    in ``group_forms`` ("1’234"). After any other run ("9'58", "2’3") the
    digits are two numbers. The modifier apostrophe (U+02BC) counts as a
    letter in Unicode;
    with ``apostrophe_ends_word`` it is an apostrophe that ends a word, as in
    "bintʼi un"."""
    marks = ".," + "".join(re.escape(n) for n, a in script.native_digits if not a.isdigit())
    groups = "".join(map(re.escape, group_mark + group_forms))
    joins = SOFT_HYPHEN + "".join(re.escape(a) for a in sorted(apostrophes))
    letter = r"[^\W\d_ʼ]" if apostrophe_ends_word else r"[^\W\d_]"
    if script.fold_marks or script.word_chars:
        inner = (_combining_marks() if script.fold_marks else "") + re.escape(script.word_chars)
        word = rf"{letter}(?:{letter}|[{inner}]|[{joins}]{letter})*"
    else:
        word = rf"{letter}+(?:[{joins}]{letter}+)*"
    if group_mark.isspace():
        # a space joins a group of three digits, or a group that no slash
        # and digit follow: "5 1/2" is 5 and 1/2, not "5 1" and 2
        joined = rf"[{marks}]\d+|{re.escape(group_mark)}(?:\d{{3}}(?!\d)|\d+(?!\d|/\d))"
    else:
        joined = rf"[{marks}]\d+" if group_mark in ".," else rf"[{marks}]\d+|[{groups}]\d{{3}}(?!\d)"
    if group_forms:
        # another form of the mark joins only a group of three: "1’234", not "9’58"
        joined += rf"|[{''.join(map(re.escape, group_forms))}]\d{{3}}(?!\d)"
    return re.compile(rf"(?P<digits>(?:(?<![^\s(\[])(?:[{SIGNS}][{marks}]?|[{marks}]))?\d+(?:{joined})*)|(?P<word>{word})")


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


def tokenize(text: str, ordinal_suffixes: frozenset[str] = frozenset(),
             lone_decimal_marks: frozenset[str] = frozenset(),
             abbreviations: frozenset[str] = frozenset(),
             number_words: frozenset[str] | None = None,
             script: Script = DEFAULT_SCRIPT, *,
             compound_words: frozenset[str] = frozenset(),
             compound_inner: frozenset[str] = frozenset(),
             compound_last: frozenset[str] = frozenset(),
             shared_letter: bool = False,
             dotted_i: bool = False,
             apostrophes: frozenset[str] = frozenset(),
             suffix_marks: frozenset[str] = frozenset({"", "."}),
             digit_suffix_marks: frozenset[str] = frozenset(),
             period_ordinals: PeriodCues | None = None,
             dot_ordinal: bool = False, date_months: frozenset[str] = frozenset(),
             phrases: frozenset[tuple[str, ...]] = frozenset(), group_mark: str = ".",
             compounds: frozenset[str] = frozenset(), day_month: bool = False,
             suffix_fits: Callable[[str, str], bool] | None = None, group_forms: str = "",
             unspaced: frozenset[str] | None = None, unspaced_cues: dict | None = None,
             cued_numbers: frozenset[str] = frozenset(), denominator_suffixes: frozenset[str] = frozenset(),
             suffix_cardinals: dict[str, str] | None = None, suffix_joiner: tuple[str, str] = ("", ""),
             halves: frozenset[str] = frozenset(), half_units: frozenset[str] = frozenset(),
             split_marks: str = "", digit_scales: re.Pattern | None = None) -> list[Token]:
    """Words and digit strings of ``text``; punctuation only shows in gaps.

    A word glued to a digit string is its ordinal suffix when the language
    lists it, after an optional dot ("1.º"). A digit string glued to the end
    of a word ("mp3") is part of a name and is dropped, and so is a digit
    string with a digit that the script does not read. A digit string keeps a
    mark before its first digit, also after a sign, only when the language
    lists the mark as a lone decimal mark and only digits follow it (".5",
    "-.5"). An abbreviation is a listed word with a period that no sentence
    end follows ("dez. 2025"); it is dropped, so it breaks the link between
    the words around it. Given ``number_words``, a compound joined by hyphens
    or dot signs with a word outside them is one noun ("segunda-feira",
    "mil·límetres"): its words are dropped in
    the same way; and a word outside them loses a prefix of the script when
    the rest is a number word.

    Given ``compound_words``, a word that is no compound word itself but
    splits whole into them ("einundzwanzig", "kaksikymmentä") becomes one
    token per part, each glued to the one before. A word in
    ``compound_inner`` ("und") is never the first or last part, and a word in
    ``compound_last`` (fy "fiven") is only the last part. With
    ``shared_letter``, two parts may share a doubled letter ("ettusen").
    ``suffix_marks`` are the marks that may stand between a digit string and
    its ordinal suffix ("" in "21st", ":" in "3:e"). A word after one of
    ``digit_suffix_marks`` right after a digit string is its ordinal suffix
    or else its case ending, which is dropped ("5'inci", "5-öt"). A
    language may list ``apostrophes`` that join letters into one word
    ("п'ять").

    With ``period_ordinals``, a period between a digit string and the next
    word makes it an ordinal when one of the cues shows it ("am 3. Mai", not
    "in 1905. Dann"). With ``dot_ordinal``, a period after a digit string
    makes it an ordinal when a lower-case word or a digit follows ("2.
    emelet"); before one of ``date_months`` the period follows the year of a
    date, which is no ordinal ("2008. február"). In both cases the period is
    not part of the token. With ``day_month``, a day and a month with a period
    after them and no digit next are a date ("31.5.", "24.12. ist"): both
    numbers are ordinals, and the digit string reads no number.

    The words of each phrase in ``phrases`` become one token
    ("quatre-vingts"). A word that holds one of ``split_marks`` and is no
    number word becomes one token per piece when each piece is a number
    word; the tagger keeps the pieces only when they make one number. ``group_mark`` joins digits as "." and "," do
    ("1'234"), and so does each character of ``group_forms`` ("1’234"). An
    ordinal suffix listed with a hyphen ("-lea") follows a hyphen ("2-lea"). The words of each listed compound in ``compounds``
    become one token ("dètz-e-sèt", "bint'i un"). Given ``suffix_fits``, a
    listed suffix is the ordinal suffix only where ``suffix_fits(suffix,
    digits)`` is true ("1er", not "3er"). ``digit_scales`` matches the scale words, of one letter each,
    that a word glued to digits starts with ("만" in "3만원"): each one is a token that links to the digits.
    """
    scan = text
    if script.bidi_controls:
        scan = text.translate({ord(c): " " for c in BIDI_CONTROLS})
    scan = _WIDE_RUN.sub(_silent_wide_run, scan)
    table = script.digit_table
    tokens: list[Token] = []
    previous_end = 0
    matches = list(_token_pattern(script, apostrophes, group_mark, bool(compounds), group_forms).finditer(scan))
    ascii_digits = _ascii_digits(group_mark)
    # another form of the group mark reads as the mark: "1’234" is "1'234"
    group_folds = {ord(form): group_mark for form in group_forms}
    skip_until = -1
    for index, match in enumerate(matches):
        if match.start() < skip_until:
            continue
        is_digits = match.lastgroup == "digits"
        latin = match.group().translate(table).translate(group_folds) if is_digits else ""
        if is_digits and not (ascii_digits.fullmatch(latin) and _one_digit_script(match.group(), table)):
            continue
        if not is_digits and match.group().casefold() in abbreviations and _abbreviated(scan, match.end()):
            continue
        start = match.start()
        unsigned = latin.lstrip(SIGNS)
        if is_digits and unsigned[0] in ".," and not (
                unsigned[0] in lone_decimal_marks and _LONE_MARK.fullmatch(unsigned)):
            cut = len(latin) - len(unsigned) + 1
            start += cut
            latin = latin[cut:]
        gap = scan[previous_end:start]
        # a digit string glued to a word is dropped, except after a word
        # that is a joiner prefix alone: "و500" is "و" and "500"
        glued_to_word = is_digits and gap == "" and tokens and not tokens[-1].is_digits
        after_joiner = bool(glued_to_word) and (unspaced is not None
                                                or script.fold(tokens[-1].text) in script.joiner_prefixes
                                                or digit_scales is not None and tokens[-1].attached  # "1만5천"
                                                # "fl-1964": an article with its hyphen
                                                or tokens[-1].text[-1] in script.word_chars
                                                and script.fold(tokens[-1].text) in script.clitic_prefixes
                                                # "IT-3" is a code, not "it-3"
                                                and not (len(tokens[-1].text) > 2 and tokens[-1].text.isupper()))
        if glued_to_word and not after_joiner:
            previous_end = match.end()
            continue
        if not is_digits and tokens and tokens[-1].is_digits and not tokens[-1].suffix \
                and gap in digit_suffix_marks and tokens[-1].end == previous_end:
            if digit_scales and gap == "" and (scales := digit_scales.match(match.group())):
                # "3만원": the scale word joins the digits, and the rest of the word is dropped
                for k, char in enumerate(scales.group()):
                    tokens.append(Token(char, start + k, start + k + 1, False, "", attached=True, part=True))
                previous_end = start + scales.end()
            continue  # a case ending glued to digits: "5-öt", "5'te"
        if is_digits and (exponent := _EXPONENT.match(scan, match.end())):
            previous_end = skip_until = exponent.end()
            continue  # "1e5" and "2.5e-3" are numbers in E notation, no 1 and no 1st
        end, suffix = match.end(), ""
        if is_digits and index + 1 < len(matches) and matches[index + 1].lastgroup == "word":
            following = matches[index + 1]
            between = scan[match.end():following.start()]
            candidates = [following.group()] if between in suffix_marks or between in digit_suffix_marks else []
            if between == "-":  # a suffix listed with a hyphen ("-lea") takes one ("2-lea")
                candidates.append("-" + following.group())
            suffix = next((c for c in candidates if c.casefold() in ordinal_suffixes
                           and (suffix_fits is None or suffix_fits(c, latin))), "")
            if suffix:
                end = skip_until = following.end()
                latin += text[match.end():end]
        if is_digits and dot_ordinal and not suffix and _dot_ordinal(text, end, date_months):
            suffix = "."  # the period stays outside the span, as punctuation
        word = text[start:end]
        letters = word.replace(SOFT_HYPHEN, "")
        if is_digits:
            folded = ""
        elif dotted_i:  # Turkic: "I" is "ı" and "İ" is "i"
            folded = letters.replace("I", "ı").replace("İ", "i").casefold()
        else:
            folded = fold(letters)
            if folded == word.casefold():
                folded = ""
        lookup = folded or word.casefold()
        # the offset in the text of each letter of the word
        offsets = [start + k for k, char in enumerate(word) if char != SOFT_HYPHEN]
        parts = []
        if compound_words and not is_digits and lookup not in compound_words and (
                number_words is None or lookup not in number_words):
            source = folded if dotted_i else letters.translate(_APOSTROPHES)
            if len(source) == len(offsets):
                parts = _split_compound(source, compound_words, compound_inner, shared_letter, compound_last,
                                        script.fold if script.letter_folds else str.casefold)
        fused = []
        if denominator_suffixes and not is_digits and len(lookup) == len(offsets):
            fused = _split_fused(lookup, denominator_suffixes, suffix_cardinals, suffix_joiner)
            # a suffix word of the lexicon splits only after a number word, into a cardinal as it is written:
            # "cento onceavos" is 111 parts, "un millonavu" is the word of the lexicon
            if lookup in number_words and not (tokens and gap.isspace() and tokens[-1].norm in number_words
                                               and all(lookup[a:b] == norm for a, b, norm in fused[:-1])):
                fused = []
        if not is_digits and any(mark in letters for mark in split_marks) and len(letters) == len(offsets) \
                and script.fold(letters) not in number_words:
            pieces = list(re.finditer(f"[^{re.escape(split_marks)}]+", letters))
            spans, k = [], 0
            while k < len(pieces):
                a, last = pieces[k].start(), None
                for n in range(len(pieces), k, -1):  # the longest listed run: "یک‌صد" is one word
                    if script.fold(letters[a:pieces[n - 1].end()]) in number_words:
                        last = n
                        break
                if last:
                    spans.append((a, pieces[last - 1].end(), script.fold(letters[a:pieces[last - 1].end()])))
                    k = last
                    continue
                word, b = pieces[k].group(), pieces[k].end()
                joiner = next((j for j in compound_inner  # "ویکم" is "و" and "یکم"
                               if word.startswith(j) and script.fold(word[len(j):]) in number_words), None)
                if joiner is None:
                    spans = []
                    break
                spans += [(a, a + len(joiner), joiner), (a + len(joiner), b, script.fold(word[len(joiner):]))]
                k += 1
            if len(spans) > 1:
                fused = spans
        if parts:
            for n, (a, b) in enumerate(parts):
                first, last = offsets[a], offsets[b - 1] + 1
                piece = text[first:last]
                tokens.append(Token(piece, first, last, False, gap if n == 0 else "",
                                    key=None if script == DEFAULT_SCRIPT else script.fold(piece),
                                    glued=n > 0, folded=source[a:b].casefold(), part=True))
        elif fused:
            # each part reads as a word of its own: the gap is a space, the span is the part
            for n, (a, b, norm) in enumerate(fused):
                first, last = offsets[a], offsets[b - 1] + 1
                tokens.append(Token(text[first:last], first, last, False, gap if n == 0 else " ", folded=norm))
        else:
            key = None
            if script != DEFAULT_SCRIPT:
                key = latin if is_digits else script.fold(letters)
            elif is_digits and latin != word:
                key = latin
            period = (period_ordinals is not None and is_digits and not suffix
                      and match.group().isdigit() and _period_ordinal(text, start, end, period_ordinals)) \
                or (day_month and is_digits and not suffix and _DAY_MONTH.fullmatch(latin) is not None
                    and _DAY_MONTH_END.match(text, end) is not None)
            tokens.append(Token(word, start, end, is_digits, gap, suffix, key=key, folded=folded,
                                attached=after_joiner, period_ordinal=period,
                                measured=is_digits and _measured(text, start, end)))
        previous_end = end
    if compounds:
        tokens = _join_compounds(text, tokens, compounds)
    if unspaced is not None:
        tokens = _split_unspaced(tokens, number_words or frozenset(), unspaced, script, unspaced_cues or {},
                                 cued_numbers)
    if number_words is None:
        return tokens
    if script.joiner_prefixes or script.clitic_prefixes:
        tokens = _split_prefixes(tokens, number_words, script)
    if phrases:
        tokens = _merge_phrases(text, tokens, phrases)
    return _link_apostrophes(_note_elisions(_drop_compound_nouns(text, tokens, number_words, halves, half_units)),
                             number_words, script)


def _link_apostrophes(tokens: list[Token], number_words: frozenset[str], script: Script) -> list[Token]:
    """An apostrophe that ends a number word that the lexicon lists with it
    ("seba'") does not part it from the next word."""
    found = list(tokens)
    for k in range(1, len(tokens)):
        gap = tokens[k].gap.translate(_APOSTROPHES)
        if gap[:1] == "'" and gap[1:].isspace() and script.fold(tokens[k - 1].text + "'") in number_words:
            found[k] = replace(tokens[k], gap=gap[1:])
    return found


def _measured(text: str, start: int, end: int) -> bool:
    """A percent sign follows the digits, or a currency sign stands beside them."""
    before, after = text[:start].rstrip()[-1:], text[end:].lstrip()[:1]
    return after != "" and (after in "%٪‰" or unicodedata.category(after) == "Sc") \
        or before != "" and unicodedata.category(before) == "Sc"


# A key suffix that no lexicon word holds, so the piece reads as a word.
WORD_ONLY = "\0"


def _split_unspaced(tokens: list[Token], number_words: frozenset[str], unspaced: frozenset[str],
                    script: Script, cues: dict, cued_numbers: frozenset[str] = frozenset()) -> list[Token]:
    """Each word cut into the longest number word or unspaced word at each
    letter, or the letter alone where none starts. An unspaced word right after
    a number word is not cut where it starts with a number word, so "万一" stays out of "一万一千", and neither is
    a cued word whose first matching cue says "number". A cued number word
    with no "number" cue reads as a word.
    Each piece after the
    first links to the one before it, and a word with no gap before it links
    to the token before it."""
    surfaces = number_words | unspaced
    longest = max(map(len, surfaces), default=1)
    found: list[Token] = []

    def cut_whole(key: str, word: str, end: int, index: int, linked: bool) -> bool:
        before = script.fold(word[:end - len(key)])
        rest = script.fold(word[end:])
        if not rest and index + 1 < len(tokens) and tokens[index + 1].gap == "" and not tokens[index + 1].is_digits:
            rest = script.fold(tokens[index + 1].text)
        # across a space a cue sees the word before only for a word that ends there: "一 百", not "五 百姓"
        prev = found[-1].norm if found and (linked or spaced and not rest) else None
        for cue in cues.get(key, ()):
            # a cue of two letters or more is the end of the text before the word: "分之" before "百"
            if ((cue.prev is None or prev in cue.prev or any(len(w) > 1 and before.endswith(w) for w in cue.prev))
                    and (cue.next is None or any(_starts(rest, w) for w in cue.next)
                         # "@end": the numeral and this word are the whole text
                         or "@end" in cue.next and not rest and len(tokens) == 1 and all(c in cue.prev for c in before))):
                return cue.then != "number"
        return True

    for index, token in enumerate(tokens):
        if token.is_digits:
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
            if key in cued_numbers and cut_whole(key, word, k + size, index, linked or k > 0):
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


def _strip_clitic(key: str, number_words: frozenset[str], script: Script) -> str | None:
    """The number word left when a clitic prefix comes off ``key``."""
    for prefix in sorted(script.clitic_prefixes, key=len, reverse=True):
        rest = key[len(prefix):]
        if key.startswith(prefix) and (len(prefix) > 1 or len(rest) >= script.clitic_min_rest) and rest in number_words:
            return rest
    return None


def _prefix_of(word: str, stripped: str | None) -> str:
    return "" if stripped is None or stripped == word else word[:len(word) - len(stripped)]


def _split_prefixes(tokens: list[Token], number_words: frozenset[str], script: Script) -> list[Token]:
    """Each word that is no number word but holds one after a prefix: a
    joiner prefix becomes a joiner token of its own, with the rest of the
    word glued to it ("وعشرون" is "و" and "عشرون"); a clitic prefix stays in
    the text of the word and leaves its lookup ("الثالث" reads "ثالث")."""
    found: list[Token] = []
    for token in tokens:
        if token.is_digits or token.norm in number_words:
            found.append(token)
            continue
        split = _joiner_split(token, number_words, script)
        if split:
            joiner, rest = split
            stripped = rest.norm if rest.norm in number_words else _strip_clitic(rest.norm, number_words, script)
            found += [joiner, replace(rest, key=stripped, prefix=_prefix_of(rest.norm, stripped))]
            continue
        stripped = _strip_clitic(token.norm, number_words, script)
        found.append(token if stripped is None else replace(token, key=stripped, clitic=True,
                                                            prefix=_prefix_of(token.norm, stripped)))
    return found


def _joiner_split(token: Token, number_words: frozenset[str], script: Script) -> tuple[Token, Token] | None:
    """The joiner prefix and the rest of ``token`` when the rest is a number
    word, with or without a clitic prefix. The marks on the prefix letter go
    with the prefix ("وَ")."""
    for cut in range(len(token.text) - 1, 0, -1):
        head, rest = token.text[:cut], token.text[cut:]
        if script.fold(head) not in script.joiner_prefixes or unicodedata.category(rest[0]).startswith("M"):
            continue
        key = script.fold(rest)
        if key in number_words or _strip_clitic(key, number_words, script):
            middle = token.start + cut
            return (replace(token, text=head, end=middle, key=script.fold(head)),
                    Token(rest, middle, token.end, False, "", key=key, attached=True))
    return None


def _split_compound(word: str, parts: frozenset[str], inner: frozenset[str],
                    shared_letter: bool = False, last: frozenset[str] = frozenset(),
                    key=str.casefold) -> list[tuple[int, int]]:
    """The offsets of the fewest parts that ``word`` splits into, each one in
    ``parts`` after ``key`` folds it, no ``inner`` part at either end and no
    ``last`` part before the end; [] when
    it splits in no way. Among splits with as many parts, the one with the
    longest last part wins. With ``shared_letter``, a part that ends in a
    double letter shares its last letter with the next part ("ettusen" is
    "ett" and "tusen"), so the two parts overlap by one letter."""
    longest = max(map(len, parts), default=0)
    # best[k]: the fewest parts that cover word[:k], as a list of offsets
    best: dict[int, list[tuple[int, int]]] = {0: []}
    for covered in range(len(word)):
        if covered not in best:
            continue
        starts = [covered]
        if shared_letter and covered >= 2 and word[covered - 1] == word[covered - 2]:
            starts.append(covered - 1)
        for start in starts:
            for end in range(min(len(word), start + longest), covered, -1):
                part = key(word[start:end])
                if part not in parts or (part in inner and (start == 0 or end == len(word))) \
                        or (part in last and end < len(word)):
                    continue
                split = best[covered] + [(start, end)]
                if end not in best or len(split) < len(best[end]):
                    best[end] = split
    found = best.get(len(word), [])
    return found if len(found) > 1 else []


def _split_fused(word: str, suffixes: frozenset[str], cardinals: dict[str, str],
                 joiner: tuple[str, str]) -> list[tuple[int, int, str]]:
    """(start, end, word) of each part of a cardinal with a denominator suffix in one word: "treintaidosavos"
    is "treinta", "y", "dos" and the suffix "avos". ``cardinals`` gives the number word of each form with no
    acute accent, as the word holds it ("veintidosavos"). ``joiner`` is the letters of the joiner inside the
    word and the joiner word they stand for. The suffix may share its first letter with the cardinal
    ("cuarentavos")."""
    inner = {joiner[0]: joiner[1]} if joiner[0] else {}
    parts = frozenset(cardinals) | frozenset(inner)
    for suffix in sorted(suffixes, key=len, reverse=True):
        stem = word[:-len(suffix)]
        if not stem or not word.endswith(suffix):
            continue
        for cardinal in (stem, stem + suffix[0]):
            split = [(0, len(cardinal))] if cardinal in cardinals else _split_compound(cardinal, parts, frozenset(inner))
            if split:
                return [(a, min(b, len(stem)), inner.get(cardinal[a:b]) or cardinals[cardinal[a:b]])
                        for a, b in split] + [(len(stem), len(word), SUFFIX_MARK + suffix)]
    return []


def _period_ordinal(text: str, start: int, end: int, cues: PeriodCues) -> bool:
    """True when a period, one space and a word follow the digits from
    ``start`` to ``end``, and a cue shows the period marks an ordinal: "am
    3. Mai", "17. mai", not "i 1905. Dette" or "3." at a text end."""
    after = _NEXT_WORD.match(text, end)
    if after is None:
        return False
    word = after.group(1)
    if cues.space_groups and (groups := _GROUPS_BEFORE.search(text, max(0, start - 64), start)):
        start = groups.start()
    if sum(c.isdigit() for c in text[start:end]) <= cues.free_digits or (cues.lowercase and word[0].islower()):
        return True
    before = _PREVIOUS_WORD.search(text, max(0, start - 64), start)
    return before is not None and before.group(1).casefold() in cues.before


# The marks that may stand between the words of a compound. A hyphen and a
# space stand for each other ("dètz-e-sèt", "dètz e sèt"); a space next to an
# apostrophe is part of it ("bint' uito"); each apostrophe sign stands for the
# straight one; a period and each dot sign stand for the middle dot
# ("mil.lèsim", "mil•lèsim").
# Before the lookup form of a denominator suffix cut from its word: no free word starts with it.
SUFFIX_MARK = "-"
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


def _drop_compound_nouns(text: str, tokens: list[Token], number_words: frozenset[str],
                         halves: frozenset[str], half_units: frozenset[str]) -> list[Token]:
    """The tokens without the words of each compound joined by hyphens or
    dot signs that holds a word outside ``number_words``. The token after a dropped word gets the
    text since the last kept token as its gap, so it links to nothing. A
    kept word with only a space between it and the compound notes the noun
    beside it, for an article ("um guarda-chuva", "liburu-denda bat"). A unit
    right after a half is no such word: "une demi-heure" is half an hour."""
    dropped = set()
    start = 0
    for i in range(1, len(tokens) + 1):
        if i < len(tokens) and (tokens[i].gap == "-" or tokens[i].gap in _WORD_DOTS or tokens[i].glued):
            continue
        compound = tokens[start:i]
        if len(compound) > 1 and any(not t.is_digits and t.norm not in number_words
                                     and not (k > start and t.norm in half_units and tokens[k - 1].norm in halves)
                                     for k, t in enumerate(compound, start)):
            dropped.update(k for k in range(start, i) if not tokens[k].is_digits)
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
