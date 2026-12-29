"""Find the numbers of a text: the leftmost longest reading at each position."""
import json
import unicodedata
import re
from dataclasses import replace
from functools import cache, lru_cache
from pathlib import Path

from linguatag import closest_lang, default_region, likely_script, standardize_lang

from numtag import digits
from numtag.digits import Rational
from numtag.grammar import Grammar, Parse, Pieces
from numtag.lexicon import (CARDINAL_ROLES, LEXICONS, SCALE_ROLES, Lexicon, Scale, UnsupportedLanguageError,
                            is_reader, load, writer_block)
from numtag.lexicon import revision as lexicon_revision
from numtag.mention import DigitRun, Form, Kind, MixedMeasure, NumberMention, Part, Reason, Role
from numtag.roman import roman_numerals
from numtag.tokenize import (
    FRACTION_CHARACTERS, SIGNS, SLASHES, SUFFIX_MARK, Token, fold, priced_before, proper_fraction, tokenize)

# The Arabic-Indic and the Extended Arabic-Indic digits, and the Arabic decimal separator.
EASTERN_DIGITS = ("٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹")
EASTERN_DECIMAL_MARK = "٫"
# The marks that close a phrase right behind a word.
STOPS = ".,;:!?…)]}\"'»”’״׃"

# A weak number: an article alone before a noun, or a word with a common
# meaning that is no number. Scores are deterministic, not probabilities.
AMBIGUOUS_CONFIDENCE = 0.4
# The score of a mention, by the reason it is not sure.
CONFIDENCE = {None: 1.0, Reason.ARTICLE: 0.3, Reason.HOMOGRAPH: AMBIGUOUS_CONFIDENCE}

# linguatag puts two regions of one language at 5 or less, an Arabic lect at 5 from "ar" and a member of Marwari at 4
# from "mwr". Another language that shares the region can be as near ("gsw" and "de-CH"): the tag tests name each one.
SAME_LANGUAGE = 5
# The lexicon that a language with no lexicon reads, for each language that reads the words of another one.
NEIGHBOURS = {language: row["lexicon"] for language, row in json.loads(
    (Path(__file__).parent / "neighbours.json").read_text(encoding="utf-8")).items()}


@lru_cache(maxsize=4096)
def lexicon_name(lang: str) -> str:
    """The lexicon file for a language tag: the file of the whole tag when there is one ("pt-BR"
    reads pt-BR, "fr_be" fr-BE), else the file of its language and its likely script ("sr-Latn-BA" and
    "sr-ME" read sr-Latn), else the closest file of its language ("pt" reads pt-PT, "no" reads Bokmål, nb,
    "de-AT" reads de). An Arabic lect in Arabic script reads ar when it has no file, and a
    member of Marwari in Devanagari reads mwr. Any other language with no file raises, unless
    ``neighbours.json`` names a file for it ("bs" reads hr, and "vro" raises)."""
    tag = standardize_lang(lang)
    if tag in LEXICONS:
        return tag
    name = closest_lang(tag, LEXICONS, max_distance=0)
    if name is None or default_region(name) != default_region(tag):
        language = tag.partition("-")[0]
        name = NEIGHBOURS.get(language) or closest_lang(language, LEXICONS, max_distance=SAME_LANGUAGE)
        if name is not None and (script := likely_script(tag)):
            name = closest_lang(f"{language}-{script}", LEXICONS, max_distance=0) or name
    if name is None:
        raise UnsupportedLanguageError(f"no lexicon for language {lang!r}")
    return name


@cache
def languages() -> tuple[str, ...]:
    """The name of each lexicon that reads numbers: the languages that ``tag_numbers`` reads. A writer-only
    lexicon is in ``writer_languages`` only."""
    return tuple(name for name in LEXICONS if is_reader(name))


@cache
def writer_languages() -> tuple[str, ...]:
    """The name of each lexicon that has a writer: the languages that ``spell`` writes."""
    return tuple(name for name in LEXICONS if writer_block(name) is not None)


def revision(lang: str) -> str:
    """The sha256 of the canonical bytes of the lexicon that ``lang`` reads, with its base lexicon
    merged in. It changes when any word or setting of the lexicon changes."""
    return lexicon_revision(lexicon_name(lang))


def _rejoin(text: str, tokens: list[Token], lexicon: Lexicon) -> list[Token]:
    """A word split at a character of ``word_chars`` stays one word unless its
    pieces make one number: "دو‌سه" is not read."""
    marks = lexicon.script.word_chars
    groups: list[list[Token]] = []
    for token in tokens:
        if groups and not token.is_fraction and not text[groups[-1][-1].end:token.start].strip(marks):
            groups[-1].append(token)
        else:
            groups.append([token])
    found = []
    for group in groups:
        start, end = group[0].start, group[-1].end
        if len(group) > 1 and [m.char_span for m in _tag_run(text, text, lexicon, group)] != [(start, end)]:
            group = [Token(text[start:end], start, end, False, group[0].gap, key=lexicon.script.fold(text[start:end]))]
        found += group
    return found


def lexicon_of(lang: str, scale: Scale | str | None = None) -> Lexicon:
    return load(lexicon_name(lang), Scale(scale) if scale else None)


def eastern_table(lexicon: Lexicon) -> dict[int, str]:
    """The Eastern digits as ASCII digits, and the Arabic decimal separator as the decimal mark of the language."""
    table = {ord(char): str(n) for run in EASTERN_DIGITS for n, char in enumerate(run)}
    return {**table, ord(EASTERN_DECIMAL_MARK): lexicon.decimal_mark}


