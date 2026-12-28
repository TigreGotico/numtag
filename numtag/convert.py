"""Put the numbers of a text in digits."""
import re
import unicodedata

from numtag.mention import Form, Kind, Scale
from numtag.pynumber import digit_string
from numtag.tagger import eastern_table, lexicon_of, tag_numbers, underscores_as_spaces
from numtag.tokenize import strip_clitic, tokenize


def numbers_to_digits(text: str, lang: str, *, ordinals: bool = False, scale: Scale | None = None) -> str:
    """``text`` with each number written in words put in digits.

    Digits stay as written ("Version 2.0", "007"), in Western digits ("٠٠٧" is "007"), and the Arabic decimal
    separator becomes the decimal mark of the language (de "١٢٫٥" is "12,5"). A sign
    word gives the signed value ("minus 5" is "-5"). An ordinal stays, unless ``ordinals`` is true.
    A fraction is its decimal value ("one third" is "0.3333333333333333"), and where the lexicon sets
    ``fraction_words_kept``, or the fraction ends in a word of ``half_hour``, the counts go in digits and the
    fraction words stay ("dois e meio" is "2 e meio", "a las cinco y media" is "a las 5 y media").
    A time of day written with a point before a word of ``clock_colon_after`` is written with a colon
    ("um 13.30 Uhr" is "um 13:30 Uhr"). ``lang`` and ``scale`` are as in ``tag_numbers``. A number that
    ``str`` cannot write (``NumberMention.number`` is None) stays as written. Where the lexicon sets
    ``prefix_mark_before_digits``, a preposition or an article glued to the number word stays before the digits
    ("בשש" is "ב-6").
    """
    lexicon = lexicon_of(lang, scale)
    phrases = "|".join(re.escape(phrase) for phrase in lexicon.half_hour)
    half_hours = re.compile(rf"\b(?:{phrases})\b", re.IGNORECASE).finditer(underscores_as_spaces(text)) if phrases else ()
    half_hour_ends = {found.end() for found in half_hours}
    eastern = eastern_table(lexicon)
    out, at = [], 0
    for mention in tag_numbers(text, lang, scale=scale, native_digits=True):
        value = mention.number
        if value is None:
            continue
        start, end = mention.char_span
        words = text[start:end]
        if mention.form is Form.DIGITS and not any(char.isalpha() for char in words):
            written = words.translate(eastern)
        elif mention.kind is Kind.ORDINAL and not ordinals:
            continue
        elif mention.kind is Kind.FRACTION and (lexicon.fraction_words_kept or end in half_hour_ends) \
                and not mention.value.lstrip("-").isdigit():
            written = _fraction_words(underscores_as_spaces(words), lang, scale)
        else:
            written = digit_string(value)
            if lexicon.prefix_mark_before_digits:
                written = _prefix(underscores_as_spaces(words), lexicon) + written
        out += [text[at:start], written]
        at = end
    out.append(text[at:])
    text = "".join(out)
    colon = lexicon.clock_colon_after
    if colon:
        text = _clock(colon).sub(lambda m: f"{m[1]}:{m[2].ljust(2, '0')}", text)
    return text


def _prefix(words: str, lexicon) -> str:
    """The clitic prefix of the number word that starts ``words``, with its vowel marks, and the mark before digits."""
    token = tokenize(words, lexicon)[0]
    # "במאה" is a number word of its own, and so is "מאה", the rest of it after the prefix
    prefix = token.prefix or token.norm.removesuffix(strip_clitic(token.norm, lexicon) or token.norm)
    if not prefix:
        return ""
    cut = next(n for n in range(1, len(words))
               if lexicon.script.fold(words[:n]) == prefix and not unicodedata.combining(words[n]))
    return words[:cut] + lexicon.prefix_mark_before_digits


def _clock(words: tuple[str, ...]) -> re.Pattern:
    after = "|".join(re.escape(word) for word in words)
    return re.compile(rf"\b([01]?[0-9]|2[0-4])\.([0-5][0-9]?)(?=\s+(?:{after})(?!\w))", re.IGNORECASE)


def _one(text: str, lang: str, scale, kind: Kind):
    """The number that all of ``text`` is, when it is one number of ``kind``."""
    found = tag_numbers(text, lang, scale=scale, native_digits=True)
    return found[0] if len(found) == 1 and found[0].char_span == (0, len(text)) and found[0].kind is kind else None


def _fraction_words(text: str, lang: str, scale) -> str:
    """The words of a fraction with each count in digits and each fraction word kept: "dois milhões e um
    quarto" is "2000000 e 1 quarto", "doze vinte e cinco avos" is "12 25 avos"."""
    lexicon = lexicon_of(lang, scale)
    tails = "|".join(r"\s+".join(map(re.escape, phrase)) for phrase in lexicon.less_a_quarter + lexicon.and_a_half)
    tail = re.search(rf"\s+(?:{tails})$", text, re.IGNORECASE) if tails else None
    if tail:  # "kumi na mbili kasoro robo" is "12 kasoro robo": the words change the whole number before them
        return numbers_to_digits(text[:tail.start()], lang, scale=scale) + tail[0]
    joiners = "|".join(re.escape(word) for word in sorted(lexicon.joiners, key=len, reverse=True))
    found = list(re.finditer(rf" (?:{joiners}) ", text)) if joiners else []
    last = found[-1] if found else None
    if last and _one(text[last.end():], lang, scale, Kind.FRACTION):
        return (numbers_to_digits(text[:last.start()], lang, scale=scale) + last[0]
                + _fraction_words(text[last.end():], lang, scale))
    words, out, at = text.split(" "), [], 0
    while at < len(words):
        for end in range(len(words), at, -1):
            count = _one(" ".join(words[at:end]), lang, scale, Kind.CARDINAL)
            if count:
                out.append(count.value)
                at = end
                break
        else:
            out.append(words[at])
            at += 1
    return " ".join(out)
