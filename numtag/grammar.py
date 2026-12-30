"""The number grammar: one engine, driven by a language's lexicon.

Each rule takes a token position and returns every way it can read a number
part that starts there, as parses that record where they end. The tagger keeps
the longest parse at each position, so a number ends where no rule can take
the next word.

    number      := minus? (cardinal tail? | half-group | fraction | ordinal | digits-ordinal)
    cardinal    := group (joiner? group)*            group scales strictly descending
    group       := count? multiplier | small | small-decimal | digits
    multiplier  := scale-word
    count       := small | small-decimal | digits | cardinal of thousands   ("mil e quinhentos" milhões)
    small       := hundreds (joiner tens-units)? | tens-units      below 1000
    tens-units  := unit | ten (joiner unit)? | unit teen | unit ten-multiplier (joiner unit)?
    tail        := collective-tail | of-tail | half-tail | fraction-tail | decimal-tail
                 | half-collective-tail                              "cem e meia dúzia"

After a range cue ("entre", "between") the first number ends at a joiner that
splits the words into two numbers, the first smaller: "entre cem mil e um
milhão" is two numbers. Where two numbers could also split at another
joiner, the split with the fewest significant digits wins: "mil milhões e
mil e quinhentos milhões" is 1000000000 and 1500000000.
"""
import copy
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field, replace

from numtag import digits
from numtag.digits import Rational
from numtag.lexicon import AMOUNT_ROLES, CARDINAL_ROLES, MARK_ROLES, SCALE_ROLES, Entry, Joiner, Lexicon, TensOrder
from numtag.mention import Kind, Role
from numtag.tokenize import SIGNS, Token

_NO_ROLES: dict[str, tuple[Entry, ...]] = {}

ZERO = Rational("0")
_ZERO = re.compile(r"[-\u2212]?0(?:[.,]0+)?")
ONE = Rational("1")
HALF = Rational("1", "2")
LESS_A_QUARTER = Rational("1", "4", True)
A_QUARTER = Rational("1", "4")
# The power of ten of "mil" and "thousand": the only scale whose cardinal
# counts a larger scale noun ("mil milhões", "mil biliões", "a thousand million").
THOUSAND = 3
# Four digits with no group mark, from 1000 to 2099.
YEAR = re.compile(r"1\d{3}|20\d\d")
# The most words before the suffix word of a denominator that reads as a cardinal run.
COMPOUND_DENOMINATOR_WORDS = 8

# A part of a reading: its role, its first token, the token after it, and the
# value of its words alone (None for a word that names no number).
Piece = tuple[Role, int, int, Rational | None]
Pieces = tuple[Piece, ...]


def _piece(role: Role, start: int, end: int, value: Rational | None = None) -> Pieces:
    return ((role, start, end, value),)


def _joined(end: int, start: int) -> Pieces:
    """The joiner between a part that ends at ``end`` and one that starts
    at ``start``: a joiner token when there is one between them."""
    return _piece(Role.JOINER, end, start) if start > end else ()


def _add_count(parts: Pieces, start: int, end: int, value: Rational) -> Pieces:
    """``parts`` and the words from ``start`` to ``end``, which add ``value``.
    A count below the next scale word is one part, with its joiners: the
    words join a count right before them ("twenty first", "hundred and
    first"), and after a scale word they are a count of their own."""
    last = len(parts) - 1 if parts and parts[-1][0] == Role.JOINER else len(parts)
    if last and parts[last - 1][0] == Role.COUNT:
        _, first, _, count = parts[last - 1]
        return parts[:last - 1] + _piece(Role.COUNT, first, end, count + value)
    return parts + _piece(Role.COUNT, start, end, value)


def _times_power(parts: Pieces, at: int, exponent: int) -> Pieces:
    """``parts`` and the scale ordinal at ``at``, which multiplies the count
    right before it: "two hundredth" is one count, as "two hundred" is, and
    "six thousandth" is a count and a scale, as "six thousand" is."""
    word = ONE.scaled(exponent)
    if exponent >= THOUSAND:
        return parts + _piece(Role.SCALE, at, at + 1, word)
    if parts and parts[-1][0] == Role.COUNT and parts[-1][2] == at:
        _, first, _, count = parts[-1]
        return parts[:-1] + _piece(Role.COUNT, first, at + 1, count * word)
    return parts + _piece(Role.COUNT, at, at + 1, word)


def _from(parts: Pieces, start: int) -> Pieces:
    """``parts`` with the first one widened back to ``start``: a prefix or
    particle is in the part it introduces ("kedua", "wis sin")."""
    role, _, end, value = parts[0]
    return _piece(role, start, end, value) + parts[1:]


def _to(parts: Pieces, end: int) -> Pieces:
    """``parts`` with the last one widened to ``end``: an ending is in the
    part it ends ("hogeita batgarren")."""
    role, start, _, value = parts[-1]
    return parts[:-1] + _piece(role, start, end, value)


@dataclass(frozen=True)
class Parse:
    """A reading of the tokens from a start position up to ``end``."""
    end: int
    value: Rational
    # ORDINAL, or CARDINAL for every other reading: the tagger decides
    # between cardinal, decimal and fraction from the value.
    kind: Kind = Kind.CARDINAL
    # The value went through a decimal marker or a decimal digit string.
    decimal: bool = False
    # A word of the number has a common meaning that is no number.
    ambiguous: bool = False
    # The position of the case form that names the parts ("üçte" in "üçte
    # bir"): the number goes on after it although its ending closes it.
    parts_at: int | None = None
    # The parts of the reading in order, from the rule that gave the value.
    parts: Pieces = field(default=(), compare=False)


@dataclass(frozen=True)
class Group:
    """``count`` times ten to the power ``exponent``."""
    end: int
    count: Rational
    exponent: int = 0
    # The multiplier is a noun ("milhão"), not a numeral ("mil").
    noun: bool = False
    decimal: bool = False
    # A count that is itself a cardinal ("mil e quinhentos milhões") adds the
    # power of its largest scale to the place of the group, and a count of one
    # scale word ("mil milhões") also to the unit that a half after it halves.
    top: int = 0
    half_top: int = 0
    parts: Pieces = field(default=(), compare=False)

    @property
    def start(self) -> int:
        return self.parts[0][1]

    @property
    def order(self) -> int:
        return self.exponent + self.top

    @property
    def unit(self) -> int:
        return self.exponent + self.half_top


@dataclass(frozen=True)
class Count:
    end: int
    value: Rational
    # Written out, as opposed to the implicit one before "mil".
    explicit: bool = True
    # A count that only a multiplier or a collective can follow ("a", "meio").
    needs_multiplier: bool = False
    decimal: bool = False
    # For a count that is a cardinal: the power of its largest scale, and the
    # same power when the cardinal is one scale word with its count.
    top: int = 0
    half_top: int = 0
    # The word for one to nine that a joiner puts after the thousands: "2" in "mil e dois".
    joined_unit: str = ""
    # The count ends in a half with its article ("två och en halv"), so a singular noun takes it.
    article_half: bool = False
    parts: Pieces = field(default=(), compare=False)


def _sum(groups: tuple[Group, ...]) -> Rational:
    total = ZERO
    for group in groups:
        total = total + group.count.scaled(group.exponent)
    return total


def _run_parts(run: tuple[Group, ...]) -> Pieces:
    """The parts of a run of groups, with the joiners between them."""
    parts = run[0].parts
    for previous, group in zip(run, run[1:]):
        parts += _joined(previous.end, group.start) + group.parts
    return parts