def tag_numbers(text: str, lang: str, *, scale: Scale | None = None,
                native_digits: bool = False) -> list[NumberMention]:
    """Every non-overlapping number in ``text``, in reading order. With ``native_digits``, the Arabic-Indic and
    Extended Arabic-Indic digits read as the digits they write in every language ("١٢" is 12), and
    the Arabic decimal separator as the decimal mark of the language. An underscore between two letters
    reads as a space ("twenty_one" is 21)."""
    lexicon = lexicon_of(lang, scale)
    # each change puts one character in the place of one, so the spans of the tokens fit the text as written
    original = text
    if native_digits:
        text = text.translate(eastern_table(lexicon))
    text = underscores_as_spaces(text)
    tokens = tokenize(text, lexicon)
    if lexicon.compound_at_word_chars:
        tokens = _rejoin(text, tokens, lexicon)
    short = [k for k, t in enumerate(tokens) if t.prefix and len(t.norm) < lexicon.script.clitic_min_rest]
    alone = _short_words_alone(tokens, lexicon, short)
    while True:
        # such a word keeps its article and is a word of its own, which ends a number like any other word
        words = [replace(t, key=None, clitic=False, prefix="", attached=False) if k in alone else t
                 for k, t in enumerate(tokens)]
        mentions: list[NumberMention] = []
        for run in _runs(words, lexicon):
            mentions += _tag_run(text, original, lexicon, run)
        # a short word that ends its mention joined no word after it ("ناقص الست", "مئة والست"): it is a word
        unjoined = {k for k in short if k not in alone and not any(
            m.char_span[0] <= tokens[k].start and tokens[k].end < m.char_span[1] for m in mentions)}
        if not unjoined:
            break
        alone |= unjoined
    tokens = words
    # a number that stops before the suffix of its own word is no number: "seisavos" holds no six
    suffixes = {t.start for t in tokens if not t.is_digits and t.norm.startswith(SUFFIX_MARK)}
    mentions = [m for m in mentions if m.char_span[1] not in suffixes]
    # "1/0" is a fraction with a zero denominator: it has no value, so its
    # digits give no mention. A chain of slashes ("3/5/2025") is no fraction.
    after_slash = [k > 0 and t.gap in SLASHES for k, t in enumerate(tokens)] + [False]
    no_value = [(tokens[k - 1].start, t.end) for k, t in enumerate(tokens)
                if after_slash[k] and tokens[k - 1].is_digits and t.is_digits and not t.norm.strip("0")
                and not after_slash[k - 1] and not after_slash[k + 1]]
    mentions = [m for m in mentions
                if not any(start < m.char_span[1] and m.char_span[0] < end for start, end in no_value)]
    mentions = _slash_fractions(text, original, lexicon, tokens, mentions, after_slash)
    for token, value, kind, reason, gender in roman_numerals(text, lexicon, tokens, [m.char_span for m in mentions]):
        span = (token.start, token.end)
        mentions.append(NumberMention(
            span, token.text, value, kind, Form.ROMAN, gender, CONFIDENCE[reason],
            reasons=frozenset() if reason is None else frozenset({reason}),
            parts=(Part(Role.COUNT, span, token.text, value),), lang=lexicon.lang))
    return sorted(mentions, key=lambda m: m.char_span)


def tag_digit_runs(text: str, lang: str) -> list[DigitRun]:
    """Every run of two or more spoken digits in ``text``, in reading order.

    A digit is a mention of ``tag_numbers`` that is one cardinal word from 0
    to 9 and no article. Only spaces stand between the digits of a run.
    """
    runs: list[DigitRun] = []
    run: list[NumberMention] = []
    for mention in tag_numbers(text, lang) + [None]:
        digit = (mention is not None and mention.kind is Kind.CARDINAL and mention.form is Form.WORDS
                 and len(mention.value) == 1 and Reason.ARTICLE not in mention.reasons)
        if digit and run and not text[run[-1].char_span[1]:mention.char_span[0]].strip(" "):
            run.append(mention)
            continue
        if len(run) > 1:
            start, end = run[0].char_span[0], run[-1].char_span[1]
            runs.append(DigitRun((start, end), text[start:end], "".join(m.value for m in run), tuple(run)))
        run = [mention] if digit else []
    return runs


def tag_mixed_measures(text: str, lang: str) -> list[MixedMeasure]:
    """Every whole number, unit word, joiner and fraction below one in ``text``.

    "due centimetri e mezzo" is one measure of 2.5. Exactly two words stand
    between the two mentions of ``tag_numbers``: the unit and a joiner of the
    language. A unit of ``units_before_half`` needs no joiner: vi "hai tháng
    rưỡi" is 2.5. The whole number is a cardinal that is not negative.
    """
    lexicon = load(lexicon_name(lang))
    mentions = tag_numbers(text, lang)
    measures = []
    for whole, part in zip(mentions, mentions[1:]):
        between = text[whole.char_span[1]:part.char_span[0]]
        words = between.split(" ")
        if (whole.kind is not Kind.CARDINAL or not whole.value.isdigit() or part.kind is not Kind.FRACTION
                or "-" in part.value or len(words) not in (3, 4) or words[0] or words[-1] or not words[1].isalpha()
                or (words[2].casefold() not in lexicon.joiners if len(words) == 4
                    else words[1].casefold() not in lexicon.units_before_half)):
            continue
        fraction = Rational.from_value(part.value)
        if digits.compare(fraction.numerator, fraction.denominator) >= 0:  # the part is one or more
            continue
        start = whole.char_span[1] + 1
        span = (whole.char_span[0], part.char_span[1])
        value = (Rational.from_value(whole.value) + Rational.from_value(part.value)).canonical()
        measures.append(MixedMeasure(span, text[span[0]:span[1]], value, words[1], (start, start + len(words[1])),
                                     (whole, part)))
    return measures


