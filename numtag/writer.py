"""Write a number as words from the ``writer`` block of a lexicon.

The block holds rule sets in the text syntax of ICU rule-based number
formatting (the CLDR RBNF files) and says which rule set speaks each form.
``Writer`` parses the rules once and runs them on digit strings: no value
passes through ``float``, and no rule or branch names a language.
docs/lexicon-format.md specifies the block.
"""
import re
from bisect import bisect_right
from collections.abc import Iterable
from copy import deepcopy
from dataclasses import dataclass, field, replace
from enum import Enum
from functools import cache

from numtag import digits, tagger
from numtag.mention import Scale
from numtag.pynumber import digit_string
from numtag.lexicon import UnsupportedLanguageError, is_reader, load, writer_and_settings, writer_block
from numtag.tagger import lexicon_name, place_of
from numtag.tokenize import SOFT_HYPHEN

QUOTIENT, REMAINDER, CALL = "←", "→", "="
MARKS = QUOTIENT + REMAINDER + CALL + "[]$#<>"
GENDERS = ("masculine", "feminine", "neuter", "plural")


class NoWriterError(UnsupportedLanguageError):
    """The language has a lexicon and no writer."""


class FractionRefused(Exception):
    """The decimal has no fraction reading that reads back as itself."""


class UnsupportedFormError(UnsupportedLanguageError):
    """The language has a writer and no words for the form that the call asks for. ``missing`` names what
    it lacks: "form", "gender", "case", "sign", "decimal" or "scientific"."""

    def __init__(self, message: str, missing: str):
        super().__init__(message)
        self.missing = missing


class InvalidNumberError(ValueError):
    """The value is not a number that ``spell`` reads."""


class OutOfRangeError(ValueError):
    """The value is above ``maximum``, the largest number that the form has words for."""

    def __init__(self, message: str, maximum: str):
        super().__init__(message)
        self.maximum = maximum


class SpokenForm(str, Enum):
    """What the words say about the number."""
    CARDINAL = "cardinal"  # "twenty-one"
    ORDINAL = "ordinal"    # "twenty-first"
    YEAR = "year"          # "nineteen ninety-nine"; a language with no year rules reads the cardinal
    DIGITS = "digits"      # "two one": each digit of the written number


class SpellingReason(str, Enum):
    """Why a spelling stands at its rank."""
    STANDARD = "standard"                  # the spelling the writer gives by default
    NO_CONJUNCTION = "no_conjunction"      # the same without the optional joiner
    VARIANT_SPELLING = "variant_spelling"  # a second spelling of the same word
    STRONG = "strong"                      # the declension with no article before the number


@dataclass(frozen=True)
class Spelling:
    """One way to write a number as words. Rank 0 is the default."""
    text: str
    reason: SpellingReason
    rank: int
    names: frozenset[str] = field(default=frozenset(), compare=False)  # the names of its variant: ar "joined"


@dataclass(frozen=True)
class _Rule:
    base: str
    divisor: str
    tokens: tuple
    round: tuple | None = None  # the tokens read when the remainder is 0 ("dwutysięczny" beside "dwa tysiące pierwszy")


class NoRule(ValueError):
    """A rule set has no rule for the number, or for a negative number."""

    def __init__(self, ruleset: str, number: str, negative: bool = False):
        super().__init__(f"rule set {ruleset!r} has no rule for " + ("negative numbers" if negative else number))
        self.number, self.negative = number, negative


class _Ruleset:
    def __init__(self, name: str, rules: list[dict]):
        self.name = name
        self.negative = None
        self.rules: list[_Rule] = []
        for spec in rules:
            tokens = _parse(spec["text"], f"{name} {spec['value']!r}")
            if spec["value"] == "-x":
                self.negative = tokens
            else:
                round_text = spec.get("round")
                round_tokens = _parse(round_text, f"{name} {spec['value']!r} round") if round_text else None
                self.rules.append(_Rule(spec["value"], _divisor(spec["value"], spec.get("radix", 10)), tokens,
                                        round_tokens))
        self.rules.sort(key=lambda rule: (len(rule.base), rule.base))
        self.bases = [(len(rule.base), rule.base) for rule in self.rules]

    def find(self, number: str) -> _Rule:
        """The rule with the largest base not above ``number``, a magnitude with no leading zero."""
        k = bisect_right(self.bases, (len(number), number))
        if not k:
            raise NoRule(self.name, number)
        return self.rules[k - 1]


@cache
def _divisor(base: str, radix: int) -> str:
    """The radix to the exponent of the base: 1000 for the base 1500 at radix 10."""
    if radix == 10:
        return "1" + "0" * (len(base) - 1)
    divisor, step = "1", str(radix)
    while digits.compare(digits.multiply(divisor, step), base) <= 0:
        divisor = digits.multiply(divisor, step)
    return divisor


def _parse(text: str, where: str) -> tuple:
    """The tokens of a rule text: ("lit", s), ("quo", set), ("rem", set), ("call", set), ("opt", tokens), and
    ("plural", {category: word}) for a CLDR ``$(cardinal,one{…}other{…})$`` that agrees with the quotient."""
    text = text.removesuffix(";")
    tokens: list = []
    stack: list[list] = []
    literal = ""
    k = 0
    while k < len(text):
        char = text[k]
        if literal and char in MARKS:
            tokens.append(("lit", literal))
            literal = ""
        if char in (QUOTIENT, REMAINDER, CALL):
            end = text.find(char, k + 1)
            inner = text[k + 1:end] if end > k else "?"
            if inner and not inner.startswith("%") or char == CALL and not inner:
                raise ValueError(f"{where}: unsupported rule text {text!r}")
            tokens.append(({QUOTIENT: "quo", REMAINDER: "rem", CALL: "call"}[char], inner[1:] or None))
            k = end
        elif text.startswith("$(cardinal,", k):
            end = text.find(")$", k)
            forms = dict(re.findall(r"(\w+)\{([^}]*)\}", text[k + len("$(cardinal,"):end]))
            if end < 0 or "other" not in forms:
                raise ValueError(f"{where}: unsupported rule text {text!r}")
            tokens.append(("plural", forms))
            k = end + 1
        elif char == "[" and "|" in text[k + 1:text.find("]", k)]:  # "[a|b]": a with a remainder, else b
            end = text.find("]", k)
            with_rest, without = text[k + 1:end].split("|", 1)
            tokens.append(("alt", (_parse(with_rest, where), _parse(without, where))))
            k = end
        elif char == "[":
            stack.append(tokens)
            tokens = []
        elif char == "]":
            if not stack:
                raise ValueError(f"{where}: unbalanced bracket in {text!r}")
            inner, tokens = tokens, stack.pop()
            tokens.append(("opt", tuple(inner)))
        elif char in "$#<>":
            raise ValueError(f"{where}: unsupported rule text {text!r}")
        else:
            literal += char
        k += 1
    if stack:
        raise ValueError(f"{where}: unbalanced bracket in {text!r}")
    if literal:
        tokens.append(("lit", literal))
    return tuple(tokens)