class Grammar:
    def __init__(self, lexicon: Lexicon, tokens: list[Token], unsigned: int | None = None, after: str = "",
                 priced: frozenset[int] = frozenset()):
        """``unsigned``: the index of a signed digit string that starts a
        number, read without its sign. The tagger negates that number.
        ``after``: the marks between the last token and the next word, empty where the text ends.
        ``priced``: the indexes of the digit strings with a currency sign or code before them, each right before a noun
        that can follow a year."""
        self.lex = lexicon
        self.tokens = tokens
        self.unsigned = unsigned
        self.after = after
        self.priced = priced
        self._groups: dict[tuple[int, bool, bool], list[Group]] = {}
        self._cardinals: dict[tuple[int, bool, bool], list[tuple[Group, ...]]] = {}
        self._vague: dict[int, bool] = {}
        self._parses: dict[int, list[Parse]] = {}
        self._roles = {k: (lexicon.by_role if t.part else lexicon.whole_by_role).get(t.norm, _NO_ROLES)
                       for k, t in enumerate(tokens) if not t.is_digits}
        # every ordinal reads a word with one of these roles at or after its start
        self._last_ordinal_word = max((k for k, roles in self._roles.items() if not roles.keys().isdisjoint(
            ("ordinal", "ordinal_scale", "ordinal_ending", "ordinal_prefix"))), default=-1)
        # a fraction ends at or after a fraction word, so none starts after the last one
        self._last_fraction_word = max((k for k, t in enumerate(tokens)
                                        if not t.is_digits and t.norm in lexicon.fraction_words), default=-1)
        if lexicon.fraction_agreement:  # a plural ordinal names the parts: "trois onzièmes"
            self._last_fraction_word = max([self._last_fraction_word] + [k for k in self._roles if self._plural_ordinal(k) or self._part_ordinal(k, "1")])
        if lexicon.ordinal_articles and lexicon.one_before_ordinal_scale_is_fraction:  # "one twenty-first"
            self._last_fraction_word = max(self._last_fraction_word, self._last_ordinal_word)
        group, decimal = re.escape(lexicon.group_mark), re.escape(lexicon.decimal_mark)
        # a group mark that is a space joins digits in the tokenizer, so a head or a
        # space group may hold marks of its own: "1\u00a0000 000", "1 000\u00a0000"
        joined = rf"(?:{group}[0-9]{{3}})*" if lexicon.group_mark.isspace() else ""
        marks = decimal + ("." if lexicon.decimal_mark == "," else "")
        self._group_head = re.compile(rf"[1-9][0-9]{{0,2}}{joined}")
        self._group_tail = re.compile(rf"[0-9]{{3}}{joined}(?:[{marks}][0-9]+)?")
        grouped = rf"[1-9][0-9]{{0,2}}(?:{group}[0-9]{{3}})+"
        if lexicon.digit_grouping == "indian":
            grouped += rf"|[1-9][0-9]?(?:{group}[0-9]{{2}})+{group}[0-9]{{3}}"
        self._digit_pattern = re.compile(rf"(?:{grouped}|[0-9]+)(?:{decimal}([0-9]+))?")
        # SI 5.4.4 "43 279.168 29": where the comma marks decimals and a mark
        # other than "." groups digits, a point after the groups marks them too
        self._group_point = re.compile(rf"([1-9][0-9]{{0,2}}(?:{group}[0-9]{{3}})+)\.([0-9]+)") \
            if lexicon.decimal_mark == "," and lexicon.group_mark != "." else None

    def unsigned_at(self, start: int) -> "Grammar":
        """This grammar with the signed digit string at ``start`` read
        without its sign. It shares the per-token tables, which a scan of
        every token builds, and starts with empty memos."""
        return self._with_empty_memos(self.tokens, start)

    def prefix(self, end: int) -> "Grammar":
        """This grammar over the first ``end`` tokens only, as a grammar built on them."""
        return self._with_empty_memos(self.tokens[:end], self.unsigned)

    def _with_empty_memos(self, tokens: list[Token], unsigned: int | None) -> "Grammar":
        grammar = copy.copy(self)
        grammar.tokens, grammar.unsigned = tokens, unsigned
        grammar._groups, grammar._cardinals, grammar._vague, grammar._parses = {}, {}, {}, {}
        return grammar

    # Token access -----------------------------------------------------
    # A position before the first token reads as no word: "i - 1" at the
    # first token must not wrap to the last one.

    def _entries(self, i: int) -> tuple[Entry, ...]:
        """Every reading of the word at ``i``; none for a digit string."""
        if not 0 <= i < len(self.tokens) or self.tokens[i].is_digits:
            return ()
        return self.lex.readings.get(self.tokens[i].norm, ())

    def _readings(self, i: int, role: str) -> tuple[Entry, ...]:
        return self._roles.get(i, _NO_ROLES).get(role, ())

    def _singular_count(self, numerator: str) -> bool:
        """The part word takes the singular after this count: one, and where ``fraction_one_ending_is_singular``
        every count that ends in one but not in eleven ("двадцать одна вторая")."""
        if numerator == "1":
            return True
        return self.lex.fraction_one_ending_is_singular and numerator.endswith("1") and not numerator.endswith("11")

    def _part_ordinal(self, i: int, numerator: str) -> bool:
        """The last word of an ordinal denominator agrees with the count: a singular feminine ordinal
        after a count that takes the singular, a plural ordinal after any other."""
        if self.lex.fraction_one_ending_is_singular and self._singular_count(numerator):
            return any(e.gender == "feminine" and not e.plural for e in self._readings(i, "ordinal"))
        return self._plural_ordinal(i)

    def _composes(self, ordinal: Parse, start: int) -> bool:
        """The words before the last one and that ordinal word make one ordinal. The count must end above
        the place of the word, and a ten word before a unit makes no ordinal: 13 is "тринадцатый", so
        "двадцать третьих" and "сто вторых" are ordinals and "десять третьих" and "пять десятых" are not."""
        last = ordinal.end - 1
        # one word: "двухтысячных"
        if all(t.glued for t in self.tokens[start + 1:ordinal.end]):
            return True
        words = [e.value for e in self._readings(last, "ordinal") if e.value.isdigit()]
        if not words or not ordinal.value.is_whole():
            return False
        total = _whole(ordinal.value)
        for word in words:
            if digits.compare(total, word) <= 0:
                continue
            count = digits.subtract(total, word)
            round_enough = count.endswith("0" * len(word))
            if round_enough and not (len(word) == 1 and count[-2:-1] == "1"):
                return True
        return False

    def _plural_part(self, i: int) -> bool:
        """The word is the plural form of a part word, an ordinal or a scale ordinal ("третьих", "тысячных")."""
        return any(e.plural for e in self._readings(i, "denominator"))

    def _plural_ordinal(self, i: int) -> bool:
        """A plural ordinal that can name parts: no collective and no feminine form (ca "dotzenes" and oc
        "dotzenas" are dozens)."""
        return not self._readings(i, "collective") and any(
            e.plural and e.gender != "feminine" for role in ("ordinal", "ordinal_scale") for e in self._readings(i, role))

    def _ends_part(self, i: int) -> bool:
        """The words end before ``i``: no token follows, or punctuation does."""
        return i >= len(self.tokens) or self.tokens[i].gap.strip(" -") != ""

    def _half_is_part(self, i: int) -> bool:
        """The half at ``i``, which is also an adjective, names parts: the words end after it. Before a comma,
        a bracket or a quote only the capital of a noun shows it ("drei Halbe, bitte", "drei halbe, trockene Brote")."""
        if i + 1 < len(self.tokens):
            return False
        if not self.after:
            return True
        return "/" not in self.after and (self.after.strip()[:1] in tuple(".!?;:") or self.tokens[i].text.istitle())

    def _is_word(self, i: int, words: frozenset[str]) -> bool:
        return 0 <= i < len(self.tokens) and not self.tokens[i].is_digits and self.tokens[i].norm in words

    def _is_phrase(self, i: int, phrase: tuple[str, ...]) -> bool:
        return i + len(phrase) <= len(self.tokens) and all(
            not token.is_digits and token.norm == word for token, word in zip(self.tokens[i:], phrase))

    def _after_vague(self, i: int) -> bool:
        """A vague quantity ("nekoliko") stands before position ``i``: right
        before it, with one clitic between, or before a scale word or
        collective that itself follows one ("nekoliko stotina tisuća"). Only
        a space or a hyphen joins the words."""
        if not self.lex.vague_quantifiers:
            return False
        path = []
        while i not in self._vague:
            path.append(i)
            found, i = self._vague_step(i)
            if found is not None:
                break
        else:
            found = self._vague[i]
        self._vague.update(dict.fromkeys(path, found))
        return found

    def _vague_step(self, i: int) -> tuple[bool | None, int]:
        """(True, i) when a vague phrase ends before ``i``; (False, i) when
        nothing does; (None, j) when the chain goes on at ``j``. A plural
        scale word ("dezenas") is a vague phrase only before "de" and a scale
        word, so "dezenas mil" keeps the number "mil"."""
        end = i
        counted = False
        if 0 < i < len(self.tokens) and self.tokens[i].links_to_previous():
            if self._is_word(i - 1, self.lex.vague_clitics) and self.tokens[i - 1].links_to_previous():
                end = i - 1
            elif i > 1 and self._is_word(i - 1, self.lex.of_words) and self.tokens[i - 1].links_to_previous():
                # "centenas de milhar": the plural counts the scale word after "de"
                end, counted = i - 1, True
        else:
            return False, i
        for phrase in self.lex.vague_quantifiers:
            start = end - len(phrase)
            if start >= 0 and all(t.norm == w and not t.is_digits for t, w in zip(self.tokens[start:end], phrase)) \
                    and (len(phrase) > 1 or counted or not self._plural_scale(start)) \
                    and not (start > 0 and self.starts_number(start - 1)
                             and (not self.tokens[start - 1].is_digits or self._plural_scale(start))):
                return True, i
        before = end - 1
        # "nekoliko sto tisuća": the vague word counts the hundred before the scale word
        if self._counted_hundred(before):
            return True, i
        if any(e.role in AMOUNT_ROLES for e in self._entries(before)):
            return None, before
        return False, i

    def _counted_hundred(self, i: int) -> bool:
        """A hundred word right after a word of ``vague_hundred_counters``, or
        with one clitic between: the word counts the hundred."""
        if not self.lex.vague_hundred_counters or not any(e.value == "100" for e in self._readings(i, "hundred")):
            return False
        k = i - 1
        if k > 0 and self._is_word(k, self.lex.vague_clitics) and self.tokens[i].links_to_previous():
            i, k = k, k - 1
        return k >= 0 and self.tokens[i].links_to_previous() and self._is_word(k, self.lex.vague_hundred_counters)

    def _plural_scale(self, i: int) -> bool:
        """"milhões": a plural scale word or collective. With a count before it
        ("3 milhões") it is a number, not a vague quantity."""
        return any(e.role in AMOUNT_ROLES and e.plural for e in self._entries(i))

    def _goes_on(self, i: int, hundred: Entry) -> bool:
        """A hundred word that takes no count ("cento", "cem", never "dois
        cem") and goes on as a number: a bound form ("alguns cento e vinte")
        or one before a scale word ("algumas cem mil")."""
        return not self._readings(i, "hundred_multiplier") and (hundred.bound or self._takes_multiplier(i + 1))

    def _joined_after(self, i: int) -> bool:
        """A joiner and a number or a half follow position ``i``, past any
        scale words: "mil milhões e duzentos mil" and "mil milhões e meio" go
        on after "mil". Only where the joiner before the last group is
        required: an optional one can join two phrases, as hr "i" does in
        "nekoliko tisuća i pet"."""
        if self.lex.joiner_before_last_group != Joiner.REQUIRED:
            return False
        while any(e.role in SCALE_ROLES for e in self._entries(i)):
            i += 1
        return self._is_word(i, self.lex.joiners) and (
            self.starts_number(i + 1) or bool(self._readings(i + 1, "half")))

    def _after_joiner(self, i: int, policy: Joiner) -> list[int]:
        """Positions where the next part may start after position ``i``."""
        joined = [i + 1] if policy != Joiner.NEVER and self._is_word(i, self.lex.joiners) else []
        return joined if policy == Joiner.REQUIRED else [i] + joined

    def _after_whole_part(self, marker: int) -> list[int]:
        """Where a fraction starts after the decimal marker and its own joiner: uk "дві цілих і одна третя"."""
        return [marker + 2] if self._is_word(marker + 1, self.lex.whole_part_joiners) else []

    def _takes_multiplier(self, i: int) -> bool:
        return any(e.role in SCALE_ROLES for e in self._entries(i)) and not self.closes(i - 1) and not self._own_count(i) \
            and not self._names(i)

    def _names(self, i: int) -> bool:
        """A name of ``name_after_number`` starts at ``i``: vi "triệu phú" (millionaire) is no 10^6."""
        return bool(self.lex.names_after_number) and self.lex.starts_name(self.tokens, i)

    def closes(self, i: int) -> bool:
        """True when the word at ``i`` takes a case ending that closes the
        number: "ikide" (at two) counts no "yüz" after it."""
        entries = self._entries(i)
        if not entries:
            return False
        # the parts after a decimal marker leave it open: "iki tam onda beş"
        if self.lex.decimal_fraction and self._is_word(i - 1, self.lex.decimal_markers) \
                and any(e.fraction_case for e in entries):
            return False
        return all(e.final for e in entries)

    def _part_ordinals(self, i: int) -> list[Entry]:
        """The one-word ordinals at ``i``: an ordinal entry, or an ordinal form of a unit, ten or hundred."""
        return [e for e in (*self._readings(i, "ordinal"), *(e for e in self._entries(i) if e.ordinal and e.role in CARDINAL_ROLES))
                if e.value not in self.lex.part_noun_skips_ordinals]

    def _ordinal_form(self, i: int) -> bool:
        """True when every reading of the word at ``i`` that can be part of
        a cardinal is an ordinal form ("viides", "kolmannesta")."""
        entries = [e for e in self._entries(i) if e.role in CARDINAL_ROLES]
        return bool(entries) and all(e.ordinal for e in entries)

    def _agrees(self, noun: bool, plural: bool, count: Rational, words: bool = False) -> bool:
        """Where a noun agrees with its count, a singular noun takes only a
        count below two: "um milhão", "meio milhão", "mil e um milhões". A
        plural noun takes no count of one or a half written in words: "meio
        milhões" and "um milhões" are not one number."""
        if not (noun and self.lex.scale_noun_agrees):
            return True
        if plural:
            return not (words and count in (ONE, HALF))
        return _whole(count) in ("0", "1")

    def _year(self, i: int) -> bool:
        """Digits that look like a year stand at ``i``."""
        return self.tokens[i].is_digits and YEAR.fullmatch(self.tokens[i].norm) is not None

    def _follows_year(self, i: int) -> bool:
        """True for a plural scale word that needs no count at ``i``, right after digits that look like a year: "in 2020
        millions of people". An amount of money is no year: "$2000 millions"."""
        return (i > 0 and i - 1 not in self.priced and self._year(i - 1)
                and any(e.after_year for role in ("scale_noun", "scale_numeral") for e in self._readings(i, role)))

    def _takes_count(self, i: int, count: Rational, count_exponent: int = 0, whole_group: bool = False) -> bool:
        """True when a multiplier at ``i`` takes ``count``, whose own scale
        word has ``count_exponent``: a larger scale word that agrees with the
        count. In "dois milhão" the "dois" stays a number, and in "cinquenta
        bilhões mil" the "mil" counts no billions. Where the lexicon says so,
        a hundred or ten multiplier counts no group of thousands: "bin yüz"
        is 1100, and "kaksituhatta kymmenen" is 2010. Nor does a hundred multiplier count
        a hundred word: "yüz yüze" is 100 and 100. Where a bare hundred word
        follows a scale word, a ``whole_group`` count of a hundred or more is
        no count of "hundred": in "tusind hundrede" the thousand ends its
        group and "hundrede" is the next one. A multiplier that starts a
        glued denominator takes no count: in "hét százezred" it is the
        "száz" of "százezred"."""
        if self._glued_denominators(i) or self._follows_year(i):
            return False
        scale_words = self.multipliers(i)
        if not scale_words:
            small = self._readings(i, "hundred_multiplier") + self._readings(i, "ten_multiplier")
            # vi "mười hai chục": "chục" is also a noun for ten things, and "mười" and "hai chục" are no two numbers
            if self._readings(i, "ten_multiplier") and self._readings(i, "collective"):
                return False
            if self._readings(i - 1, "hundred") and self._readings(i, "hundred_multiplier"):
                return False
            if self.lex.small_multiplier_starts_group and any(e.exponent <= count_exponent for e in small):
                return False
            # Where the lexicon says so, a hundred multiplier takes no count
            # of a thousand or more: in "dvou tisíc sta" (2100) "sta" is 100.
            if self.lex.hundred_counts_below_thousand and len(_whole(count)) > 3:
                return False
            return self._takes_multiplier(i) and not (
                whole_group and self.lex.bare_hundred_after_scale and len(_whole(count)) > 2)
        return any(self._agrees(noun, plural, count) and count_exponent < exponent
                   for _, exponent, _, noun, _, plural in scale_words)

    def _homograph(self, i: int) -> bool:
        readings = self._entries(i)
        return bool(readings) and all(e.ambiguous for e in readings)

    def starts_number(self, i: int) -> bool:
        if not 0 <= i < len(self.tokens):
            return False
        token = self.tokens[i]
        return token.is_digits or any(
            e.role != "half" and e.role not in MARK_ROLES and (token.part or not e.part)
            for e in self.lex.readings.get(token.norm, ()))

    def _digit_value(self, i: int) -> tuple[int, Rational, bool] | None:
        """End, value and whether it has decimals, of the digit string at
        ``i`` in the locale's marks; None when the marks do not fit. Where the
        locale groups digits with a space, "1 234 567,8" is one string. In
        every locale "27 000" is one, because "000" alone is no number."""
        token = self.tokens[i] if i < len(self.tokens) else None
        if token is None or not token.is_digits or token.suffix or token.period_ordinal:
            return None
        end, text = i + 1, self.tokens[i].latin
        if text[0] in SIGNS:
            # a sign starts a number and never stands inside one: the tagger
            # reads a signed number without its sign and negates it
            if i != self.unsigned:
                return None
            text = text[1:]
        if text[0] in ".,":
            # a lone decimal mark (".5"): the tokenizer keeps only a listed one
            return end, Rational.from_decimal("0", text[1:]), True
        if self._group_head.fullmatch(text):
            last = self._last_space_group(end)
            while end < last:
                group = self.tokens[end].latin
                if self.lex.decimal_mark == "," and "." in group:
                    # SI 5.4.4 "43 279.168 29": a space group and a point are no two group marks
                    head, fraction = group.split(".")
                    return end + 1, Rational.from_decimal((text + head).replace(self.lex.group_mark, ""), fraction), True
                text += self.lex.group_mark + group
                end += 1
        match = self._digit_pattern.fullmatch(text)
        if not match and self._group_point and (si := self._group_point.fullmatch(text)):
            return end, Rational.from_decimal(si[1].replace(self.lex.group_mark, ""), si[2]), True
        if not match and (mark := self.lex.alternative_decimal_mark) \
                and (token.measured or self._scale_follows(end)) \
                and (other := re.fullmatch(rf"([0-9]+){re.escape(mark)}([0-9]{{1,2}})", text)):
            return end, Rational.from_decimal(other[1], other[2]), True
        if not match:
            # Where the comma marks decimals, a point that cannot group digits marks them: "1.5", "3.14159", "0.500".
            # An hour and minutes with a point ("14.30") are a time and read no number.
            # They are an amount with their own sign or a percent phrase: "um 1.25 %".
            # With no clock word beside them, they are one in Spanish, with an hour of "0" ("0.25") and before a scale
            # word ("1.25 Millionen").
            point = re.fullmatch(r"(0|[1-9][0-9]*)\.([0-9]+)", text) if self.lex.decimal_mark != "." else None
            if point is None or (re.fullmatch(r"[1-9][0-9]{0,2}", point[1]) and len(point[2]) == 3):
                return None
            amount = token.sign or any(self._is_phrase(end, p) for p in self.lex.percent_phrases)
            if not amount and re.fullmatch(r"(?:1?[0-9]|2[0-3])\.[0-5][0-9]|24\.00", text):
                clocked = (i > 0 and self.tokens[i - 1].norm in self.lex.clock_before) \
                    or (end < len(self.tokens) and self.tokens[end].norm in self.lex.clock_after)
                value = Rational.from_decimal(point[1], point[2])
                if clocked or not (self.lex.point_decimal and text != "24.00" or point[1] == "0" or self._scale_follows(end, value)):
                    return None
            return end, Rational.from_decimal(point[1], point[2]), True
        whole_text = text.split(self.lex.decimal_mark)[0] if match.group(1) else text
        whole = whole_text.replace(self.lex.group_mark, "")
        return end, Rational.from_decimal(whole, match.group(1) or ""), bool(match.group(1))

    def _scale_follows(self, i: int, count: Rational | None = None) -> bool:
        """A scale word or a percent phrase stands right after the digits. With ``count``, a scale noun that takes this count."""
        if i >= len(self.tokens) or not (self.tokens[i].gap.isspace() or self.tokens[i].attached) or self.tokens[i].clitic:
            return False
        return any(e.role in ("scale_numeral", "scale_noun")
                   and (count is None or self._agrees(e.role == "scale_noun", e.plural, count)) for e in self._entries(i)) \
            or any(self._is_phrase(i, p) for p in self.lex.percent_phrases)

    def _last_space_group(self, i: int) -> int:
        """The end of the groups of three digits from ``i``. Where the locale does not group digits with a space, the last
        group is "000", and no telephone number stands there: "800 123 000", "+351 210 000 000". A no-break space or a thin
        space stands in no telephone number."""
        head, end, zeros = self.tokens[i - 1], i, False
        if not self.lex.space_groups and (head.gap.endswith("+") or i > 1 and head.gap.isspace() and self.tokens[i - 2].is_digits):
            return i
        while end < len(self.tokens) and self._space_group(end):
            zeros = self.tokens[end].latin.partition(self.lex.decimal_mark)[0] == "000"
            if not (zeros or self.lex.space_groups) and len(head.latin) == 3 and self.tokens[end].gap == " ":
                return i
            end += 1
        if self.lex.space_groups or end == i:
            return end
        return end if zeros else i

    def _space_group(self, i: int) -> bool:
        """A group of three digits after a single space ("000" in "1 000")."""
        token = self.tokens[i]
        return (token.is_digits and not token.suffix and token.gap.isspace() and len(token.gap) == 1
                and self._group_tail.fullmatch(token.latin) is not None)

    # Below a thousand -------------------------------------------------

    def tens_units(self, i: int, nonzero: bool = False) -> list[tuple[int, str]]:
        """Below a hundred. A bound unit stands only before a teen word or a
        ten ("أحد عشر"); a teen word after a unit adds ten to it ("ثلاثة
        عشر", "שלושה עשר"), and where numbers are written as one word only
        in that word ("yksitoista"); a unit before a ten reads unit first
        where the language says so ("einundzwanzig", "خمسة وعشرون")."""
        units = self._readings(i, "unit")
        found = [(i + 1, e.value) for e in units if not e.bound and not (nonzero and e.value == "0")]
        tens = [(i + 1, ten.value, ten.bound, ten.takes_unit or bool(ten.takes_units), ten.takes_units,
                 ten.case if "nominative" not in ten.case else frozenset())
                for ten in self._readings(i, "ten")]
        # a teen is written in one word with its unit: "yksitoista" is 11,
        # "yksi toista" (one the other) is no number
        glued = i + 1 < len(self.tokens) and self.tokens[i + 1].glued
        teens = self._readings(i + 1, "teen") if glued or not self.lex.compound_words else ()
        for unit in units:
            if unit.value == "0" or unit.next_place:
                continue
            # "yksi" "toista" is 11; "kaksi" "kymmentä" is 20.
            found += [(i + 2, digits.add(teen.value, unit.value)) for teen in teens
                      if teen.ordinal_unit or not unit.ordinal]
            # vi "hai chục": a ten word that is also a noun for ten things takes no unit
            tens_noun = bool(self._readings(i + 1, "collective"))
            for m in self._readings(i + 1, "ten_multiplier"):
                if m.exponent == 1 and tens_noun:
                    found.append((i + 2, unit.value + "0"))
                elif m.exponent == 1:
                    tens.append((i + 2, unit.value + "0", False, True, frozenset(), frozenset()))
            # vi "bốn tư" is 44, as "bốn mươi tư" is
            if unit.value != "1":
                found += [(i + 2, unit.value + e.value) for e in self._readings(i + 1, "unit") if e.next_place]
            # "dua belas": a word after the unit that makes it a teen
            found += [(i + 2, digits.add(unit.value, suffix.value)) for suffix in self._readings(i + 1, "teen_suffix")]
        for end, value, bound, takes_unit, only, case in tens:
            if not bound:
                found.append((end, value))
            # A round ten from twenty up takes a unit after it, and so does
            # a ten whose entry says so ("on beş", "tizenöt").
            if self.lex.tens_order != TensOrder.UNIT_TEN and (bound or takes_unit or _round_ten(value)) \
                    and not (value == "10" and self.lex.teens_by_suffix):
                for j in self._after_joiner(end, self.lex.joiner_tens_units):
                    found += [(j + 1, digits.add(value, unit.value))
                              for unit in self._readings(j, "unit") if unit.value != "0" and not unit.before_decimals
                              and (not only or unit.value in only)
                              # vi "hăm mốt" is 21, and "bé hăm một tuần" holds 1
                              and not (bound and unit.needs_joiner)
                              and (not case or not unit.case or case & unit.case)]
        # "soixante-dix": a ten marked so also takes a number from ten to nineteen
        for ten in self._readings(i, "ten"):
            if ten.teens and _round_ten(ten.value):
                for j in self._after_joiner(i + 1, self.lex.joiner_tens_units):
                    found += [(j + 1, digits.add(ten.value, teen.value))
                              for teen in self._readings(j, "ten") if _teen(teen.value)]
        if self.lex.tens_order != TensOrder.TEN_UNIT:
            found += [(end, value) for end, value, _ in self._unit_tens(i, [u.value for u in units], "ten")]
        found += [(end, ten[0] + unit) for end, ten, unit in self._inverted(i, "ten")]
        return found

    def _inverted(self, i: int, role: str) -> list[tuple[int, str, str]]:
        """(end, ten, unit) of "pet|in|dvajset", a unit before a round ten
        of ``role`` in one compound word, where the language reads them so."""
        if self.lex.inverted_tens is None:
            return []
        found = []
        for unit in self._readings(i, "unit"):
            if unit.value == "0":
                continue
            for j in self._after_joiner(i + 1, self.lex.inverted_tens):
                if all(t.glued for t in self.tokens[i + 1:j + 1]):
                    found += [(j + 1, ten.value, unit.value) for ten in self._readings(j, role)
                              if len(ten.value) == 2 and ten.value[1] == "0" and ten.value != "10"]
        return found

    def _unit_tens(self, i: int, units: list[str], role: str) -> list[tuple[int, str, Entry]]:
        """A unit, the joiner and a round ten of ``role`` after it:
        "einundzwanzig" is 21, "enogtyvende" the ordinal 21. Where the
        lexicon writes them as one word, only the parts of one word count:
        "zwei und vierzig" is 2 and 40."""
        found = []
        for unit in units:
            if unit == "0":
                continue
            for j in self._after_joiner(i + 1, self.lex.joiner_unit_ten):
                if self.lex.unit_ten_one_word and not all(t.glued for t in self.tokens[i + 1:j + 1]):
                    continue
                found += [(j + 1, ten.value[0] + unit, ten) for ten in self._readings(j, role)
                          if _round_ten(ten.value)]
        return found

    def hundreds(self, i: int, multiplied: bool = True) -> list[tuple[int, str, bool]]:
        """(end, value, bound): a bound form stands only before the rest of
        the number ("cento e um", never "cento" alone). Without
        ``multiplied``, hundreds from a count and a multiplier only where they
        are one word ("twahûndert", not "two hundred")."""
        # "birkaç yüz": a vague quantity right before the hundred stands where
        # its one would; after "birkaç bin" the hundred starts a lower group
        found = [(i + 1, e.value, e.bound) for e in self._readings(i, "hundred")
                 if (e.value != "100" or self._goes_on(i, e) and not self._counted_hundred(i)
                     or not self._vague_step(i)[0])
                 # vi "5 trăm hai mươi nghìn": the digits count the hundred, so it does not start 120000
                 and not (e.bound and i > 0 and self.tokens[i - 1].is_digits and self._readings(i, "hundred_multiplier"))]
        counts = self.tens_units(i, nonzero=True) + self._bound_units(i)
        if self._is_word(i, self.lex.articles):
            counts.append((i + 1, "1"))
        # "ढाई सौ" is 250, "सवा सौ" 125: a count that is no whole number makes whole hundreds
        if not multiplied:
            counts = [(end, count) for end, count in counts if end < len(self.tokens) and self.tokens[end].glued]
        for end, count in self._part_counts(i) if multiplied else ():
            for multiplier in self._readings(end, "hundred_multiplier"):
                hundreds = count.scaled(multiplier.exponent)
                if (not multiplier.plural or multiplier.counted) and hundreds.is_whole():
                    found.append((end + 1, _whole(hundreds), False))
        for end, count in counts:
            for multiplier in self._readings(end, "hundred_multiplier"):
                if not multiplier.plural or multiplier.counted:
                    found.append((end + 1, digits.shift(count, multiplier.exponent), False))
            # "pet i pol stotina" is 5.5 x 100: a half after the count counts half a hundred too
            for _, after in self._halves_after(end):
                found += [(after + 1, digits.add(digits.shift(count, multiplier.exponent),
                                                 digits.shift("5", multiplier.exponent - 1)), False)
                          for multiplier in self._readings(after, "hundred_multiplier") if multiplier.counted]
        return found

    def _part_counts(self, i: int) -> list[tuple[int, Rational]]:
        """One word whose value is no whole number ("δυόμισι", "полтора"), or
        a prefix addend and a number below a hundred ("साढ़े तीन" is 7/2,
        "पौने दो" is 7/4)."""
        found = [(i + 1, Rational(e.value) + HALF) for e in self._readings(i, "unit_and_half")]
        found += [(i + 1, Rational.from_value(e.value)) for e in self._readings(i, "rational") + self._readings(i, "value_word")
                  if not Rational.from_value(e.value).is_whole()]
        return found + self._addend_counts(i)

    def _addend_counts(self, i: int) -> list[tuple[int, Rational]]:
        found = []
        for e in self._readings(i, "prefix_addend"):
            addend = Rational.from_value(e.value.removeprefix("-"))
            addend = -addend if e.value.startswith("-") else addend
            found += [(end, Rational(value) + addend) for end, value in self.tens_units(i + 1, nonzero=True)]
        return found

    def _bound_units(self, i: int) -> list[tuple[int, str]]:
        """A bound unit as the count of a multiplier ("telt" in "telt-mya")."""
        return [(i + 1, e.value) for e in self._readings(i, "unit") if e.bound and not e.next_place and e.value != "0"]

    def _noun_units(self, i: int) -> list[tuple[int, str]]:
        """A bound unit of ``before_decimals``, but not zero: vi "năm" (5, also "year")."""
        return [(i + 1, e.value) for e in self._readings(i, "unit") if e.before_decimals and e.value != "0"]

    def _cued_units(self, i: int) -> list[tuple[int, str]]:
        """A bound unit that a joiner makes clear: vi "một trăm lẻ năm" is 105 and "năm trăm linh tư" 504."""
        return [(i + 1, e.value) for e in self._readings(i, "unit") if e.cued]

    def _starts_new_number(self, i: int, end: int) -> bool:
        """The number from ``i`` to ``end`` is one word that needs a joiner after a place word, vi "một", or that word
        and a noun for ten things: "hai chục nghìn một chục trứng" is 20000 for 10 eggs."""
        return any(e.needs_joiner for e in self._readings(i, "unit")) and (
            end == i + 1 or end == i + 2 and bool(self._readings(i + 1, "ten_multiplier"))
            and bool(self._readings(i + 1, "collective")))

    def _counts_before_scale(self, i: int) -> list[tuple[int, str]]:
        """Below a thousand, a count that is a number only before a scale word: vi "một trăm năm nghìn" is 105000 and
        "một trăm năm" is 100 years, and "hai trăm một nghìn" is 201000. "một trăm tư nghìn" is 140000: the last digit takes the tens."""
        tens = [(end, value) for end, value in self.tens_units(i, nonzero=True) if len(value) == 2 and value[1] == "0"]
        found = [(e, digits.add(ten, unit)) for end, ten in tens for e, unit in self._noun_units(end)]
        for end, hundreds, _ in self.hundreds(i):
            found += [(e, digits.add(hundreds, unit)) for e, unit in self._noun_units(end)]
            if hundreds.endswith("00"):
                found += [(end + 1, digits.add(hundreds, e.value)) for e in self._readings(end, "unit") if e.needs_joiner]
                found += [(end + 1, digits.add(hundreds, e.value + "0")) for e in self._readings(end, "unit") if e.next_place]
        return found

    def small(self, i: int, nonzero: bool = False, multiplied: bool = True) -> list[tuple[int, str]]:
        found = self.tens_units(i, nonzero)
        for end, hundreds, bound in self.hundreds(i, multiplied):
            if not bound:
                found.append((end, hundreds))
            for j in self._after_joiner(end, self.lex.joiner_after_hundred):
                found += [(e, digits.add(hundreds, rest)) for e, rest in self.tens_units(j, nonzero=True)
                          if j > end or e > j + 1 or not self._starts_new_number(j, e)]
                if j > end:  # vi "một trăm lẻ năm" is 105
                    found += [(e, digits.add(hundreds, unit)) for e, unit in self._cued_units(j)]
            if hundreds.endswith("00"):  # vi "năm trăm tư": the tagger moves the last digit to the tens
                found += [(end + 1, digits.add(hundreds, e.value)) for e in self._readings(end, "unit") if e.next_place]
            if self.lex.joiner_after_hundred_one and end == i + 1:
                found += self._hundred_and_one(end, hundreds)
            if self.lex.joiner_glued_one and (j := self._glued_one(end)) is not None:
                found.append((j + 1, digits.add(hundreds, "1")))
        # a prefix addend before a word for whole hundreds adds that part of a hundred: "সাড়ে তিনশো" is 350
        for e in self._readings(i, "prefix_addend"):
            part = Rational.from_value(e.value.removeprefix("-")) * Rational("100")
            part = -part if e.value.startswith("-") else part
            found += [(i + 2, (Rational(h.value) + part).canonical())
                      for h in self._readings(i + 1, "hundred") if h.value.endswith("00")]
        return found

    def _glued_one(self, end: int) -> int | None:
        """The position of the one in a joiner and a one that are glued to
        the word before them and close the word: "hundertundeinen" is a
        hundred and a one. The joiner and the one are parts of one word, so
        "hundert und eins" is no match and "hundertundeinundzwanzig" is none."""
        one = end + 1
        if one >= len(self.tokens) or not self._is_word(end, self.lex.joiners) \
                or not self.tokens[end].glued or not self.tokens[one].glued \
                or one + 1 < len(self.tokens) and self.tokens[one + 1].glued:
            return None
        return one if any(rest == "1" and e == one + 1 for e, rest in self.tens_units(one, nonzero=True)) else None

    def _hundred_and_one(self, end: int, hundreds: str) -> list[tuple[int, str]]:
        """A hundred word with no count, the joiner and a one that counts no
        word after it: "cent et un" is 101. In "cent et un million", "cent et
        un tiers" or "cent et un cent" the one counts the word after it, so
        the hundred stands alone; "cent et deux" and "deux cent et un" are two
        numbers. The check looks at the next words only, so a long run of
        such phrases parses at a fixed depth."""
        one = end + 1
        if not self._is_word(end, self.lex.joiners) or one >= len(self.tokens) \
                or not any(rest == "1" and e == one + 1 for e, rest in self.tens_units(one, nonzero=True)):
            return []
        if self._counted_by_one(one + 1):
            return []
        return [(one + 1, digits.add(hundreds, "1"))]

    def _counted_by_one(self, k: int) -> bool:
        """True when the words at ``k`` take the one before them as a count:
        a singular scale word ("un million", "un cent"), a part word or a
        collective ("un tiers", "une douzaine", "un demi"), a decimal marker
        ("un virgule cinq") or the joiner and a half ("un et demi"), with only
        a space or a hyphen before them. A plural scale word takes no one
        ("cent et un millions" is 101 millions)."""
        if k >= len(self.tokens) or self.tokens[k].is_digits or not self.tokens[k].links_to_previous():
            return False
        if self._is_word(k, self.lex.decimal_markers):
            return True
        if self._is_word(k, self.lex.joiners):
            return bool(self._readings(k + 1, "half"))
        return any(e.role in SCALE_ROLES and not e.plural
                   or e.role in ("denominator", "collective", "article_collective", "half", "fraction",
                                 "ordinal_scale")
                   for e in self.lex.readings.get(self.tokens[k].norm, ()))

    def decimal_digits(self, i: int) -> list[tuple[int, int, str]]:
        """(start, end, digits) after a decimal marker, one reading per end: each word
        gives its own digits ("vírgula zero cinco" is .05). Where the words
        split in more than one way, the reading with the fewest parts wins,
        so "point twenty five" is .25 and not .205.

        The fractional part follows the grammar of the whole part (a
        structural ruling, no external source): a hundreds word never
        follows another part, as "cem" never follows units in a cardinal,
        so "zero vírgula vinte e cinco cem" is 0.25 and 100. A multiplier
        ("hundred") makes no digits: it multiplies the decimal number, so
        "one point two hundred" is 120."""
        if self._is_word(i, self.lex.decimal_unit_words):
            # "deux unités et quinze centièmes": only a power-of-ten fraction follows
            return [(start, end, written) for start in self._after_joiner(i + 1, Joiner.OPTIONAL)
                    for end, written in self._decimal_fraction(start)]
        if not self._is_word(i, self.lex.decimal_markers) \
                or self.lex.decimal_marker_glued and not self.tokens[i].glued:
            return []
        starts = self._after_joiner(i + 1, self.lex.joiner_after_decimal_marker)
        fractions = [(i + 1, end, written) for end, written in self._decimal_fraction(i + 1)] \
            if self.lex.decimal_fraction else []
        best = {start: (0, "", start) for start in starts}
        digit_ends: set[int] = set()
        for position in range(min(starts), len(self.tokens)):
            if position not in best:
                continue
            parts, written, origin = best[position]
            # "oh" is the digit 0 after the marker only: "one point oh five". vi "năm" is 5 there, and also "year"
            zeros = [(position + 1, e.value) for e in self._readings(position, "decimal_zero")[:1]]
            # "2 point 5": digits after the marker, alone. Before a part word
            # they are its numerator ("2 целых 5 сотых" is 2.05), or no
            # decimal digits at all ("2 целых 3 пятых").
            written_digits = self._plain_digits(position)
            digits_after = [(position + 1, written_digits)] if written_digits and not parts \
                and not self._readings(position + 1, "denominator") else []
            # a hundred written in one word with its count is digits: "egész ötszáz" is .500
            word = [(end, chunk) for end, chunk in self.small(position)
                    if len(chunk) == 3 and all(t.glued for t in self.tokens[position + 1:end])] \
                if self.lex.compound_words and self.lex.decimal_fraction and not parts else []
            if position in digit_ends:
                continue
            digit_ends.update(end for end, _ in digits_after + word)
            # the word is read whole: no count in it reads alone before its hundred
            for end, chunk in word or self.small(position, multiplied=False) + zeros + digits_after:
                # a first "one" is the decimal: "two point one half a year ago" is 2.1
                if parts and len(chunk) == 3 or (parts or chunk != "1") and self._counts_next(end, chunk):
                    continue
                # a count before a part word that is no power of ten is a numerator,
                # no decimal digit: "две целых три пятых" is 2 3/5
                if self.lex.decimal_fractions and any(
                        not e.ambiguous and e.value != digits.shift("1", len(e.value) - 1)
                        for e in self._readings(end, "denominator")):
                    continue
                if end not in best or parts + 1 < best[end][0]:
                    best[end] = (parts + 1, written + chunk, origin)
        # a fraction reading wins over digits that end at the same word
        taken = {end for _, end, _ in fractions}
        found = fractions + [(origin, end, written) for end, (parts, written, origin) in best.items()
                             if parts and end not in taken]
        if self.lex.decimal_fractions:
            for start in starts + self._after_whole_part(i):
                found += [(start, end, written) for end, written in self._decimal_fractions(start)]
        return found

    def _counts_next(self, end: int, chunk: str) -> bool:
        """The words before ``end`` count the word at ``end``, so they are no
        decimal digits: the one before a half ("drei Komma fünf ein halb" is
        3.5 and 1/2; "zero point one quarter on quarter" stays 0.1), and a unit
        that a hyphen joins to a hundreds word ("un coma vint i dos-cents" is
        1.2 and 200)."""
        if end >= len(self.tokens):
            return False
        if chunk == "1" and any(e.value == "2" and not e.plural and not e.ambiguous
                                for e in self._readings(end, "denominator")):
            return True
        return self.tokens[end].gap == "-" and bool(self._readings(end, "hundred_multiplier"))

    def _plain_digits(self, i: int) -> str | None:
        """The ASCII digits of a digit string at ``i`` with no mark, suffix
        or ordinal period: "5" in "2 point 5"."""
        token = self.tokens[i] if i < len(self.tokens) else None
        if token and token.is_digits and not token.suffix and not token.period_ordinal and token.latin.isdigit():
            return token.latin
        return None

    def _decimal_parts(self, i: int, start: int, end: int, fraction: str) -> Pieces:
        """The marker at ``i``, a joiner after it, and the decimals from
        ``start`` to ``end``."""
        return _piece(Role.DECIMAL_MARK, i, i + 1) + _joined(i + 1, start) \
            + _piece(Role.DECIMALS, start, end, Rational.from_decimal("0", fraction))

    def _glued_denominators(self, i: int, plural: bool = False) -> list[tuple[int, str, bool]]:
        """(end, value, ambiguous) of a denominator of a hundred or more glued
        to the count before it in one word: the count multiplies it, as it
        multiplies the scale word ("tízezred" is a ten-thousandth, as
        "tízezer" is ten thousand; "kétszázad" is a two-hundredth). After a
        hyphen the count is the second member of a range: "egy-kétszázad" is
        one or two hundredths."""
        if not self.lex.glued_denominators or i >= len(self.tokens) or self.tokens[i].glued \
                or self.tokens[i].gap.strip() in ("-", "–", "—"):
            return []
        found = []
        spaced = self.lex.spaced_denominator_counts
        for end, count in self.small(i, nonzero=True):
            if spaced and count not in ("10", "100", "1000") or not spaced and not all(
                    t.glued for t in self.tokens[i + 1:end + 1]):
                continue
            found += [(end + 1, digits.multiply(count, e.value), e.ambiguous) for e in self._readings(end, "denominator")
                      if (plural or not e.plural) and len(e.value) > 2 and e.value == digits.shift("1", len(e.value) - 1)
                      and not (spaced and count != "10" and e.plural)]
        return found

    def _plain_beats_compound(self, stop: int) -> bool:
        """A plural part noun ("milésimas", "tisícin") or any part word after a count of ten takes the whole plain
        numerator: "trescentas dez milésimas" is 310/1000. A singular ordinal form ("tisící") takes the count as its
        multiplier: "tři sto tisící" is 3/100000."""
        return self.lex.spaced_denominator_counts and (
            any(e.plural for e in self._readings(stop - 1, "denominator"))
            or any(e.value == "10" for e in self._entries(stop - 2)))

    def _lone_glued_denominator(self, i: int) -> list[Parse]:
        """"tízezred" with no number before it is one part of the product,
        one ten-thousandth. A number or a decimal marker before the word
        leaves it to the readings that fold that count in."""
        if not self.lex.glued_denominator_alone or i >= len(self.tokens) or i > 0 and (
                not self.tokens[i].gap.strip()
                and (self.starts_number(i - 1) or self._is_word(i - 1, self.lex.decimal_markers))):
            return []
        return [Parse(stop, Rational("1", value), ambiguous=self.lex.glued_denominator_alone_ambiguous,
                      parts=_piece(Role.DENOMINATOR, i, stop, Rational(value)))
                for stop, value, _ in self._glued_denominators(i)]

    def _lone_denominator(self, i: int) -> list[Parse]:
        """A part word that is also one part alone is a weak number: the bare
        noun also starts a compound noun that names no number, as a
        quarter-final. A number, a decimal marker or a joiner before the word
        leaves it to the readings that fold that count in: after a joiner
        with no number before it, the part adds to a whole that is no number
        word, as the hour of a time."""
        if i >= len(self.tokens) or i > 0 and not self.tokens[i].gap.strip() and (
                self.starts_number(i - 1) or self._is_word(i - 1, self.lex.decimal_markers | self.lex.joiners)):
            return []
        return [Parse(i + 1, Rational("1", e.value), ambiguous=True,
                      parts=_piece(Role.DENOMINATOR, i, i + 1, Rational(e.value)))
                for e in self._readings(i, "denominator") if e.weak_alone]

    def _inside_glued_denominator(self, i: int) -> bool:
        """True when the denominator at ``i`` ends a glued one ("ezred" in
        "tízezred"): it is no denominator of its own."""
        if i >= len(self.tokens) or not self.tokens[i].glued:
            return False
        start = i
        while start > 0 and self.tokens[start].glued:
            start -= 1
        return any(end == i + 1 for end, _, _ in self._glued_denominators(start))

    def _decimal_fractions(self, i: int) -> list[tuple[int, str]]:
        """"пять десятых", "двадцать пять сотых" after a decimal marker: the
        numerator written in as many digits as the denominator has zeros."""
        found = []
        written = self._plain_digits(i)
        numerators = self.small(i, nonzero=True) + ([(i + 1, written)] if written else [])
        compound = []
        for end, numerator in numerators:
            found += _decimals(numerator, [(end + 1, e.value) for e in self._readings(end, "denominator")])
            compound += _decimals(numerator, [(stop, value) for stop, value, _ in self._glued_denominators(end, plural=True)])
        return self._compound_first(found, compound)

    def _compound_first(self, found: list[tuple[int, str]], compound: list[tuple[int, str]]) -> list[tuple[int, str]]:
        """With a count that stands apart, "tři sto tisící" is 3 over a hundred thousand and not 300 over a
        thousand: the compound reading replaces a plain one that ends at the same word, unless that word
        is a plural noun."""
        if not self.lex.spaced_denominator_counts:
            return found + compound
        stops = {stop for stop, _ in found}
        compound = [item for item in compound if item[0] not in stops or not self._plain_beats_compound(item[0])]
        kept = {stop for stop, _ in compound}
        return [item for item in found if item[0] not in kept] + compound

    def _decimal_fraction(self, i: int) -> list[tuple[int, str]]:
        """"két tized" after "egész" is .2: a numerator below a denominator
        that is a power of ten gives that many decimal places. With the parts
        in a case that names them, the parts come first: "onda beş" after
        "tam" is .5."""
        found = []
        small = set(self.small(i, nonzero=True))
        # a numerator of a thousand or more is a whole cardinal: "kétezer-ötszáz tízezred" is .2500
        numerators = small | {(end, value) for end, value in self._whole_numbers(i) if value != "0"}
        compound = []
        for end, numerator in sorted(numerators):
            if not self._inside_glued_denominator(end):
                found += _decimals(numerator, [(end + 1, e.value) for e in self._readings(end, "denominator")])
            compound += _decimals(numerator, [(stop, value) for stop, value, _ in self._glued_denominators(end, plural=True)])
            places = len(numerator) - 1
            if places and (end, numerator) in small and numerator == digits.shift("1", places) \
                    and any(e.fraction_case for e in self._entries(end - 1)):
                found += [(stop, count.rjust(places, "0")) for stop, count in self.small(end, nonzero=True)
                          if len(count) <= places]
        return self._compound_first(found, compound)

    # Groups -----------------------------------------------------------

    def counts(self, i: int, first: bool) -> list[Count]:
        def count(end: int, value: Rational, **kwargs) -> Count:
            return Count(end, value, parts=_piece(Role.COUNT, i, end, value), **kwargs)

        smalls = self.small(i)
        found = [count(end, Rational(value)) for end, value in smalls]
        if not first and self._is_word(i - 1, self.lex.joiners):  # vi "một triệu lẻ năm" is 1000005
            found += [count(end, Rational(value)) for end, value in self._cued_units(i)]
        elif not first:  # vi "ba triệu tư": the tagger moves the last digit
            found += [count(i + 1, Rational(e.value)) for e in self._readings(i, "unit") if e.next_place]
        found += [count(end, Rational(value), needs_multiplier=True) for end, value in self._counts_before_scale(i)]
        # "полтора", "półtora": one word with a value that is no whole number
        found += [count(i + 1, Rational.from_value(e.value)) for e in self._readings(i, "rational")]
        if self._is_word(i, self.lex.articles):
            found.append(count(i + 1, ONE, needs_multiplier=True))
        if self._readings(i, "half"):
            # "half a million": the article is in the scale part, as in "a million"
            end = i + 2 if self._is_word(i + 1, self.lex.articles) else i + 1
            found.append(Count(end, HALF, needs_multiplier=True, parts=_piece(Role.HALF, i, i + 1, HALF)))
        # "a half million"
        if self._is_word(i, self.lex.articles) and self._readings(i + 1, "half"):
            found.append(Count(i + 2, HALF, needs_multiplier=True, parts=_piece(Role.HALF, i, i + 2, HALF)))
        # "puolitoista" miljoonaa: a word that is a number on its own
        found += [count(i + 1, Rational.from_value(e.value)) for e in self._readings(i, "value_word")]
        found += [count(i + 1, Rational.from_value(e.value)) for e in self._readings(i, "fraction")]
        before_decimals = [(i + 1, e.value) for e in self._readings(i, "unit") if e.before_decimals]
        for end, value in smalls + before_decimals:
            whole = _piece(Role.COUNT, i, end, Rational(value))
            for start, e, fraction in self.decimal_digits(end):
                decimal = Rational.from_decimal(value, fraction)
                parts = whole + self._decimal_parts(end, start, e, fraction)
                found.append(Count(e, decimal, decimal=True, parts=parts))
                # "one point two hundred": a multiplier after the decimals
                found += [Count(e + 1, decimal.scaled(m.exponent), decimal=True,
                                parts=parts + _piece(Role.SCALE, e, e + 1, ONE.scaled(m.exponent)))
                          for m in self._readings(e, "hundred_multiplier") if not m.plural or m.counted]
            # "two and a half million", "zweieinhalb Millionen", "iki buçuk milyon"
            if value != "0":
                found += [Count(e, Rational(value) + self._half_of(Rational(value), end), needs_multiplier=True,
                                article_half=self._has_article(half), parts=whole + half) for half, e in self._halves_after(end)]
            found += [Count(e, Rational(value) + A_QUARTER, needs_multiplier=True, parts=whole + part)
                      for part, e in self._phrases_at(end, self.lex.and_a_quarter, Role.COUNT, A_QUARTER)]
        found += [count(end, Rational(value), needs_multiplier=True) for end, value in self._bound_units(i)]
        # "δυόμισι": a unit and a half in one word; "साढ़े तीन": a prefix addend and a number
        found += [count(i + 1, Rational(e.value) + HALF) for e in self._readings(i, "unit_and_half")]
        found += [count(end, value) for end, value in self._addend_counts(i)]
        if read := self._digit_value(i):
            # after the first group, digits only count a scale word: "2
            # milhões e 500 mil" is one number, "2 milhões e 500" two
            end, value, decimal = read
            # "3456만 7898": digits continue the number after a scale word glued to digits. After a scale
            # noun they need a scale word of their own: "3조 2항" is article 3, paragraph 2
            after_scale = bool(self.lex.digit_scale_words) and i > 0 and self.tokens[i - 1].attached \
                and not self._readings(i - 1, "scale_noun")
            found.append(count(end, value, needs_multiplier=not first and not after_scale, decimal=decimal))
            # "2 and a half million": digits before the half, as words are
            if not decimal and not value.is_zero():
                whole = _piece(Role.COUNT, i, end, value)
                found += [Count(e, value + A_QUARTER, needs_multiplier=True, parts=whole + part)
                          for part, e in self._phrases_at(end, self.lex.and_a_quarter, Role.COUNT, A_QUARTER)]
                # only a half after a joiner or a word that adds a half ("2 buçuk milyon"): a year before "полмиллиона" is
                # its own number
                # "100.000 och en halv miljon" is two numbers
                found += [Count(e, value + HALF, needs_multiplier=True, parts=whole + half,
                                article_half=len(_whole(value)) <= 3 and self._has_article(half))
                          for half, e in [h for h in self._halves_after(end) if h[0][0][0] == Role.JOINER
                                          # id "2 setengah juta", but "2003 setengah juta" is a year and 500000
                                          or self.lex.joiner_before_half == Joiner.NEVER and len(_whole(value)) <= 3]
                          + self._fixed_halves(end)]
            # a counted hundred noun takes digits below a thousand as it takes
            # a word count: "3 מאות" is 300, as "שלוש מאות" is; digits glued
            # to the scale word before them continue its number: "7千6百"
            if len(_whole(value)) <= 3 and not value.is_zero():
                found += [count(end + 1, value.scaled(m.exponent), decimal=decimal,
                                needs_multiplier=not first and not (self.tokens[i].attached or after_scale))
                          for m in self._readings(end, "hundred_multiplier") if m.counted or decimal and not m.plural]
                # "5백만", "3십": the words that a digit takes with no space
                if self.lex.digit_scale_words:
                    found += [count(end + 1, value.scaled(m.exponent), needs_multiplier=not first and not after_scale)
                              for role in ("ten_multiplier", "hundred_multiplier") for m in self._readings(end, role)]
            if not decimal:
                whole = _piece(Role.COUNT, i, end, value)
                for start, e, fraction in self.decimal_digits(end):
                    point = Rational.from_decimal(value.numerator, fraction)
                    parts = whole + self._decimal_parts(end, start, e, fraction)
                    found.append(Count(e, point, decimal=True, needs_multiplier=not first, parts=parts))
                    # "2 point 5 hundred" is 250, as "two point five hundred" is
                    found += [Count(e + 1, point.scaled(m.exponent), decimal=True, needs_multiplier=not first,
                                    parts=parts + _piece(Role.SCALE, e, e + 1, ONE.scaled(m.exponent)))
                              for m in self._readings(e, "hundred_multiplier") if not m.plural or m.counted]
        return found

    def multipliers(self, i: int, starts: bool = False) -> list[tuple[int, int, str, bool, bool, bool]]:
        """(end, exponent, dual, noun, needs_count, plural) of each multiplier at ``i``.

        A noun needs a count, and so does a plural scale word when the
        language says so. A singular noun that ``starts`` the number counts
        one before "de": "milhão de pessoas" is 1000000. A dual holds its
        count ("ألفان" is two thousand) and takes none. A ``weak_alone``
        scale word reads only before another number word: ru "тысячи
        двухсот" is 1200, and "тысячи людей" holds no number."""
        if self.closes(i - 1) or self._own_count(i) or self._names(i) or self._follows_year(i):
            return []
        found = []
        for role in ("scale_numeral", "scale_noun"):
            for entry in self._readings(i, role):
                if entry.weak_alone and not self.starts_number(i + 1):
                    continue
                noun = role == "scale_noun"
                # eo "miliono unu": a noun that holds its count of one stands after no number that could count it
                if noun and entry.count == "1" and (self._after_vague(i) or i > 0 and (self.tokens[i - 1].is_digits or any(
                        self._readings(i - 1, r) for r in ("unit", "ten", "hundred", "scale_numeral", "ordinal"))
                        # "kvarono de miliono": a part of a million, not a second number
                        or i > 1 and self._readings(i - 2, "denominator") and not self._is_word(i - 1, self.lex.joiners))):
                    continue
                needs_count = not entry.count and (noun or (entry.plural and self.lex.plural_scale_needs_count))
                if starts and noun and not entry.plural and self._is_word(i + 1, self.lex.of_words):
                    needs_count = False
                found.append((i + 1, entry.exponent, entry.count, noun, needs_count, entry.plural))
        return found

    def cardinal_counts(self, i: int, first: bool) -> list[Count]:
        """A cardinal whose largest scale is the thousand, or at most the
        lexicon's ``cardinal_count_top``, counts a larger scale word after it: "mil e quinhentos milhões" is 1500 x 10^6, "a thousand
        million" is 10^9. A larger noun closes its group, so "um milhão e dois
        bilhões" is two numbers. A count with "e" after "mil" that is not
        well formed ("mil e cento e vinte" milhões) counts no noun."""
        found = []
        for run in self.cardinals(i, first, compound=False):
            if len(run) > 1 and not self._well_formed_after(run[0], run[1].count):
                continue
            if THOUSAND <= run[0].exponent <= self.lex.cardinal_count_top:
                single = len(run) == 1
                # vi has larger counts ("triệu tỷ"), and its joiner "lẻ" joins no two numbers
                joined = not single and self.lex.cardinal_count_top == THOUSAND and run[-1].exponent == 0 \
                    and self._is_word(run[-2].end, self.lex.joiners) and not self.tokens[run[-1].end - 1].is_digits
                unit = _whole(run[-1].count) if joined and not run[-1].decimal else ""
                found.append(Count(run[-1].end, _sum(run), needs_multiplier=True,
                                   decimal=any(g.decimal for g in run), top=run[0].exponent,
                                   half_top=run[0].exponent if single else 0, parts=_run_parts(run),
                                   joined_unit=unit if len(unit) == 1 else ""))
        return found

    def _own_count(self, i: int) -> bool:
        """The scale word at ``i`` stands before its count: sw "elfu tano"."""
        return self.lex.scale_before_count and i + 1 < len(self.tokens) and self.tokens[i + 1].links_to_previous() \
            and (self.tokens[i + 1].is_digits or any(e.role in CARDINAL_ROLES for e in self._entries(i + 1)))

    def _counted_after(self, i: int) -> list[Group]:
        """A scale word and the longest count after it: sw "elfu mia moja" is
        100 x 1000, and "elfu kumi na moja" is 11000, never 10001. The count
        may hold a smaller scale word: "milioni elfu moja" is 10^9, and "elfu
        elfu" 10^6. A decimal counts only as one digit string: "milioni 1.5"."""
        if not self._own_count(i):
            return []
        counts = [c for c in self.counts(i + 1, first=True) if not c.needs_multiplier and not c.value.is_zero()
                  and not (c.decimal and c.end > i + 2)]
        found = []
        for role in ("scale_numeral", "scale_noun"):
            for entry in self._readings(i, role):
                scaled = [Count(g.end, g.count.scaled(g.exponent), decimal=g.decimal, top=g.exponent, parts=g.parts)
                          for g in self.groups(i + 1, first=True, compound=False)
                          if g.parts[0][0] == Role.SCALE and 0 < g.exponent
                          and (g.exponent < entry.exponent or g.exponent == entry.exponent and g.end == i + 2)]
                if counts or scaled:
                    count = max(counts + scaled, key=lambda c: c.end)
                    found.append(Group(count.end, count.value, entry.exponent, role == "scale_noun", count.decimal, count.top,
                                       parts=_piece(Role.SCALE, i, i + 1, ONE.scaled(entry.exponent)) + count.parts))
        return found

    def groups(self, i: int, first: bool, compound: bool = True) -> list[Group]:
        key = (i, first, compound)
        if key in self._groups:
            return self._groups[key]
        found = self._counted_after(i)
        counts = self.counts(i, first) + [Count(i, ONE, explicit=False)]
        if compound:
            counts += self.cardinal_counts(i, first)
        for count in counts:
            if count.explicit and not count.needs_multiplier and (first or not count.value.is_zero()):
                found.append(Group(count.end, count.value, decimal=count.decimal, parts=count.parts))
            # "0 million people" is 0, but the zeros of "20:00 mil", "3-0 mil" and "10 000 million" count nothing
            if count.value.is_zero() and not (first and count.end == i + 1 and _ZERO.fullmatch(self.tokens[i].latin)
                                              and (i == 0 or not self.tokens[i - 1].is_digits)):
                continue
            # "nekoliko milijuna": a vague quantity stands where the count would
            vague = not count.explicit and self._after_vague(i)
            # "douăzeci de mii": a word may stand between a count and its scale word
            starts = [count.end] + ([count.end + 1] if count.explicit and self._is_word(
                count.end, self.lex.count_of) else [])
            for start in starts:
                # the article of "half a million" is in the scale part, as in "a million"
                before = count.parts + _piece(Role.OF, count.end, start) if start > count.end else count.parts
                scale_from = before[-1][2] if before and start == count.end else start
                for end, exponent, dual, noun, needs_count, plural in self.multipliers(
                        start, first and not count.explicit):
                    if count.top and exponent <= count.top:
                        continue
                    # "alguns mil e duzentos" is still 1200: a group joined after the scale words goes on the number
                    if vague and not self._joined_after(end):
                        continue
                    # a dual holds its count ("ألفان"): its one part is the scale
                    scale = _piece(Role.SCALE, scale_from, end, ONE.scaled(exponent))
                    if needs_count and not count.explicit:
                        # "milioi bat": the count of one comes after the noun
                        if self._is_word(end, self.lex.one_after_noun):
                            found.append(Group(end + 1, ONE, exponent, noun,
                                               parts=scale + _piece(Role.COUNT, end, end + 1, ONE)))
                        continue
                    if count.explicit and dual:
                        continue
                    value = Rational(dual) if dual else count.value
                    if not count.article_half and not self._agrees(noun, plural, value, words=not self.tokens[i].is_digits):
                        continue
                    # "five hundred thousand and two million" is two numbers, because English has "billion".
                    # It is one where the noun takes no such unit alone: "um milhões", or a singular in ar, where the
                    # noun alone is one, the dual is two and a unit from three takes the plural
                    alone = plural or exponent not in self.lex.dual_scales
                    if plural and self.lex.scale_noun_agrees and count.joined_unit == "1":
                        alone = False
                    if count.joined_unit and alone and exponent + THOUSAND in self.lex.written_scales:
                        continue
                    found.append(Group(end, value, exponent, noun, count.decimal,
                                       count.top, count.half_top, parts=before + scale))
        self._groups[key] = found
        return found

    def cardinals(self, i: int, first: bool = True, compound: bool = True) -> list[tuple[Group, ...]]:
        """Every run of groups with strictly descending scales from ``i``.
        Without ``compound``, no count is itself a cardinal, and a run may end
        before a scale word: that run is the count of the scale word."""
        key = (i, first, compound)
        if key in self._cardinals:
            return self._cardinals[key]
        found: list[tuple[Group, ...]] = []
        frontier = [(g,) for g in self.groups(i, first, compound)]
        while frontier:
            run = frontier.pop()
            last = run[-1]
            # A count belongs to the scale word after it: "dois milhões e três
            # milhões" is two numbers, not 2000003 and a stray "milhões".
            if compound and last.exponent == 0 and self._takes_count(last.end, last.count):
                continue
            if not self._lacks_joiner(run):
                found.append(run)
            if last.exponent == 0 or last.decimal:
                continue
            room = _room(last)
            glued = self._glued_one(last.end) if self.lex.joiner_glued_one and last.exponent == THOUSAND else None
            joined = self._after_joiner(last.end, self.lex.joiner_between_groups)
            for j in joined + ([glued] if glued is not None and glued not in joined else []):
                following = self.groups(j, first=False, compound=compound)
                # A plain group right before a scale word is the count of that
                # word: "mil milhões e dois mil milhões" is two numbers, not
                # 1000002000 and "milhões". Any other plain group joins the
                # run, so "um milhão e quinhentos mil e dois milhões" is
                # 1500000 and 2000000.
                for group in following:
                    if j == last.end and group.exponent == 0 and self._starts_new_number(j, group.end):
                        continue
                    if j == glued and not (group.exponent == 0 and group.end == j + 1 and _whole(group.count) == "1"):
                        continue
                    # A count right after a scale numeral with no joiner
                    # counts the collective after it: "treze mil duas
                    # centenas" is 13000 and 200.
                    if group.exponent == 0 and j == last.end and self._readings(group.end, "collective") \
                            and self.lex.joiner_before_last_group == Joiner.REQUIRED:
                        continue
                    count = group.count.scaled(group.exponent)
                    # a group of hundreds after the thousands joins them,
                    # except after a range cue, where the joiner joins the limits
                    hundreds = self.lex.joiner_thousand_hundreds and len(_whole(count)) == 3 \
                        and not (i > 0 and self._is_word(i - 1, self.lex.range_cues))
                    if j > last.end and self.lex.joiner_thousand_one_only \
                            and not (last.exponent == THOUSAND
                                     and (_whole(last.count) == "1" == _whole(count) or hundreds)):
                        continue
                    if compound and not group.top and self._takes_count(group.end, count, group.exponent, whole_group=True):
                        continue
                    # a comma between classes stands only before a group of a
                    # hundred or more: "one thousand, two hundred", not
                    # "one thousand, fifty"
                    if j == last.end and self.tokens[j].gap.startswith(",") and len(_whole(count)) < 3:
                        continue
                    if group.order < last.order and len(_whole(count)) <= room:
                        frontier.append(run + (group,))
        self._cardinals[key] = found
        return found

    def _lacks_joiner(self, run: tuple[Group, ...]) -> bool:
        """True for a last group below a hundred or a round hundred with no
        joiner before it, where the language requires the joiner there:
        "mil duzentos" is 1000 and 200, "mil e duzentos" is 1200, and "mil
        duzentos e quatro" is 1204. The run may still go on: "dois milhões
        quinhentos mil e quatro" is 2500004."""
        if len(run) < 2 or self.lex.joiner_before_last_group != Joiner.REQUIRED:
            return False
        if self._is_word(run[-2].end, self.lex.joiners):
            return False
        whole = _whole(run[-1].count)
        return len(whole) < 3 or (len(whole) == 3 and whole.endswith("00"))

    def _well_formed_after(self, group: Group, count: Rational) -> bool:
        """False for a count below a thousand after the joiner after the
        thousands that is not below a hundred, or, where the lexicon allows
        it, a round hundred: "mil e quinhentos" and "mil e vinte" are well
        formed, "mil e cento e vinte" and "thousand and five hundred" are
        not."""
        if group.exponent != THOUSAND or not self._is_word(group.end, self.lex.joiners):
            return True
        whole = _whole(count)
        return len(whole) < 3 or (self.lex.joiner_before_round_hundred and whole.endswith("00"))

    # Tails after a cardinal -------------------------------------------

    def _phrases_at(self, i: int, phrases: tuple[tuple[str, ...], ...], role: Role, value: Rational) -> list[tuple[Pieces, int]]:
        """The part and end of each of ``phrases`` at ``i``: one part of ``value``."""
        return [(_piece(role, i, i + len(phrase), value), i + len(phrase)) for phrase in phrases if self._is_phrase(i, phrase)]

    def _fixed_halves(self, i: int) -> list[tuple[Pieces, int]]:
        """Parts and end of "einhalb", "ar pusi", "su puse" at ``i``."""
        limit = self.lex.and_a_half_digit_limit
        if limit and self.tokens[i - 1].is_digits and not 0 < len(self.tokens[i - 1].norm.lstrip("-−0")) <= limit:
            return []  # nor does 0 take a half: sr "2:0 и по правилу"
        return self._phrases_at(i, self.lex.and_a_half, Role.HALF, HALF)

    def _halves_after(self, i: int) -> list[tuple[Pieces, int]]:
        """Parts and end of "e meia", "and a half", "einhalb", "ar pusi" and a
        bound half ("buçuk") at ``i``."""
        alone = _piece(Role.HALF, i, i + 1, HALF)
        found = self._fixed_halves(i)
        for j in self._after_joiner(i, self.lex.joiner_before_half):
            k = j + 1 if self._is_word(j, self.lex.articles) else j
            # "hundrede og en halv": an article at the end of the whole belongs to the half
            if k == i and self._is_word(i - 1, self.lex.articles):
                continue
            # nl "twaalf en een half", never "twaalf een half"
            if j == i and self.lex.spaced_count_names_parts and i < len(self.tokens) and not self.tokens[i].glued:
                continue
            found += [(_joined(i, j) + _piece(Role.HALF, j, k + 1, HALF), k + 1)
                      for _ in self._readings(k, "half")[:1]]
        return found + [(alone, i + 1) for half in self._readings(i, "half") if half.bound][:1]

    def _has_article(self, half: Pieces) -> bool:
        """The half has its article: sv "två och en halv miljon" keeps the singular noun of "en halv miljon"."""
        return self._is_word(half[-1][1], self.lex.articles)

    def _half_of(self, count: Rational, end: int) -> Rational:
        """The half after a count below a thousand that ends at ``end``. Where the last word takes the next lower
        place, it is half of the last place word: vi "một trăm rưỡi" is 150 and "hai chục rưỡi" is 25."""
        if self.lex.last_place_abbreviated and self.lex.half_of_scale:
            for entry in self._readings(end - 1, "collective"):
                return Rational(entry.value) * HALF
            if self._readings(end - 1, "hundred") or self._readings(end - 1, "hundred_multiplier"):
                return Rational("50")
        return HALF

    def _after_counted_unit(self, i: int) -> bool:
        """A count and a unit of ``units_before_half`` stand before ``i``: vi "hai tháng" before "rưỡi". A cued word
        counts where its cue or a joiner makes it a number: vi "năm tuần", "một trăm lẻ năm ngày"."""
        if i < 2 or not self._is_word(i - 1, self.lex.units_before_half):
            return False
        count, entries = self.tokens[i - 2], self._readings(i - 2, "unit")
        if any(e.cued for e in entries) and not self._is_word(i - 3, self.lex.joiners):
            return self.lex.cue(entries, self.tokens[i - 3] if i > 2 else None, self.tokens[i - 1]) == "number"
        return count.is_digits or any(e.role != "half" for e in self.lex.readings.get(count.norm, ()))

    def _lone_half(self, i: int) -> tuple[Pieces, int] | None:
        """Parts and end of "e meia" / "and a half" / "einhalb" at ``i`` when
        no number word follows."""
        for parts, end in self._fixed_halves(i):
            if not self.starts_number(end):
                return parts, end
        for parts, end in self._halves_after(i):
            # "um milhão e meio quilo": the half is half a kilo
            # vi "một triệu rưỡi một tháng" is 1500000 for one month
            bound = self.lex.last_place_abbreviated and any(e.bound for e in self._readings(end - 1, "half"))
            if (bound or not self.starts_number(end)) and not self._is_word(end, self.lex.half_units):
                return parts, end
        return None

    def collective_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        # a scale noun closes its group ("um milhão e duas dúzias", "dois
        # milhares e duas dúzias"). Where a group may follow with no joiner,
        # the thousand counts with the cardinal, as "mil" does: "one
        # thousand twenty-four dozen" is 1024 x 12
        joins_freely = self.lex.joiner_before_last_group != Joiner.REQUIRED
        closes = [g.noun and (g.exponent > THOUSAND or not joins_freely) for g in run]
        if closes[-1]:
            return []
        split = max((n + 1 for n, c in enumerate(closes) if c), default=0)
        last = run[-1]
        found = []
        for entry in self._readings(last.end, "collective"):
            # vi "một trăm hai chục" is 120, as "một trăm hai mươi" is
            if self._readings(last.end, "ten_multiplier") and len(_whole(last.count)) > 2 \
                    and self._readings(last.end - 1, "unit"):
                continue
            # A collective of a place value counts only the group after the
            # joiner, where the product fits below the group before it:
            # "treze mil e duas centenas" is 13200, "três mil e
            # quinhentas centenas" is 350000. Any other collective counts the
            # whole cardinal: "mil e duas dúzias" is 12024.
            place = split < len(run) - 1 and entry.value.strip("0") == "1" and len(
                _whole(last.count * Rational(entry.value))) <= _room(run[-2])
            cut = len(run) - 1 if place else split
            # a hundred noun counts no thousands, as a hundred multiplier does: a year before "stotine ljudi" is a year
            if self.lex.hundred_counts_below_thousand and entry.value == "100" and len(_whole(_sum(run[cut:]))) > 3:
                continue
            found += self._collective(_sum(run[:cut]), _sum(run[cut:]), entry, last.end, may_take_of=cut == 0 or place,
                                      parts=_run_parts(run))
        decimal = any(g.decimal for g in run)
        return [replace(p, decimal=decimal) for p in found]

    def _collective(self, prefix: Rational, count: Rational, entry: Entry, at: int,
                    may_take_of: bool, parts: Pieces = ()) -> list[Parse]:
        """The collective at ``at`` after the words of ``parts``."""
        size = Rational(entry.value)
        value = prefix + count * size
        end = at + 1
        parts += _piece(Role.COLLECTIVE, at, end, size)
        found = [Parse(end, value, parts=parts)]
        if (half := self._lone_half(end)) is not None:
            found.append(Parse(half[1], value + size * HALF, parts=parts + half[0]))
        if entry.addend:
            for j in self._after_joiner(end, Joiner.REQUIRED):
                found += [Parse(e, value + Rational(v), parts=parts + _joined(end, j)
                                + _piece(Role.COUNT, j, e, Rational(v)))
                          for e, v in self.small(j, nonzero=True)]
        if may_take_of:
            found += self._collective_of(value, end, parts)
        return found

    def _collective_of(self, value: Rational, i: int, parts: Pieces) -> list[Parse]:
        """"de" and a plural noun after a collective multiply it ("três
        centenas de milhões", "uma dúzia de dúzias"), and so does a class
        noun ("duas dezenas de milhar"). After the scale noun the number goes
        on as after any scale noun: "de dúzias" multiplies it, and after the
        joiner a smaller number adds to it ("duas centenas de milhar e
        quinhentos"), with a collective that counts only that number ("duas
        dezenas de milhar e três dúzias" is 20036)."""
        if not self._is_word(i, self.lex.of_words):
            return []
        at = i + 1
        parts += _piece(Role.OF, i, at)
        found = [Parse(at + 1, value * Rational(e.value),
                       parts=parts + _piece(Role.COLLECTIVE, at, at + 1, Rational(e.value)))
                 for e in self._readings(at, "collective") if e.plural]
        class_noun = self._is_word(at, self.lex.class_nouns)
        for noun in self._readings(at, "scale_noun"):
            if not (noun.plural or class_noun):
                continue
            scaled = value.scaled(noun.exponent)
            scale = parts + _piece(Role.SCALE, at, at + 1, ONE.scaled(noun.exponent))
            found += [Parse(at + 1, scaled, parts=scale)] + self._of(scaled, at + 1, parts=scale)
            for j in self._after_joiner(at + 1, Joiner.REQUIRED):
                for e, v in self.small(j, nonzero=True):
                    added = scale + _joined(at + 1, j) + _piece(Role.COUNT, j, e, Rational(v))
                    collectives = self._readings(e, "collective")
                    found += [Parse(e + 1, scaled + Rational(v) * Rational(c.value),
                                    parts=added + _piece(Role.COLLECTIVE, e, e + 1, Rational(c.value)))
                              for c in collectives]
                    if not collectives and not self._takes_multiplier(e):
                        found.append(Parse(e, scaled + Rational(v), parts=added))
        return found

    def of_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"dois milhões de dúzias": de and a plural noun multiply a cardinal
        that ends in a scale noun."""
        last = run[-1]
        if not last.noun:
            return []
        return self._of(last.count.scaled(last.exponent), last.end, prefix=_sum(run[:-1]), parts=_run_parts(run))

    def _of(self, total: Rational, i: int, prefix: Rational = ZERO, parts: Pieces = ()) -> list[Parse]:
        """"de dúzias", "de milhões" at ``i`` multiply ``total``, the last
        group, and add ``prefix``, the groups before it: "um bilião e dois
        milhões de dúzias" is 10^12 + 2 x 10^6 x 12."""
        if not self._is_word(i, self.lex.of_words):
            return []
        at = i + 1
        parts += _piece(Role.OF, i, at)
        found = [Parse(at + 1, prefix + total * Rational(e.value),
                       parts=parts + _piece(Role.COLLECTIVE, at, at + 1, Rational(e.value)))
                 for e in self._readings(at, "collective") if e.plural]
        found += [Parse(at + 1, prefix + total.scaled(e.exponent),
                        parts=parts + _piece(Role.SCALE, at, at + 1, ONE.scaled(e.exponent)))
                  for e in self._readings(at, "scale_noun") if e.plural]
        return found

    def half_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"um milhão e meio" adds half the noun, and "de dúzias" after it
        multiplies the whole ("um milhão e meio de dúzias"); "mil e meio" and
        "dois e meio" add a half of one."""
        last = run[-1]
        half = self._lone_half(last.end)
        if half is None or last.decimal:
            return []
        parts, end = _run_parts(run) + half[0], half[1]
        if last.noun or (self.lex.half_of_scale and last.exponent):
            group = last.count.scaled(last.exponent) + ONE.scaled(last.unit) * HALF
            prefix = _sum(run[:-1])
            return [Parse(end, prefix + group, parts=parts)] + self._of(group, end, prefix=prefix, parts=parts)
        return [Parse(end, _sum(run) + self._half_of(last.count, last.end), parts=parts)]

    def quarter_less_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"saa nne kasoro robo" is 4 - 1/4, and "milioni mbili kasoro robo" 2 000 000 less a quarter of a million."""
        last = run[-1]
        if last.decimal:
            return []
        return [Parse(end, _sum(run) + LESS_A_QUARTER.scaled(last.unit), parts=_run_parts(run) + part)
                for part, end in self._phrases_at(last.end, self.lex.less_a_quarter, Role.COUNT, LESS_A_QUARTER)]

    def decimal_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"um milhão vírgula cinco" is 1000000.5."""
        last = run[-1]
        if last.exponent == 0:
            return []
        return [Parse(end, _sum(run) + Rational.from_decimal("0", fraction), decimal=True,
                      parts=_run_parts(run) + self._decimal_parts(last.end, start, end, fraction))
                for start, end, fraction in self.decimal_digits(last.end)]

    def decimal_count_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"dois vírgula cinco centésimas" is 2.5 hundredths, 0.025: a decimal
        counts the parts of a plural part word after it. A part word that is
        also a common noun takes no decimal: "2,5 quartos" are rooms. Nor does
        one that is also a singular ordinal, tenths apart: nl "in 12,48 vierde" is a
        time and a rank. Where a
        part word after a decimal marker names the place of the decimals
        ("три целых шесть седьмых" is 3 6/7), or the marker names the whole
        part (bg "две цяло пет десети" is 2.5), no decimal counts parts. A
        product with no finite decimal form is a fraction: 2.5 thirds is 5/6."""
        if self.lex.decimal_fractions or not any(g.decimal for g in run):
            return []
        end = run[-1].end
        found = []
        if any(self._is_word(k, self.lex.whole_markers) for k in range(run[0].start, end)):
            return found
        for e in self._readings(end, "denominator"):
            if e.plural and not e.ambiguous and (e.value.rstrip("0") == "1" or all(o.plural for o in self._part_ordinals(end))):
                value = _sum(run) * Rational("1", e.value)
                found.append(Parse(end + 1, value, decimal="/" not in value.canonical(),
                                   parts=_run_parts(run) + _piece(Role.DENOMINATOR, end, end + 1, Rational(e.value))))
        return found

    def fraction_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"dois e um terço" is 7/3, and "tiga dua-pertiga" 11/3 where the
        language puts no joiner before a part. Digits take no part without
        the joiner."""
        last = run[-1]
        if last.decimal:
            return []
        found = []
        # sw "milioni mbili na robo tatu" is 2 750 000, as "milioni mbili na nusu" is 2 500 000
        part_of = ONE.scaled(last.unit if self.lex.scale_before_count and self.lex.half_of_scale else 0)
        starts = self._after_joiner(last.end, self.lex.joiner_before_half)
        marked = self._is_word(last.end, self.lex.decimal_markers)
        if marked and self.lex.joiner_after_decimal_marker != Joiner.NEVER:
            # "три целых и шесть седьмых": the whole part, its marker, a joiner and a fraction
            starts += self._after_joiner(last.end + 1, self.lex.joiner_after_decimal_marker)
        # "дві цілих і одна третя", but "дві цілих і третя книга" is 2 and the third: the parts have a count
        counted = marked and bool(self.lex.whole_part_joiners)
        if counted:
            starts += [last.end + 1] + self._after_whole_part(last.end)
        # "hogeita lau unitate eta bost hamarren": a noun for the whole part, a joiner and a fraction
        whole_noun = self._is_word(last.end, self.lex.whole_part_nouns)
        if whole_noun:
            starts += self._after_joiner(last.end + 1, Joiner.REQUIRED)
        for j in starts:
            if j >= len(self.tokens):  # "fem og": the text ends with the joiner
                continue
            # digits take no part without the joiner ("tiga dua-pertiga" is 11/3)
            if j == last.end and self.tokens[j - 1].is_digits:
                continue
            # "hundrede og en halv": an article at the end of the whole belongs to the part
            if j == last.end and self._is_word(j - 1, self.lex.articles):
                continue
            # "três e um quarto"; "три целых и шесть седьмых" has the marker before the joiner
            parts = _run_parts(run) + tuple(
                (Role.DECIMAL_MARK if self._is_word(k, self.lex.decimal_markers | self.lex.whole_part_nouns)
                 else Role.JOINER, k, k + 1, None)
                for k in range(last.end, j))
            # the whole part before the joiner makes the fraction clear: "três e um quarto"
            lone = self._lone_glued_denominator(j)
            fractions = self.fractions(j)
            start = run[0].start
            if self.tokens[j].glued:
                # "achthundertzwei|undvierzig Siebtel": the count goes on in the word and is over the parts,
                # also after a whole part: fy "hûndert en trije|entweintich fjirde" is 100 and 23/4
                word = j
                while self.tokens[word].glued:
                    word -= 1
                whole = {f.end for k in {start, word} for f in self.fractions(k)}
                fractions = [f for f in fractions if f.end not in whole or all(t.glued for t in self.tokens[j:f.end])]
            elif self.lex.whole_count_before_part and j > last.end:
                # "tusen og to halve" is 1002/2
                whole = {f.end for f in self._zero_and_thousand_parts(start, sure=False)}
                fractions = [f for f in fractions if f.end not in whole]
            if counted and j > last.end:
                found += [replace(f, value=_sum(run) + f.value, parts=parts + f.parts)
                          for f in fractions if f.parts and f.parts[0][0] == Role.COUNT]
                continue
            found += [replace(f, value=_sum(run) + f.value * part_of, ambiguous=f in lone and f.ambiguous, parts=parts + f.parts,
                              # "hamar unitate eta bi heren" is 10 and 2/3, no decimal
                              decimal=f.decimal or whole_noun and j > last.end + 1
                              and f.value.denominator.rstrip("0") == "1")
                      for f in fractions
                      # nl "twaalf een half", "twaalf een kwart": before these two the joiner is required
                      if j > last.end or not self.lex.spaced_count_names_parts
                      # "in groep acht twee derde van de leerlingen": the parts of something have no whole before them
                      or not self._is_word(f.end, self.lex.fraction_alone_before)
                      and (f.parts[0][3] != ONE or self._readings(f.end - 1, "ordinal"))]
            # sw "mbili na robo" is 2 1/4
            found += [Parse(j + 1, _sum(run) + part * part_of, parts=parts + _piece(Role.COUNT, j, j + 1, part))
                      for part in (Rational.from_value(e.value) for e in self._readings(j, "fraction")) if _less(part, ONE)]
            # "dois mil e terço", "dois milhões e quarto"; a half word is read by half_tail, which
            # also keeps "meio quilo" apart from the whole
            # ru "20 и вторая половина": a word with the form of an ordinal is the ordinal, not 1/2 more
            if not self.lex.part_after_joiner_needs_article and not self._readings(j, "half") \
                    and (j > last.end + 1 or not self._readings(j, "ordinal")
                         or self._is_word(j, self.lex.parts_after_joiner) and not self._year(last.end - 1)):
                found += [Parse(j + 1, _sum(run) + Rational("1", e.value),
                                parts=parts + _piece(Role.DENOMINATOR, j, j + 1, Rational(e.value)))
                          for e in self._readings(j, "denominator") if not e.plural]
        # "zweieinviertel": the whole and a quarter glued into one word (Duden,
        # DWDS); the sources show only "einviertel" and "dreiviertel", so "zweieinzehntel" stays unread
        if self.lex.part_glued_to_whole and last.end not in starts and last.end < len(self.tokens) \
                and self.tokens[last.end].glued:
            found += [replace(f, value=_sum(run) + f.value, parts=_run_parts(run) + f.parts)
                      for f in self.fractions(last.end)
                      if [p[0] for p in f.parts] == [Role.COUNT, Role.DENOMINATOR]
                      and _whole(f.parts[1][3]) == "4" and _whole(f.parts[0][3]) in ("1", "3")]
        return found

    def case_fraction_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"üçte bir" is 1/3: a cardinal whose last word is a case form that
        names the parts, and after it a count of parts below that number, so
        "ikide yüz" (at two, a hundred) is no fraction. The count is the longest
        one: "on ikide on iki" is 12 and 12, not 10/12 and 2."""
        last = run[-1]
        at = last.end - 1
        if last.decimal or not any(e.fraction_case for e in self._entries(at)):
            return []
        shares = _sum(run)
        if _whole(shares) in ("0", "1"):
            return []
        if (count := self._part_count(last.end, shares)) is None:
            return []
        end, numerator = count
        return [Parse(end, Rational(numerator, shares.canonical()), parts_at=at,
                      parts=_piece(Role.DENOMINATOR, run[0].start, last.end, shares)
                      + _piece(Role.COUNT, last.end, end, Rational(numerator)))]

    def _part_count(self, i: int, shares: Rational) -> tuple[int, str] | None:
        """(end, value) of the count of parts in words from ``i``, below ``shares``. A case form ends it: "üçte ikisi
        yüz liradan az" is 2/3 and 100. So does "bir" before a word that needs no one: "ikide bir bin lira"."""
        limit, wholes = i, self.small(i, nonzero=True) + self._whole_numbers(i)
        while limit < len(self.tokens) and not self.tokens[limit].is_digits and (entries := self._entries(limit)):
            if limit == i + 1 and any(e.role == "hundred" or e.exponent == THOUSAND for e in entries) \
                    and any(e.value == "1" for e in self._readings(i, "unit")):
                break
            if any(e.fraction_case for e in entries) and limit > i and self.starts_number(limit + 1):
                # the parts of the next fraction: "üçte iki | binde bir", "üçte iki | yüz binde bir"
                if any(e.role in ("unit", "ten") for e in entries) and any(end > limit for end, _ in wholes):
                    return None
                wholes = [(end, value) for end, value in wholes if _less(Rational(value), shares)]
                break
            limit += 1
            if self.closes(limit - 1):
                break
        end, value = max((w for w in wholes if w[0] <= limit), default=(i, "0"))
        return (end, value) if value != "0" and _less(Rational(value), shares) else None

    def particle_end(self, i: int) -> int | None:
        """The index after a particle of ``denominator_first_particles`` that starts at ``i``."""
        for particle in self.lex.denominator_first_particles:
            j, text = i, ""
            while j < len(self.tokens) and len(text) < len(particle) and not self.tokens[j].is_digits:
                text += self.tokens[j].norm
                j += 1
            if text == particle:
                return j
        return None

    def denominator_first_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"三分之一" is 1/3: the cardinal names the parts, a particle of
        ``denominator_first_particles`` follows, and the cardinal after it
        counts the parts."""
        last = run[-1]
        if not self.lex.denominator_first_particles or last.decimal:
            return []
        j = self.particle_end(last.end)
        if j is None or j == len(self.tokens) or not self.starts_number(j):
            return []
        shares = _sum(run)
        if not shares.is_whole() or shares.is_zero():
            return []
        denominator = _piece(Role.DENOMINATOR, run[0].start, j, shares)
        return [Parse(end, Rational(count, shares.canonical()), Kind.FRACTION,
                      parts=denominator + _piece(Role.COUNT, j, end, Rational(count)))
                for end, count in self._whole_numbers(j) if count != "0"]

    # Other numbers ----------------------------------------------------

    def _joins_hundred(self, start: int, end: int) -> bool:
        """A joiner apart from a hundred: "hûndert en trije fjirde" is 100 3/4, not 103/4."""
        return any(self.tokens[k].gap.isspace() and self._is_word(k, self.lex.joiners)
                   and self._readings(k - 1, "hundred") for k in range(start + 1, end))

    def _hundred_apart(self, start: int, end: int) -> bool:
        """nl "honderd twee derde" is 100 2/3: the count 102 is one word, and no joiner needs to stand before the part."""
        return self.lex.joiner_before_half != Joiner.REQUIRED and any(
            self.tokens[k].gap.isspace() and self._readings(k - 1, "hundred") for k in range(start + 1, end))

    def _mixed_ends_at(self, i: int, end: int) -> bool:
        """A hundred, a joiner apart and a fraction from ``i`` to ``end``: "hûndert en tweintich tredde" is 100 20/3."""
        return any(self._joins_hundred(k - 2, k) and any(f.end == end for f in self.fractions(k)) for k in range(i + 2, end - 1))

    def fractions(self, i: int) -> list[Parse]:
        """A numerator and a denominator: "dois terços", "a third",
        "doze vinte e cinco avos", "doze avos"."""
        if i > self._last_fraction_word:
            return []
        # an ordinal form counts no parts: "kahdennesta kymmenennestä" is 20th
        def below(start: int, end: int, denominator: str) -> Pieces:
            return _piece(Role.DENOMINATOR, start, end, Rational(denominator))

        numerators = [(end, value) for end, value in self.small(
                          i, nonzero=not (self.lex.zero_counts_parts or self.lex.spaced_count_names_parts))
                      if not self._ordinal_form(end - 1)
                      and not (self.lex.spaced_count_names_parts
                               and (self._joins_hundred(i, end) or self._hundred_apart(i, end)
                                    or not _less(Rational(value), Rational("1000"))))]
        # "1 sixth", "3 quarters": digits count the parts. A denominator that
        # is also a common noun takes no digits: "3 quartos" are three rooms.
        # A count equal to the denominator is a count of things ("2 вторых
        # места", "the 4 quarters"), and a digit after a slash is a term of
        # a slash fraction ("5 1/2 quarters"). A digit right after a decimal
        # marker with a number before it is a decimal digit ("2 point 5
        # quarters"); with none, the marker word is a noun ("at that point 3
        # quarters"). Where a plural part word is also a plural ordinal
        # form, digits before it count things ("3 пятых класса").
        if ((read := self._digit_value(i)) and not read[2] and not read[1].is_zero()
                and self.tokens[i].gap.strip() != "/"
                and not (self._is_word(i - 1, self.lex.decimal_markers) and self.starts_number(i - 2))
                # "1 Halbe": the plural "Halbe" does not agree with the count, so it is no noun beside it
                and not any(e.ambiguous and not (self.lex.fraction_agreement and e.plural
                                                 and self._singular_count(read[1].numerator))
                            or e.value == read[1].numerator
                            # nl "in 2019 derde", "7 derde plaatsen": no more parts than the whole has,
                            # but fa "264 صدم ثانیه" is a lap time of 2.64 seconds
                            or e.invariant and self._readings(read[0], "ordinal") and _less(Rational(e.value), read[1])
                            and _less(Rational(e.value), Rational("100"))
                            or e.plural and self.lex.ordinal_form_part_takes_no_digits
                            and (self._readings(read[0], "ordinal") or self._readings(read[0], "ordinal_scale"))
                            for e in self._readings(read[0], "denominator"))):
            numerators.append((read[0], read[1].numerator))
        # "doze avos": the particle is in the denominator
        found = [Parse(end + 1, Rational("1", value), parts=below(i, end + 1, value))
                 for end, value in numerators + self._thousands(i, counted=False)
                 if _above_ten(value) and self._is_word(end, self.lex.denominator_particles)]
        # "ربع" alone is a quarter, "ثلثان" two thirds
        found += [Parse(i + 1, Rational(e.numerator, e.value), ambiguous=e.ambiguous, parts=below(i, i + 1, e.value))
                  for e in self._readings(i, "denominator") if e.numerator]
        # "a décima parte", "uma quinta parte": an ordinal before a part noun
        # names the part, also as an ordinal form of a cardinal (mwr "दसवौ हिस्सो")
        if self._is_word(i + 1, self.lex.part_nouns):
            found += [Parse(i + 2, Rational("1", e.value), parts=below(i, i + 2, e.value))
                      for e in self._part_ordinals(i)]
        found += self._lone_glued_denominator(i) + self._lone_denominator(i)
        found += self._over_fractions(i) + self._parts_of_fractions(i)
        found += self._compound_denominators(i)
        found += self._denominator_first(i)
        if self._is_word(i, self.lex.articles):
            numerators.append((i + 1, "1"))
        one_is_fraction = bool(self.lex.ordinal_articles) and self.lex.one_before_ordinal_scale_is_fraction \
            and not self.lex.spaced_count_names_parts and not self._after_article(i)
        # "heren bat": one after the denominator
        found += [Parse(i + 2, Rational("1", e.value), ambiguous=e.ambiguous or bool(e.cardinal),
                        parts=below(i, i + 1, e.value) + _piece(Role.COUNT, i + 1, i + 2, ONE))
                  for e in self._readings(i, "denominator")
                  if not e.plural and self._is_word(i + 1, self.lex.one_after_noun)]
        later = []
        uncounted = len(found)
        plain_ends = {end for end, _ in numerators}
        for end, numerator in numerators:
            # a count glued to its part word lies inside that word: "tre og
            # trettifiredeler" has no count "tre og tretti", and in nb
            # "trettifiredeler" the whole word is the part of 34
            if end < len(self.tokens) and self.tokens[end].glued and (
                    not all(self.tokens[k].glued for k in range(i + 1, end))
                    or self._glued_compound_denominators(i)):
                continue
            count = _piece(Role.COUNT, i, end, Rational(numerator))
            if self._is_word(end + 1, self.lex.part_nouns):
                found += [Parse(end + 2, Rational(numerator, e.value), parts=count + below(end, end + 2, e.value))
                          for e in self._part_ordinals(end)]
            # "um quinto andar" is the fifth floor, "um quinto do bolo" a fifth
            ordinal_after_article = end == i + 1 and self._is_word(i, self.lex.articles) \
                and bool(self._readings(end, "ordinal")) and bool(self.lex.partitives) \
                and end + 1 < len(self.tokens) \
                and not self._is_word(end + 1, self.lex.partitives | self.lex.joiners)
            # "egy tízezred": the count before a glued denominator
            # a plain numerator that ends at the same part word keeps its place: "trescentas dez milésimas"
            plain_stops = {e for e, _ in numerators if e > end and self._readings(e, "denominator")}
            found += [Parse(stop, Rational(numerator, value), ambiguous=ambiguous, parts=count + below(end, stop, value))
                      for stop, value, ambiguous in self._glued_denominators(end, plural=True)
                      if not (stop - 1 in plain_stops and self._plain_beats_compound(stop))]
            glued = self._inside_glued_denominator(end)
            for entry in () if glued else self._readings(end, "denominator"):
                # "um terço", "dois terços"; "dois milésimo" is the ordinal 2000.º
                if self.lex.fraction_agreement and not entry.invariant and entry.plural == self._singular_count(numerator):
                    continue
                if ordinal_after_article:
                    continue
                if entry.counted_by and self.tokens[end - 1].norm not in entry.counted_by \
                        or entry.ends_phrase and (numerator == entry.value or not self._ends_part(end + 1)):
                    continue
                # nl "de drie derde landen": as many parts as the whole has count things, but for "drie derde van het land"
                if self.lex.whole_fraction_before and entry.invariant and numerator == entry.value \
                        and self._readings(end, "ordinal") and not self._ends_part(end + 1) \
                        and not self._is_word(end + 1, self.lex.whole_fraction_before):
                    continue
                # "fünf Halbe" is 5/2; in "drei halbe Brote" the half is an adjective
                adjective = entry.plural and entry.ambiguous and self._readings(end, "half")
                if adjective and (self.tokens[i].glued or not self._half_is_part(end)):
                    continue
                found.append(Parse(end + 1, Rational(numerator, entry.value), ambiguous=entry.ambiguous and not adjective,
                                   parts=count + below(end, end + 1, entry.value)))
                # "ein halbes Viertel": the half of a part is one eighth
                if self._readings(end, "half"):
                    found += [Parse(end + 2, Rational(numerator, digits.multiply(entry.value, part.value)),
                                    parts=count + below(end, end + 2, digits.multiply(entry.value, part.value)))
                              for part in self._readings(end + 1, "denominator")
                              if not part.plural and not part.ambiguous]
            found += [Parse(stop, Rational(numerator, value), parts=count + below(end, stop, value))
                      for stop, value in self._glued_compound_denominators(end)]
            if self.lex.spaced_count_names_parts and numerator != "1" and not self.tokens[i].is_digits:
                found += [Parse(p.end, Rational(numerator, _whole(p.value)), parts=count + below(end, p.end, _whole(p.value)))
                          for p in self._one_word_ordinals(end)]
            # "tres vint-e-unens": a count above one and a plural ordinal of
            # several words are the parts of that ordinal
            if self.lex.fraction_agreement and (numerator != "1" or self.lex.fraction_one_ending_is_singular) \
                    and not glued and end < len(self.tokens):
                # "сто двадцать вторых" is 120/2 before it is 100/22: the longer count ends at the part word
                for part in self._plural_ordinal_parts(i, end, numerator):
                    (later if part.end - 1 in plain_ends and self._readings(part.end - 1, "denominator")
                     and not (end - i > 1 and numerator.endswith("00")) else found).append(part)
            # el «ένα δέκατο τρίτο»: one before a singular ordinal that takes the ordinal after it
            if numerator == "1" and not glued:
                found += [Parse(p.end, Rational("1", _whole(p.value)), ambiguous=not self._ends_part(p.end),
                                parts=count + below(end, p.end, _whole(p.value)))
                          for p in self.ordinals(end) if self._ends_in_one_part(end, p.end)]
            # "one twenty-first", "un onzième": where an article marks the ordinal, a count of one before
            # an ordinal above ten with no denominator word names one part, as in "one hundredth", when
            # the words end there. Before a noun or "of" the ordinal stays ("a twenty-first birthday",
            # "one twenty-first of May"). The count may still stand apart, so the reading is a homograph.
            if numerator == "1" and one_is_fraction and not glued and end < len(self.tokens):
                found += [Parse(p.end, Rational("1", _whole(p.value)), ambiguous=True,
                                parts=count + below(end, p.end, _whole(p.value)))
                          for p in self.ordinals(end)
                          if p.value.is_whole() and (p.end - end > 1 or not self._readings(end, "denominator"))
                          and not self._plural_ordinal(p.end - 1)
                          and _above_ten(_whole(p.value)) and self._ends_part(p.end)]
            for after, denominator in self.small(end, nonzero=True) + self._thousands(end):
                if _above_ten(denominator) and self._is_word(after, self.lex.denominator_particles):
                    found.append(Parse(after + 1, Rational(numerator, denominator),
                                       parts=count + below(end, after + 1, denominator)))
            # "seperenam belas": the prefix makes the cardinal after it the
            # denominator, and the cardinal may go on past the word
            if self._readings(end, "denominator_prefix") and end + 1 < len(self.tokens) \
                    and self.tokens[end + 1].glued:
                found += [Parse(stop, Rational(numerator, value), parts=count + below(end, stop, value))
                          for stop, value in self._whole_numbers(end + 1) if value != "0"]
        # "one thousand twenty-fifths", "mille vingt-cinquièmes": a count of a thousand or more. The
        # words also read as one plural ordinal ("les mille vingt-cinquièmes"), so the reading is a homograph
        if self.lex.fraction_agreement:
            for end, numerator in self._thousands(i):
                if end < len(self.tokens) and self.tokens[end].glued:
                    continue  # "tremila|cento": the count ends with its word
                found += [replace(p, ambiguous=True) for p in self._plural_ordinal_parts(i, end, numerator)]
        found += later
        if self.lex.zero_counts_parts:
            # zero before a part word counts parts only where the words end: "صفر سوم فروردین" is an hour and a day
            found[uncounted:] = [p for p in found[uncounted:] if not p.value.is_zero() or self._ends_part(p.end)]
        if self.lex.whole_count_before_part:
            found += self._zero_and_thousand_parts(i)
        return [p for p in found if not self._stands_before_a_part(p, i)] if self.lex.part_word_ends_phrase else found

    def _one_word_ordinals(self, i: int) -> list[Parse]:
        """nl "honderdenderde" in "vijf honderdenderde" (5/103): an ordinal of one word with several number words."""
        end = i + 1
        while end < len(self.tokens) and self.tokens[end].glued:
            end += 1
        if end - i < 2 or self.tokens[i].glued or not self.tokens[i].gap.isspace():
            return []
        return [p for p in self.ordinals(i) if p.end == end and p.value.is_whole()]

    def _stands_before_a_part(self, fraction: Parse, i: int) -> bool:
        """"دفع مئة ألف ثلث المبلغ" is 100000 and a third of the amount: a count of a hundred or more, or the end of
        one after a joiner, stands apart from a bare singular part word where a word follows. A plural one is counted
        only by 3 to 10: "ألف وعشرة أخماس" is 1010/5, and "ألفين أثمان الكتب" 2000 and the prices of the books.
        With ``fraction_agreement`` a part word that agrees is counted: bg "сто хилядни", "сто и една трета"."""
        role, _, _, count = fraction.parts[0]
        if role != Role.COUNT or not self._readings(fraction.end - 1, "denominator"):
            return False
        value = _whole(count)
        plural = self._plural_part(fraction.end - 1)
        if self.lex.fraction_agreement:
            counted = plural or self._singular_count(value)
        elif plural:
            counted = digits.compare(value[-2:], "3") >= 0 and digits.compare(value[-2:], "10") <= 0
        else:
            counted = self._ends_part(fraction.end)
        return (len(value) > 2 or self._is_word(i - 1, self.lex.joiners)) and not counted

    def _zero_and_thousand_parts(self, i: int, sure: bool = True) -> list[Parse]:
        """A count of zero, or of a thousand or more, written in
        words before a part word: "nolla viidesosaa" is 0 and "ezer harmad"
        1000/3. A joiner before a count below the parts leaves a mixed number. A part word that
        is also an ordinal form is left to the ordinal ("tuhannesta
        neljännestä" is 1004th), and a part word after punctuation starts a new
        phrase. After a partitive cue in the clause, a count of a thousand or
        more is the whole that the part is taken of. Where the orthography joins a
        small count to the thousand, a small count that stands apart counts the
        parts alone. Without ``sure``, a count after a cue and a part word that is also a common noun are in the list."""
        # "ein|undzwanzigtausend Drittel", "hundre og | tjue tusen tredeler": the count starts before ``i``.
        # "öt és | ezer harmad" is 5 and 1000/3, and "ein und | zwanzig tausend Drittel" can be 21000/3
        if i and (self.tokens[i].glued or self._is_word(i - 1, self.lex.joiners)
                  and (any(run[-1].end > i for run in self.cardinals(i - 2))
                       or self.lex.tens_order != TensOrder.TEN_UNIT and self._readings(i, "ten") and self._readings(i - 2, "unit"))):
            return []
        start = i
        while start and self.tokens[start].links_to_previous():
            start -= 1
        partitive = any(self._is_word(k, self.lex.partitive_cues) for k in range(start, i))
        score = i and self.tokens[i].links_to_previous() and self.tens_units(i - 1)  # "tri nula" is a result
        counts = [(end, value) for end, value in self.tens_units(i) if value == "0" and not score]
        if not (partitive and sure):
            counts += self._thousands(i)
        found = []
        for end, numerator in counts:
            if end >= len(self.tokens) or self.tokens[end].glued or not self.tokens[end].links_to_previous() \
                    or any(t.is_digits for t in self.tokens[i:end]):
                continue
            # "hiru milioi laurden": the reader of a fraction after a scale word takes it
            if self.lex.fraction_after_scale and any(stop == end for stop, *_ in self.multipliers(end - 1)):
                continue
            rest = self._joined_rest(i, end)
            # "två tusen tre hundradelar": the last word is a count of its own
            word = end - 1
            while self.tokens[word].glued:
                word -= 1
            if self.lex.small_count_apart_counts_parts and word > i and not self._is_word(word - 1, self.lex.joiners) \
                    and any(stop == end and len(value) <= 2 for stop, value in self.small(word, nonzero=True)):
                continue
            # "tusen halva priser": before a noun the half is an adjective
            half = bool(self._readings(end, "half"))
            if half and not self._ends_part(end + 1):
                continue
            denominators = [(end + 1, e.value, e.ambiguous and not (half and e.plural and self._half_is_part(end)))
                            for e in self._readings(end, "denominator")
                            # ar "ثلثان" is two thirds and takes no count
                            if e.numerator in ("", "1") and (not self.lex.fraction_agreement or e.invariant
                                                             or e.plural != self._singular_count(numerator))]
            if numerator != "0":  # "nulla kétszázad" stays two readings
                denominators += self._glued_denominators(end, plural=True)
                denominators += [(stop, value, False) for stop, value in self._glued_compound_denominators(end)]
            count = _piece(Role.COUNT, i, end, Rational(numerator))
            found += [Parse(stop, Rational(numerator, value), ambiguous=ambiguous,
                            parts=count + _piece(Role.DENOMINATOR, end, stop, Rational(value)))
                      for stop, value, ambiguous in denominators
                      # a common noun takes a thousand things, not a thousand parts
                      # ("ألف ربع"); after a joiner the count goes with the part: "ألفان وثلاث مئة ربع" is 2300/4 at a low score
                      if (not (ambiguous and sure) or (numerator == "0" or rest) and not self.lex.fraction_agreement)
                      # "tusen og to hundredeler" is 1000 and 2/100, "tusen og to halve" 1002/2
                      and not (rest and _less(Rational(rest), Rational(value)))
                      and (self.lex.part_word_ends_phrase and self._plural_part(stop - 1)
                           or not any(e.ordinal or e.role in ("ordinal", "ordinal_scale") for e in self._entries(stop - 1)))]
        return found

    def _joined_rest(self, i: int, end: int) -> str | None:
        """The count below a thousand from the last joiner between ``i`` and ``end`` to ``end``: "2" in "tusen og to".
        A joiner inside a written word does not count."""
        for k in range(end - 1, i, -1):
            if not self.tokens[k].glued and self._is_word(k, self.lex.joiners):
                return next((value for stop, value in self.small(k + 1, nonzero=True) if stop == end), None)
        return None

    def _plural_ordinal_parts(self, i: int, end: int, numerator: str) -> list[Parse]:
        """The count from ``i`` to ``end`` over a plural ordinal of several words after it. A homograph
        last word ("seconds") leaves two readings, unless a word of ``fraction_of`` follows. A count that
        ends in a round group leaves two readings always: "three hundred twenty-fifths" is also 3/125."""
        count = _piece(Role.COUNT, i, end, Rational(numerator))
        round_count = end - i > 1 and numerator.endswith("00")
        return [Parse(p.end, Rational(numerator, _whole(p.value)),
                      parts=count + _piece(Role.DENOMINATOR, end, p.end, Rational(_whole(p.value))),
                      # "εκατοστά δεύτερα" is also centimetres and then "second"
                      ambiguous=round_count or p.end - end > 1 and any(e.ambiguous for e in self._readings(end, "denominator"))
                      or any(e.ambiguous for e in self._readings(p.end - 1, "ordinal"))
                      and not self._is_word(p.end, self.lex.fraction_of_words))
                for p in self.ordinals(end)
                if p.value.is_whole() and not p.ambiguous and self._part_ordinal(p.end - 1, numerator)
                and _above_ten(_whole(p.value)) and not self._ten_takes_no_unit(end, p.end)]

    def _ends_in_one_part(self, i: int, end: int) -> bool:
        """The last two words of an ordinal are a ten or hundred with ``takes_units`` and an ordinal that
        it takes, both singular: el «εικοστό πρώτο». «εικοστό πρώτων» (a twentieth of raw ...) has a genitive."""
        return end - i > 1 and any(
            unit.value in ten.takes_units and not (unit.gender or unit.plural or unit.case)
            for ten in self._readings(end - 2, "ordinal") if not ten.gender
            for unit in self._readings(end - 1, "ordinal"))

    def _ten_takes_no_unit(self, i: int, end: int) -> bool:
        """A ten ordinal with ``takes_units`` stands before another unit: el «δέκατα πρώτα» is no 11th part."""
        return any(t.takes_units and not any(u.value in t.takes_units for u in self._readings(k + 1, "ordinal"))
                   for k in range(i, end - 1) for t in self._readings(k, "ordinal"))

    def _whole_numbers(self, i: int) -> list[tuple[int, str]]:
        """(end, value) of each cardinal from ``i`` that is whole and has no decimals."""
        return [(run[-1].end, _whole(value)) for run in self.cardinals(i)
                if not run[-1].decimal and (value := _sum(run)).is_whole()]

    def _thousands(self, i: int, counted: bool = True) -> list[tuple[int, str]]:
        """(end, value) of each cardinal of a thousand or more from ``i``, where a denominator particle can
        follow: "dos mil avos". Without ``counted``, the scale word has no count: in "tres mil un avos" the
        three counts the parts."""
        return [(run[-1].end, _whole(_sum(run))) for run in self.cardinals(i)
                if run[0].exponent and _sum(run).is_whole() and (counted or run[0].end == i + 1)]

    def _glued_compound_denominators(self, i: int) -> list[tuple[int, str]]:
        """(end, value) of a denominator written as one word whose last part
        is a denominator and whose parts before it are number words: nb
        "trettifiredeler" is 34 and sv "tvåhundradelar" 200. The last part
        stands for its cardinal, so the parts are a cardinal run. The word
        stands apart from the count: "zweizehntausendstel" and
        "ein-Zweihundertstel" are no count and part."""
        if i >= len(self.tokens) or not (self.tokens[i].gap.isspace() or i == 0 and not self.tokens[i].gap):
            return []
        found = []
        k = i + 1
        while k < len(self.tokens) and self.tokens[k].glued:
            for entry in self._readings(k, "denominator"):
                for word in (entry.cardinal,) if entry.cardinal else self.lex.cardinal_words.get(entry.value, ()):
                    # a scale word spelled apart in the cardinal ("två miljoner")
                    # stands glued inside the compound ("tvåmiljontedelar")
                    for glued in (True, False):
                        words = self.tokens[:k] + [replace(self.tokens[k], key=word, glued=glued)]
                        found += [(end, value) for end, value in Grammar(self.lex, words)._whole_numbers(i) if end == k + 1]
                # da "hundredeogenogtyvendedel": a listed compound part with no
                # one-word cardinal adds to the round number before it
                if entry.value not in self.lex.cardinal_words:
                    found += [(k + 1, digits.add(value, entry.value)) for end, value in self._whole_numbers(i)
                              if (end == k or end == k - 1 and self._is_word(k - 1, self.lex.joiners))
                              and len(entry.value) <= len(value) - len(value.rstrip("0"))]
            k += 1
        return list(dict.fromkeys(found))

    def _compound_denominators(self, i: int) -> list[Parse]:
        """A denominator of several words whose last word takes a suffix, and
        the one after it: "hogeita hamarren bat" is one part of 30. The last
        word stands for its cardinal, so the words are a cardinal run. The
        suffix word followed by "bat" is also "about N" ("ehunen bat film"),
        so the reading is a homograph."""
        found = []
        for k in range(i + 1, min(i + COMPOUND_DENOMINATOR_WORDS, len(self.tokens) - 1)):
            if not self._is_word(k + 1, self.lex.one_after_noun):
                continue
            for entry in self._readings(k, "denominator"):
                if not entry.cardinal:
                    continue
                words = self.tokens[:k] + [replace(self.tokens[k], key=entry.cardinal)]
                found += [Parse(k + 2, Rational("1", value), ambiguous=True,
                                parts=_piece(Role.DENOMINATOR, i, end, Rational(value)) + _piece(Role.COUNT, end, k + 2, ONE))
                          for end, value in Grammar(self.lex, words)._whole_numbers(i) if end == k + 1 and value != "0"]
        return found

    def _denominator_first(self, i: int) -> list[Parse]:
        """A denominator in the ablative and the count after it: eu
        "hamarretik zazpi" is 7/10. The count is smaller than the
        denominator. With no count after it the word is no number, as in the
        clock phrase "hirurak eta bostetik"."""
        found = []
        # "hogeita bostetik bi" is 2/25: a number before the word belongs to the denominator, but not before
        # a part noun that is also a fraction alone: "mbili na robo tatu" is 2 3/4
        number_words = self.lex.number_words
        if i and not self._readings(i, "fraction") and (self.tokens[i - 1].is_digits or self.tokens[i - 1].norm in number_words):
            return found
        for entry in self._readings(i, "ablative_denominator"):
            denominator = Rational(entry.value)
            found += [Parse(end, Rational(numerator, entry.value), ambiguous=entry.ambiguous,
                            parts=_piece(Role.DENOMINATOR, i, i + 1, denominator)
                            + _piece(Role.COUNT, i + 1, end, Rational(numerator)))
                      for end, numerator in self.small(i + 1, nonzero=True) if _less(Rational(numerator), denominator)]
        return found

    def _over_fractions(self, i: int) -> list[Parse]:
        """A cardinal, a word that reads "a/b" aloud, and a second cardinal:
        the first is the numerator and the second the denominator. The word
        belongs to the denominator part. A phrase of ``fraction_over_one`` or
        ``fraction_over_two`` has no numerator before it: it stands for one or two."""
        found = []
        for count, phrases in (("1", self.lex.fraction_over_one), ("2", self.lex.fraction_over_two)):
            for phrase in phrases:
                if self._is_phrase(i, phrase):
                    found += self._over_denominators(i, i + len(phrase), count, ())
        for end, numerator in self._whole_numbers(i) if self.lex.fraction_over else ():
            for phrase in self.lex.fraction_over:
                if self._is_phrase(end, phrase):
                    found += self._over_denominators(end, end + len(phrase), numerator,
                                                     _piece(Role.COUNT, i, end, Rational(numerator)))
        return found

    def _over_denominators(self, start: int, at: int, numerator: str, count: Pieces) -> list[Parse]:
        """The parses of ``numerator`` over each cardinal that starts at ``at``; the phrase from ``start`` joins the denominator."""
        return [Parse(end, Rational(numerator, value), parts=count + _piece(Role.DENOMINATOR, start, end, Rational(value)))
                for end, value in self._whole_numbers(at) if value != "0"]

    def _parts_of_fractions(self, i: int) -> list[Parse]:
        """The denominator first: "তিন ভাগের দুই ভাগ" is 2/3, a cardinal, a
        word for "of the parts", a cardinal and a word for "part". A word
        for "per hundred" stands for the denominator: "শতকরা দশ ভাগ" is
        10/100. The closing word is required."""
        if not self.lex.fraction_part:
            return []
        heads = [(i + 1, "100", _piece(Role.DENOMINATOR, i, i + 1, Rational("100")))] \
            if self._is_word(i, self.lex.fraction_per_hundred) else []
        heads += [(end + len(phrase), value, _piece(Role.DENOMINATOR, i, end + len(phrase), Rational(value)))
                  for end, value in self._whole_numbers(i) if value not in ("0", "1")
                  for phrase in self.lex.fraction_parts_of if self._is_phrase(end, phrase)]
        return [Parse(end + 1, Rational(numerator, denominator),
                      parts=below + _piece(Role.COUNT, start, end + 1, Rational(numerator)))
                for start, denominator, below in heads for end, numerator in self._whole_numbers(start)
                if numerator != "0" and self._is_word(end, self.lex.fraction_part)]

    def scale_fractions(self, i: int) -> list[Parse]:
        """A fraction word after a scale word takes that part of it: "milioi
        erdi bat" is 500000 and "hiru milioi laurden" 750000. With no count,
        the scale word and the fraction word make one compound noun, with or
        without the one after it."""
        if not self.lex.fraction_after_scale:
            return []
        found = []
        for end, exponent, _, _, _, plural in self.multipliers(i):
            if plural:
                continue
            scale = _piece(Role.SCALE, i, end, ONE.scaled(exponent))
            one = _piece(Role.COUNT, end + 1, end + 2, ONE) if self._is_word(end + 1, self.lex.one_after_noun) else ()
            for share, piece in self._parts(end):
                found.append(Parse(end + 1, ONE.scaled(exponent) * share, parts=scale + piece))
                if one:
                    found.append(Parse(end + 2, ONE.scaled(exponent) * share, parts=scale + piece + one))
        for run in self.cardinals(i):
            if run[-1].exponent and not run[-1].decimal:
                found += [Parse(run[-1].end + 1, _sum(run) * share, parts=_run_parts(run) + piece)
                          for share, piece in self._parts(run[-1].end)]
        return found

    def _parts(self, i: int) -> list[tuple[Rational, Pieces]]:
        """The share that a singular half or denominator at ``i`` names, and its part."""
        return [(HALF, _piece(Role.HALF, i, i + 1, HALF)) for _ in self._readings(i, "half")] + [
            (Rational("1", e.value), _piece(Role.DENOMINATOR, i, i + 1, Rational(e.value)))
            for e in self._readings(i, "denominator") if not e.plural]

    def fraction_of_collective(self, fraction: Parse) -> list[Parse]:
        """"um terço de dúzia", "one third of a dozen": that part of the collective."""
        if not self._is_word(fraction.end, self.lex.fraction_of_words):
            return []
        at = fraction.end + 2 if self._is_word(fraction.end + 1, self.lex.articles) else fraction.end + 1
        parts = fraction.parts + _piece(Role.OF, fraction.end, fraction.end + 1)
        return [Parse(at + 1, fraction.value * Rational(entry.value),
                      parts=parts + _piece(Role.COLLECTIVE, fraction.end + 1, at + 1, Rational(entry.value)))
                for entry in self._readings(at, "collective") if not entry.plural]

    def fraction_of_scale(self, fraction: Parse) -> list[Parse]:
        """"um quarto de milhão", "a quarter of a million": that part of the
        singular scale noun. A scale numeral ("mil") is no noun: "um quarto
        de mil euros" is a quarter and a thousand."""
        if not self.lex.fraction_of_scale or not self._is_word(fraction.end, self.lex.fraction_of_words):
            return []
        start = fraction.end + 1
        at = start + 1 if self._is_word(start, self.lex.articles) else start
        parts = fraction.parts + _piece(Role.OF, fraction.end, start)
        # a scale word that starts a longer number ("mil milhões", "milhar de
        # milhões", "um milhão e meio") is not the whole part
        longest = max((p.end for i in {start, at} for p in self._numbers(i)), default=at)
        return [Parse(end, fraction.value * ONE.scaled(exponent),
                      parts=parts + _piece(Role.SCALE, start, end, ONE.scaled(exponent)))
                for end, exponent, dual, noun, _, plural in self.multipliers(at)
                if noun and not dual and not plural and end >= longest]

    def half_collectives(self, i: int) -> list[Parse]:
        """"meia dúzia", "half a dozen", "a half dozen". The article of "half
        a dozen" is in the collective part, as in "a dozen"."""
        found = []
        if self._readings(i, "half"):
            at = i + 2 if self._is_word(i + 1, self.lex.articles) else i + 1
            found += [Parse(at + 1, HALF * Rational(entry.value),
                            parts=_piece(Role.HALF, i, i + 1, HALF)
                            + _piece(Role.COLLECTIVE, i + 1, at + 1, Rational(entry.value)))
                      for entry in self._readings(at, "collective") if not entry.plural]
        if self._is_word(i, self.lex.articles) and self._readings(i + 1, "half"):
            found += [Parse(i + 3, HALF * Rational(entry.value),
                            parts=_piece(Role.HALF, i, i + 2, HALF)
                            + _piece(Role.COLLECTIVE, i + 2, i + 3, Rational(entry.value)))
                      for entry in self._readings(i + 2, "collective") if not entry.plural]
        return found

    def half_collective_tail(self, run: tuple[Group, ...]) -> list[Parse]:
        """"cem e meia dúzia" is 106, as "um milhão e duas dúzias" adds its
        dozens."""
        if run[-1].decimal:
            return []
        found = []
        for j in self._after_joiner(run[-1].end, Joiner.REQUIRED):
            parts = _run_parts(run) + _joined(run[-1].end, j)
            found += [replace(p, value=_sum(run) + p.value, parts=parts + p.parts) for p in self.half_collectives(j)]
        return found

    def half_numbers(self, i: int) -> list[Parse]:
        """"meia dúzia" and "meia dúzia de milhar", "dúzia e meia", and a
        half alone."""
        halves = [half for half in self._readings(i, "half") if not half.bound or self._after_counted_unit(i)]
        half_part = _piece(Role.HALF, i, i + 1, HALF)
        clock = self.lex.clock_half and self.starts_number(i + 1)
        found = [] if clock else [Parse(i + 1, HALF, ambiguous=half.ambiguous, parts=half_part) for half in halves]
        # "erdi bat": one after the half, as after a denominator
        if self._is_word(i + 1, self.lex.one_after_noun):
            found += [Parse(i + 2, HALF, ambiguous=half.ambiguous,
                            parts=half_part + _piece(Role.COUNT, i + 1, i + 2, ONE)) for half in halves]
        for parse in self.half_collectives(i):
            found += [parse] + self._collective_of(parse.value, parse.end, parse.parts)
        for entry in self._readings(i, "collective"):
            if not entry.plural and (half := self._lone_half(i + 1)) is not None:
                found.append(Parse(half[1], Rational(entry.value) * Rational("3", "2"),
                                   parts=_piece(Role.COLLECTIVE, i, i + 1, Rational(entry.value)) + half[0]))
        return found

    def ordinals(self, i: int) -> list[Parse]:
        """"vigésimo primeiro", "dois milésimo", "twenty-first", "two hundredth"."""
        if i > self._last_ordinal_word:
            return []
        prefixes: list[tuple[int, Rational | None, Joiner, tuple[Group, ...]]] = [(i, None, Joiner.NEVER, ())]
        prefixes += [(run[-1].end, _sum(run), self._joiner_after(run[-1]), run) for run in self.cardinals(i)
                     if not run[-1].decimal]
        found = []
        by_place = self.lex.ordinal_joiner_by_place
        # "the one hundredth" is the ordinal, "one hundredth" the fraction; a one that is also
        # an article stays the fraction: "le un centième"
        # where a spaced count names parts, "de ien hûndertste" stays 1/100 after its article too
        one_is_fraction = self.lex.one_before_ordinal_scale_is_fraction and not (
            self.lex.ordinal_articles and not self.lex.spaced_count_names_parts and self._after_article(i)
            and not self._is_word(i, self.lex.articles))
        for start, prefix, policy, run in prefixes:
            run_parts = _run_parts(run) if run else ()
            # after a ten, the joiner is the one between a ten and a unit:
            # "forty and eighth" is 40 and 8th, as "forty and eight" is 40 and 8
            tens = bool(run) and not run[-1].exponent and not _whole(run[-1].count).endswith("00")
            positions = [start] if prefix is None or self.lex.ordinal_style == "every_word" \
                else self._after_joiner(
                    start, policy if by_place or tens else Joiner.OPTIONAL)
            last_group_counts = by_place and len(run) > 1 and not run[-1].exponent
            # "soixante-dixième": a ten that takes a teen takes a teen ordinal
            teens = any(t.teens for t in self._readings(start - 1, "ten")) and bool(run)
            # "20 first" is 20 and 1st, and "the 100 thousandth" is one ordinal; where a spaced count
            # names parts, an article makes a part word the ordinal: fy "de 100 tredde" is 103rd, not 100/3
            digits_before = prefix is not None and self.tokens[start - 1].is_digits and not (
                self.lex.spaced_count_names_parts and self._after_article(i)
                and (self._readings(start, "denominator") or any(t.glued for t in self.tokens[start + 1:start + 2])))
            for j in positions:
                scales = not by_place or (j == start and not last_group_counts)
                # with a joiner too: "place 20 and first in points" is 20 and 1st
                if digits_before and (j != start or not scales):
                    continue
                found += self._ordinal_words(j, run, run_parts + _joined(start, j), scales=scales, teens=teens,
                                             one_is_fraction=one_is_fraction, only_scales=digits_before)
                # nn "tusen og hundrede": the joiner that stands before a round hundred
                if by_place and j != start and self.lex.joiner_before_round_hundred and run[-1].exponent >= THOUSAND \
                        and any(s.exponent == 2 for s in self._readings(j, "ordinal_scale")):
                    found += self._ordinal_words(j, run, run_parts + _joined(start, j), only_scales=True)
            if self.lex.scale_ordinal_after_count and prefix is not None and start not in positions \
                    and not self._readings(start, "denominator"):
                # the joiner of a unit ordinal stands before no scale ordinal: "دو میلیونم"; a count and a
                # word that is also a denominator stay a fraction: "دو هزارم" is 2/1000
                found += self._ordinal_words(start, run, run_parts, only_scales=True, one_is_fraction=one_is_fraction)
            if not last_group_counts:
                continue
            # "six thousand nine hundredth": the scale ordinal counts only the
            # last group, 6000 + 9 x 100, when it fits below the group before
            for scale in self._readings(start, "ordinal_scale"):
                count = run[-1].count.scaled(scale.exponent)
                if not scale.plural and len(_whole(count)) <= _room(run[-2]):
                    found += self._ordinal_rest(start + 1, _sum(run[:-1]) + count, scale.ambiguous,
                                                _times_power(run_parts, start, scale.exponent))
        found += self._ordinal_affixes(i)
        if not self.lex.ordinal_articles or self._after_article(i):
            return found
        # "noua clădire" is "the new building": "a noua" is the ordinal
        return [p for p in found if not any(
            e.after_article for e in self.lex.readings.get(self.tokens[p.end - 1].norm, ())
            if e.role in ("ordinal", "ordinal_scale"))]

    def _ordinal_affixes(self, i: int) -> list[Parse]:
        """A cardinal with an ordinal ending on its last word ("ventitreesimo",
        "hogeita batgarren"), or an ordinal prefix on its first ("kedua",
        "ke-2", "第三")."""
        found = [Parse(run[-1].end + 1, _sum(run), Kind.ORDINAL, parts=_to(_run_parts(run), run[-1].end + 1))
                 for run in self.cardinals(i)
                 if not run[-1].decimal and (endings := self._readings(run[-1].end, "ordinal_ending"))
                 and (self.tokens[run[-1].end].glued or any(e.spaced for e in endings))]
        prefixes = self._readings(i, "ordinal_prefix")
        if prefixes and i + 1 < len(self.tokens) and (
                self.tokens[i + 1].glued or self.tokens[i + 1].gap in ("-", "")):
            # "kedua pihak": a prefixed word that starts the phrase, before a
            # word, may count a group ("both sides"); after a word it is an
            # ordinal ("anaknya yang kedua", "terbesar kedua di dunia")
            weak = i == 0 and self.tokens[i + 1].glued and any(p.ambiguous for p in prefixes)
            found += [Parse(run[-1].end, _sum(run), Kind.ORDINAL,
                            ambiguous=weak and run[-1].end < len(self.tokens), parts=_from(_run_parts(run), i))
                      for run in self.cardinals(i + 1) if not run[-1].decimal and _sum(run).is_whole()]
        return found


    def _definite(self, i: int) -> bool:
        return self.lex.definite(self.tokens[i])

    def _joiner_after(self, last: Group) -> Joiner:
        """Where a joiner may stand before the ordinal word that ends a
        number, by the place of the cardinal word before it: after a scale
        word as between groups, after a round hundred as after "hundred",
        else as between a ten and a unit ("tjueførste", never "tjue og
        første")."""
        if last.exponent:
            return self.lex.joiner_between_groups
        if _whole(last.count).endswith("00"):
            return self.lex.joiner_after_hundred
        return self.lex.joiner_tens_units

    def _ordinal_words(self, j: int, run: tuple[Group, ...], before: Pieces, scales: bool = True,
                       teens: bool = False, one_is_fraction: bool = True, only_scales: bool = False) -> list[Parse]:
        """The ordinal words at ``j`` after the cardinal ``run``, with the
        scale ordinals that multiply its last group when ``scales``. Where the
        joiner goes by place, no joiner stands before a scale ordinal ("to
        og hundrede" is 2 and 100th). Where an ordinal is its cardinal with the last word made
        ordinal, a scale ordinal below the power of ten of the run's last
        group adds one of its own when its cardinal word names a number by
        itself: "duizendhonderdste" is 1100, as "duizend honderd" is 1100.
        With ``teens``, a teen ordinal follows the ten ("soixante-dix-septième").
        ``before`` holds the parts of the run and of a joiner after it."""
        prefix = _sum(run) if run else None
        top = run[-1].exponent if run else 0
        found = []
        for scale in self._readings(j, "ordinal_scale") if scales else ():
            if scale.plural or (one_is_fraction and prefix is not None and prefix.canonical() == "1"):
                continue  # "dois milésimos" and "um milésimo" are fractions
            if prefix is not None and scale.exponent < top and scale.alone \
                    and self.lex.ordinal_style in ("last_word", "tail_words"):
                value = prefix + ONE.scaled(scale.exponent)
                parts = before + _piece(Role.SCALE if scale.exponent >= THOUSAND else Role.COUNT, j, j + 1,
                                        ONE.scaled(scale.exponent))
            else:
                value = self._scaled_count(run, scale.exponent, not self._readings(j, "denominator"))
                if value is None:
                    continue
                parts = _times_power(before, j, scale.exponent)
            found += self._ordinal_rest(j + 1, value, scale.ambiguous and prefix is None, parts)
        if only_scales:
            return found
        words = [(j + 1, entry.value, entry) for entry in self._readings(j, "ordinal")]
        if self.lex.tens_order != TensOrder.TEN_UNIT:
            units = [e.value for e in self._readings(j, "unit")]
            words += self._unit_tens(j, units, "ordinal")
        words += [(end, digits.add(ten, unit), Entry("ordinal", digits.add(ten, unit)))
                  for end, ten, unit in self._inverted(j, "ordinal")]
        for end, value, entry in words:
            if prefix is None:
                rest = self._ordinal_rest(end, Rational(value), entry.ambiguous,
                                          _piece(Role.COUNT, j, end, Rational(value)))
                if entry.bound:
                    found += rest[1:]
                elif value in self.lex.bound_ordinal_values:
                    found += rest[:1]
                else:
                    found += rest
            elif entry.standalone and self.tokens[j].gap != "-":
                continue  # "dix premiers" is 10 and 1st, never 11th
            elif self.lex.ordinal_style == "last_word" \
                    and (self._takes_ordinal(prefix, value) or (teens and _teen(value))):
                found.append(Parse(end, prefix + Rational(value), Kind.ORDINAL,
                                   parts=_add_count(before, j, end, Rational(value))))
            elif self.lex.ordinal_style == "first_word" and _whole(prefix).endswith("00") \
                    and self._definite(before[0][1]) == self._definite(j):
                # ar "المئة والثالث والعشرون": group words of a cardinal, then the ordinal of the last two digits,
                # both with the article or both without it
                # a definite group and one ordinal word is also a list ("المئة والثاني": the hundred, and the
                # second), so that reading is a homograph; an ordinal with its ten is one number
                single = self._definite(j)
                found += [replace(rest, value=prefix + rest.value, parts=before + rest.parts,
                                  ambiguous=rest.ambiguous or single and rest.end == end)
                          for rest in self._ordinal_rest(end, Rational(value), entry.ambiguous,
                                                         _piece(Role.COUNT, j, end, Rational(value)))]
            elif self.lex.ordinal_style == "tail_words" and self._takes_ordinal(prefix, value):
                found += self._ordinal_rest(end, prefix + Rational(value), False,
                                            _add_count(before, j, end, Rational(value)))
        return found

    def _takes_ordinal(self, count: Rational, value: str) -> bool:
        """An ordinal word adds to ``count``. Where the teen ordinals are words of their own, a unit ordinal
        joins no "ten": "ten third" is 10 and 3rd."""
        return _room_for(count, value) and (self.lex.ten_joins_unit_ordinal
                                            or not (len(value) == 1 and count.numerator.endswith("10")))

    def _ordinal_rest(self, j: int, value: Rational, ambiguous: bool, parts: Pieces) -> list[Parse]:
        """The parse so far, and in "every_word" and "tail_words" style each
        smaller ordinal word that adds to it."""
        found = [Parse(j, value, Kind.ORDINAL, ambiguous=ambiguous, parts=parts)]
        if self.lex.ordinal_style == "first_word" and len(value.numerator) == 1 and value.denominator == "1":
            # "الحادي عشر", "الخامس والعشرون": the ordinal unit, then the
            # teen word or the joiner and a cardinal ten
            unit = value.numerator
            if self._readings(j, "teen"):
                found.append(Parse(j + 1, Rational("1" + unit), Kind.ORDINAL, ambiguous=ambiguous,
                                   parts=_add_count(parts, j, j + 1, Rational("10"))))
            for k in self._after_joiner(j, self.lex.joiner_tens_units):
                found += [Parse(k + 1, Rational(ten.value[0] + unit), Kind.ORDINAL, ambiguous=ambiguous,
                                parts=_add_count(parts + _joined(j, k), k, k + 1, Rational(ten.value)))
                          for ten in self._readings(k, "ten") if _round_ten(ten.value)]
        if self.lex.ordinal_style in ("every_word", "tail_words"):
            for entry in self._readings(j, "ordinal"):
                if self._takes_ordinal(value, entry.value):
                    found += self._ordinal_rest(j + 1, value + Rational(entry.value), False,
                                                _add_count(parts, j, j + 1, Rational(entry.value)))
        if self.lex.scale_ordinal_after_count and self.lex.ordinal_style == "every_word":
            found += self._ordinal_group_rest(j, value, parts)
        return found

    def _scaled_count(self, run: tuple[Group, ...], exponent: int, whole: bool) -> Rational | None:
        """The value of a scale ordinal after the cardinal ``run``. Where a count may stand before it, a run
        that its last group cannot multiply is the count, unless the scale word is also a denominator:
        "τρεις χιλιάδες εκατόν πενήντα εννέα τρισεκατομμυριοστός" is 3159 x 10^12."""
        value = _ordinal_scale_value(run, exponent)
        if value is None and whole and self.lex.scale_ordinal_after_count and run:
            return _sum(run).scaled(exponent)
        return value

    def _ordinal_group_rest(self, j: int, value: Rational, parts: Pieces) -> list[Parse]:
        """A scale ordinal, with or without a count, that follows a scale ordinal and fits below it:
        "οκτώ εκατομμυριοστός εξακόσια εβδομήντα δύο χιλιοστός" is 8672000th."""
        found = []
        for scale in self._readings(j, "ordinal_scale"):
            added = ONE.scaled(scale.exponent)
            if not scale.plural and _room_for(value, added.numerator):
                found += self._ordinal_rest(j + 1, value + added, False, _times_power(parts, j, scale.exponent))
        for run in self.cardinals(j):
            end = run[-1].end
            if run[-1].decimal:
                continue
            for scale in self._readings(end, "ordinal_scale"):
                added = self._scaled_count(run, scale.exponent, not self._readings(end, "denominator"))
                if not scale.plural and added is not None and _room_for(value, added.numerator):
                    found += self._ordinal_rest(end + 1, value + added,
                                                False, parts + _times_power(_run_parts(run), end, scale.exponent))
        return found

    def digit_ordinal(self, i: int) -> list[Parse]:
        """An ordinal in digits ("2e", "17."). The suffix on the last group
        marks the whole number: "10 000e" is the ten-thousandth, also with
        the locale's group mark, and with a space where the locale groups
        digits with one."""
        head, j = "", i
        if self.lex.space_groups and re.fullmatch(r"[1-9][0-9]{0,2}", self._plain_digits(i) or ""):
            head, j = self.tokens[i].latin, i + 1
            while j < len(self.tokens) and self._space_group(j) and self._plain_digits(j):
                head, j = head + self.tokens[j].latin, j + 1
        token = self.tokens[j] if j < len(self.tokens) else None
        if token is None or not (token.is_digits and (token.suffix or token.period_ordinal)):
            return []
        written = token.digits
        if not head and re.fullmatch(rf"[1-9][0-9]{{0,2}}(?:{re.escape(self.lex.group_mark)}[0-9]{{3}})+", written):
            written = written.replace(self.lex.group_mark, "")
        if not written.isdigit() or head and not (
                len(written) == 3 and token.gap.isspace() and len(token.gap) == 1):
            return []
        value = Rational(digits.normalise(head + written))
        return [Parse(j + 1, value, Kind.ORDINAL, parts=_piece(Role.COUNT, i, j + 1, value))]

    # The whole number -------------------------------------------------

    def numbers(self, i: int) -> list[Parse]:
        """Every reading from ``i``. Among readings of the same length the
        first wins, so "a million and a half" takes the half of the noun
        before the half of one. After a range cue the first number ends at
        the range joiner. Where the words split into two numbers at more
        than one joiner, the split with the fewest significant digits wins."""
        left = self._range_left(i)
        if left is None:
            left = self._split_left(i)
        return self._numbers(i) if left is None else left

    def _range_left(self, i: int) -> list[Parse] | None:
        """After a range cue ("entre", "between"), the readings of the first
        number when a joiner splits the words into two numbers, the left one
        smaller: "entre cem mil e um milhão" is 100000 and 1000000."""
        if i == 0 or not self._is_word(i - 1, self.lex.range_cues):
            return None
        signed = i == self.unsigned
        splits = [(left, right, inner, digits) for left, right, inner, digits in self._splits(i)
                  if _less(-left[0].value if signed else left[0].value, right.value)]
        if signed and splits:
            # a negative first limit is below any right side, so only the
            # right limit that reaches furthest leaves two numbers: "entre -2
            # milhões e meio e 3 milhões" does not split at the first "e"
            furthest = max(right.end for _, right, _, _ in splits)
            splits = [split for split in splits if split[1].end == furthest]
        return self._fewest_digits((left, inner, digits) for left, _, inner, digits in splits)

    def _split_left(self, i: int) -> list[Parse] | None:
        """With no range cue, where the longest number from ``i`` and the
        number right after it could also split at a joiner, the readings of
        the first number of the split with the fewest significant digits:
        "mil milhões e mil e quinhentos milhões" is 1000000000 and
        1500000000, not 1000001000 and 500000000. None when the longest
        reading wins."""
        plain = self._numbers(i)
        if not plain:
            return None
        first = max(plain, key=lambda p: p.end)
        joined = self._is_word(first.end, self.lex.joiners)
        start = first.end + 1 if joined else first.end
        after = self._numbers(start) if start < len(self.tokens) else []
        if not after:
            return None
        second = max(after, key=lambda p: p.end)
        digits = _significant_digits(first.value) + _significant_digits(second.value)
        splits = [(left, inner, n) for left, right, inner, n in self._splits(i)
                  if right.end == second.end and left[0].end != first.end]
        best = self._fewest_digits([([first], joined and self._inner(i, first.end), digits)] + splits)
        return None if best[0] is first else best

    def _splits(self, i: int) -> Iterator[tuple[list[Parse], Parse, bool, int]]:
        """Each joiner that splits the words from ``i`` into two numbers:
        the readings of the first, the longest reading of the second, True
        for a joiner inside a number below a thousand, and the significant
        digits of both. A joiner inside a number below a thousand ("sessenta
        e sete") splits only where the words read as two numbers there with
        no split. A first number never ends past the longest reading from
        ``i``, so the search stops there: a run of number words with no
        joiner ("um um um") is a list, and the search stays linear."""
        plain = self._numbers(i)
        if not plain:
            return
        default = max(plain, key=lambda p: p.end).end
        for k in range(i + 1, min(default + 1, len(self.tokens) - 1)):
            if not self._number_word(k - 1):
                break
            if not self._is_word(k, self.lex.joiners):
                continue
            inner = self._inner(i, k)
            right = self._numbers(k + 1)
            # it also splits where the number after it reaches past the
            # longest reading: "cem e um milhão" is no number, so "entre cem
            # e um milhão" is 100 and 1000000, not 101 and a bare "milhão"
            # "mellem hundrede og en halv million" is 100 and 500000: the half with its article starts the second number
            half = self._is_word(k + 1, self.lex.articles) and bool(self._readings(k + 2, "half"))
            if inner and k != default and not any(p.end > default or half and k + 3 < p.end == default for p in right):
                continue
            left = [p for p in self.prefix(k)._numbers(i) if p.end == k]
            if not (left and right):
                continue
            longest = max(right, key=lambda p: p.end)
            yield left, longest, inner, _significant_digits(left[0].value) + _significant_digits(longest.value)

    def _inner(self, i: int, k: int) -> bool:
        """True when the joiner at ``k`` is inside a number below a thousand
        that starts at ``i`` or later: "sessenta e sete"."""
        return any(end > k + 1 for x in range(i, k) for end, _ in self.small(x))

    @staticmethod
    def _fewest_digits(splits: Iterable[tuple[list[Parse], bool, int]]) -> list[Parse] | None:
        """The first number of the split with the fewest significant digits
        across both numbers, and then the longest first number: "entre dois
        milhões e mil e quinhentos milhões" is 2000000 and 1500000000, not
        2001000 and 500000000; "dois milhões e mil e três milhões" is 2001000
        and 3000000. A split inside a number below a thousand wins only with
        fewer digits, so "between two thousand and one hundred and fifty
        thousand" is 2000 and 150000."""
        best = min(splits, key=lambda s: (s[2], s[1], -s[0][0].end), default=None)
        return None if best is None else best[0]

    def _weak_word(self, i: int) -> bool:
        """A cardinal word alone that may be another word: "sei" ("you
        are") anywhere, "neuf" ("new") when no word follows it ("un manteau
        neuf", not "neuf maisons"), hu "hat" ("takes effect") after "nem"
        and before "rám"."""
        entries = [e for e in self._entries(i) if e.role in ("unit", "ten", "hundred")]
        # a hyphenated noun gives no token, so the word before it is not at the end ("hat ITF-tornán")
        at_end = not self.tokens[i].noun_after and (i + 1 == len(self.tokens) or self._is_word(i + 1, self.lex.joiners))
        joined = at_end and i + 1 < len(self.tokens) and self._number_at(i + 2)
        before = self.tokens[i - 1] if i > 0 else None
        after = self.tokens[i + 1] if i + 1 < len(self.tokens) else None
        return any(e.ambiguous or (e.weak_at_end and at_end and not (e.joined_count and joined)) for e in entries) \
            or self.lex.cue(entries, before, after) == "homograph"

    def _number_at(self, i: int) -> bool:
        """Digits or a cardinal word, not an article, an ordinal or a form
        with another meaning ("egy", "első", "egyben")."""
        if i >= len(self.tokens):
            return False
        token = self.tokens[i]
        return token.is_digits or (token.norm not in self.lex.articles and token.norm not in self.lex.ambiguous_words
                                   and any(not e.ordinal for e in self.lex.readings.get(token.norm, ())))

    def _after_article(self, i: int) -> bool:
        """An ordinal article stands before ``i``, also inside a hyphenated
        word the tokenizer dropped ("cea de-a doua")."""
        if i > 0 and self._is_word(i - 1, self.lex.ordinal_articles):
            return True
        words = re.findall(r"[^\W\d_]+", self.tokens[i].gap) if i < len(self.tokens) else []
        return bool(words) and words[-1].casefold() in self.lex.ordinal_articles

    def _counts_next_part(self, run: tuple[Group, ...]) -> bool:
        """True when the last word of the run counts the parts of the word
        after it: "ett tusen to hundredeler" is 1000 and 2/100, not 1002."""
        if len(run) < 2 or run[-1].decimal or run[-1].end - run[-2].end != 1:
            return False
        k = run[-2].end
        return any(not f.ambiguous and f.parts and f.parts[0][0] == Role.COUNT and f.parts[0][2] == k + 1
                   and f.end > k + 1 for f in self.fractions(k))

    def _ambiguous_cardinal(self, i: int) -> bool:
        """True when every cardinal reading of the word at ``i`` is also a
        common word that is no number: "семью" is 7 and "family"."""
        cardinal = [e for role in ("unit", "ten", "hundred") for e in self._readings(i, role)]
        return bool(cardinal) and all(e.ambiguous for e in cardinal)

    def _number_word(self, i: int) -> bool:
        token = self.tokens[i]
        lex = self.lex
        return (token.is_digits or token.norm in lex.readings or token.norm in lex.joiners
                or token.norm in lex.of_words or token.norm in lex.decimal_markers or token.norm in lex.decimal_unit_words or token.norm in lex.articles)

    def _numbers(self, i: int) -> list[Parse]:
        if i in self._parses:
            return list(self._parses[i])
        fractions = self.fractions(i)
        ordinals = self.ordinals(i)
        if self.lex.fraction_agreement:
            # "tres cent-unens": a plural ordinal after a count names parts, so the fraction of the same words wins
            ends = {f.end for f in fractions}
            by_place = self.lex.ordinal_composes_by_place
            ordinals = [o for o in ordinals if not (
                o.end in ends and (self._plural_part(o.end - 1) if by_place else self._plural_ordinal(o.end - 1))
                and not (by_place and self._composes(o, i)))]
        if self.lex.part_word_ends_phrase:
            # "сто пети" is 100/5, and the 105th is "сто и пети". Before a noun the joiner is only left out: "сто пети ред"
            ends = {f.end for f in fractions}
            parted = [o for o in ordinals if o.end in ends and o.end > i + 1 and self._ends_part(o.end)
                      and self._plural_part(o.end - 1) and not self._is_word(o.end - 2, self.lex.joiners)
                      # "двайсет пети" is the 25th with its joiner left out
                      and not (self._composes(o, i) and self._readings(o.end - 2, "ten")
                               and any(len(e.value) == 1 for e in self._readings(o.end - 1, "ordinal")))]
            ordinals = [o for o in ordinals if o not in parted]
            # 13 is one word, so "десет трети" is 10/3 only; "хиляда четвърти" has two readings
            unsure = {o.end for o in parted if self._composes(o, i)}
            fractions = [replace(f, ambiguous=True) if f.end in unsure else f for f in fractions]
        if self.lex.spaced_count_names_parts:
            ends = {f.end for f in fractions}
            # only a space sets a count apart: "hûndert-fjirtichste" stays one ordinal
            # "de hûndert tredde rûnte": after an article the ordinal is one ordinal
            article = self._after_article(i)
            # "vijf honderdenderde" is 5/103, and "een honderddertigste verjaardag" keeps the ordinal
            counted = {f.end for f in fractions if self.tokens[f.end - 1].glued and f.parts[0][3] != ONE}
            ordinals = [o for o in ordinals if not self.tokens[o.end - 1].gap.isspace() and o.end not in counted
                        or (article or o.end not in ends) and not self._mixed_ends_at(i, o.end)]
        found = self.digit_ordinal(i) + self.half_numbers(i) + ordinals + fractions
        # "wis sin", "tis tlata": a particle makes the cardinal after it an ordinal
        # "mwaka wa 1984" is the year 1984, and "mwaka wa tatu" the third year
        # "nyumba ya nne" is the fourth house, and "zaidi ya nne" more than four
        # "nyumba ya milioni hamsini" is a house for 50 million, and "albamu ya 1994" the album of that year
        after_noun = self._is_word(i, self.lex.ordinal_particles_after_noun) \
            and (i == 0 or self._is_word(i - 1, self.lex.ordinal_nouns))
        if after_noun or self._is_word(i, self.lex.ordinal_particles):
            short = after_noun or self._is_word(i - 1, self.lex.year_nouns)
            found += [Parse(run[-1].end, _sum(run), Kind.ORDINAL, parts=_from(_run_parts(run), i))
                      for run in self.cardinals(i + 1) if not run[-1].decimal
                      and not (short and len(_whole(_sum(run))) > 3)]
            found += [Parse(i + 2, Rational(e.value), Kind.ORDINAL, parts=_piece(Role.COUNT, i, i + 2, Rational(e.value)))
                      for e in self._readings(i + 1, "unit") if e.cued]
        for e in self._readings(i, "unit"):
            if e.cued and self.lex.cue((e,), self.tokens[i - 1] if i > 0 else None,
                                       self.tokens[i + 1] if i + 1 < len(self.tokens) else None) in ("number", "homograph"):
                found.append(Parse(i + 1, Rational(e.value), parts=_piece(Role.COUNT, i, i + 1, Rational(e.value))))
        for fraction in fractions:
            found += self.fraction_of_collective(fraction)
            found += self.fraction_of_scale(fraction)
        if self._is_word(i, self.lex.articles):
            collectives = [e for e in self._readings(i + 1, "collective") + self._readings(i + 1, "article_collective")
                           if not e.plural]
            # "a couple hundred", "a couple of thousand": a vague phrase stands where the
            # count of the scale word would, as "a few" does in "a few hundred"
            if collectives and not any(
                    tuple(t.norm for t in self.tokens[i:i + len(phrase)]) == phrase
                    and any(self._readings(i + len(phrase), role) for role in AMOUNT_ROLES)
                    for phrase in self.lex.vague_quantifiers):
                for entry in collectives:
                    found += [replace(p, ambiguous=entry.ambiguous) for p in
                              self._collective(Rational("0"), ONE, entry, i + 1, may_take_of=True,
                                               parts=_piece(Role.COUNT, i, i + 1, ONE))]
        if self.lex.bare_noun_counts_one and not self._after_vague(i):
            # "дюжина яиц", "четверть часа": the noun alone is one of it
            for entry in self._readings(i, "collective"):
                if not entry.plural:
                    found += [replace(p, ambiguous=entry.ambiguous)
                              for p in self._collective(ZERO, ONE, entry, i, may_take_of=True)]
            found += [Parse(i + 1, Rational("1", e.value), ambiguous=e.ambiguous,
                            parts=_piece(Role.DENOMINATOR, i, i + 1, Rational(e.value)))
                      for e in self._readings(i, "denominator") if not e.plural]
        # "dozena bat": the count of one after the collective
        for entry in self._readings(i, "collective"):
            if not entry.plural and self._is_word(i + 1, self.lex.one_after_noun):
                found += [replace(p, end=p.end + 1, parts=p.parts + _piece(Role.COUNT, p.end, p.end + 1, ONE))
                          for p in self._collective(Rational("0"), ONE, entry, i, may_take_of=False)
                          if p.end == i + 1]
        found += self.scale_fractions(i)
        for run in self.cardinals(i):
            if self._counts_next_part(run):
                continue
            # a lone homograph ("نه": nine or "no", "семью": 7 or "family",
            # "neuf" at the end: new) is a low-confidence number
            lone = run[-1].end == i + 1 and (
                self._homograph(i) or self._ambiguous_cardinal(i) or self._weak_word(i))
            found.append(Parse(run[-1].end, _sum(run), decimal=any(g.decimal for g in run), ambiguous=lone,
                               parts=_run_parts(run)))
            found += self.collective_tail(run) + self.of_tail(run) + self.half_tail(run)
            found += self.decimal_tail(run) + self.fraction_tail(run) + self.half_collective_tail(run)
            found += self.decimal_count_tail(run)
            found += self.case_fraction_tail(run) + self.quarter_less_tail(run)
            found += self.denominator_first_tail(run)
        # "jedna stotina" is also 1/100: the word for one rests on the homograph, as an article does
        if weak := [Rational(e.value) for e in self._readings(i + 1, "collective") if e.ambiguous]:
            found = [replace(p, ambiguous=True) if p.end == i + 2 and p.value in weak else p for p in found]
        self._parses[i] = found
        return list(found)


def _decimals(numerator: str, denominators: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """(end, decimals) of ``numerator`` over each denominator, given as (end, value), that is a power of ten above it."""
    return [(end, numerator.rjust(len(value) - 1, "0")) for end, value in denominators
            if len(numerator) < len(value) and value == digits.shift("1", len(value) - 1)]


def _whole(value: Rational) -> str:
    return digits.divide_whole(value.numerator, value.denominator)[0]


def _round_ten(value: str) -> bool:
    """True for 20, 30, ... 90: a ten that a unit can join."""
    return len(value) == 2 and value[1] == "0" and value != "10"


def _significant_digits(value: Rational) -> int:
    """The digits of a value without its leading and trailing zeros: a limit
    of a range is most often a round number."""
    return len(value.canonical().lstrip("-").replace(".", "").strip("0"))


def _less(a: Rational, b: Rational) -> bool:
    difference = b + -a
    return not difference.negative and not difference.is_zero()


def _ordinal_scale_value(run: tuple[Group, ...], exponent: int) -> Rational | None:
    """An ordinal scale word multiplies only the last group of its prefix
    and adds the groups before it: "six thousand two hundredth" is 6200th,
    and "one million two hundred thousandth" is 1200000th. None when the
    product does not fit below the group before it."""
    if not run:
        return ONE.scaled(exponent)
    last = run[-1].count.scaled(run[-1].exponent + exponent)
    if len(run) > 1 and len(_whole(last)) > _room(run[-2]):
        return None
    return _sum(run[:-1]) + last


def _room(group: Group) -> int:
    """How many digits the groups after ``group`` may fill: the place of the
    group and the trailing zeros of its count. "mil e quinhentos milhões"
    leaves 8, so "e seiscentos milhões" is a new number; "meio milhão", a
    count that is not whole, leaves 6, so "e duzentos mil" adds to it."""
    if not group.count.is_whole():
        return group.exponent
    whole = _whole(group.count)
    return group.exponent + len(whole) - len(whole.rstrip("0"))


def _teen(value: str) -> bool:
    """True for a digit string from ten to nineteen."""
    return len(value) == 2 and value[0] == "1"


def _above_ten(value: str) -> bool:
    """True for a digit string above ten: "avos" takes only such a
    denominator ("doze avos"; "dez avos" is ten grandparents)."""
    return len(value) > 2 or (len(value) == 2 and value != "10")


def _room_for(total: Rational, addend: str) -> bool:
    """True when ``addend`` fits in the trailing zeros of the whole ``total``
    ("vigésimo" + "primeiro", not "vigésimo" + "décimo")."""
    if total.denominator != "1":
        return False
    zeros = len(total.numerator) - len(total.numerator.rstrip("0"))
    return zeros >= len(addend)