def _slash_fractions(text: str, original: str, lexicon: Lexicon, tokens: list[Token], mentions: list[NumberMention],
                     after_slash: list[bool]) -> list[NumberMention]:
    """A digit fraction with a slash, "3/4", or a fraction character, "¾", is one FRACTION mention. A sure
    cardinal right before it, with only a space between, makes a mixed
    number: "5 1/2" is 5.5, and a sign of the whole covers the fraction. Four
    digits with no group mark are no whole part, because they are mostly a
    year: "In 2023 1/3 of adults" is 2023 and 1/3. Only
    a fraction below one reads, so "24/7" and "50/50" keep their two numbers.
    So do a year behind the slash ("12/2008"), a chain of slashes ("12/05/2024"), a term with a leading zero
    ("03/04") and a numerator right after a sign ("5-1/2"). A whole number may touch a fraction character
    ("2½"), and a character that touches digits with no whole number ("3.5½", "½5") gives nothing. A scale word
    right after it takes the fraction as its count: "2 1/2 million"."""
    by_span = {m.char_span: m for m in mentions}
    by_end = {m.char_span[1]: m for m in mentions}
    by_start = {m.char_span[0]: m for m in mentions}
    consumed: set[tuple[int, int]] = set()
    fractions = []
    for k, bottom in enumerate(tokens):
        character = bottom.is_fraction
        if after_slash[k] == character or after_slash[k + 1] or not character and after_slash[k - 1]:
            continue
        first_term = k if character else k - 1
        top = tokens[first_term]
        signed = top.latin[0] in SIGNS
        terms = FRACTION_CHARACTERS[top.text.lstrip(SIGNS)] if character else (top.latin.lstrip(SIGNS), bottom.latin)
        scale_words, exponent = _scale_after(lexicon, tokens[k + 1:k + 3])
        longer = by_start.get(scale_words[0].start) if scale_words else None
        if longer and longer.char_span[1] == scale_words[-1].end:
            longer = None
        # A thousand can start a number with no count: "½ mil doscientos" is 0.5 and 1200. A million has a count.
        if longer and (exponent < 6 or longer.char_span[1] < scale_words[-1].end):
            scale_words, longer = [], None
        minus = None if signed else _minus_before(original, lexicon, tokens, first_term)
        start = minus.start if minus else top.start
        terms_read = [] if character else [by_span.get((start, top.end)), by_span.get((bottom.start, bottom.end))]
        if scale_words and terms_read[1:] == [None]:  # the denominator counts the scale word: "2 million" in "1/2 million"
            terms_read[1] = by_span.get((bottom.start, scale_words[-1].end))
        if not character and (not proper_fraction(original, top, bottom)
                              or any(m is None or m.kind != Kind.CARDINAL for m in terms_read)):
            continue
        behind_number = character and _is_digit(original[:top.start][-1:])
        # the joiner is glued to the character, or has a hyphen: ar "3 و½", he "3 ו-½"
        joiner = tokens[first_term - 1] if character and first_term and top.gap in ("", "-", "\u05be") \
            and tokens[first_term - 1].norm in lexicon.script.joiner_prefixes else None
        gap, last = (joiner.gap, first_term - 2) if joiner else (top.gap, first_term - 1)
        spaced = gap != "" and not gap.strip(" \u00a0\u202f")
        whole = by_end.get(tokens[last].end) if last >= 0 and (spaced or character and not joiner and gap == "") \
            and not (signed or after_slash[last]) else None
        # Four digits with no group mark are mostly a year: "In 2023 1/3 of
        # adults", "minus 2023 1/2".
        year = tokens[last].latin.lstrip(SIGNS)
        if whole and (whole.char_span in consumed or whole.kind != Kind.CARDINAL or whole.reasons
                      or (spaced and len(year) == 4 and year.isdigit())
                      or scale_words and any(p.role == Role.SCALE for p in whole.parts)):
            whole = None
        # "مليون ونصف" is 1500000, so "مليون و½" is no sure 1000000.5
        if joiner and whole and whole.parts[-1].role == Role.SCALE:
            whole = None
        if behind_number and not whole or character and _is_digit(original[top.end:top.end + 1]):
            continue
        value = Rational(*terms, signed)
        parts = (Part(Role.COUNT, (top.start, top.end), top.text, value.canonical()),) if character else (
                 Part(Role.COUNT, (top.start, top.end), original[top.start:top.end],
                      Rational(terms[0], negative=signed).canonical()),
                 Part(Role.DENOMINATOR, (bottom.start, bottom.end), original[bottom.start:bottom.end], terms[1]))
        first, form, gender, scale = start, Form.DIGITS, None, None
        if minus:
            value = -value
            parts = (Part(Role.MINUS, (minus.start, minus.end), original[minus.start:minus.end]),) + parts
        if whole:
            value = Rational(whole.value.lstrip(SIGNS)) + value
            if whole.text[0] in SIGNS or any(p.role == Role.MINUS for p in whole.parts):
                value = -value
            first, gender, scale = whole.char_span[0], whole.gender, whole.number_scale
            form = Form.DIGITS if whole.form == Form.DIGITS else Form.MIXED
            if joiner:
                parts = (Part(Role.JOINER, (joiner.start, joiner.end), original[joiner.start:joiner.end]),) + parts
            parts = whole.parts + parts
            consumed.add(whole.char_span)
        consumed.update(m.char_span for m in terms_read)
        end, kind = bottom.end, Kind.FRACTION
        if scale_words:
            end, value, form = scale_words[-1].end, value.scaled(exponent), Form.MIXED
            kind = Kind.CARDINAL if value.is_whole() else Kind.FRACTION
            gender, scale = _gender(lexicon, scale_words), _number_scale(lexicon, scale_words)
            word_span = (scale_words[0].start, end)
            consumed.update((word.start, end) for word in scale_words)
            if longer:  # ru "½ миллиона два раза": the words after the million are a number of their own
                consumed.add(longer.char_span)
                rest = _tag_run(text, original, lexicon, [t for t in tokens if end <= t.start < longer.char_span[1]])
                mentions = mentions + rest
                by_span.update((m.char_span, m) for m in rest)
                by_end.update((m.char_span[1], m) for m in rest)
            parts += (Part(Role.SCALE, word_span, original[word_span[0]:end], Rational("1").scaled(exponent).canonical()),)
        fractions.append(NumberMention((first, end), original[first:end], value.canonical(), kind, form, gender,
                                       number_scale=scale, parts=parts, lang=lexicon.lang))
    return [m for m in mentions if m.char_span not in consumed] + fractions


def _is_digit(char: str) -> bool:
    """A digit of any script, or a character with a value such as "²" and "½"."""
    return char != "" and unicodedata.category(char) in ("Nd", "No")


def _minus_before(text: str, lexicon: Lexicon, tokens: list[Token], first: int) -> Token | None:
    """The minus word right before the fraction that starts at token ``first``: "minus" in "minus ½"."""
    if not first or tokens[first - 1].norm not in lexicon.minus_words:
        return None
    # the longest idiom with the minus word, or the number that it is taken from
    context = max((2, *map(len, lexicon.minus_idioms)))
    run = _runs(tokens[max(0, first - context):first + 1], lexicon)[-1]
    if len(run) < 2 or not _is_minus(Grammar(lexicon, run), lexicon, run, len(run) - 2):
        return None
    word = run[-2]
    return word if word.norm not in lexicon.minus_alone or text[:word.start].strip() == "" else None


def _scale_after(lexicon: Lexicon, tokens: list[Token]) -> tuple[list[Token], int]:
    """The scale words at the start of ``tokens``, one or a smaller one before a larger one ("thousand million"), and
    their power of ten together."""
    words: list[Token] = []
    exponents: list[int] = []
    for word in tokens:
        found = {e.exponent for e in lexicon.readings.get(word.norm, ())
                 if e.role in ("scale_numeral", "scale_noun") and not e.ordinal and not e.count}
        if word.is_digits or len(found) != 1 or not word.links_to_previous() or exponents and exponents[-1] >= max(found):
            break
        words.append(word)
        exponents += found
    return words, sum(exponents)