def _called(tokens: tuple):
    """The names of the rule sets that a rule text calls."""
    for kind, value in tokens:
        if kind == "opt":
            yield from _called(value)
        elif kind == "alt":
            yield from _called(value[0])
            yield from _called(value[1])
        elif kind not in ("lit", "plural") and value:
            yield value


def _tidy(text: str) -> str:
    return " ".join(text.replace(SOFT_HYPHEN, "").split())


class Writer:
    """The writer of one lexicon at one scale."""

    def __init__(self, name: str, block: dict, scale: str, last_place_abbreviated: bool, default_case: dict):
        self.name = name
        self.block = block
        self.last_place_abbreviated = last_place_abbreviated
        self.rulesets = {key: _Ruleset(key, spec["rules"]) for key, spec in block["rulesets"].items()}
        for ruleset in self.rulesets.values():
            for rule in ruleset.rules:
                for name in [*_called(rule.tokens), *_called(rule.round or ())]:
                    if name not in self.rulesets:
                        raise ValueError(f"{self.name}: rule set {ruleset.name!r} calls the unknown rule set {name!r}")
        self.forms = block["forms"]
        for form, case in default_case.items():
            if case not in self.forms.get(form, {}).get("case", {}):
                raise ValueError(f"{self.name}: the setting default_case names the case {case!r} of the form "
                                 f"{form!r}, which the writer block does not have")
        self.default_case = default_case
        self.decimal = block["decimal"]
        fraction = block.get("fraction") or {}
        self.fraction = {**fraction, **fraction.get("scale", {}).get(scale, {})}
        self.scale = scale
        self._small: dict[tuple[str, str], str] = {}  # (rule set, number below 1000): words, before _tidy

    def render(self, ruleset: str, number: str, negative: bool = False) -> str:
        """The words of a whole number (digits, no sign) in a rule set; ``negative`` applies its minus rule."""
        return _tidy(self._run(self.rulesets[ruleset], digits.normalise(number), negative))

    def _run(self, ruleset: _Ruleset, number: str, negative: bool = False) -> str:
        """``number`` has no leading zero."""
        if negative:
            if ruleset.negative is None:
                raise NoRule(ruleset.name, number, negative=True)
            return self._fill(ruleset.negative, ruleset, number, "1", number)
        small = len(number) <= 3
        if small and (text := self._small.get((ruleset.name, number))) is not None:
            return text
        rule = ruleset.find(number)
        quotient, remainder = digits.divide_whole(number, rule.divisor)
        tokens = rule.round if rule.round is not None and remainder == "0" else rule.tokens
        text = self._fill(tokens, ruleset, number, quotient, remainder)
        if small:
            self._small[ruleset.name, number] = text
        return text

    def _fill(self, tokens: tuple, ruleset: _Ruleset, number: str, quotient: str, remainder: str) -> str:
        """``quotient`` and ``remainder`` have no leading zero."""
        out = ""
        for kind, value in tokens:
            if kind == "lit":
                out += value
            elif kind == "opt":
                if remainder != "0":
                    out += self._fill(value, ruleset, number, quotient, remainder)
            elif kind == "alt":
                out += self._fill(value[0 if remainder != "0" else 1], ruleset, number, quotient, remainder)
            elif kind == "plural":
                out += value.get(self.plural_category(quotient)) or value["other"]
            else:
                target = self.rulesets[value] if value else ruleset
                out += self._run(target, {"quo": quotient, "rem": remainder, "call": number}[kind])
        return out

    def plural_category(self, number: str) -> str:
        """The CLDR plural category of a whole number, from the ``plural`` list of the writer block: the
        first entry whose ``equals`` holds the whole number, or whose ``mod10`` holds the last digit and whose
        ``not_mod100`` misses the last two."""
        last, last_two = number[-1:], digits.normalise(number[-2:])
        for entry in self.block.get("plural", ()):
            if "equals" in entry:
                if digits.normalise(number) in map(str, entry["equals"]):
                    return entry["category"]
            elif last in map(str, entry["mod10"]) and last_two not in map(str, entry.get("not_mod100", ())):
                return entry["category"]
        return "other"

    def minus(self, ruleset: str) -> str:
        """The minus word of a rule set: the text of its minus rule apart from the number."""
        if self.rulesets[ruleset].negative is None:
            raise UnsupportedFormError(f"rule set {ruleset!r} has no rule for negative numbers", "sign")
        return _tidy("".join(value for kind, value in self.rulesets[ruleset].negative if kind == "lit"))

    def spec(self, form: SpokenForm, scale: str | None = None) -> dict:
        """The form, with the sub-form of the scale in place of the base."""
        spec = self.forms.get(form.value)
        if spec is None and form in (SpokenForm.YEAR, SpokenForm.DIGITS):
            spec = self.forms["cardinal"]
        if spec is None:
            raise UnsupportedFormError(f"{self.name}: no {form.value} form", "form")
        return spec.get("scale", {}).get(scale or self.scale, spec)

    def variants(self, form: SpokenForm, gender: str | None, case: str | None, scale: str | None = None) -> list[dict]:
        spec = self.spec(form, scale)
        if case is not None:
            if case not in spec.get("case", {}):
                error = UnsupportedFormError if case in _case_names() else ValueError
                raise error(f"{self.name}: no case {case!r}; it has {sorted(spec.get('case', {}))}",
                            *(["case"] if error is UnsupportedFormError else []))
            by_case = spec["case"][case]
            if isinstance(by_case, list):
                return by_case
            if gender not in by_case and "variants" in by_case:
                return by_case["variants"]
            if gender not in by_case:
                raise UnsupportedFormError(f"{self.name}: case {case!r} needs a gender of {sorted(by_case)}, "
                                           f"not {gender!r}", "gender")
            return by_case[gender]
        return spec.get("gender", {}).get(gender, spec["variants"])