def _short_words_alone(tokens: list[Token], lexicon: Lexicon, short: list[int]) -> set[int]:
    """The positions of the words whose article came off before a short rest and that no bare hundred, scale
    or teen word follows, and no joined word with the article: ar "الست" is "the lady", but "الست مئة" is
    600, "الست عشرة" is 16 and "الست والعشرون" is 26. Before a joined word without the article it is no
    number: "الست وعشرون" is the lady and 20."""
    alone = set()
    for k in short:
        after = tokens[k + 1:k + 3]
        if after and not after[0].prefix and (after[0].gap.isspace() or after[0].gap == "-") and any(
                entry.role in ("hundred", "scale_numeral", "teen") for entry in lexicon.readings.get(after[0].norm, ())):
            continue
        if len(after) == 2 and after[0].norm in lexicon.joiners and lexicon.definite(after[1]):
            continue
        alone.add(k)
    return alone


def underscores_as_spaces(text: str) -> str:
    """``text`` with a space for each underscore between two letters, one character for one, so every offset
    stays the same. A combining mark counts as a letter: hi "दो_सौ" is "दो सौ"."""
    if "_" not in text:
        return text
    chars = list(text)
    for k in range(1, len(chars) - 1):
        if chars[k] == "_" and unicodedata.category(chars[k - 1])[0] in "LM" \
                and unicodedata.category(chars[k + 1])[0] == "L":
            chars[k] = " "
    return "".join(chars)


def _runs(tokens: list[Token], lexicon: Lexicon) -> list[list[Token]]:
    """Stretches of tokens with only spaces or hyphens between them: a
    number never crosses punctuation. A clock word joins the digits it touches
    or follows with a period ("14.30h", "kl. 14.30"). Where the lexicon allows
    it, a comma after a scale word links a number word: "dois milhões,
    duzentos e trinta e seis mil" is one number."""
    runs: list[list[Token]] = []
    for k, token in enumerate(tokens):
        if runs and not _opens_number(lexicon, runs[-1][-1], token) and (
                token.links_to_previous() or _comma_between_classes(lexicon, runs[-1], token)
                     or _minus_before_clitic(lexicon, runs[-1][-1], token)
                     or _clock_word_joins(lexicon, runs[-1][-1], token)
                     or _smaller_class_follows(lexicon, tokens[k - 1:k + 2])):
            runs[-1].append(token)
        else:
            runs.append([token])
    return runs


def _opens_number(lexicon: Lexicon, previous: Token, token: Token) -> bool:
    """A word that opens a number does not join a number or a joiner before it: kab "mya u lxemsa" is 100 and 5.
    Digits after a scale word and a hyphen open one too: "$3bn-200k"."""
    return token.norm in lexicon.initial_words and (previous.norm in lexicon.joiners
                                                    or previous.norm in lexicon.readings) \
        or token.is_digits and token.gap == "-" and any(
            e.role in ("scale_numeral", "scale_noun") for e in lexicon.readings.get(previous.norm, ()))


def _minus_before_clitic(lexicon: Lexicon, previous: Token, token: Token) -> bool:
    """A minus word before a number word with an article prefix: ar "ناقص الألف" is -1000."""
    return previous.norm in lexicon.minus_words and token.gap.isspace() and lexicon.definite(token)


def _clock_word_joins(lexicon: Lexicon, previous: Token, token: Token) -> bool:
    """A clock word that touches the digits ("14.30h", "14.30Uhr"), and the
    digits after an abbreviated clock word and its period ("kl. 14.30")."""
    if token.is_digits:
        return token.gap.startswith(".") and token.gap[1:].isspace() and previous.norm in lexicon.clock_abbreviation
    return previous.is_digits and token.gap == "" and token.norm in lexicon.clock_after


def _smaller_class_follows(lexicon: Lexicon, tokens: list[Token]) -> bool:
    """Digits with a smaller scale word after a short scale word and its period: "3 Mio. 500 Tsd."."""
    if len(tokens) < 3 or not tokens[1].is_digits or not tokens[0].text.endswith(".") \
            or tokens[1].gap.strip(" ") != "." or not tokens[2].links_to_previous():
        return False
    upper, lower = ([e.exponent for e in lexicon.readings.get(t.norm, ()) if e.role in ("scale_numeral", "scale_noun")]
                    for t in (tokens[0], tokens[2]))
    return bool(upper and lower) and max(lower) < min(upper)


def _comma_between_classes(lexicon: Lexicon, run: list[Token], token: Token) -> bool:
    """The classes go from the largest down, so the class after the comma
    is smaller: "dois milhões, mil e quinhentos" is one number, and "dois
    mil, milhões de pessoas" is two thousand and then a noun phrase."""
    previous = run[-1]
    if not (lexicon.comma_between_classes and token.gap.startswith(",") and token.gap[1:].isspace()
            and not previous.is_digits and not token.is_digits):
        return False
    classes = ("scale_numeral", "scale_noun")
    after = lexicon.readings.get(token.norm, ())
    if lexicon.scale_before_count:
        # "elfu mia moja, mia mbili": the count stands between the scale word and the comma
        if not (previous.is_digits or lexicon.readings.get(previous.norm)) or not any(e.role in (*classes, "hundred") for e in after):
            return False
        previous = next((t for t in reversed(run) if any(e.role in classes for e in lexicon.readings.get(t.norm, ()))), previous)
    scales = [e.exponent for e in lexicon.readings.get(previous.norm, ()) if e.role in classes]
    return bool(scales) and any(e.role != "half" for e in after) \
        and all(e.exponent < max(scales) for e in after if e.role in classes)


def _full_years(text: str, grammar: Grammar, lexicon: Lexicon, run: list[Token], i: int) -> bool:
    """The word at ``i`` is "만" (full) before an age: a number below 1000 and a word of ``age_nouns``."""
    if run[i].norm not in lexicon.full_years or i + 1 == len(run):
        return False
    # "만 오천 살" (15000 years) is no age of a person
    if any(len(p.value.numerator) > 3 for p in grammar.numbers(i + 1)):
        return False
    if run[i + 1].is_digits:
        # a word glued to digits is no token of the run: "5세"
        noun = re.match(r"\w+", text[run[i + 1].end:])
        return bool(noun) and noun.group() in lexicon.age_nouns
    after = next((k for k in range(i + 1, len(run)) if run[k].norm not in lexicon.readings
                  or k > i + 1 and run[k].norm in lexicon.age_nouns), None)
    return after is not None and run[after].norm in lexicon.age_nouns


def _tag_run(text: str, original: str, lexicon: Lexicon, run: list[Token]) -> list[NumberMention]:
    """The numbers of ``run``. The tokens are from ``text``, and a mention shows ``original``, the text as written."""
    marks = re.match(r"\W*", text[run[-1].end:]).group()
    # "$2000 millions": digits with a currency sign are no year
    priced = frozenset(k for k, t in enumerate(run[:-1]) if t.is_digits
                       and any(e.after_year for e in lexicon.readings.get(run[k + 1].norm, ()))
                       and priced_before(text, run[:k + 1], lexicon))
    grammar = Grammar(lexicon, run, after=marks if run[-1].end + len(marks) < len(text) else "", priced=priced)
    whole = text.strip()
    mentions = []
    number_end = -1  # the run index after the last number
    count_end = -1  # the run index after the last sure cardinal
    i = 0
    while i < len(run):
        if name := lexicon.name_at("number_names", run, i):
            i += len(name)  # "سه شنبه" is Tuesday: a name holds no number
            continue
        if _full_years(text, grammar, lexicon, run, i):
            i += 1
            continue
        negative = _is_minus(grammar, lexicon, run, i)
        start = i + 1 if negative else i
        # "-2 milhões e meio" is minus two and a half million: the sign of a
        # digit string that starts a number applies to the whole number
        signed = _signed(run[start])
        reader = grammar.unsigned_at(start) if signed else grammar
        # a number starts and ends at the edges of a word, never inside one
        best = None if run[i].glued or not _may_start(lexicon, run[start]) else _longest_number(reader, lexicon, run, start)
        if best is None:
            i += 1
            continue
        # "gari lina kasoro tatu": the car has three defects
        if negative and run[i].norm in lexicon.minus_alone and not (
                i == 0 and best.end == len(run) and whole.rstrip(".!?") == text[run[0].start:run[-1].end]):
            negative, i = False, start
        if _part_of_a_fraction(reader, lexicon, run, start, best):
            i += 1
            continue
        if _part_of_vague(lexicon, run, i, best.end):
            i = best.end
            continue
        if not negative and (
                _starts_after_a_word(lexicon, run, start, best)
                or _percent_word(lexicon, run, start, best, number_end) or _not_a_single(lexicon, run, start, best)
                # "öt hét" is five weeks: right after a sure cardinal, a word
                # that is also a noun is the noun that the cardinal counts
                or i == count_end and best.end == start + 1 and run[start].norm in lexicon.nouns_after_count):
            i += 1
            continue
        cue = _verdict(lexicon, run, start, best, negative)
        if cue == "word":
            i = start if negative else best.end
            continue
        alone = whole == text[run[start].start:run[start].end]
        reason = _reason(reader, lexicon, run, start, best, alone=alone, signed=negative, cue=cue)
        mentions.append(_mention(original, lexicon, run, i, start, best, reason, signed))
        count_end = best.end if mentions[-1].kind == Kind.CARDINAL and reason is None else -1
        i = number_end = best.end
    return mentions


def _may_start(lexicon: Lexicon, token: Token) -> bool:
    word = token.norm
    return (token.is_digits or word in lexicon.readings or word in lexicon.articles or word in lexicon.ordinal_particles
            or word in lexicon.ordinal_particles_after_noun or word in lexicon.fraction_per_hundred
            or word in lexicon.fraction_over_starts)


def _longest_number(grammar: Grammar, lexicon: Lexicon, run: list[Token], start: int) -> Parse | None:
    """The longest reading from ``start`` that ends at the edge of a word and, where the language marks a skipped place,
    marks each one."""
    parses = [p for p in grammar.numbers(start) if _whole_words(grammar, run, start, p)
              and (not lexicon.joiner_marks_gap or _fraction_terms_marked(lexicon, run, p)
                   or _gaps_marked(lexicon, run[start:p.end])
                   or _abbreviated_place(lexicon, run[start:p.end]) and _gaps_marked(lexicon, run[start:p.end - 1]))
              and not _ends_in_a_name(lexicon, run, start, p.end)]
    return max(parses, key=lambda p: p.end, default=None)


def _part_of_a_fraction(grammar: Grammar, lexicon: Lexicon, run: list[Token], start: int, parse: Parse) -> bool:
    """True for a cued word beside a denominator-first particle: it is a number only inside the whole fraction."""
    return parse.end == start + 1 and run[start].norm in lexicon.cued_numbers and (
        grammar.particle_end(parse.end) is not None
        or any(grammar.particle_end(start - len(p)) == start for p in lexicon.denominator_first_particles if len(p) <= start))


def _part_of_vague(lexicon: Lexicon, run: list[Token], i: int, end: int) -> bool:
    """True when the number from ``i`` to ``end`` is part of a vague quantity: "yüz binlerce", and "birkaç on bin", a count
    word, or a count word and a scale word, after the vague word."""
    count = run[i:end]
    return count[0].norm in lexicon.vague_count and (
        len(count) == 1 and end < len(run) and run[end].norm in lexicon.vague_after_count
        or i > 0 and run[i - 1].norm in lexicon.vague_before_count
        and (len(count) == 1 or len(count) == 2 and any(
            e.role in SCALE_ROLES for e in lexicon.readings.get(count[1].norm, ()))))


def _starts_after_a_word(lexicon: Lexicon, run: list[Token], start: int, parse: Parse) -> bool:
    """True when a "starts" cue cuts the first word off a longer number: "يوم التلات مية" is Tuesday and 100."""
    return parse.end > start + 1 and not run[start].is_digits and lexicon.cue(
        lexicon.readings.get(run[start].norm, ()), run[start - 1] if start > 0 else None, run[start + 1],
        starts=True) == "word"


def _verdict(lexicon: Lexicon, run: list[Token], start: int, parse: Parse, negative: bool) -> str | None:
    """What the words around a number say: "number", "homograph", "word" (it is no number) or None."""
    before = run[start - 1] if start > 0 else None
    after = run[parse.end] if parse.end < len(run) else None
    # a cue decides only a lone word: "vigésimo segundo" stays 22
    cue = None if parse.end != start + 1 or run[start].is_digits else lexicon.cue(
        lexicon.readings.get(run[start].norm, ()), before, after)
    # "구조" is 9 x 10^12 and "rescue": a number in one word that the lexicon lists as another word
    if cue != "word" and not negative and (cues := lexicon.homograph(run[start:parse.end])) is not None:
        cue = lexicon.verdict(cues, before, after) or "homograph"
    if cue != "word" and lexicon.after_short_form and _price_and_count(lexicon, run, start, parse):
        cue = "homograph"
    return cue