@cache
def _writer(name: str, scale: str | None = None) -> Writer:
    """The writer at ``scale``, by default the scale of the lexicon."""
    block, settings = writer_and_settings(name)
    if block is None:
        raise NoWriterError(f"no writer for language {name!r}")
    return Writer(name, block, scale or settings["scale"], settings["last_place_abbreviated"], settings["default_case"])


@cache
def _case_names() -> frozenset[str]:
    """The case names of every writer."""
    names = set()
    for block in filter(None, map(writer_block, tagger.LEXICONS)):
        names.update(block["decimal"].get("by_case", {}))
        for spec in block["forms"].values():
            for sub in [spec, *spec.get("scale", {}).values()]:
                names.update(sub.get("case", {}))
    return frozenset(names)


def capabilities(lang: str) -> dict:
    """What ``spell`` writes for a language, read from its lexicon.

    ``forms`` maps "cardinal" and "ordinal" to their ``genders`` (the values of
    ``gender`` that the lexicon has words for), ``cases`` (each case with the values of
    ``gender`` it takes, None for a call with no gender), ``maximum`` and the
    ``names`` of their spelling variants, each for the default scale of the
    language. ``decimals`` is empty when the language has no decimal word.
    ``negative`` says whether the cardinal reads a minus sign. ``reader`` says
    whether ``tag_numbers`` reads the language: False for a writer-only lexicon. A language with
    no writer has ``writer`` False, ``reader`` True, ``negative`` False and no other key but
    ``lang``. A language with no lexicon has every key, each one empty or False.
    """
    try:
        name = lexicon_name(lang)
    except UnsupportedLanguageError:
        return {"lang": lang, "reader": False, "writer": False, "forms": {}, "fraction": False, "scientific": False,
                "scales": (), "decimals": (), "negative": False}
    return deepcopy(_capabilities(name))


@cache
def _capabilities(name: str) -> dict:
    """The table of the lexicon ``name``. Every call shares it, so a caller gets a copy."""
    block = writer_block(name)
    if block is None:
        return {"lang": name, "reader": True, "writer": False, "negative": False}
    writer, forms = _writer(name), {}
    for form in block["forms"]:
        spec = writer.spec(SpokenForm(form))
        cases = {}
        for case, by_gender in spec.get("case", {}).items():
            free = isinstance(by_gender, list) or "variants" in by_gender
            cases[case] = ((None,) if free else ()) + tuple(sorted(g for g in by_gender if g != "variants")
                                                         if isinstance(by_gender, dict) else ())
        variants = [v for variants in _variant_lists(spec) for v in variants]
        forms[form] = {"genders": tuple(sorted(spec.get("gender", {}))), "cases": cases,
                       "default_case": writer.default_case.get(form), "maximum": spec["maximum"],
                       "names": tuple(sorted({n for v in variants for n in v.get("names", ())}
                                             | (_late_names(writer) if form == "cardinal" else set())))}
    scales = tuple(sorted({scale for spec in block["forms"].values() for scale in spec.get("scale", {})}))
    decimals = (("number",) if "place_words" in block["decimal"] else ("digits", "number")) \
        + (("fraction",) if "by_case" in block["decimal"] else ())
    return {"lang": name, "reader": is_reader(name), "writer": True, "forms": forms, "fraction": bool(block.get("fraction")),
            "scientific": "scientific" in block, "scales": scales,
            "decimals": decimals if block["decimal"]["word"] else (),
            "negative": all(writer.rulesets[v["ruleset"]].negative is not None
                            for v in writer.spec(SpokenForm.CARDINAL)["variants"])}


def _variant_lists(spec: dict):
    """Each list of variants of a form: the default, and one for each gender and case."""
    yield spec["variants"]
    yield from spec.get("gender", {}).values()
    for by_gender in spec.get("case", {}).values():
        yield from [by_gender] if isinstance(by_gender, list) else by_gender.values()


def _written(value: str) -> tuple[bool, str, str]:
    """The sign, whole digits and fraction digits of a decimal digit string, with every zero as written."""
    negative = value.startswith("-")
    whole, point, fraction = value.removeprefix("-").partition(".")
    if not _is_digits(whole) or point and not _is_digits(fraction):
        raise InvalidNumberError(f"{value!r} is not a digit string")
    return negative, whole, fraction


def _split(value: str) -> tuple[bool, str, str]:
    """The parts of ``_written`` as a number: no leading zeros, and no decimals that are all zeros. Other decimals
    keep their trailing zeros: "1.80" reads "eight zero" or "eighty"."""
    negative, whole, fraction = _written(value)
    return negative, digits.normalise(whole), fraction if fraction.strip("0") else ""


def _is_digits(text: str) -> bool:
    return text.isascii() and text.isdigit()


def _round(whole: str, fraction: str, places: int) -> tuple[str, str]:
    """Whole and fraction digits rounded half away from zero to ``places`` decimals."""
    if not fraction[places:].strip("0"):  # nothing but written zeros goes: "2.500" to two places is "2.50"
        return whole, fraction[:places] if fraction[:places].strip("0") else ""
    kept = whole + fraction[:places]
    if fraction[places] >= "5":
        kept = digits.add(kept, "1")
    kept = kept.rjust(places + 1, "0")
    return digits.normalise(kept[:len(kept) - places]), kept[len(kept) - places:].rstrip("0") if places else ""


def spell(value: "str | int | float | Decimal", lang: str, *, form: SpokenForm = SpokenForm.CARDINAL, gender: str | None = None,
          case: str | None = None, scale=None, places: int | None = None,
          scientific: bool = False, decimals: str | None = None, first: bool = False,
          variant: "str | tuple[str, ...] | None" = None, decimal_word: str | None = None) -> tuple[Spelling, ...]:
    """Every accepted spelling of ``value`` in the language, best first.

    ``value`` is a canonical digit string ("21", "-2.5") or a fraction "n/m".
    The form ``DIGITS`` reads every digit of a string, zeros included: "007", "1.50".
    An ``int``, a ``float`` or a ``Decimal`` is the digit string of its decimal value, with no
    exponent and no trailing zeros: 1e-05 is "0.00001", 2.0 is "2", and a ``float`` that is not
    finite raises ``InvalidNumberError``.
    ``gender`` and ``scale`` select a reading only where the lexicon lists one,
    and any other lexicon ignores them; a ``scale`` other than short or long
    raises ``ValueError``. With no ``scale`` the form reads at
    the lexicon's ``scale`` setting. ``case`` raises ``ValueError`` where
    the lexicon has no such case. With no ``case``, a form reads in the case
    that the lexicon's ``default_case`` setting gives it, if any. ``places`` is the count of decimals read,
    default the lexicon's. ``scientific`` reads the exponent form where the
    lexicon has one. ``decimals`` is "digits" (one word per decimal),
    "number" (the decimals as one number, with the trailing zeros as
    written: "1.80" reads eighty) or "fraction" (the whole word and a
    fraction of a power of ten), default the lexicon's. ``first`` returns only
    the first spelling, and renders no other. ``variant`` returns only the
    spellings whose ``names`` hold it, or the spellings of the call without
    ``variant`` when no spelling of the number holds it. A tuple of names returns
    the spellings that hold every name: the names apply in order, and a name that
    no spelling left holds is skipped. ``decimal_word`` is the word between the
    whole part and the decimals, one of the decimal words of the lexicon.
    """
    if not isinstance(value, str):
        value = digit_string(value)
    scale = scale and Scale(scale).value
    writer = _writer(lexicon_name(lang), scale)
    form = SpokenForm(form)
    if case is None:  # a year or a digit with no form of its own reads the cardinal
        case = writer.default_case.get(form.value if form.value in writer.forms else SpokenForm.CARDINAL.value)
    if gender is not None and gender not in GENDERS:
        raise ValueError(f"{writer.name}: no gender {gender!r}; use {', '.join(map(repr, GENDERS))}")
    if decimals not in (None, "digits", "number", "fraction"):
        raise ValueError(f"decimals is 'digits', 'number' or 'fraction', not {decimals!r}")
    if decimals == "fraction" and "by_case" not in writer.decimal:
        raise UnsupportedFormError(f"{writer.name}: no fraction reading of decimals", "decimal")
    if scientific and "scientific" not in writer.block:
        raise UnsupportedFormError(f"{writer.name}: no scientific form", "scientific")
    spec = writer.spec(form, scale)
    maximum = writer.spec(SpokenForm.CARDINAL, scale).get("maximum")
    spellings: list[Spelling] = []
    variants = writer.variants(form, gender, case, scale)
    block = writer.block["scientific"] if scientific else None
    # hr "četiri puta deset na jedan": a second reading of the exponent
    alts = block.get("variants", []) if block and form is SpokenForm.CARDINAL and "/" not in value else []
    reads = [decimals] if decimals else [writer.decimal.get("read", "digits"), *writer.decimal.get("variant_read", [])]
    words = [writer.decimal["word"], *writer.decimal.get("variant_word", [])]
    if decimal_word is not None:
        if decimal_word not in words:
            raise UnsupportedFormError(f"{writer.name}: no decimal word {decimal_word!r}; it has {[w for w in words if w]}",
                                       "decimal")
        words = [decimal_word]
    late_names = _late_names(writer) if form is SpokenForm.CARDINAL else ()  # names of spellings that come after the rule sets
    if variant is not None:
        if not isinstance(variant, (str, tuple)):
            raise ValueError(f"variant is a name or a tuple of names, not {variant!r}")
        names = {n for each in _variant_lists(spec) for v in each for n in v.get("names", ())}
        for name in variant if isinstance(variant, tuple) else (variant,):
            if name not in names and name not in late_names:
                raise UnsupportedFormError(f"{writer.name}: no variant {name!r} of the {form.value} form; "
                                           f"it has {sorted(names)}", "form")
    if isinstance(variant, tuple):
        kept = spell(value, lang, form=form, gender=gender, case=case, scale=scale, places=places,
                     scientific=scientific, decimals=decimals, decimal_word=decimal_word)
        for name in variant:
            kept = tuple(s for s in kept if name in s.names) or kept
        return kept[:1] if first else kept

    late = variant in late_names
    if variant is not None and not late:  # the variants after the last named one cannot hide a named spelling
        variants = variants[:max((k + 1 for k, v in enumerate(variants) if variant in v.get("names", ())), default=None)]

    def add(text: str, reason: str, names: Iterable[str] = ()) -> None:
        names = frozenset(names)
        seen = next((s for s in spellings if s.text == text), None)
        if seen is None:
            spellings.append(Spelling(text, SpellingReason(reason), len(spellings), names))
        elif seen.names and len(names) == 1:  # two variants write this number alike: acw "تلطعش" is emphatic and colloquial
            spellings[seen.rank] = replace(seen, names=seen.names | names)

    for number, (word, read) in enumerate((word, read) for word in words for read in reads):
        for each in variants:
            if "whole_only" in each and (form is SpokenForm.DIGITS or "/" not in value and _split(value)[2]):
                continue
            try:
                text = _fraction(writer, each["ruleset"], value, maximum) if "/" in value else \
                    _speak(writer, each["ruleset"], value, form, places, block, read, spec, word, case)
            except FractionRefused:
                if decimals:
                    raise UnsupportedFormError(f"{writer.name}: the fraction reading of {value} reads back as another number", "decimal") from None
                continue
            except NoRule as error:
                raise _no_rule_error(writer, each["ruleset"], case, value, error) from None
            add(text, each["reason"] if number == 0 else "variant_spelling", each.get("names", ()))
            if first and variant is None:
                return tuple(spellings)
            if first and (named := [s for s in spellings if variant in s.names]):
                return named[0],
    for alt in alts:
        text = _speak(writer, variants[0]["ruleset"], value, form, places, {**block, **alt}, reads[0], spec, words[0], case)
        add(text, "variant_spelling", alt["names"])
    if variant is not None and not late:  # the spellings below carry no variant names
        kept = tuple(s for s in spellings if variant in s.names)
        if first and not kept:
            return spellings[0],
        return kept or spell(value, lang, form=form, gender=gender, case=case, scale=scale, places=places,
                             scientific=scientific, decimals=decimals, first=first, decimal_word=decimal_word)
    if form is SpokenForm.CARDINAL and decimals is None and places is None and not scientific:
        ruleset = writer.variants(form, gender, case, scale)[0]["ruleset"]
        extra = _scale_fractions(writer, ruleset, value)
        for text in [*_fraction_words(writer, ruleset, value), *extra]:
            add(text, "variant_spelling")
    if form is SpokenForm.CARDINAL and "/" in value:
        ruleset = writer.variants(form, gender, case, scale)[0]["ruleset"]
        for text in _fraction_variants(writer, ruleset, value):
            add(text, "variant_spelling")
    if form is SpokenForm.CARDINAL:
        for name, text in _named_fraction_forms(writer, value):
            add(text, "variant_spelling", (name,))
        for spelling in list(spellings):
            if short := _abbreviated(writer, value, spelling.text):
                add(short, "variant_spelling")
    if late:
        kept = tuple(s for s in spellings if variant in s.names)
        return kept[:1] if first and kept else tuple(spellings[:1]) if first else kept or tuple(spellings)
    return tuple(spellings)