def _mention(text: str, lexicon: Lexicon, run: list[Token], i: int, start: int, parse: Parse, reason: Reason | None,
             signed: bool) -> NumberMention:
    """The mention of ``parse``, which starts at ``start``, or at ``i`` with a minus word. ``signed``: its digits hold the
    sign."""
    value, pieces, words = parse.value, parse.parts, run[start:parse.end]
    if lexicon.last_place_abbreviated and (place := _abbreviated_place(lexicon, words)):
        # the grammar reads the digit as units: "一百五" is 105 + 5 x 9 = 150
        digit = next(e.value for e in lexicon.readings[words[-1].norm] if e.role == "unit")
        shift = Rational(digit) * Rational(str(10 ** (place - 1) - 1))
        value = value + shift
        # the part that holds the digit takes the same shift
        role, first, end, part_value = pieces[-1]
        pieces = pieces[:-1] + ((role, first, end, part_value + shift),)
    if signed:
        # the digit string is one part with its sign: "-2" is -2
        role, first, end, part_value = pieces[0]
        pieces = ((role, first, end, -part_value),) + pieces[1:]
    if start > i:
        pieces = ((Role.MINUS, i, start, None),) + pieces
    kind = _kind(lexicon, words, parse)
    # "היום השני" is the second day; "השני עשר" stays 12
    if len(words) == 1 and (lexicon.script.fold(words[0].text) in lexicon.lone_ordinals
                            or start == i and words[0].norm in lexicon.ordinals_before_stop
                            and _before_stop(lexicon, text, words[0].end)):
        kind = Kind.ORDINAL
    span = (run[i].start, words[-1].end)
    return NumberMention(
        span, text[span[0]:span[1]], (-value if signed != (start > i) else value).canonical(), kind, _form(words),
        _gender(lexicon, words), CONFIDENCE[reason], number_scale=_number_scale(lexicon, words),
        reasons=frozenset() if reason is None else frozenset({reason}), parts=_parts(text, run, pieces),
        lang=lexicon.lang)


def _before_stop(lexicon: Lexicon, text: str, end: int) -> bool:
    """Whether the text ends at ``end``, or a mark that closes a phrase stands there. A quote or a bracket after a space
    opens the next phrase: "שני \"מומחים\"" is two "experts". A comma before a number lists counts: "שני, שלושה ילדים" is two
    or three children."""
    rest = text[end:]
    if rest.startswith(",") and (following := rest[1:].split(maxsplit=1)):
        return not following[0][0].isdecimal() and fold(following[0].strip(STOPS)) not in lexicon.readings
    return not rest.strip() or rest[0] in STOPS


def _parts(text: str, run: list[Token], pieces: Pieces) -> tuple[Part, ...]:
    """The parts of a parse, with their character spans in ``text``."""
    parts = []
    for role, start, end, value in pieces:
        span = (run[start].start, run[end - 1].end)
        parts.append(Part(role, span, text[span[0]:span[1]], None if value is None else value.canonical()))
    return tuple(parts)


def _signed(token: Token) -> bool:
    return token.is_digits and not token.suffix and not token.period_ordinal and token.latin[:1] in SIGNS


def _not_a_single(lexicon: Lexicon, run: list[Token], start: int, parse: Parse) -> bool:
    """True when the word for one follows a negative particle: ru "ни
    одного", pl "ani jednego" mean "not a single", no count."""
    return (parse.end == start + 1 and start > 0 and not run[start].is_digits
            and run[start - 1].norm in lexicon.negative_particles and parse.value.canonical() == "1")


def _percent_word(lexicon: Lexicon, run: list[Token], start: int, parse: Parse, number_end: int) -> bool:
    """True when the word at ``start`` ends a percent phrase after a number
    ("vint per cent", "20 per cent"), after a slot that holds a number
    ("{brightness} per cent de brillantor"), or alone ("per cent", a line of
    a vocabulary file). After a number the word may be followed by a joiner
    ("por ciento y cinco"): the words after the joiner are a new number.
    "Ho he venut per cent." (for a hundred) and "per cent vint" (for 120)
    keep their number."""
    if run[start].is_digits:
        return False
    one_word = parse.end == start + 1
    if not one_word and run[start + 1].norm not in lexicon.joiners:
        return False
    for phrase in lexicon.percent_phrases:
        head = start - len(phrase) + 1
        if head >= 0 and tuple(t.norm for t in run[head:start + 1]) == phrase \
                and (number_end == head
                     # "cien por cien y cinco": the number "cien" opens the phrase "cien por cien"
                     or number_end == head + 1 and not one_word
                     or one_word and (
                    lexicon.percent_phrase_is_no_number
                    or head == 0 and (run[0].gap.rstrip().endswith("}") or parse.end == len(run)))):
            return True
    return False


def _is_minus(grammar: Grammar, lexicon: Lexicon, run: list[Token], i: int) -> bool:
    """A minus word that starts a number: not after a number ("cinco menos
    dois"), not inside an idiom ("pelo menos dois") and not at the end of a
    run ("Quero menos.")."""
    if i + 1 == len(run) or run[i].is_digits or run[i].norm not in lexicon.minus_words:
        return False
    if i > 0 and (run[i - 1].is_fraction or grammar.starts_number(i - 1)):
        return False
    words = [t.norm for t in run[:i + 1]]
    return not any(tuple(words[-len(idiom):]) == idiom for idiom in lexicon.minus_idioms)


def _whole_words(grammar: Grammar, run: list[Token], start: int, parse: Parse) -> bool:
    """True when the tokens of ``parse`` from ``start`` end at the edge of a
    word, and no form before the last one closes the number with a case
    ending ("yüzde" ends its number, so "yüzde elli" is no 150), except the
    form that names the parts of a fraction ("üçte bir")."""
    end = parse.end
    if end < len(run) and run[end].glued:
        return False
    if any(e.spaced for e in grammar.lex.of(run[end - 1].norm, "ordinal_ending")):
        end -= 1  # "백다섯 번째": the ending stands after the closed number
    return not any(grammar.closes(k) for k in range(start, end - 1) if k != parse.parts_at)


_PLACE_ROLES = ("ten", "hundred", "ten_multiplier", "hundred_multiplier", "scale_numeral", "scale_noun")


def place_of(lexicon: Lexicon, word: str) -> int | None:
    """The power of ten that a place word names, or None for another word."""
    for entry in lexicon.readings.get(word, ()):
        if entry.role in _PLACE_ROLES:
            return entry.exponent if entry.exponent else len(entry.value) - 1
    return None


def _ends_in_a_name(lexicon: Lexicon, run: list[Token], start: int, end: int) -> bool:
    """True when the last word of a number of several words starts a name: vi "mười triệu tư liệu" holds 10^7 and "tư liệu"
    (documents)."""
    return bool(lexicon.names_after_number) and end - start > 1 and lexicon.starts_name(
        run, end - 1, after_unit=place_of(lexicon, run[end - 2].norm) != 1)


def _price_and_count(lexicon: Lexicon, run: list[Token], start: int, parse: Parse) -> bool:
    """True when the end of the number can also count the noun after it: vi "một triệu hai vé" is 1200000 tickets, and
    also a million for two tickets, and "ba mươi nghìn mười quả" is 30000 for ten eggs. The year after its noun is sure."""
    words = run[start:parse.end]
    if parse.end == len(run) or run[parse.end].norm in lexicon.after_short_form or parse.decimal:
        return False
    if _abbreviated_place(lexicon, words):
        return not any(e.next_place for e in lexicon.readings[words[-1].norm])
    if start > 0 and any(e.before_decimals for e in lexicon.readings.get(run[start - 1].norm, ())):
        return False
    places = [0 if t.is_digits else place_of(lexicon, t.norm) or 0 for t in words]
    scale = max((k for k, place in enumerate(places) if place > 2), default=len(words))
    rest = words[scale + 1:]
    # vi "không trăm" names the empty hundreds: "hai nghìn không trăm hai mươi người" is 2020 people
    return bool(rest) and max(places[scale + 1:]) == 1 and not any(
        t.norm in lexicon.joiners or lexicon.of(t.norm, "hundred") for t in rest)


def _abbreviated_place(lexicon: Lexicon, words: list[Token]) -> int | None:
    """The place of the word before a last lone digit that takes the next
    lower place: zh "一百五" gives 2, as 五 stands for 50."""
    if not lexicon.last_place_abbreviated or len(words) < 2 or words[-1].is_digits:
        return None
    # where no space stands between words, a space before the digit starts a new number: "一百 五" is 100 and 5
    if words[-1].gap.isspace() and not lexicon.word_spaces:
        return None
    if not any(e.role == "unit" and e.value != "0" for e in lexicon.readings.get(words[-1].norm, ())):
        return None
    place = place_of(lexicon, words[-2].norm)
    return place if place and place >= 2 else None


_SCALE_EXPONENTS: dict[int, tuple[Lexicon, list[int]]] = {}


def _scale_exponents(lexicon: Lexicon) -> list[int]:
    """The sorted powers of ten of the scale words of ``lexicon``, kept per lexicon (a Lexicon is
    unhashable, so the key is its id and the entry holds the lexicon alive)."""
    if id(lexicon) not in _SCALE_EXPONENTS:
        _SCALE_EXPONENTS[id(lexicon)] = lexicon, sorted(
            {e.exponent for entries in lexicon.readings.values() for e in entries
             if e.role in ("scale_numeral", "scale_noun")})
    return _SCALE_EXPONENTS[id(lexicon)][1]


def _fraction_terms_marked(lexicon: Lexicon, run: list[Token], parse: Parse) -> bool:
    """True for a fraction whose denominator and count each mark their gaps: zh "一百分之一"."""
    return any(role == Role.DENOMINATOR for role, *_ in parse.parts) \
        and all(_gaps_marked(lexicon, run[start:end]) for _, start, end, _ in parse.parts)


def _gaps_marked(lexicon: Lexicon, words: list[Token]) -> bool:
    """True when a joiner stands at each skipped place: zh "一百零五" is 105,
    and "一百五" is no 105. A place word multiplies the digit before it, or 1,
    and every term after the last place at least as high ("十二万" is 12 x
    10^4, "三亿四千万" is 3 x 10^8 + 4000 x 10^4). Two terms in a row whose
    places differ by more than one need a joiner between them. After a place
    word, the rest needs a joiner only when it is below the next lower scale
    word: "一亿一百零七万" is 101070000, "一亿零五" is 100000005."""
    if any(t.is_digits for t in words):
        return True
    scales = _scale_exponents(lexicon)
    terms: list[tuple[int, bool, bool]] = []  # (place, a joiner stands before it, a place word ends here)
    digit, joined = False, False
    for token in words:
        if token.norm in lexicon.joiners:
            joined = True
            continue
        place = place_of(lexicon, token.norm)
        if place is None:
            if any(e.role == "unit" for e in lexicon.readings.get(token.norm, ())):
                digit = True
            continue
        tail = next((k + 1 for k in range(len(terms) - 1, -1, -1) if terms[k][0] >= place), 0)
        if digit or not terms[tail:]:
            terms.append((0, joined, False))
            joined = False
        terms[tail:] = [(p + place, j, e) for p, j, e in terms[tail:]] + [(place, True, True)]
        digit = False
    if digit:
        terms.append((0, joined, False))

    def marked(upper: tuple[int, bool, bool], lower: tuple[int, bool, bool]) -> bool:
        if lower[1]:
            return True
        if upper[2]:
            return lower[0] >= max((s for s in scales if s < upper[0]), default=upper[0] - 1)
        return upper[0] - lower[0] <= 1
    return all(marked(upper, lower) for upper, lower in zip(terms, terms[1:]))


def _ordinal_word(lexicon: Lexicon, tokens: list[Token]) -> bool:
    """True when the last word of a number has an ordinal form among its
    readings. A form that is both an ordinal and a case of a cardinal reads
    as the ordinal (Estonian "viies" is "fifth" and "in five"). A teen
    with no ordinal form ("toista" in "yhdestoista") leaves the choice to
    the unit before it."""
    last = tokens[-1]
    if last.is_digits:
        return False
    entries = [e for e in lexicon.readings.get(last.norm, ()) if e.role in CARDINAL_ROLES]
    teens = [e for e in entries if e.role == "teen"]
    if len(tokens) > 1 and teens:
        return any(e.ordinal for e in teens) or _ordinal_word(lexicon, tokens[:-1])
    entries = [e for e in entries if e.role != "teen"] or entries
    return any(e.ordinal for e in entries)


def _kind(lexicon: Lexicon, tokens: list[Token], parse: Parse) -> Kind:
    """A whole value is cardinal, also when the words hold a decimal mark or
    a half ("2,5 milhões", "dois vírgula zero"). A value that is not whole is
    decimal when the words use a decimal mark, else a fraction. A whole
    value whose last word is an ordinal form is ordinal ("kahdeskymmenes")."""
    if parse.kind in (Kind.ORDINAL, Kind.FRACTION):  # "百分之百" is a fraction of value 1
        return parse.kind
    if parse.value.is_whole():
        return Kind.ORDINAL if _ordinal_word(lexicon, tokens) else Kind.CARDINAL
    return Kind.DECIMAL if parse.decimal else Kind.FRACTION