def _fraction_words(writer: Writer, ruleset: str, value: str) -> list[str]:
    """The fraction words of a positive decimal that the lexicon names: ne "सवा दुई" is 2.25."""
    fraction = as_fraction(value)
    if "." not in value or "/" not in fraction or value.startswith("-"):
        return []
    if (word := writer.fraction.get("words", {}).get(fraction)) is not None:
        return [word]  # a named word replaces the mixed form: hi "डेढ़ (साढ़े एक नहीं)"
    top, bottom = fraction.split("/")
    text = _mixed_words(writer, ruleset, *digits.divide_whole(top, bottom), bottom)
    return [text] if text else []


def _mixed_words(writer: Writer, ruleset: str, whole: str, rest: str, bottom: str) -> str | None:
    """The ``mixed_words`` form of a whole part and a rest (hi "सवा दो" is 9/4), or None where the lexicon has none or
    leaves it out for this whole part (hi: not from a hundred up, "सवा सौ" is 125)."""
    spec, key = writer.fraction, f"{rest}/{bottom}"
    form = spec.get("mixed_words", {}).get(key)
    blocked = spec.get("mixed_words_not_after", {}).get(key)
    if not form or blocked and re.fullmatch(blocked, whole):
        return None
    number = digits.add(whole, "1") if "{next}" in form else whole
    if number == "0" or digits.compare(number, spec.get("mixed_words_below", "100")) >= 0:
        return None
    return form.replace("{whole}", writer.render(ruleset, whole)).replace("{next}", writer.render(ruleset, number))


@cache
def _place_words(name: str) -> tuple[tuple[int, str], ...]:
    """The writer's own place words that "one" counts, by exponent: hi (2, "सौ"), (3, "हज़ार"), (5, "लाख")."""
    writer = _writer(name)
    ruleset = writer.variants(SpokenForm.CARDINAL, None, None)[0]["ruleset"]
    one = writer.render(ruleset, "1") + " "
    places = []
    for exponent in range(2, 19):
        try:
            text = writer.render(ruleset, "1" + "0" * exponent)
        except ValueError:
            break
        if text.startswith(one) and " " not in text[len(one):]:
            places.append((exponent, text[len(one):]))
    return tuple(places)


@cache
def _named_decimals(name: str) -> frozenset[str]:
    """The decimals of the parts that ``scale_words`` names: hi "25", "5", "75"."""
    allowed = _writer(name).fraction["scale_words"]
    found = set()
    for key in (*allowed.get("words", ()), *allowed.get("mixed_words", ())):
        top, bottom = key.split("/")
        rest = digits.divide_whole(top, bottom)[1]
        for places in (1, 2):
            whole, left = digits.divide_whole(digits.shift(rest, places), bottom)
            if left == "0":
                found.add(whole.zfill(places).rstrip("0"))
                break
    found.discard("")
    return frozenset(found)


def _scale_fractions(writer: Writer, ruleset: str, value: str) -> list[str]:
    """A whole number as a fraction word that counts a place word, for the fractions that
    ``scale_words`` lists: hi "सवा सौ" is 125, "पौने पाँच लाख" is 475000 (Guru 1927 §176)."""
    spec = writer.fraction
    if "scale_words" not in spec or not _is_digits(value):
        return []
    allowed = spec["scale_words"]
    value = digits.normalise(value)
    places = _place_words(writer.name)
    found = []
    for k, (exponent, place) in enumerate(places):
        if exponent >= len(value) + 2:
            break
        if "places" in allowed and exponent not in allowed["places"]:
            continue
        padded = value.zfill(exponent + 1)
        whole, rest = padded[:-exponent], padded[-exponent:].rstrip("0")
        if rest not in _named_decimals(writer.name):
            continue
        top, bottom = as_fraction(f"{whole}.{rest}").split("/")
        part = f"{digits.divide_whole(top, bottom)[1]}/{bottom}"
        count = digits.add(whole, "1") if "{next}" in spec["mixed_words"].get(part, "") else whole
        if k + 1 < len(places) and len(count) > places[k + 1][0] - exponent:  # the count stays below the next place
            continue
        key = f"{top}/{bottom}"
        if key in spec.get("words", {}):
            if key in allowed.get("words", ()):
                found.append(f"{spec['words'][key]} {place}")
                continue
        if whole == "0" or part not in allowed.get("mixed_words", ()):
            continue
        texts = _fraction_words(writer, ruleset, f"{whole}.{rest}")
        if key in spec.get("words", {}):
            # a named word replaces the mixed form, unless variant_words lists the mixed form: mwr "साढौ तीन"
            mixed = spec["mixed_words"][part].replace("{whole}", writer.render(ruleset, whole))
            texts = [text for text in spec.get("variant_words", {}).get(key, ()) if text == mixed]
        found += [f"{text} {place}" for text in texts]
    return found


def _abbreviated(writer: Writer, value: str, text: str) -> str | None:
    """``text`` without its last place word, where the lexicon setting
    last_place_abbreviated reads a last digit after a place word as the next
    lower place: zh "一百五十" gives "一百五", and "两千两百" gives "两千二"."""
    if not writer.last_place_abbreviated or not _is_digits(value):
        return None
    lexicon = load(writer.name)
    whole = digits.normalise(value)
    place = len(whole) - len(whole.rstrip("0"))
    if place < 1 or len(whole) < place + 2 or whole[-place - 2] == "0":
        return None
    for cut in range(len(text) - 1, 0, -1):
        if place_of(lexicon, text[cut:]) == place:
            short = text[:cut]
            break
    else:
        return None
    for start in range(len(short) - 1, 0, -1):
        digit = [e for e in lexicon.readings.get(short[start:], ()) if e.role == "unit" and e.value != "0"]
        if digit:
            if place_of(lexicon, short[:start][-1:]) != place + 1:
                return None
            # zh "两千两" ends on the alternate digit, heard as the unit 两 (tael): keep the standard digit word
            return short[:start] + spell(digit[0].value, writer.name)[0].text
    return None


def _no_rule_error(writer: Writer, ruleset: str, case: str | None, value: str, error: NoRule) -> ValueError:
    """The public error for a number that a rule set has no rule for: a negative number, or a number
    below the first rule or above the last rule of a case."""
    if case is None:
        return UnsupportedFormError(str(error), "sign" if error.negative else "form")
    if error.negative or digits.normalise(error.number) == "0":
        return UnsupportedFormError(f"{writer.name}: case {case!r} has no form for {value}",
                                    "sign" if error.negative else "case")
    maximum = digits.subtract(writer.rulesets[ruleset].rules[-1].base, "1")
    return OutOfRangeError(f"{writer.name}: the lexicon writes no number above {maximum}", maximum)


def _speak(writer: Writer, ruleset: str, value: str, form: SpokenForm, places: int | None, scientific: dict | None,
           decimals: str, spec: dict, word: str | None, case: str | None) -> str:
    if form is SpokenForm.DIGITS:
        return _each_digit(writer, ruleset, *_written(value), word)
    negative, whole, fraction = _split(value)
    pad = places if decimals == "fraction" and places is not None and len(fraction) > places else None
    places = writer.decimal["places"] if places is None else places
    if form is SpokenForm.ORDINAL:
        return _ordinal(writer, ruleset, negative, whole, fraction, spec)
    if scientific and (text := _exponent(writer, ruleset, negative, whole, fraction, places, decimals, word, scientific)):
        return text
    _check_maximum(writer, whole, spec.get("maximum"))
    if fraction and places <= 0 and digits.compare(whole, "1") < 0 and fraction[0] < "5":
        negative, whole, fraction = False, "0", ""
    elif fraction and places > 0 and whole == "0" and _below_quantum(fraction, places):
        first = len(fraction) - len(fraction.lstrip("0")) + 1
        whole, fraction = _round(whole, fraction, first)
        places = first
    else:
        whole, fraction = _round(whole, fraction, max(places, 0))
    if fraction and pad:
        fraction = fraction.ljust(pad, "0")
    return _plain(writer, ruleset, negative, whole, fraction, decimals, word, case)


def _check_maximum(writer: Writer, number: str, maximum: str | None) -> None:
    if maximum and digits.compare(number, maximum) > 0:
        raise OutOfRangeError(f"{writer.name}: the lexicon writes no number above {maximum}", maximum)


def _below_quantum(fraction: str, places: int) -> bool:
    """Whether 0.<fraction> is under half of the last place that ``places`` reads."""
    zeros = len(fraction) - len(fraction.lstrip("0"))
    return zeros > places or zeros == places and fraction[zeros] < "5"


def _plain(writer: Writer, ruleset: str, negative: bool, whole: str, fraction: str, decimals: str,
           word: str | None, case: str | None = None) -> str:
    if digits.normalise(whole) == "0" and not fraction:
        negative = False
    if fraction:
        ruleset = writer.decimal.get("ruleset", ruleset)
    text = writer.render(writer.decimal.get("whole_ruleset", ruleset) if fraction else ruleset, whole, negative)
    if fraction and word is None:
        raise UnsupportedFormError(f"{writer.name}: no decimal word; a number with decimals has no reading",
                                   "decimal")
    if fraction and decimals == "fraction":
        top, bottom = fraction.lstrip("0"), "1" + "0" * len(fraction)
        _check_fraction_limit(writer, whole, fraction, top)
        by_case = writer.decimal["by_case"]
        if (case or "nominative") not in by_case:
            raise UnsupportedFormError(f"{writer.name}: no case {case!r} for decimals; it has {sorted(by_case)}",
                                       "case")
        spec = by_case[case or "nominative"]
        parts = [writer.render(spec["numerator"], top), writer.render(spec[_category(writer, spec, top)], bottom)]
        if whole == "0" and spec["whole"].get("zero") == "":
            return " ".join(([writer.minus(spec["numerator"])] if negative else []) + parts)
        return " ".join([writer.render(spec["numerator"], whole, negative), spec["whole"][_category(writer, spec["whole"], whole)], *parts])
    if fraction and (place_words := writer.decimal.get("place_words")):
        if decimals == "digits":
            raise UnsupportedFormError(f"{writer.name}: no digit by digit reading of decimals", "decimal")
        if len(fraction) > len(place_words):
            raise UnsupportedFormError(f"{writer.name}: no reading of more than {len(place_words)} decimals", "decimal")
        # kk "үш бүтін жүзден он төрт" is 3.14: the word of the hundredths, then their count
        return " ".join([text, word, place_words[len(fraction) - 1], writer.render(ruleset, fraction.lstrip("0"))])
    if fraction:
        if decimals == "number":
            zeros = len(fraction) - len(fraction.lstrip("0"))
            spoken = [writer.render(ruleset, "0")] * zeros + [writer.render(ruleset, fraction[zeros:])]
        else:
            spoken = [writer.render(ruleset, d) for d in fraction]
        space = "" if writer.decimal.get("joined") else " "
        text += space + space.join([word, *spoken])
    return text


def _check_fraction_limit(writer: Writer, whole: str, fraction: str, top: str) -> None:
    """Refuse the fraction reading of more decimals than the limit allows, or of a whole part that ends in a
    word that the numerator would join."""
    limit = writer.decimal.get("fraction_limit")
    if not limit:
        return
    if len(fraction) > limit.get("places", len(fraction)):
        raise FractionRefused
    for rule in limit.get("unless", ()):
        if (re.search(rule.get("whole", ""), whole) and re.search(rule.get("numerator", ""), top)
                and digits.compare(top, rule.get("numerator_below", "1" + "0" * len(top))) < 0):
            raise FractionRefused


def _category(writer: Writer, forms: dict, number: str) -> str:
    """The key of ``forms`` for a number: ``zero`` for 0, else its plural category when ``forms`` has it, else ``other``."""
    if number == "0" and "zero" in forms:
        return "zero"
    category = writer.plural_category(number)
    return category if category in forms else "other"


def _each_digit(writer: Writer, ruleset: str, negative: bool, whole: str, fraction: str, word: str | None) -> str:
    words = [writer.render(ruleset, d) for d in whole]
    if fraction and word is None:
        raise UnsupportedFormError(f"{writer.name}: no decimal word; a number with decimals has no reading",
                                   "decimal")
    if fraction and "place_words" in writer.decimal:
        raise UnsupportedFormError(f"{writer.name}: no digit by digit reading of decimals", "decimal")
    if fraction:
        words += [word, *[writer.render(ruleset, d) for d in fraction]]
        if writer.decimal.get("joined"):
            point = len(whole) - 1
            words = [*words[:point], "".join(words[point:])]
    return " ".join(([writer.minus(ruleset)] if negative else []) + words)