def _form(tokens: list[Token]) -> Form:
    if all(t.is_digits for t in tokens):
        return Form.DIGITS
    return Form.MIXED if any(t.is_digits for t in tokens) else Form.WORDS


def _gender(lexicon: Lexicon, tokens: list[Token]) -> str | None:
    """The gender of the last word that shows one."""
    for token in reversed(tokens):
        if token.is_digits:
            gender = lexicon.ordinal_suffixes.get(fold(token.suffix))
            if gender:
                return gender
            continue
        genders = {e.gender for e in lexicon.readings.get(token.norm, ())}
        if len(genders) == 1 and None not in genders:
            return genders.pop()
    return None


def _number_scale(lexicon: Lexicon, tokens: list[Token]) -> Scale | None:
    """The lexicon's scale when a word of the number has a power of ten that
    differs between the long and the short scale."""
    dependent = any(e.scale_dependent for t in tokens if not t.is_digits
                    for e in lexicon.readings.get(t.norm, ()))
    return lexicon.scale if dependent else None


def _reason(grammar: Grammar, lexicon: Lexicon, run: list[Token], start: int, parse: Parse,
            *, alone: bool = False, signed: bool = False, cue: str | None = None) -> Reason | None:
    """Why the number is not sure, or None for a sure number. ``alone``: the
    word is the whole text. ``signed``: a minus word starts the number.
    ``cue``: the verdict of a lexicon cue on the words around a lone word."""
    if cue == "number":
        return None
    if cue == "homograph":
        return None if signed else Reason.HOMOGRAPH
    # The article stands next to its noun: before it ("um livro"), or after
    # it where the language puts it there ("liburu bat"). A number in digits
    # and an ordinal are part of the noun phrase: "un 20 por ciento", "una
    # segunda curiosidad". A hyphenated noun gives no token, and the word
    # beside it notes it: "um guarda-chuva", "liburu-denda bat". A homograph
    # alone is the adjective or noun of the phrase ("un nou enregistrament"),
    # unless it is a noun that a count takes ("egy hét" is one week).
    noun = start - 1 if lexicon.article_after_noun else parse.end
    # The word is the number after a noun that names a number ("o número
    # um"), and before a percent phrase, where it counts the hundredths ("un
    # pour cent")
    percent_follows = any(tuple(t.norm for t in run[parse.end:parse.end + len(p)]) == p
                          for p in lexicon.percent_phrases)
    named = start > 0 and run[start - 1].norm in lexicon.number_nouns or percent_follows
    hyphenated_noun = run[start].noun_before if lexicon.article_after_noun else run[start].noun_after
    lone_article = (parse.end == start + 1 and run[start].norm in lexicon.articles and not named
                    and (hyphenated_noun
                         or 0 <= noun < len(run)
                         and (run[noun].is_digits or not grammar.starts_number(noun)
                              or all(_kind(lexicon, run[noun:p.end], p) == Kind.ORDINAL
                                     or p.end == noun + 1 and p.ambiguous
                                     and run[noun].norm not in lexicon.nouns_after_count
                                     for p in grammar.numbers(noun)))))
    if lone_article:
        return Reason.ARTICLE
    # "Er lud mich ein.": a lone article that ends the clause is no numeral
    if parse.end == start + 1 == len(run) and run[start].norm in lexicon.article_needs_noun and not named:
        return Reason.ARTICLE
    # an article that is the whole text, as a line of a vocabulary file
    # ("un", "eine"), has the same two readings and no noun to decide them
    if alone and parse.end == start + 1 and run[start].norm in lexicon.articles:
        return Reason.ARTICLE
    # one word whose every reading has a common meaning that is no number
    entries = () if run[start].is_digits else lexicon.readings.get(run[start].norm, ())
    lone_ambiguous = parse.end == start + 1 and bool(entries) and all(e.ambiguous for e in entries)
    # a number written as one word that the lexicon lists with another
    # meaning ("üksteist" is eleven and "each other")
    word = run[start:parse.end]
    listed = len(word) > 1 and all(t.glued for t in word[1:]) \
        and "".join(t.norm for t in word) in lexicon.ambiguous_words
    # "Um décimo sobreviveu.": after an article, a word that is also a
    # singular denominator reads as the ordinal because no partitive follows
    # it, and a verb there gives the same reading as a noun
    weak_ordinal = parse.end == start + 1 and start > 0 and bool(lexicon.partitives) \
        and run[start - 1].norm in lexicon.articles \
        and any(not e.plural for e in lexicon.of(run[start].norm, "denominator")) \
        and _kind(lexicon, word, parse) == Kind.ORDINAL
    # "al per cent": a percent phrase with no number before it, at the end or
    # before "of", is the price ("Ho he venut per cent.") or the percent sign
    # with its number missing ("el tant per cent de descompte"). Before a
    # noun it is the price: "per cent euros".
    bare_percent = parse.end == start + 1 and not run[start].is_digits \
        and (parse.end == len(run) or run[parse.end].norm in lexicon.of_words) and any(
            tuple(t.norm for t in run[max(start - len(p) + 1, 0):start + 1]) == p for p in lexicon.percent_phrases)
    # a word that is weak only at the end of a clause is the number when it
    # is the whole text with no punctuation: a spoken answer ("hat" answers "hány?")
    whole = alone and parse.end == start + 1 and bool(entries) \
        and all(e.weak_at_end and not e.ambiguous for e in entries)
    # "miinus viis": a minus word starts only a number, so it makes the reading clear
    cardinal_percent = (percent_follows or start > 0 and run[start - 1].norm in lexicon.percent_before) \
        and parse.kind == Kind.CARDINAL
    # vi "ba phẩy hai năm" is 3.25, and also 3.2 years: a last decimal that is also a noun
    last_decimal = parse.decimal and run[parse.end - 2].norm not in lexicon.decimal_markers \
        and any(e.ambiguous for e in lexicon.of(run[parse.end - 1].norm, "decimal_zero"))
    homograph = ((parse.ambiguous and not whole) or lone_ambiguous) and not cardinal_percent \
        or listed or weak_ordinal or bare_percent or last_decimal
    return Reason.HOMOGRAPH if homograph and not signed else None