def _ordinal(writer: Writer, ruleset: str, negative: bool, whole: str, fraction: str, spec: dict) -> str:
    minimum = spec.get("minimum", "0")
    _check_maximum(writer, whole, spec.get("maximum"))
    if negative and writer.rulesets[ruleset].negative is not None and not fraction:
        return writer.render(ruleset, whole, negative=True)
    if negative or fraction or digits.compare(whole, minimum) < 0:
        missing = "sign" if negative else "decimal" if fraction else "form"
        raise UnsupportedFormError(f"ordinals must be whole numbers from {minimum}", missing)
    return writer.render(ruleset, whole)


def _exponent(writer: Writer, ruleset: str, negative: bool, whole: str, fraction: str, places: int,
              decimals: str, word: str | None, spec: dict) -> str | None:
    """The reading by the ``scientific`` block ``spec``, or None when the exponent is 0."""
    figures = (whole + fraction).lstrip("0")
    if not figures:
        return None
    exponent = len(whole) - 1 if whole != "0" else -(len(fraction) - len(fraction.lstrip("0")) + 1)
    figures = figures.rstrip("0") or "0"
    places = max(places, 0)
    if len(figures) - 1 > places:
        kept = figures[:places + 1]
        if figures[places + 1] >= "5":
            kept = digits.add(kept, "1")
            if len(kept) > places + 1:
                kept, exponent = kept[:-1], exponent + 1
        figures = kept.rstrip("0") or "0"
    if exponent == 0:
        return None
    mantissa = _plain(writer, ruleset, False, figures[0], figures[1:], spec.get("mantissa", decimals), word)
    sign = writer.minus(ruleset) + " " if negative else ""
    power = writer.render(spec.get("exponent", ruleset), str(abs(exponent)))
    sign_power = writer.minus(ruleset) + " " if exponent < 0 else ""
    after = f" {spec['after']}" if spec.get("after") else ""
    return f"{sign}{mantissa} {spec['times']} {sign_power}{power}{after}"


def _late_names(writer: Writer) -> frozenset[str]:
    """The variant names of the spellings that ``spell`` adds after the rule-set variants: ar "fuel" (a bare part
    word), hr "kratko" (the cardinal exponent)."""
    scientific = writer.block.get("scientific") or {}
    return frozenset(writer.fraction.get("variant_named", {})) \
        | {name for alt in scientific.get("variants", []) for name in alt["names"]}


def _named_fraction_forms(writer: Writer, value: str) -> list[tuple[str, str]]:
    """The (name, text) pairs of ``variant_named`` for a positive fraction "n/m": ar "fuel" is the part word."""
    named = writer.fraction.get("variant_named", {})
    top, _, bottom = value.partition("/")
    if not (named and _is_digits(top) and _is_digits(bottom)):
        return []
    key = f"{digits.normalise(top)}/{digits.normalise(bottom)}"
    return [(name, text) for name, forms in named.items() for text in forms.get(key, [])]


def _fraction_variants(writer: Writer, ruleset: str, value: str) -> list[str]:
    """The ``variant_words`` of a positive fraction: the forms of the exact value ("1/2"), then the
    forms of its denominator ("/4") with ``{num}`` the spelled numerator, for a numerator below it."""
    spec = writer.fraction
    variants = spec.get("variant_words", {})
    top, _, bottom = value.partition("/")
    if not (_is_digits(top) and _is_digits(bottom)):
        return []
    top, bottom = digits.normalise(top), digits.normalise(bottom)
    forms = list(variants.get(f"{top}/{bottom}", []))
    if top != "0" and digits.compare(top, bottom) < 0:
        count = writer.render(spec.get("numerator", ruleset), top) if variants else ""
        forms += [form.replace("{num}", count) for form in variants.get(f"/{bottom}", [])]
    for by_count in spec.get("variant_by_count", []):  # bg "една единадесета" after "една единайсета"
        try:
            forms.append(_counted(writer, ruleset, {**spec, "by_count": by_count}, top, bottom))
        except NoRule:
            pass
    return forms


def _fraction(writer: Writer, ruleset: str, value: str, maximum: str | None) -> str:
    if writer.block.get("fraction", {}) is None:
        raise UnsupportedFormError(f"{writer.name}: no fraction form", "form")
    spec = writer.fraction
    top, _, bottom = value.partition("/")
    terms = top.removeprefix("-"), bottom.removeprefix("-")
    if not all(map(_is_digits, terms)):
        raise InvalidNumberError(f"{value!r} is not a fraction of two whole numbers")
    negative = top.startswith("-") != bottom.startswith("-")
    top, bottom = map(digits.normalise, terms)
    negative = negative and top != "0"
    if bottom == "0":
        raise InvalidNumberError(f"denominator is zero: {value}")
    _check_maximum(writer, top, maximum)
    _check_maximum(writer, bottom, maximum)
    whole, rest = digits.divide_whole(top, bottom)
    text = None
    if spec and spec.get("mixed") is False:
        if bottom == "1":
            raise UnsupportedFormError(f"{writer.name}: a fraction over 1 has no counted reading: {value}", "form")
        text = _counted(writer, ruleset, spec, top, bottom)
        if "mixed_for_ordinals" in spec and _reads_as_ordinal(top, bottom):
            text = _mixed_for_ordinals(writer, ruleset, spec, whole, rest, bottom)
    elif spec and bottom == "1" and spec.get("over_one") is False:
        raise UnsupportedFormError(f"{writer.name}: a fraction with the denominator 1 has no spelling: {value}", "form")
    elif spec and rest != "0" and digits.compare("2", bottom) <= 0 and digits.compare(bottom, str(spec["limit"])) <= 0:
        text = _mixed(writer, ruleset, spec, whole, rest, bottom)
    if text is None:
        text = f"{writer.render(ruleset, top)} {_ordinal_of(writer, bottom)}"
    return f"{writer.minus(ruleset)} {text}" if negative else text


def _reads_as_ordinal(top: str, bottom: str) -> bool:
    """The count and the ordinal of the denominator are one compound ordinal: the count ends above the
    place of the ordinal ("сто двадцать вторых" is the 122nd), and a ten before a unit makes none (13 is one word)."""
    return top != "0" and top.endswith("0" * len(bottom)) and not (len(bottom) == 1 and top[-2:-1] == "1")


def _mixed_for_ordinals(writer: Writer, ruleset: str, spec: dict, whole: str, rest: str, bottom: str) -> str:
    """The whole part and the rest of an improper fraction whose plain spelling is also an ordinal:
    "шесть целых и две трети", "десять с половиной", or the whole number when there is no rest."""
    words = spec["mixed_for_ordinals"]
    if rest == "0":
        return writer.render(ruleset, whole)
    if digits.multiply(rest, "2") == bottom:
        return f"{writer.render(ruleset, whole)} {words['half']}"
    count = writer.render(spec["numerator"], whole)
    noun = words["whole"]["one" if writer.plural_category(whole) == "one" else "other"]
    return f"{count} {noun} {words['joiner']} {_counted(writer, ruleset, spec, rest, bottom)}"


def _counted(writer: Writer, ruleset: str, spec: dict, top: str, bottom: str) -> str:
    """The numerator and the word of the denominator: a named word, the reading of the ``ruleset``
    when the spec names one, else a one-word ordinal or the ``denominator`` text. A named word, an
    ordinal and a ``ruleset`` reading take the plural ending after a numerator other than 1."""
    if (word := spec.get("words", {}).get(f"{top}/{bottom}")) is not None:  # bn "আধা" is 1/2
        return word
    whole, rest = digits.divide_whole(top, bottom)
    if whole != "0" and (text := _mixed_words(writer, ruleset, whole, rest, bottom)):
        return text
    count = writer.render(spec.get("numerator_by_denominator", {}).get(bottom) or spec.get("numerator", ruleset), top)
    single = spec.get("single", "")
    if bottom not in spec["named"] and "by_count" in spec:  # the case of the part follows the numerator (pl, cs)
        rule = next(rule for rule in spec["by_count"] if re.fullmatch(rule["count"], top))
        word = _capital(spec, writer.render(rule["ruleset"], bottom))
        return word if rule.get("bare") else f"{count} {word}"  # ar "ثلثان": the dual holds the count
    if bottom not in spec["named"] and "ruleset" in spec:
        word = writer.render(spec["ruleset"], bottom)
        if "{denominator}" in spec.get("denominator", ""):  # tr "üçte iki": the part in the locative, then the count
            return spec["denominator"].replace("{denominator}", word).replace("{numerator}", count)
        if top == "1" and single.startswith("{denominator} "):  # the count after the part: eu "heren bat"
            return single.replace("{denominator}", word)
        if top != "1" and " " in word and "{numerator}" in spec.get("denominator", ""):  # eu "hamahiru zati berrogeita zazpi"
            return spec["denominator"].replace("{numerator}", count).replace("{cardinal}", writer.render(ruleset, bottom))
        one = top == "1" or writer.plural_category(top) == "one"
        return f"{count} {_capital(spec, word if one else _plural(word, spec['plural']))}"
    if top == "1" and bottom in spec["named"] and single.startswith("{denominator} "):
        return single.replace("{denominator}", spec["named"][bottom])
    word = spec["named"].get(bottom)
    if word is None and spec.get("ordinal", True):
        word = _ordinal_of(writer, bottom)
    if word is None or " " in word:  # bn "দশ ভাগের ছয় ভাগ": no ordinal names the part
        word = spec["denominator"].replace("{cardinal}", writer.render(ruleset, bottom))
        if "{numerator}" in word:  # a template that places the numerator itself: "trei pe douăzeci și cinci"
            return word.replace("{numerator}", writer.render(ruleset, top))
    elif top != "1":
        word = _plural(word, spec["plural"])
    return f"{count}{spec.get('joiner', ' ')}{_capital(spec, word)}"


def _capital(spec: dict, word: str) -> str:
    return word[:1].upper() + word[1:] if spec.get("capitalise") else word


def _plural(word: str, plural: str | dict) -> str:
    """A string is a suffix; a map replaces the first matching ending ("o" to "i": "terzo", "terzi")."""
    if isinstance(plural, str):
        return word + plural
    end = next((end for end in plural if word.endswith(end)), "")
    return word[:len(word) - len(end)] + plural.get(end, "")


def _ordinal_of(writer: Writer, number: str) -> str:
    if "ordinal" not in writer.forms:
        raise UnsupportedFormError(f"{writer.name}: no fraction form", "form")
    return writer.render(writer.variants(SpokenForm.ORDINAL, None, None)[0]["ruleset"], number)


def _mixed(writer: Writer, ruleset: str, spec: dict, whole: str, numerator: str, denominator: str) -> str | None:
    lead = [writer.render(ruleset, whole)] if whole != "0" else []
    if lead and denominator in spec.get("mixed_named", {}):
        return " ".join([*lead, spec["mixed_named"][denominator]])
    if lead and "mixed_named" in spec:
        return None  # the mixed forms are the ones that ``mixed_named`` lists
    blocked = spec.get("mixed_words_not_after", {}).get(f"{numerator}/{denominator}")
    if denominator in spec["named"] and not (lead and blocked and re.fullmatch(blocked, whole)):
        word = spec["named"][denominator]
        if numerator != "1":
            plural = spec.get("plural", {})
            if isinstance(plural, dict) and not any(word.endswith(end) for end in plural):
                return None  # no plural of the named word: the count and the ordinal
            word = f"{writer.render(ruleset, numerator)} {_plural(word, plural)}"
        return " ".join([*lead, word])
    word = spec["denominator"].replace("{cardinal}", writer.render(ruleset, denominator))
    if numerator == "1" and not lead:
        return spec["single"].replace("{denominator}", word)
    return " ".join([*lead, writer.render(ruleset, numerator), word])


def as_fraction(value: str) -> str:
    """A decimal digit string as the fraction in lowest terms: "0.75" is "3/4".
    A whole number and a fraction stay as they are."""
    if "/" in value:
        return value
    negative, whole, fraction = _split(value)
    if not fraction:
        return value
    top, bottom = digits.normalise(whole + fraction), "1" + "0" * len(fraction)
    divisor = digits.gcd(top, bottom)
    top, bottom = digits.divide_whole(top, divisor)[0], digits.divide_whole(bottom, divisor)[0]
    return f"{'-' if negative else ''}{top}/{bottom}"
