"""Load a language's number words from its JSON file.

The file format is specified in docs/lexicon-format.md and by
lexicon.schema.json. Every file names the one ``format_version`` that the
loader reads. The loader refuses a file with another version, and a key
that it does not read, by name.

Each entry names a word, its role and its value, with the facts the form
shows (gender, plural, ambiguous) and the source of the rule. Each setting
and word list is an object with its value and its source. A file may name a
base file in "extends"; its settings and lists then replace those of the
base, and an entry replaces the base entry with the same word and role.

A language that inflects its numbers lists, in "inflection", classes of
suffixes, and gives an entry "stems": each stem joins each suffix of its
classes into one more form of the entry ("kahde" and "lle" make "kahdelle").
A class may mark its forms as ordinal or as naming the parts of a fraction
("fraction_case": "üç" and "te" make "üçte", as in "üçte bir").
"""
import hashlib
import json
import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from enum import Enum
from functools import cache, cached_property
from pathlib import Path

from numtag.mention import Scale
from numtag.tokenize import COMPOUND_MARK, SUFFIX_MARK, Script, Token, fold

_HERE = Path(__file__).parent

FORMAT_VERSION = 40
# The verdicts of a context cue.
CUE_VERDICTS = ("number", "word", "homograph")
# The cue classes that need no word list.
BUILTIN_CLASSES = ("@number", "@article", "@ordinal", "@end")


class UnsupportedLanguageError(ValueError):
    """No lexicon reads the language. A caller can tell it apart from a bad
    ``scale``, which raises a plain ``ValueError``."""


class Joiner(str, Enum):
    """Where the joiner word ("e", "and") may go between two parts."""
    REQUIRED = "required"
    OPTIONAL = "optional"
    NEVER = "never"


class TensOrder(str, Enum):
    """The order of a ten and a unit: "twenty-one", "einundzwanzig" and
    "خمسة وعشرون", or both ("tjueen" and "enogtjue")."""
    TEN_UNIT = "ten_unit"
    UNIT_TEN = "unit_ten"
    BOTH = "both"


# Roles whose value is a digit string; a "fraction" word has a fraction
# ("3/2"). A "teen" adds ten to the unit before it ("yksi" "toista", "ثلاثة
# عشر"); a "value_word" is a whole number on its own, also one that is not
# whole ("puolitoista" is 3/2); a unit-and-half word is its value and a half
# ("δυόμισι"); a "rational" word is a number that is no whole number
# ("полтора" is 3/2); a "teen_suffix" adds its value to the unit before it
# ("dua belas" is 12); an "article_collective" is a collective that only the
# article counts ("a couple", never "one couple"); a "prefix_addend" adds its
# signed fraction to the number below a hundred after it ("साढ़े तीन" is 7/2).
VALUE_ROLES = ("unit", "ten", "hundred", "collective", "article_collective", "denominator", "ordinal", "fraction",
               "teen", "decimal_zero", "value_word", "unit_and_half", "rational", "teen_suffix", "prefix_addend", "ablative_denominator")
# Roles whose value is a power of ten. A "ten_multiplier" counts tens
# ("kaksi" "kymmentä" is 20), as a hundred multiplier counts hundreds.
SCALE_ROLES = ("hundred_multiplier", "scale_numeral", "scale_noun", "ten_multiplier")
# Roles of the words that count a quantity of ten's powers or of things.
AMOUNT_ROLES = SCALE_ROLES + ("collective",)
# Roles of the words a cardinal is made of.
CARDINAL_ROLES = ("unit", "ten", "hundred", "teen") + SCALE_ROLES
# Roles of the parts of a compound number word where the lexicon splits by
# role: a fraction noun or a collective is no part.
COMPOUND_ROLES = ("unit", "ten", "hundred", "ordinal", "ordinal_scale", "half", "rational") + SCALE_ROLES
# Roles with no value: a part of a word that makes the cardinal before it an
# ordinal ("ventitre|esimo", "bi|garren"), a word or part that makes the
# cardinal after it an ordinal ("ke|dua", "ke-2"), and a part that makes the
# cardinal after it a denominator ("se|per|enam belas").
MARK_ROLES = ("ordinal_ending", "ordinal_prefix", "denominator_prefix")


@dataclass(frozen=True)
class Cue:
    """A neighbour that decides a word: ``prev`` holds the words that may
    stand right before it and ``next`` the words right after it, as literal
    folded words or built-in ``@`` classes. A ``next`` item may also be a pair
    (members, word): one or more members, then the word. None matches any word.
    A ``starts`` cue decides the word only where it starts a longer number,
    and the other cues only a lone word."""
    prev: frozenset[str] | None
    next: frozenset | None
    then: str
    starts: bool = False


@dataclass(frozen=True)
class Entry:
    """One reading of a word."""
    role: str
    value: str = ""
    exponent: int = 0
    gender: str | None = None
    plural: bool = False
    # The word has a common meaning that is no number ("segundo", "quarto").
    ambiguous: bool = False
    # A cardinal may follow the collective after the joiner ("four score and seven").
    addend: bool = False
    # The form stands only before the rest of the number ("cento e um",
    # "пол" in "полмиллиона").
    bound: bool = False
    # A scale word with its count in the form: the dual "ألفان" is 2 x 10^3.
    count: str = ""
    # A plural multiplier that a count takes, in words or in digits below a
    # thousand ("מאות" in "שלוש מאות" and "3 מאות").
    counted: bool = False
    # A denominator that stands alone as this numerator over it ("ربع" is 1/4).
    numerator: str = ""
    # A denominator with one form for every numerator ("سوم" in "دو سوم").
    invariant: bool = False
    # The cardinal word that a denominator ends in when its last word takes
    # a suffix: eu "hamarren" is the cardinal "hamar" with -(r)en, so
    # "hogeita hamarren" is the denominator 30.
    cardinal: str = ""
    # A denominator that also names one part alone, with no count, no
    # article and no one after it, at the score of a homograph: eu
    # "laurden" is 1/4, and also starts the compound "final laurden".
    weak_alone: bool = False
    # The power of ten differs between the long and the short scale ("bilião").
    scale_dependent: bool = False
    # The word names a place in a sequence ("viides", "beşinci"): a number
    # whose last word is ordinal is an ordinal.
    ordinal: bool = False
    # A case ending or a suffix closes the number ("beşte", "ötöt"): no
    # word of the number follows the form.
    final: bool = False
    # No number word and no joiner before the form joins it (kab "lxemsa", an hour noun).
    initial: bool = False
    # A ten that takes a unit after it although it is not a round ten from
    # twenty up ("on beş", "tizenöt").
    takes_unit: bool = False
    # A ten that takes only these units after it, past the joiner: the old
    # spelling "diez y seis" is 16, and "diez y uno" is no number.
    takes_units: frozenset[str] = frozenset()
    # The grammatical cases the form stands in. Every word of a cardinal
    # declines, so a ten with no nominative form takes only a unit that
    # shares a case with it: Russian "двадцати девяти" is 29, and
    # "без двадцати девять" is 20 and 9. A ten with a nominative form takes
    # any unit: the animate accusative "двадцать одного" is 21.
    case: frozenset[str] = frozenset()
    # A case form that names the parts when a count follows it: Turkish
    # "üçte bir" is one third.
    fraction_case: bool = False
    # A teen that also follows the ordinal form of its unit ("yhdes"
    # "toista" is 11th; Estonian "teine" "teist" is no number).
    ordinal_unit: bool = False
    # The cardinal word of an ordinal scale word names a number by itself
    # ("tausend", "honderd"), not only after a count ("thousand").
    alone: bool = False
    # A ten that takes a number from ten to nineteen after it, as well as a
    # unit: "soixante-dix" is 70, "hogeita hamar" is 30.
    teens: bool = False
    # The word is read only as a piece of a longer word that the tokenizer
    # splits ("vent" in "ventuno", "se" in "seratus").
    part: bool = False
    # An ordinal read only after an ordinal article ("a noua", not "noua
    # clădire").
    after_article: bool = False
    # An ordinal ending that is also a word of its own after the cardinal: ko "백두 번째" is the 102nd.
    spaced: bool = False
    # A word with a common meaning that ends a phrase, as an adjective after
    # its noun ("un manteau neuf"): weak when no word follows it.
    weak_at_end: bool = False
    # With weak_at_end: a joiner that a number follows does not end the
    # clause ("hat és hét" lists two numbers). An adjective goes before
    # "et deux chapeaux", so fr "neuf" leaves it out.
    joined_count: bool = False
    # An ordinal that is never the last word of a longer ordinal: French
    # "premier" and "second" ("vingt et unième", "vingt-deuxième"),
    # Italian "secondo" ("ventiduesimo"). Only a hyphen joins it to a
    # number before it: ICU 78 wrote the Catalan 22nd "vint-i-segon".
    standalone: bool = False
    # vi "năm" (5, also "year"): a ``bound`` unit that also stands before a decimal marker, and after a joiner in a number.
    before_decimals: bool = False
    # A ``bound`` unit that is also a number alone where a cue of ``context`` says so, after an ordinal particle, and
    # after a joiner in a number.
    cued: bool = False
    # vi "tư" (4): a ``bound`` unit that stands only for the place below the word before it: "bốn tư" 44, "trăm tư" 140.
    next_place: bool = False
    # vi "một" (1): right after a hundred or a scale word it starts a new number: "mười triệu một tháng" is 10^7 and 1.
    needs_joiner: bool = False
    # The cues of the words around a lone word, in order: the first that
    # matches decides it ("segundo o relatório" is no number).
    context: tuple[Cue, ...] = ()


@dataclass(frozen=True)
class Lexicon:
    lang: str
    scale: Scale
    group_mark: str
    decimal_mark: str
    # Digits may also be grouped by a space ("1 000 000").
    space_groups: bool
    plural_scale_needs_count: bool
    scale_noun_agrees: bool
    joiner_tens_units: Joiner
    joiner_after_hundred: Joiner
    joiner_between_groups: Joiner
    # "mil e quinhentos": a round hundred may follow the joiner after a thousand.
    joiner_before_round_hundred: bool
    # "mil e duzentos": the joiner before a last group below a hundred or a
    # round hundred; where it is required, "mil duzentos" is two numbers.
    joiner_before_last_group: Joiner
    # "dois milhões, duzentos e trinta e seis mil": a comma may follow a
    # scale word between two classes of one number.
    comma_between_classes: bool
    # "every_word": "vigésimo primeiro"; "last_word": "twenty-first".
    ordinal_style: str
    tens_order: TensOrder
    # The joiner between a unit and the ten after it ("und" in "einundzwanzig").
    joiner_unit_ten: Joiner
    # A unit before the ten is one written word with it: "zwei und vierzig" is two numbers.
    unit_ten_one_word: bool
    # A count of one before an ordinal scale word makes a fraction ("um milésimo").
    one_before_ordinal_scale_is_fraction: bool
    scale_ordinal_after_count: bool
    # Ordinal values that stay ordinals before a part noun (hi "दूसरा भाग").
    part_noun_skips_ordinals: frozenset[str]
    # The joiner before an ordinal word stands where it stands before the
    # cardinal word in that place, and none before a scale ordinal: "tjue og
    # tredje" is 20 and 3rd, "hundre og femte" is 105th.
    ordinal_joiner_by_place: bool
    # A unit ordinal after "ten" adds to it ("ten fifth" is 15th); where the
    # teen ordinals are words of their own, it does not ("zehn dritte").
    ten_joins_unit_ordinal: bool
    # A hundred word after a group of a hundred or more starts the next group
    # ("tusind hundrede" is 1100), as the hundred word names 100 alone.
    bare_hundred_after_scale: bool
    # A hundred or ten multiplier after a group of thousands starts the next
    # group and counts no group ("bin yüz" is 1100, not 100000).
    small_multiplier_starts_group: bool
    # A hundred multiplier takes no count of a thousand or more ("dvou
    # tisíc sta" is 2100).
    hundred_counts_below_thousand: bool
    # A scale word stands before its count: sw "elfu tano" is 5000.
    scale_before_count: bool
    # Number words written together as one word ("zweihundert",
    # "kaksikymmentäviisi"): the tokenizer splits the word into the chain of
    # number words it is made of.
    compound_words: bool
    # Two parts of a compound share a doubled letter ("ettusen" is "ett" and "tusen").
    compound_shared_letter: bool
    # A word that holds a character of ``word_chars`` and whose pieces are all
    # number words reads as those words.
    compound_at_word_chars: bool
    # A part word after zero is a fraction of value 0.
    zero_counts_parts: bool
    # A second decimal mark, read where one or two digits follow it and a
    # scale word, a percent or a currency sign marks the number ("55,5 مليار").
    alternative_decimal_mark: str
    # A period after digits makes an ordinal ("am 3. Mai") when a cue shows
    # it: a word before the digits ("zum 1000. Mal"), with
    # period_ordinal_lowercase any lower-case word after it ("17. mai"), or
    # a number of at most period_ordinal_free_digits digits.
    period_ordinals: bool
    period_ordinal_lowercase: bool
    # A number of at most this many digits needs no cue ("3. Platz").
    period_ordinal_free_digits: int
    # The marks that may stand between digits and an ordinal suffix ("." in "1.º").
    ordinal_suffix_marks: frozenset[str]
    readings: dict[str, tuple[Entry, ...]]
    joiners: frozenset[str]
    decimal_markers: frozenset[str]
    # "цяло" in "две цяло и пет десети": a decimal marker that names the whole part.
    whole_markers: frozenset[str]
    # "deux unités et quinze centièmes": a word that joins a whole number to a decimal fraction only.
    decimal_unit_words: frozenset[str]
    # "unitate" in "hogeita lau unitate eta bost hamarren": a noun that ends the whole part before a fraction.
    whole_part_nouns: frozenset[str]
    minus_words: frozenset[str]
    minus_idioms: tuple[tuple[str, ...], ...]
    # A minus word that is also a noun: a sign only where the number is the whole text.
    minus_alone: frozenset[str]
    # Clitic prefixes that are the definite article, not a preposition.
    article_prefixes: frozenset[str]
    # "per cent" in "vint per cent": a phrase whose last word is a number
    # word but names the percent sign after a number.
    percent_phrases: tuple[tuple[str, ...], ...]
    # "ни" in "ни одного": a particle that makes the word for one after it
    # a negative pronoun, "not a single".
    negative_particles: frozenset[str]
    # "número" in "o número um": a noun that names a number, so the article
    # word after it is the number.
    number_nouns: frozenset[str]
    # fa "سه شنبه" (Tuesday): a name whose first word is a number word, and
    # that names no number.
    number_names: tuple[tuple[str, ...], ...]
    # vi "tư liệu" (documents), "triệu phú" (millionaire): a name whose first word ends no number of several words.
    names_after_number: tuple[tuple[str, ...], ...]
    # vi "tư thế" (posture): the same, but not after a ten word: "hai tư thế" is 2, and "hai mươi tư bản" is 24 copies.
    names_after_unit: tuple[tuple[str, ...], ...]
    # vi "nhân viên" (employee): "hai tư nhân viên" is 24 employees, and does not hold the name "tư nhân".
    nouns_after_number: tuple[tuple[str, ...], ...]
    # The words after which the short form stays sure: vi "một triệu hai mỗi tháng". Before another word it is not
    # sure, because "một triệu hai vé" is also a million for two tickets. Empty: the short form is always sure.
    after_short_form: frozenset[str]
    # Words as written that are ordinals where they stand alone and counts
    # inside a longer number (he "השני").
    lone_ordinals: frozenset[str]
    articles: frozenset[str]
    of_words: frozenset[str]
    denominator_particles: frozenset[str]
    # "um terço de dúzia": the word between a fraction and a collective.
    fraction_of_words: frozenset[str]
    # "milhar" in "duas dezenas de milhar": a singular noun that names a class.
    class_nouns: frozenset[str]
    # "quilo" in "meio quilo": a unit that a half before it halves.
    half_units: frozenset[str]
    # "dez" in "3 dez. 2025": a word that a period makes an abbreviation.
    abbreviations: frozenset[str]
    # "." in ".5": a mark that makes the digits after it decimals.
    lone_decimal_marks: frozenset[str]
    # "einhalb" in "zweieinhalb": a word that adds a half to the number before it.
    and_a_half: frozenset[str]
    range_cues: frozenset[str]
    # "yüzde" in "yüzde yüz": a percent word before the number, which then is the amount, never a homograph.
    percent_before: frozenset[str]
    # "birkaç" in "birkaç on bin": a vague word whose count after it is part of the vague quantity.
    vague_before_count: frozenset[str]
    # "binlerce" in "yüz binlerce": a vague word whose count before it is part of the vague quantity.
    vague_after_count: frozenset[str]
    # "on" in "on binlerce": the first word of a count that a vague word takes.
    vague_count: frozenset[str]
    # "zum" in "zum 1000. Mal": a word before digits that makes their period an ordinal mark.
    period_ordinal_before: frozenset[str]
    # "ein" in "Er lud mich ein.": an article that alone at the end of a
    # clause is no numeral.
    article_needs_noun: frozenset[str]
    # "do" in "um quinto do bolo": a word after an article and a word that is
    # both a denominator and an ordinal that keeps the fraction. Any other
    # word there makes the ordinal ("um quinto andar"). Empty: always the
    # fraction.
    partitives: frozenset[str]
    # "parte" in "a décima parte": a noun that makes the ordinal before it a
    # fraction.
    part_nouns: frozenset[str]
    # "hét" in "öt hét" (five weeks): a number word that, right after a sure
    # cardinal, is the noun that the cardinal counts.
    nouns_after_count: frozenset[str]
    ordinal_suffixes: dict[str, str | None] = field(default_factory=dict)
    # fr "er": a suffix that follows only these digit strings ("1er", no "3er").
    ordinal_suffix_after: dict[str, frozenset[str]] = field(default_factory=dict)
    # fr "d": a suffix that reads only as written ("2d", no "2D").
    ordinal_suffix_cased: dict[str, str] = field(default_factory=dict)
    # The letters I and İ are two letters with the lower-case forms ı and i.
    dotted_i: bool = False
    # A denominator after a numerator above one takes its plural form
    # ("dois terços"); False where it keeps one form ("két harmad").
    fraction_agreement: bool = True
    # "tuhat yksi kolmasosaa" is 1001/3: a count of zero or of a thousand or more counts the parts.
    whole_count_before_part: bool = False
    # With fraction_agreement: a count that ends in one but not in eleven takes
    # the singular part word ("двадцать одна вторая").
    fraction_one_ending_is_singular: bool = False
    # A plural ordinal that the count and the ordinal word compose stays the
    # ordinal, not the fraction ("двадцать третьих" is the 23rd, "десять третьих" is 10/3).
    ordinal_composes_by_place: bool = False
    # A count below a thousand that a space sets apart from a part word is its numerator, not a part
    # of one ordinal (fy "trije hûndertste" is 3/100, "trijehûndertste" 300th).
    spaced_count_names_parts: bool = False
    # After a decimal marker a numerator and a power-of-ten denominator
    # give the decimals ("öt egész két tized" is 5.2).
    decimal_fraction: bool = False
    # A count glued to the part word of a hundred or more multiplies it, as
    # it multiplies the scale word ("kétszázad" is 1/200, as "kétszáz" is 200).
    glued_denominators: bool = False
    # With glued_denominators: the count of ten, a hundred or a thousand stands apart from the part word
    # ("dez milésimas" is 1/10000).
    spaced_denominator_counts: bool = False
    # The glued part word with no number before it is one part of the
    # product ("háromszázad" is 1/300); False where it names no number.
    glued_denominator_alone: bool = False
    # The lone reading has a second meaning, the count of parts, and has the
    # score of a homograph ("háromszázad másodperc" as 3/100).
    glued_denominator_alone_ambiguous: bool = False
    # A period right after a digit string makes it an ordinal when a
    # lower-case word or a digit follows ("a 2. emelet").
    dot_ordinal: bool = False
    # Marks that glue a case ending to a digit string ("5-öt", "5'te").
    digit_suffix_marks: frozenset[str] = frozenset()
    # Month names before which the period after digits ends the year of a
    # date, not an ordinal ("2008. február").
    date_months: frozenset[str] = frozenset()
    # Every form an entry lists as having a common meaning that is no
    # number, also a number written as one word ("üksteist", each other).
    ambiguous_words: frozenset[str] = frozenset()
    # "um" in "um 14.30": a word before an hour and minutes written with a
    # point, which then read as a time and no number.
    clock_before: frozenset[str] = frozenset()
    # "Uhr" in "14.30 Uhr": the same, as a word after them.
    clock_after: frozenset[str] = frozenset()
    # "kl" in "kl. 14.30": a clock word that is an abbreviation, so its period
    # joins it to the digits after it. It is also a clock_before word.
    clock_abbreviation: frozenset[str] = frozenset()
    # Spanish: an hour and minutes with a point are a decimal unless a clock
    # word stands beside them; elsewhere only an hour of "0" is.
    point_decimal: bool = False
    # A word between a numerator and a denominator cardinal, as "a/b" is
    # read aloud: eu "zati" in "hiru zati lau" (3/4).
    # An item may hold several words (ar "أجزاء من").
    fraction_over: tuple[tuple[str, ...], ...] = ()
    # A phrase that stands for the numerator itself, before the denominator
    # cardinal: ar "جزء من" is one part of it, "جزءان من" two parts.
    fraction_over_one: tuple[tuple[str, ...], ...] = ()
    fraction_over_two: tuple[tuple[str, ...], ...] = ()
    # Denominator first: bn "ভাগের" after the denominator cardinal and "ভাগ"
    # after the numerator, "তিন ভাগের দুই ভাগ" (2/3); "শতকরা" stands for a
    # denominator of 100 before the numerator, "শতকরা দশ ভাগ" (10/100).
    # A parts-of entry may hold several words (hi "भागों में से").
    fraction_parts_of: tuple[tuple[str, ...], ...] = ()
    fraction_part: frozenset[str] = frozenset()
    fraction_per_hundred: frozenset[str] = frozenset()
    # "wis" in "wis sin": a word that makes the cardinal after it an ordinal.
    ordinal_particles: frozenset[str] = frozenset()
    # "mwaka" in "mwaka wa 1984": after it and an ordinal particle, a number of four digits or more names a year.
    year_nouns: frozenset[str] = frozenset()
    # Values whose ordinal has a bound form for compounds: in ar "الحادي
    # عشر" is the 11th, so "الأول" (1st) starts no compound.
    bound_ordinal_values: frozenset[str] = frozenset()
    # A half after any scale word is half of that scale ("אלף וחצי" is 1500).
    half_of_scale: bool = False
    # A half right before a number names the half hour before that hour:
    # German "halb drei" is 2:30, so the half is no number of its own.
    clock_half: bool = False
    # "dois e meio": numbers_to_digits writes the counts of a fraction in digits and keeps its fraction words.
    fraction_words_kept: bool = False
    # "Uhr" in "13.30 Uhr": a word after a time of day that numbers_to_digits writes with a colon.
    clock_colon_after: tuple[str, ...] = ()
    # "e media" after "ás cinco": a word or phrase that names the half hour, which numbers_to_digits keeps.
    half_hour: tuple[str, ...] = ()
    script: Script = Script()
    # "petindvajset", "pětadvacet": a unit, then the joiner as this policy
    # says, then a round ten, all parts of one compound word.
    inverted_tens: Joiner | None = None
    # A compound number word splits only into words with a role inside a
    # cardinal or an ordinal, and the joiners ("petin|dvajset" is no split).
    compound_parts_by_role: bool = False
    # The suffixes that make a denominator of a cardinal in one word (es "avos" in "treintaidosavos"), and the
    # letters that stand for the joiner inside that word ("i" for "y").
    denominator_suffixes: frozenset[str] = frozenset()
    denominator_suffix_joiner: str = ""
    # zh "三分之一": a particle between the denominator before it and the numerator after it.
    denominator_first_particles: tuple[str, ...] = ()
    # "дюжина яиц": a singular collective or fraction noun alone counts one.
    bare_noun_counts_one: bool = False
    # "две целых пять десятых": after a decimal marker, a fraction whose
    # denominator is a power of ten gives the decimals.
    decimal_fractions: bool = False
    # "две цяло и пет": the joiner after a decimal marker.
    joiner_after_decimal_marker: Joiner = Joiner.NEVER
    # ko "삼점일사" is 3.14, and "십 점 이십 점" is two scores: the decimal marker reads only inside a word.
    decimal_marker_glued: bool = False
    # Marks that join letters into one word ("п'ять").
    word_apostrophes: frozenset[str] = frozenset()
    # Where the joiner may go before a half or a fraction after a whole
    # ("dua setengah", "tiga dua-pertiga", "two and a half").
    joiner_before_half: Joiner = Joiner.REQUIRED
    # The joiner between two groups stands only between a thousand and a one
    # ("mil y una"); before any other group, the parts are two numbers.
    joiner_thousand_one_only: bool = False
    # Where joiner_thousand_one_only holds, the joiner also stands between
    # the thousands and a group of hundreds ("mil y quinientos"), except
    # after a range cue, where it joins the two limits.
    joiner_thousand_hundreds: bool = False
    # The joiner stands between a hundred word with no count and a one that
    # starts no longer number, whatever joiner_after_hundred says: fr "cent
    # et un" is 101, "deux cent et un" is two numbers, and "cent et un
    # million" is 100 and a million.
    joiner_after_hundred_one: bool = False
    # The joiner and a one, glued to a hundred word or to a thousand word and
    # closing the word, are part of the number whatever the joiner_* settings
    # say: de "hundertundeinen" is 101. With spaces they follow those settings.
    joiner_glued_one: bool = False
    half_unit_hyphen: bool = False
    # A percent phrase names the percent sign with no number before it too:
    # "tanto por ciento" holds no 100.
    percent_phrase_is_no_number: bool = False
    # A plural part word that is also a plural ordinal form takes no count
    # in digits: "3 пятых класса" is three fifth-grade classes, and a
    # fraction in digits is written "3/5".
    ordinal_form_part_takes_no_digits: bool = False
    # A part word after the joiner takes an article: "six and a quarter",
    # never "six and quarter" ("forty and eighth" is 40 and 8th).
    part_after_joiner_needs_article: bool = False
    # Number words of several words, as tuples of their words ("quatre-vingts").
    phrases: frozenset[tuple[str, ...]] = frozenset()
    # "de" in "douăzeci de mii": a word between a count and its scale word.
    count_of: frozenset[str] = frozenset()
    # "bat" in "milioi bat": a word after a noun that counts one of it.
    one_after_noun: frozenset[str] = frozenset()
    # "nekoliko" in "nekoliko milijuna ljudi": a word of vague quantity. Right
    # before a scale word it takes the place of a count, so the scale word
    # names no number. Entries of the role "vague_quantifier" fill the map: the
    # folded words of each phrase, and whether the phrase is also an ordinary
    # noun or adverb.
    vague_quantifiers: dict[tuple[str, ...], bool] = field(default_factory=dict)
    # "how" in "how many": the folded words that, right before a vague phrase,
    # make it no vague quantity.
    vague_not_after: dict[tuple[str, ...], frozenset[str]] = field(default_factory=dict)
    # "duona" in "duona miliono": the phrases that take the place of a count, as
    # every vague phrase does, but state an exact part, so they are no result.
    vague_silent: frozenset[tuple[str, ...]] = frozenset()
    # "of" in "thousands of millions": a word that joins a plural scale word to
    # the scale word that it counts.
    vague_of: frozenset[str] = frozenset()
    # "je" in "nekoliko je tisuća": a clitic that may stand between a vague
    # quantifier and the scale word.
    vague_clitics: frozenset[str] = frozenset()
    # "nekoliko" in "nekoliko sto tisuća": a vague word that counts the hundred after it.
    vague_hundred_counters: frozenset[str] = frozenset()
    # "od" in "od pet tisuća trećina": after it in a clause, a thousands count takes no part word.
    partitive_cues: frozenset[str] = frozenset()
    # "a" in "a noua": the word before an ordinal that needs an article.
    ordinal_articles: frozenset[str] = frozenset()
    # The article follows its noun ("etxe bat"), so it is weak after a word.
    article_after_noun: bool = False
    # A fraction word after a scale word takes a part of it ("milioi erdi
    # bat" is 500000, "hiru milioi laurden" 750000).
    fraction_after_scale: bool = False
    # A fraction below one, with its own count, glued to the whole number
    # before it adds to it ("zweieinviertel" is 2.25).
    part_glued_to_whole: bool = False
    # A fraction before "de" and a scale noun takes that part of it ("um
    # quarto de milhão" is 250000, "a quarter of a million" the same).
    fraction_of_scale: bool = False
    # Words written in several parts ("dètz-e-sèt", "bint'i un"): the
    # tokenizer reads each as one token.
    compounds: frozenset[str] = frozenset()
    # A script with no space between words (zh, ja): the tokenizer cuts each
    # run of letters at the number words and ``unspaced_words``, longest first.
    word_spaces: bool = True
    unspaced_words: frozenset[str] = frozenset()
    # The cues of each ``unspaced_cued_word``; a "number" cue keeps the word
    # from being cut whole ("周三" in "每周三次").
    unspaced_cues: dict[str, tuple[Cue, ...]] = field(default_factory=dict)
    # Number words that read alone only after a "number" cue of
    # ``unspaced_cues`` ("百" in "百余人", not in "百姓").
    cued_numbers: frozenset[str] = frozenset()
    # ko "3만" is 30000: the scale words that digits take with no space, and the words that start with one
    # and are no scale word ("5조각" is five pieces).
    digit_scale_words: frozenset[str] = frozenset()
    digit_scale_exceptions: frozenset[str] = frozenset()
    # ko "구조" is 9 x 10^12 and "rescue": the cues of a number in one word that is also a common word.
    homograph_cues: dict[str, tuple[Cue, ...]] = field(default_factory=dict)
    # ko "백만이" is 1000002, and "a million" with a particle: the same cues by the end of the last word of a number.
    homograph_endings: dict[str, tuple[Cue, ...]] = field(default_factory=dict)
    # zh "一百零五": the joiner stands where a place is skipped, so "一百五"
    # is no 105.
    joiner_marks_gap: bool = False
    # zh "一百五" is 150: a lone digit after a place word of 100 or more
    # takes the next lower place.
    last_place_abbreviated: bool = False
    # "século" in "século XIX": a noun that marks a place in a series, so
    # the Roman numeral beside it is an ordinal.
    roman_series_nouns: frozenset[str] = frozenset()
    # "rei" in "o rei Luís I": a regnal title before a name.
    roman_titles: frozenset[str] = frozenset()
    # "CD", "MIX": a Roman numeral that is also a word or a common
    # abbreviation, which reads only after a strong cue.
    roman_words: frozenset[str] = frozenset()
    # pt "vi": a word only in lower case, so "Felipe VI" reads like any numeral.
    roman_lower_words: frozenset[str] = frozenset()
    # "I" is a pronoun: a series noun before a single letter or a numeral
    # that is also a word counts only in title case ("Part I", not "the
    # part I like").
    roman_pronoun_letters: bool = False
    # A title-case word before a numeral is a cue ("Luís XIV"), unless the
    # language writes every noun in title case ("Größe XIV").
    roman_title_case_cue: bool = True
    # An ordinal suffix of the language in lower case glued to an upper-case
    # numeral makes it an ordinal ("XIXe", "Ier").
    roman_ordinal_suffix: bool = False
    # fr-CH "’": other characters that group digits as group_mark does ("1’234").
    group_mark_forms: str = ""
    # "indian": a group of three digits, then groups of two ("1,00,000").
    digit_grouping: str = "thousands"
    # The largest scale whose cardinal counts a larger scale word: hi 5, so
    # "एक लाख खरब" is 10^5 x 10^11.
    cardinal_count_top: int = 3

    def definite(self, token: Token) -> bool:
        """True when the word has the article: read off as a prefix, or the first letters of a number word
        whose rest is a number word ("الأربعون", while the hamza-less "الف" is a word of its own)."""
        return token.prefix in self.article_prefixes or any(
            token.norm.startswith(p) and token.norm[len(p):] in self.readings for p in self.article_prefixes)

    def ordinal_suffix_fits(self, suffix: str, digits: str) -> bool:
        """True when ``suffix`` is an ordinal suffix of the language that may
        follow the digit string ``digits``: fr "er" follows only "1" ("1er",
        no "3er"), and "d" follows "2" only in lower case ("2d", no "2D")."""
        key = fold(suffix)
        if key not in self.ordinal_suffixes:
            return False
        if key in self.ordinal_suffix_cased and suffix != self.ordinal_suffix_cased[key]:
            return False
        return key not in self.ordinal_suffix_after or digits in self.ordinal_suffix_after[key]

    def cue(self, entries, before: Token | None, after: Token | None, starts: bool = False) -> str | None:
        """The verdict of the first cue of ``entries`` that the words around a
        lone word match ("number", "word" or "homograph"), or None. With
        ``starts``, only the cues of a word that starts a longer number."""
        return self.verdict((cue for entry in entries for cue in entry.context if cue.starts == starts), before, after)

    def homograph(self, words: list[Token]) -> tuple[Cue, ...] | None:
        """The cues of the number ``words`` that is also another word: those of the whole number, written as one word
        of two parts or more, else those of the end of its last word."""
        if not words[-1].glued:
            return None
        first = max(k for k, token in enumerate(words) if not token.glued)
        word = "".join(token.norm for token in words[first:])
        if first == 0 and word in self.homograph_cues:
            return self.homograph_cues[word]
        return next((cues for end, cues in self.homograph_endings.items() if word.endswith(end)), None)

    def verdict(self, cues: Iterable[Cue], before: Token | None, after: Token | None) -> str | None:
        """The verdict of the first of ``cues`` that the words around a word match, or None."""
        return next((cue.then for cue in cues if (cue.prev is None or self._fits(cue.prev, before))
                     and (cue.next is None or self._fits(cue.next, after))), None)

    def starts_name(self, tokens: list[Token], i: int, after_unit: bool = False) -> bool:
        """True when a name whose first word ends no number starts at ``i``. ``after_unit``: no ten word stands
        before it."""
        return bool(self.name_at("names_after_number", tokens, i)
                    or after_unit and self.name_at("names_after_unit", tokens, i)) \
            and self.name_at("nouns_after_number", tokens, i + 1) is None

    def name_at(self, field: str, tokens: list[Token], i: int) -> tuple[str, ...] | None:
        """The first name of ``field`` whose words stand at ``i``, or None."""
        if i >= len(tokens):
            return None
        return next((name for name in self._names_by_word[field].get(tokens[i].norm, ())
                     if tuple(t.norm for t in tokens[i:i + len(name)]) == name), None)

    @cached_property
    def _names_by_word(self) -> dict[str, dict[str, list[tuple[str, ...]]]]:
        """The names of each field, by their first word."""
        out: dict[str, dict[str, list[tuple[str, ...]]]] = {}
        for field in ("number_names", "names_after_number", "names_after_unit", "nouns_after_number"):
            out[field] = {}
            for name in getattr(self, field):
                out[field].setdefault(name[0], []).append(name)
        return out

    def _fits(self, words: frozenset[str], token: Token | None) -> bool:
        if token is None:
            return "@end" in words
        if token.norm in words:
            return True
        readings = () if token.is_digits else self.readings.get(token.norm, ())
        return ("@article" in words and token.norm in self.articles
                or "@ordinal" in words and any(e.ordinal or e.role == "ordinal" for e in readings)
                or "@number" in words and (token.is_digits or token.norm not in self.articles and any(
                    e.role in CARDINAL_ROLES and not e.ordinal and not e.ambiguous for e in readings)))

    def of(self, word: str, role: str, parts: bool = True) -> tuple[Entry, ...]:
        """The entries of ``word`` with ``role``; with ``parts`` False, only
        those that are no piece of a longer word."""
        return (self.by_role if parts else self.whole_by_role).get(word, _NO_ROLES).get(role, ())

    @cached_property
    def by_role(self) -> dict[str, dict[str, tuple[Entry, ...]]]:
        """The entries of each word, by role."""
        return _group_by_role(self.readings, skip_parts=False)

    @cached_property
    def whole_by_role(self) -> dict[str, dict[str, tuple[Entry, ...]]]:
        """The entries of each word that are no piece of a longer word, by role."""
        return _group_by_role(self.readings, skip_parts=True)

    @cached_property
    def number_words(self) -> frozenset[str]:
        """Every word that may be part of a number."""
        return frozenset(self.readings) | self.joiners | self.and_a_half \
            | (self.decimal_markers if self.decimal_marker_glued else frozenset())

    @cached_property
    def digit_scale_pattern(self) -> re.Pattern | None:
        """The scale words at the start of a word glued to digits, each with at most one unit word before it:
        ko "만" in "3만원", "만오천" in "1만오천원". A word of ``digit_scale_exceptions`` holds none, unless
        a scale word follows it: "3천사백" is 3400."""
        if not self.digit_scale_words:
            return None
        units = "|".join(w for w, entries in self.readings.items() if any(e.role == "unit" and e.part for e in entries))
        scales, exceptions = ("|".join(map(re.escape, words)) for words in (
            self.digit_scale_words, self.digit_scale_exceptions))
        return re.compile(f"(?:(?!(?:{exceptions or '$^'})(?!{scales}))(?:{scales}|(?:{units})(?={scales})))+")

    @cached_property
    def teens_by_suffix(self) -> bool:
        """A teen is a unit and a suffix word ("dua belas"), so "sepuluh" takes no unit."""
        return any(e.role == "teen_suffix" for entries in self.readings.values() for e in entries)

    @cached_property
    def half_words(self) -> frozenset[str]:
        return frozenset(w for w, entries in self.readings.items() if any(e.role == "half" for e in entries))

    @cached_property
    def fraction_over_starts(self) -> frozenset[str]:
        """The first word of each phrase that starts a fraction with no numerator before it."""
        return frozenset(phrase[0] for phrase in (*self.fraction_over_one, *self.fraction_over_two))

    @cached_property
    def fraction_words(self) -> frozenset[str]:
        """Every word that a fraction needs at least one of. A parts-of or
        per-hundred fraction closes with a ``fraction_part`` word, so its
        other words ("में", "से") need no place here."""
        return frozenset(w for w, entries in self.readings.items()
                         if any(e.role in ("denominator", "denominator_prefix", "ablative_denominator") for e in entries)) \
            | self.denominator_particles | self.part_nouns | self.fraction_part \
            | {word for phrase in (*self.fraction_over, *self.fraction_over_one, *self.fraction_over_two) for word in phrase}

    @cached_property
    def unaccented_number_words(self) -> dict[str, str]:
        """The number word of each form with or with no acute accent: a cardinal inside a word with a
        denominator suffix may lose its accent ("veintidosavos")."""
        words = sorted(self.number_words)
        bare = {unicodedata.normalize("NFC", unicodedata.normalize("NFD", w).replace("\u0301", "")): w for w in words}
        return bare | {w: w for w in words}

    @cached_property
    def compound_parts(self) -> frozenset[str]:
        """The words a compound number word splits into: with
        compound_parts_by_role, every word with a role inside a cardinal or
        an ordinal, and the joiners; otherwise every number word."""
        if not self.compound_words:
            return frozenset()
        if not self.compound_parts_by_role:
            return self.number_words
        return frozenset(w for w, entries in self.readings.items()
                         if any(e.role in COMPOUND_ROLES for e in entries)) | self.joiners

    @cached_property
    def cardinal_words(self) -> dict[str, tuple[str, ...]]:
        """The cardinal words of each value, for a compound denominator to
        read through: "tvåhundradelar" reads as "två" "hundra"."""
        found: dict[str, list[str]] = {}
        for word, entries in self.readings.items():
            for e in entries:
                if e.role in CARDINAL_ROLES and not (e.bound or e.part or e.ordinal or e.count):
                    found.setdefault(e.value or "1" + "0" * e.exponent, []).append(word)
        return {value: tuple(dict.fromkeys(words)) for value, words in found.items()}

    @cached_property
    def initial_words(self) -> frozenset[str]:
        """The words that open a number."""
        return frozenset(w for w, entries in self.readings.items() if all(e.initial for e in entries))

    @cached_property
    def compound_last_parts(self) -> frozenset[str]:
        """The compound parts that close a number, so they are only the last
        part of a compound: fy "fiven" is no part of "fiventweintich"."""
        return frozenset(w for w in self.compound_parts
                         if (entries := self.readings.get(w)) and all(e.final for e in entries))


_NO_ROLES: dict[str, tuple[Entry, ...]] = {}


def _group_by_role(readings: dict[str, tuple[Entry, ...]],
                   skip_parts: bool) -> dict[str, dict[str, tuple[Entry, ...]]]:
    found: dict[str, dict[str, list[Entry]]] = {}
    for word, entries in readings.items():
        for entry in entries:
            if not (skip_parts and entry.part):
                found.setdefault(word, {}).setdefault(entry.role, []).append(entry)
    return {word: {role: tuple(entries) for role, entries in roles.items()} for word, roles in found.items()}


# Settings and word lists that a lexicon may leave out, with the value each then has.
DEFAULT_SETTINGS = {
    "tens_order": TensOrder.TEN_UNIT.value,
    "joiner_unit_ten": Joiner.REQUIRED.value,
    "one_before_ordinal_scale_is_fraction": True,
    "scale_ordinal_after_count": False,
    "part_noun_skips_ordinals": [],
    "ordinal_joiner_by_place": False,
    "ten_joins_unit_ordinal": True,
    "bare_hundred_after_scale": False,
    "small_multiplier_starts_group": False,
    "hundred_counts_below_thousand": False,
    "scale_before_count": False,
    "compound_words": False,
    "compound_shared_letter": False,
    "compound_at_word_chars": False,
    "zero_counts_parts": False,
    "alternative_decimal_mark": "",
    "period_ordinals": False,
    "period_ordinal_lowercase": False,
    "period_ordinal_free_digits": 0,
    "unit_ten_one_word": False,
    "ordinal_suffix_marks": ["", "."],
    "roman_pronoun_letters": False,
    "roman_title_case_cue": True,
    "roman_ordinal_suffix": False,
    "group_mark_forms": "",
    "digit_grouping": "thousands",
    "cardinal_count_top": 3,
    "dotted_i": False,
    "fraction_agreement": True,
    "whole_count_before_part": False,
    "fraction_one_ending_is_singular": False,
    "ordinal_composes_by_place": False,
    "spaced_count_names_parts": False,
    "decimal_fraction": False,
    "glued_denominators": False,
    "spaced_denominator_counts": False,
    "glued_denominator_alone": False,
    "glued_denominator_alone_ambiguous": False,
    "dot_ordinal": False,
    "point_decimal": False,
    "half_of_scale": False,
    "clock_half": False,
    "fraction_words_kept": False,
    "compound_parts_by_role": False,
    "denominator_suffix_joiner": "",
    "bare_noun_counts_one": False,
    "decimal_fractions": False,
    "joiner_after_decimal_marker": Joiner.NEVER.value,
    "decimal_marker_glued": False,
    "joiner_before_half": Joiner.REQUIRED.value,
    "part_after_joiner_needs_article": False,
    "ordinal_form_part_takes_no_digits": False,
    "joiner_thousand_one_only": False,
    "joiner_thousand_hundreds": False,
    "joiner_after_hundred_one": False,
    "joiner_glued_one": False,
    "half_unit_hyphen": False,
    "percent_phrase_is_no_number": False,
    "article_after_noun": False,
    "fraction_after_scale": False,
    "part_glued_to_whole": False,
    "fraction_of_scale": False,
    "inverted_tens": None,
    "inflection_position": "every",
    "native_digits": None,
    "fold_marks": False,
    "kept_marks": "",
    "letter_folds": {},
    "word_chars": "",
    "bidi_controls": False,
    "clitic_min_rest": 1,
    "word_spaces": True,
    "joiner_marks_gap": False,
    "last_place_abbreviated": False,
    "default_case": {},
}
DEFAULT_WORDS = {
    "and_a_half": [],
    "period_ordinal_before": [],
    "article_needs_noun": [],
    "partitive": [],
    "part_noun": [],
    "percent_phrase": [],
    "negative_particle": [],
    "noun_after_count": [],
    "number_noun": [],
    "decimal_unit_word": [],
    "denominator_suffix": [],
    "denominator_first_particle": [],
    "number_name": [],
    "name_after_number": [],
    "name_after_unit": [],
    "noun_after_number": [],
    "after_short_form": [],
    "lone_ordinal": [],
    "percent_before": [],
    "digit_suffix_mark": [],
    "date_month": [],
    "clock_before": [],
    "clock_abbreviation": [],
    "clock_after": [],
    "clock_colon_after": [],
    "half_hour": [],
    "ordinal_particle": [],
    "year_noun": [],
    "minus_alone": [],
    "fraction_over": [],
    "fraction_over_one": [],
    "fraction_over_two": [],
    "fraction_parts_of": [],
    "fraction_part": [],
    "fraction_per_hundred": [],
    "word_apostrophe": [],
    "count_of": [],
    "one_after_noun": [],
    "vague_clitic": [],
    "vague_of": [],
    "vague_hundred_counter": [],
    "partitive_cue": [],
    "ordinal_article": [],
    "roman_series_noun": [],
    "roman_title": [],
    "roman_word": [],
    "roman_lower_word": [],
    "ordinal_suffix_mark": [],
    "joiner_prefix": [],
    "article_prefix": [],
    "clitic_prefix": [],
    "unspaced_word": [],
    "unspaced_cued_word": [],
    "cued_number": [],
    "digit_scale_word": [],
    "digit_scale_exception": [],
    "homograph_number": [],
    "homograph_ending": [],
    "whole_part_noun": [],
    "vague_before_count": [],
    "vague_after_count": [],
    "vague_count": [],
    "whole_marker": [],
}
# Settings and word lists that every lexicon without "extends" must hold.
REQUIRED_SETTINGS = frozenset((
    "scale", "group_mark", "decimal_mark", "space_groups", "plural_scale_needs_count", "scale_noun_agrees",
    "joiner_tens_units", "joiner_after_hundred", "joiner_between_groups", "joiner_before_round_hundred",
    "joiner_before_last_group", "comma_between_classes", "ordinal_style"))
REQUIRED_WORDS = frozenset((
    "joiner", "decimal_marker", "minus", "minus_idioms", "article_one", "of", "denominator_particle",
    "fraction_of", "class_noun", "half_unit", "abbreviation", "lone_decimal_mark", "range_cue"))
SETTINGS = REQUIRED_SETTINGS | frozenset(DEFAULT_SETTINGS)
# The settings of a writer-only lexicon: a file with no "extends" and no "words" holds these and a writer block.
WRITER_ONLY_SETTINGS = frozenset(("scale", "decimal_mark", "group_mark"))
WORDS = REQUIRED_WORDS | frozenset(DEFAULT_WORDS)

TOP_KEYS = frozenset(("format_version", "extends", "settings", "words", "inflection", "entries", "writer"))
WRITER_KEYS = frozenset(("source", "rulesets", "forms", "decimal", "scientific", "fraction", "plural"))
RULESET_KEYS = frozenset(("source", "rules"))
RULE_KEYS = frozenset(("value", "radix", "text", "round", "source"))
FORM_KEYS = frozenset(("variants", "gender", "case", "minimum", "maximum", "scale"))
VARIANT_KEYS = frozenset(("ruleset", "reason", "source", "names", "whole_only"))
DECIMAL_CASE_KEYS = frozenset(("numerator", "one", "other", "whole"))
DECIMAL_KEYS = frozenset(("word", "variant_word", "places", "read", "variant_read", "whole_ruleset", "by_case",
                          "fraction_limit", "joined", "ruleset", "source"))
SCIENTIFIC_KEYS = frozenset(("times", "source", "mantissa", "exponent", "after", "variants"))
SCIENTIFIC_VARIANT_KEYS = frozenset(("names", "exponent", "after", "source"))
FRACTION_KEYS = frozenset((
    "limit",
    "named",
    "ordinal",
    "joiner",
    "words",
    "mixed_words",
    "mixed_words_below",
    "numerator_by_denominator",
    "mixed_words_not_after",
    "over_one",
    "mixed_named",
    "denominator",
    "single",
    "mixed",
    "capitalise",
    "plural",
    "ruleset",
    "by_count",
    "variant_by_count",
    "mixed_for_ordinals",
    "numerator",
    "variant_words",
    "variant_named",
    "scale_words",
    "source",
))
ITEM_KEYS = frozenset(("value", "source"))
INFLECTION_KEYS = ITEM_KEYS | {"ordinal", "fraction_case"}
NATIVE_DIGITS_KEYS = frozenset(("digits", "decimal_mark", "group_mark"))

# The keys of an entry that the loader reads, by role. Every entry holds the
# keys that name and cite it and the keys that make its forms.
_FORM_KEYS = frozenset(("word", "role", "source", "stems", "excluded_forms", "ambiguous_forms", "weak_forms",
                        "ordinal", "final", "gender", "plural", "ambiguous", "part"))
_VALUE_KEYS = _FORM_KEYS | {"value", "addend", "bound", "takes_unit", "takes_units", "case", "ordinal_unit",
                            "numerator", "weak_alone", "invariant", "cardinal", "teens", "after_article",
                            "weak_at_end", "joined_count", "weak_after", "weak_before", "standalone", "before_decimals", "cued", "next_place", "needs_joiner",
                            "number_after", "context", "initial"}
# A denominator that names a scale word takes its value from that word.
SCALE_OF_KEYS = _FORM_KEYS | {"scale_of"}
ENTRY_KEYS = {
    **dict.fromkeys(VALUE_ROLES, _VALUE_KEYS),
    **dict.fromkeys(SCALE_ROLES, _FORM_KEYS | {"value", "rank", "count", "counted", "context", "weak_alone"}),
    **dict.fromkeys(MARK_ROLES, _FORM_KEYS),
    "ordinal_ending": _FORM_KEYS | {"spaced"},
    "half": _FORM_KEYS | {"bound"},
    "ordinal_scale": _FORM_KEYS | {"value", "after_article"},
    "ordinal_suffix": frozenset(("word", "role", "source", "gender", "after", "cased")),
    "vague_quantifier": frozenset(("word", "role", "source", "ambiguous", "not_after", "silent")),
}


# The word lists whose item holds cues, and the keys of such a cue.
CUED_WORDS = {"unspaced_cued_word": ("number", "word"), "cued_number": ("number", "word"),
              **dict.fromkeys(("homograph_number", "homograph_ending"), ("number", "word", "homograph"))}
CUED_WORD_CUE_KEYS = frozenset(("prev", "next", "then", "source", "words"))
CUE_KEYS = frozenset(("prev", "next", "then", "source", "starts"))


def _refuse(lang: str, where: str, found, allowed) -> None:
    if unknown := sorted(set(found) - allowed):
        raise ValueError(f"{lang}: unknown key {', '.join(map(repr, unknown))} in {where}")


def _check(lang: str, data: dict) -> None:
    """Refuse a file with another format version or a key that the loader does not read."""
    if (version := data.get("format_version")) != FORMAT_VERSION:
        raise ValueError(f"{lang}: format_version {version!r} is unknown; this loader reads version {FORMAT_VERSION}")
    _refuse(lang, "the lexicon", data, TOP_KEYS)
    if "extends" not in data and "words" not in data:
        _check_writer_only(lang, data)
    if "writer" in data:
        if data["writer"] is not None:
            # the writer of a file with a base is checked whole after the merge with the base
            (_check_rulesets if "extends" in data else _check_writer)(lang, data["writer"])
        elif "extends" not in data:
            raise ValueError(f"{lang}: a null writer block drops the writer of a base, and this file has no base")
    cue_lists = {name for name in data.get("words", {}) if name.startswith("cue_")}
    for section, allowed in (("settings", SETTINGS), ("words", WORDS | cue_lists)):
        _refuse(lang, section, data.get(section, ()), allowed)
        for name, item in data.get(section, {}).items():
            _refuse(lang, f"{section} {name!r}", item, ITEM_KEYS | ({"context"} if name in CUED_WORDS else set()))
    for name, verdicts in CUED_WORDS.items():
        for cue in data.get("words", {}).get(name, {}).get("context", ()):
            _check_cue(lang, f"a cue of {name!r}", cue, verdicts, CUED_WORD_CUE_KEYS)
            if unknown := sorted(set(cue.get("words", ())) - set(data["words"][name]["value"])):
                raise ValueError(f"{lang}: the cue words {', '.join(map(repr, unknown))} are not in {name!r}")
    for name, item in data.get("inflection", {}).items():
        _refuse(lang, f"inflection {name!r}", item, INFLECTION_KEYS)
    if native := data.get("settings", {}).get("native_digits"):
        _refuse(lang, "setting 'native_digits'", native["value"], NATIVE_DIGITS_KEYS)
    for spec in data.get("entries", ()):
        role = spec["role"]
        allowed = SCALE_OF_KEYS if role == "denominator" and "scale_of" in spec else ENTRY_KEYS.get(role)
        if allowed and not spec.keys() <= allowed:
            _refuse(lang, f"entry {spec['word']!r} of role {role!r}", spec, allowed)
        for cue in spec.get("context", ()):
            _check_cue(lang, f"a cue of entry {spec['word']!r}", cue, CUE_VERDICTS)
            if "starts" in cue and (cue["starts"] is not True or cue["then"] != "word"):
                raise ValueError(f"{lang}: 'starts' in a cue of entry {spec['word']!r} is true, "
                                 f"and only with a 'then' of 'word'")


def _check_writer_only(lang: str, data: dict) -> None:
    """A file with no "extends" and no "words" is a writer-only lexicon: settings, a writer block and nothing else."""
    _refuse(lang, "a writer-only lexicon", data, {"format_version", "settings", "writer"})
    if not data.get("writer"):
        raise ValueError(f"{lang}: a lexicon with no 'words' is a writer-only lexicon and needs a writer block")
    settings = data.get("settings", {})
    _refuse(lang, "the settings of a writer-only lexicon", settings, WRITER_ONLY_SETTINGS)
    if missing := sorted(WRITER_ONLY_SETTINGS - set(settings)):
        raise ValueError(f"{lang}: a writer-only lexicon needs the settings {', '.join(map(repr, missing))}")


def is_reader(lang: str) -> bool:
    """Whether the lexicon ``lang`` names reads numbers: False for a writer-only lexicon."""
    return "words" in _read(lang)


def _check_cue(lang: str, where: str, cue: dict, verdicts, keys=CUE_KEYS) -> None:
    _refuse(lang, where, cue, keys)
    # only a cue of ``homograph_number`` or ``homograph_ending`` may match every neighbour
    sided = "prev" in cue or "next" in cue or verdicts == CUED_WORDS["homograph_number"] and keys == CUED_WORD_CUE_KEYS
    if cue.get("then") not in verdicts or "source" not in cue or not sided:
        raise ValueError(f"{lang}: {where} needs 'prev' or 'next', a 'source', and a 'then' of "
                         f"{', '.join(map(repr, verdicts))}")


def _check_rulesets(lang: str, writer: dict) -> None:
    """Refuse a key of the writer block or of a rule set or rule that the writer does not read, and a bad rule value."""
    _refuse(lang, "the writer block", writer, WRITER_KEYS)
    for name, ruleset in writer.get("rulesets", {}).items():
        _refuse(lang, f"rule set {name!r}", ruleset, RULESET_KEYS)
        for rule in ruleset["rules"]:
            _refuse(lang, f"a rule of {name!r}", rule, RULE_KEYS)
            value = rule["value"]
            if value != "-x" and not (value.isascii() and value.isdigit() and (value == "0" or value[0] != "0")):
                raise ValueError(f"{lang}: the value {value!r} of a rule of {name!r} is not '-x' or a whole number "
                                 "with no leading zero")


def _check_writer(lang: str, writer: dict) -> None:
    """Refuse a key of the writer block that the writer does not read, and a rule set or form that is missing."""
    _check_rulesets(lang, writer)
    for key in ("source", "rulesets", "forms", "decimal"):
        if key not in writer:
            raise ValueError(f"{lang}: the writer block has no {key!r}")
    forms = list(writer["forms"].items())
    for name, form in writer["forms"].items():
        for scale, sub in form.get("scale", {}).items():
            if scale not in ("short", "long") or "scale" in sub:
                raise ValueError(f"{lang}: form {name!r} has the scale {scale!r}; a scale is 'short' or 'long' "
                                 "and holds no scale")
            forms.append((f"{name} {scale}", sub))
    for name, form in forms:
        _refuse(lang, f"form {name!r}", form, FORM_KEYS)
        lists = [form["variants"], *form.get("gender", {}).values()]
        for by_case in form.get("case", {}).values():  # a list, or a list for each gender
            lists += by_case.values() if isinstance(by_case, dict) else [by_case]
        for variants in lists:
            for variant in variants:
                _refuse(lang, f"a variant of form {name!r}", variant, VARIANT_KEYS)
                names = variant.get("names")
                if names is not None and not (isinstance(names, list) and names and all(
                        isinstance(word, str) and word.isascii() and word.isalpha() and word.islower() for word in names)):
                    raise ValueError(f"{lang}: form {name!r}: 'names' is a non-empty list of lower-case words")
                if "whole_only" in variant and (variant["whole_only"] is not True or variant is variants[0]):
                    raise ValueError(f"{lang}: form {name!r}: 'whole_only' is true, on a variant after the first")
                if variant["ruleset"] not in writer["rulesets"]:
                    raise ValueError(f"{lang}: form {name!r} names the unknown rule set {variant['ruleset']!r}")
    _refuse(lang, "decimal", writer["decimal"], DECIMAL_KEYS)
    if writer["decimal"].get("whole_ruleset", next(iter(writer["rulesets"]))) not in writer["rulesets"]:
        raise ValueError(f"{lang}: the decimal whole_ruleset names the unknown rule set {writer['decimal']['whole_ruleset']!r}")
    if writer["decimal"].get("ruleset", next(iter(writer["rulesets"]))) not in writer["rulesets"]:
        raise ValueError(f"{lang}: the decimal ruleset {writer['decimal']['ruleset']!r} is not in the rule sets")
    for read in [writer["decimal"].get("read", "digits"), *writer["decimal"].get("variant_read", [])]:
        if read not in ("digits", "number", "fraction"):
            raise ValueError(f"{lang}: the decimal read {read!r} is not 'digits', 'number' or 'fraction'")
    if "fraction" in [writer["decimal"].get("read"), *writer["decimal"].get("variant_read", [])]:
        if "by_case" not in writer["decimal"]:
            raise ValueError(f"{lang}: the decimal read 'fraction' needs 'by_case'")
        for case, spec in writer["decimal"]["by_case"].items():
            categories = {entry["category"] for entry in writer.get("plural", ())}
            _refuse(lang, f"decimal case {case!r}", spec, DECIMAL_CASE_KEYS | categories)
            _refuse(lang, f"the whole word of decimal case {case!r}", spec["whole"], categories | {"zero", "one", "other"})
            for key in spec.keys() - {"whole"}:
                if spec[key] not in writer["rulesets"]:
                    raise ValueError(f"{lang}: decimal case {case!r} names the unknown rule set {spec[key]!r}")
    scientific = writer.get("scientific", {})
    _refuse(lang, "scientific", scientific, SCIENTIFIC_KEYS)
    for alt in scientific.get("variants", []):
        _refuse(lang, "a scientific variant", alt, SCIENTIFIC_VARIANT_KEYS)
    for name in [scientific.get("exponent"), *(alt.get("exponent") for alt in scientific.get("variants", []))]:
        if name is not None and name not in writer["rulesets"]:
            raise ValueError(f"{lang}: the scientific block names the unknown rule set {name!r}")
    fraction = writer.get("fraction") or {}
    _refuse(lang, "fraction", fraction, FRACTION_KEYS)
    for key in ("ruleset", "numerator"):
        if (name := fraction.get(key)) is not None and name not in writer["rulesets"]:
            raise ValueError(f"{lang}: the fraction names the unknown rule set {name!r}")
    for rule in [*fraction.get("by_count", []), *(r for rules in fraction.get("variant_by_count", []) for r in rules)]:
        if rule["ruleset"] not in writer["rulesets"]:
            raise ValueError(f"{lang}: the fraction names the unknown rule set {rule['ruleset']!r}")
    for name in fraction.get("numerator_by_denominator", {}).values():
        if name not in writer["rulesets"]:
            raise ValueError(f"{lang}: the fraction names the unknown rule set {name!r}")


def _read(lang: str) -> dict:
    path = _HERE / f"{lang}.json"
    if not path.is_file():
        raise UnsupportedLanguageError(f"no lexicon for language {lang!r}")
    data = json.loads(path.read_text(encoding="utf-8"))
    _check(lang, data)
    if "extends" not in data:
        return data
    base = _read(data["extends"])
    if "words" not in base:
        raise ValueError(f"{lang}: the base {data['extends']!r} is a writer-only lexicon, and a lexicon extends a reader only")
    # the singular and the plural of a part word are two entries: "ein Drittel", "zwei Drittel"
    def key(e: dict) -> tuple:
        return e["word"], e["role"], e.get("plural", False)
    entries = {key(e): e for e in base.get("entries", [])}
    entries.update({key(e): e for e in data.get("entries", [])})
    merged = {"format_version": data["format_version"],
              "settings": {**base["settings"], **data.get("settings", {})},
              "words": {**base["words"], **data.get("words", {})},
              "inflection": {**base.get("inflection", {}), **data.get("inflection", {})},
              "entries": list(entries.values())}
    if "writer" in data and data["writer"] is None:
        return merged
    if writer := {**base.get("writer", {}), **data.get("writer", {})}:
        if "rulesets" in base.get("writer", {}) and "rulesets" in data.get("writer", {}):
            writer["rulesets"] = {**base["writer"]["rulesets"], **data["writer"]["rulesets"]}
        _check_writer(lang, writer)
        merged["writer"] = writer
    return merged


def writer_block(lang: str) -> dict | None:
    """The ``writer`` block of the lexicon ``lang`` names, or None when it has none."""
    return _read(lang).get("writer")


def writer_and_settings(lang: str) -> tuple[dict | None, dict]:
    """``writer_block`` and each setting with its value. It reads a writer-only lexicon too."""
    data = _read(lang)
    return data.get("writer"), _settings(data)


def _settings(data: dict) -> dict:
    return {**DEFAULT_SETTINGS, **{key: item["value"] for key, item in data["settings"].items()}}


@cache
def revision(lang: str) -> str:
    """The sha256 of the canonical bytes of the lexicon ``lang`` names, with
    its base merged in: sorted keys, no spaces, UTF-8."""
    canonical = json.dumps(_read(lang), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _forms(spec: dict, inflection: dict, suffix_ends: bool) -> list[tuple[str, bool, bool, bool]]:
    """(word, ordinal, final, fraction_case) of every form of an entry: the
    word itself, and each stem joined to each suffix of its classes. A
    suffix closes the number where the language puts case endings only on
    the last word."""
    ordinal, final = spec.get("ordinal", False), spec.get("final", False)
    forms = {spec["word"].casefold(): (ordinal, final, False)}
    for stem, classes in spec.get("stems", {}).items():
        for name in classes:
            suffixes = inflection[name]
            for suffix in suffixes["value"]:
                forms.setdefault((stem + suffix).casefold(), (
                    ordinal or suffixes.get("ordinal", False), final or (suffix_ends and suffix != ""),
                    suffixes.get("fraction_case", False)))
    excluded = {w.casefold() for w in spec.get("excluded_forms", [])}
    return [(word, *flags) for word, flags in forms.items() if word not in excluded]


def _illion_exponent(rank: int, scale: Scale) -> int:
    """The power of ten of the rank-th "-illion": 10**(3n+3) short, 10**(6n) long."""
    return 3 * rank + 3 if scale == Scale.SHORT else 6 * rank


LEXICONS = tuple(sorted(path.stem for path in _HERE.glob("*.json")))


@cache
def load(lang: str, scale: Scale | None = None) -> Lexicon:
    data = _read(lang)
    if "words" not in data:
        raise UnsupportedLanguageError(f"no reader for language {lang!r}: its lexicon holds a writer only")
    settings = _settings(data)
    raw_words = {**DEFAULT_WORDS, **{key: item["value"] for key, item in data["words"].items()}}
    script = _script(settings, raw_words)
    words = {key: [form for w in value for form in sorted(script.lexicon_forms(w))]
             for key, value in raw_words.items()}
    scale = Scale(scale or settings["scale"])
    readings: dict[str, list[Entry]] = {}
    suffixes: dict[str, str | None] = {}
    suffix_after: dict[str, frozenset[str]] = {}
    suffix_cased: dict[str, str] = {}
    inflection = data.get("inflection", {})
    suffix_ends = settings["inflection_position"] == "last"

    ambiguous_words: set[str] = set()
    cue_classes = {"@" + key[4:]: frozenset(fold(w) for w in value) for key, value in words.items()
                   if key.startswith("cue_")}

    def side(names) -> frozenset[str] | None:
        if names is None:
            return None
        found: set[str] = set()
        for name in names:
            if name in BUILTIN_CLASSES:
                found.add(name)
            elif name.startswith("@") and "+" in name:
                head, word = name.split("+", 1)
                if not word or "+" in word:
                    raise ValueError(f"{lang}: the cue {name!r} needs one word after '+', with no '+' in it")
                if head not in cue_classes:
                    raise ValueError(f"{lang}: the cue class {head!r} has no word list 'cue_{head[1:]}'")
                found.add((cue_classes[head], fold(word)))
            elif name.startswith("@"):
                if name not in cue_classes:
                    raise ValueError(f"{lang}: the cue class {name!r} has no word list 'cue_{name[1:]}'")
                found |= cue_classes[name]
            else:
                found |= {fold(name)} | {fold(form) for form in script.lexicon_forms(name)}
        return frozenset(found)

    def cues(spec: dict, weak: bool) -> tuple[Cue, ...]:
        """The cues of ``context``, then those of the older keys. A form
        outside ``weak_forms`` takes no ``weak_after`` or ``weak_before`` cue."""
        found = [Cue(side(c.get("prev")), side(c.get("next")), c["then"], c.get("starts", False))
                 for c in spec.get("context", ())]
        if "number_after" in spec:
            found.append(Cue(side(spec["number_after"]), None, "number"))
        if weak:
            if "weak_after" in spec:
                found.append(Cue(side(spec["weak_after"]), None, "homograph"))
            if "weak_before" in spec:
                found.append(Cue(None, side(spec["weak_before"]), "homograph"))
        return tuple(found)

    def word_cues(name: str) -> dict[str, tuple[Cue, ...]]:
        """The cues of each word of a list in ``CUED_WORDS``."""
        return {fold(w): tuple(Cue(side(c.get("prev")), side(c.get("next")), c["then"])
                               for c in data["words"].get(name, {}).get("context", ()) if w in c.get("words", (w,)))
                for w in words[name]}

    vague_quantifiers: dict[tuple[str, ...], bool] = {}
    vague_not_after: dict[tuple[str, ...], frozenset[str]] = {}
    vague_silent: set[tuple[str, ...]] = set()

    def put(spec: dict, entry: Entry) -> None:
        ambiguous = {w.casefold() for w in spec.get("ambiguous_forms", [])}
        ambiguous_words.update(ambiguous)
        weak = {w.casefold() for w in spec.get("weak_forms", [])}
        all_cues, strong_cues = cues(spec, True), cues(spec, False)
        for word, ordinal, final, fraction_case in _forms(spec, inflection, suffix_ends):
            reading = replace(entry, ordinal=ordinal, final=final, fraction_case=fraction_case,
                              ambiguous=entry.ambiguous or word in ambiguous, context=all_cues)
            if weak and word not in weak:
                # "hatkor" (at six) is no verb form: the weak cues hold for "hat" only
                reading = replace(reading, weak_at_end=False, joined_count=False, context=strong_cues)
            for form in script.lexicon_forms(word):
                readings.setdefault(fold(form), []).append(reading)

    # Ordinal scale words and denominators that name a scale word ("scale_of")
    # come last: each takes its power of ten from the cardinal scale word.
    entries = sorted(data["entries"], key=lambda e: e["role"] == "ordinal_scale" or "scale_of" in e)
    for spec in entries:
        role = spec["role"]
        facts = dict(gender=spec.get("gender"), plural=spec.get("plural", False),
                     ambiguous=spec.get("ambiguous", False), part=spec.get("part", False))
        if role == "denominator" and "scale_of" in spec:
            cardinal = [e for e in readings[fold(script.fold(spec["scale_of"]))] if e.role in SCALE_ROLES]
            put(spec, Entry(role, "1" + "0" * cardinal[0].exponent, scale_dependent=cardinal[0].scale_dependent,
                            **facts))
        elif role in VALUE_ROLES:
            put(spec, Entry(role, spec["value"], addend=spec.get("addend", False),
                            bound=spec.get("bound", False), initial=spec.get("initial", False),
                            takes_unit=spec.get("takes_unit", False),
                            takes_units=frozenset(spec.get("takes_units", ())),
                            case=frozenset(spec.get("case", ())),
                            ordinal_unit=spec.get("ordinal_unit", False), numerator=spec.get("numerator", ""),
                            weak_alone=spec.get("weak_alone", False), invariant=spec.get("invariant", False),
                            cardinal=spec.get("cardinal", ""),
                            teens=spec.get("teens", False),
                            after_article=spec.get("after_article", False),
                            weak_at_end=spec.get("weak_at_end", False), joined_count=spec.get("joined_count", False),
                            standalone=spec.get("standalone", False),
                            before_decimals=spec.get("before_decimals", False),
                            cued=spec.get("cued", False), next_place=spec.get("next_place", False),
                            needs_joiner=spec.get("needs_joiner", False), **facts))
        elif role in SCALE_ROLES:
            facts.update(count=spec.get("count", ""), counted=spec.get("counted", False),
                         weak_alone=spec.get("weak_alone", False))
            if "value" in spec:
                put(spec, Entry(role, exponent=spec["value"], **facts))
            else:
                rank = spec["rank"]
                dependent = _illion_exponent(rank, Scale.SHORT) != _illion_exponent(rank, Scale.LONG)
                put(spec, Entry(role, exponent=_illion_exponent(rank, scale),
                                scale_dependent=dependent, **facts))
        elif role == "half":
            put(spec, Entry(role, "1", bound=spec.get("bound", False), **facts))
        elif role in MARK_ROLES:
            put(spec, Entry(role, spaced=spec.get("spaced", False), **facts))
        elif role == "ordinal_scale":
            named = readings[fold(script.fold(spec["value"]))]
            cardinal = [e for e in named if e.role in SCALE_ROLES]
            alone = any(e.role in ("hundred", "scale_numeral") for e in named)
            put(spec, Entry(role, exponent=cardinal[0].exponent,
                            scale_dependent=cardinal[0].scale_dependent, alone=alone,
                            after_article=spec.get("after_article", False), **facts))
        elif role == "ordinal_suffix":
            suffixes[fold(spec["word"])] = spec.get("gender")
            if "after" in spec:
                suffix_after[fold(spec["word"])] = frozenset(spec["after"])
            if spec.get("cased", False):
                suffix_cased[fold(spec["word"])] = spec["word"]
        elif role == "vague_quantifier":
            phrase = tuple(fold(w) for w in spec["word"].split())
            vague_quantifiers[phrase] = spec.get("ambiguous", False)
            if spec.get("silent", False):
                vague_silent.add(phrase)
            if "not_after" in spec:
                vague_not_after[phrase] = frozenset(fold(w) for w in spec["not_after"])
        else:
            raise ValueError(f"{lang}: unknown role {role!r} for {spec['word']!r}")

    return Lexicon(
        lang=lang, scale=scale,
        group_mark=settings["group_mark"], decimal_mark=settings["decimal_mark"],
        space_groups=settings["space_groups"],
        plural_scale_needs_count=settings["plural_scale_needs_count"],
        scale_noun_agrees=settings["scale_noun_agrees"],
        joiner_tens_units=Joiner(settings["joiner_tens_units"]),
        joiner_after_hundred=Joiner(settings["joiner_after_hundred"]),
        joiner_between_groups=Joiner(settings["joiner_between_groups"]),
        joiner_before_round_hundred=settings["joiner_before_round_hundred"],
        joiner_before_last_group=Joiner(settings["joiner_before_last_group"]),
        comma_between_classes=settings["comma_between_classes"],
        ordinal_style=settings["ordinal_style"],
        tens_order=TensOrder(settings["tens_order"]),
        joiner_unit_ten=Joiner(settings["joiner_unit_ten"]),
        unit_ten_one_word=settings["unit_ten_one_word"],
        one_before_ordinal_scale_is_fraction=settings["one_before_ordinal_scale_is_fraction"],
        scale_ordinal_after_count=settings["scale_ordinal_after_count"],
        part_noun_skips_ordinals=frozenset(settings["part_noun_skips_ordinals"]),
        ordinal_joiner_by_place=settings["ordinal_joiner_by_place"],
        ten_joins_unit_ordinal=settings["ten_joins_unit_ordinal"],
        bare_hundred_after_scale=settings["bare_hundred_after_scale"],
        small_multiplier_starts_group=settings["small_multiplier_starts_group"],
        hundred_counts_below_thousand=settings["hundred_counts_below_thousand"],
        scale_before_count=settings["scale_before_count"],
        compound_words=settings["compound_words"],
        compound_shared_letter=settings["compound_shared_letter"],
        compound_at_word_chars=settings["compound_at_word_chars"],
        zero_counts_parts=settings["zero_counts_parts"],
        alternative_decimal_mark=settings["alternative_decimal_mark"],
        period_ordinals=settings["period_ordinals"],
        period_ordinal_lowercase=settings["period_ordinal_lowercase"],
        period_ordinal_free_digits=settings["period_ordinal_free_digits"],
        ordinal_suffix_marks=frozenset(settings["ordinal_suffix_marks"]) | frozenset(words["ordinal_suffix_mark"]),
        readings={w: tuple(e) for w, e in readings.items()},
        joiners=frozenset(words["joiner"]),
        decimal_markers=frozenset(words["decimal_marker"]),
        whole_markers=frozenset(words["whole_marker"]),
        decimal_unit_words=frozenset(fold(w) for w in words["decimal_unit_word"]),
        whole_part_nouns=frozenset(words["whole_part_noun"]),
        minus_words=frozenset(words["minus"]),
        minus_idioms=tuple(tuple(p.split()) for p in words["minus_idioms"]),
        minus_alone=frozenset(words["minus_alone"]),
        article_prefixes=frozenset(fold(p) for p in words["article_prefix"]),
        negative_particles=frozenset(words["negative_particle"]),
        number_nouns=frozenset(words["number_noun"]),
        lone_ordinals=frozenset(map(script.fold, words["lone_ordinal"])),
        number_names=tuple(tuple(fold(w) for w in p.split()) for p in words["number_name"]),
        names_after_number=tuple(tuple(fold(w) for w in p.split()) for p in words["name_after_number"]),
        names_after_unit=tuple(tuple(fold(w) for w in p.split()) for p in words["name_after_unit"]),
        nouns_after_number=tuple(tuple(fold(w) for w in p.split()) for p in words["noun_after_number"]),
        after_short_form=frozenset(fold(w) for w in words["after_short_form"]),
        percent_phrases=tuple(tuple(fold(w) for w in p.split()) for p in words["percent_phrase"]),
        articles=frozenset(words["article_one"]),
        of_words=frozenset(words["of"]),
        denominator_particles=frozenset(words["denominator_particle"])
        | {SUFFIX_MARK + suffix for suffix in words["denominator_suffix"]},
        denominator_suffixes=frozenset(words["denominator_suffix"]),
        denominator_suffix_joiner=settings["denominator_suffix_joiner"],
        denominator_first_particles=tuple(fold(w) for w in words["denominator_first_particle"]),
        fraction_of_words=frozenset(words["fraction_of"]),
        class_nouns=frozenset(words["class_noun"]),
        half_units=frozenset(words["half_unit"]),
        abbreviations=frozenset(words["abbreviation"]),
        lone_decimal_marks=frozenset(words["lone_decimal_mark"]),
        and_a_half=frozenset(w.casefold() for w in words["and_a_half"]),
        range_cues=frozenset(words["range_cue"]),
        percent_before=frozenset(words["percent_before"]),
        vague_before_count=frozenset(words["vague_before_count"]),
        vague_after_count=frozenset(words["vague_after_count"]),
        vague_count=frozenset(words["vague_count"]),
        period_ordinal_before=frozenset(w.casefold() for w in words["period_ordinal_before"]),
        article_needs_noun=frozenset(words["article_needs_noun"]),
        partitives=frozenset(words["partitive"]),
        part_nouns=frozenset(words["part_noun"]),
        nouns_after_count=frozenset(words["noun_after_count"]),
        ordinal_suffixes=suffixes,
        ordinal_suffix_after=suffix_after,
        ordinal_suffix_cased=suffix_cased,
        dotted_i=settings["dotted_i"],
        fraction_agreement=settings["fraction_agreement"],
        whole_count_before_part=settings["whole_count_before_part"],
        fraction_one_ending_is_singular=settings["fraction_one_ending_is_singular"],
        ordinal_composes_by_place=settings["ordinal_composes_by_place"],
        spaced_count_names_parts=settings["spaced_count_names_parts"],
        decimal_fraction=settings["decimal_fraction"],
        glued_denominators=settings["glued_denominators"],
        spaced_denominator_counts=settings["spaced_denominator_counts"],
        glued_denominator_alone=settings["glued_denominator_alone"],
        glued_denominator_alone_ambiguous=settings["glued_denominator_alone_ambiguous"],
        dot_ordinal=settings["dot_ordinal"],
        digit_suffix_marks=frozenset(words["digit_suffix_mark"]),
        date_months=frozenset(w.casefold() for w in words["date_month"]),
        clock_before=frozenset(w.casefold() for w in (*words["clock_before"], *words["clock_abbreviation"])),
        clock_abbreviation=frozenset(w.casefold() for w in words["clock_abbreviation"]),
        point_decimal=settings["point_decimal"],
        clock_after=frozenset(w.casefold() for w in words["clock_after"]),
        ambiguous_words=frozenset(ambiguous_words),
        ordinal_particles=frozenset(words["ordinal_particle"]),
        year_nouns=frozenset(words["year_noun"]),
        fraction_over=tuple(tuple(p.split()) for p in words["fraction_over"]),
        fraction_over_one=tuple(tuple(p.split()) for p in words["fraction_over_one"]),
        fraction_over_two=tuple(tuple(p.split()) for p in words["fraction_over_two"]),
        fraction_parts_of=tuple(tuple(p.split()) for p in words["fraction_parts_of"]),
        fraction_part=frozenset(words["fraction_part"]),
        fraction_per_hundred=frozenset(words["fraction_per_hundred"]),
        bound_ordinal_values=frozenset(e.value for es in readings.values() for e in es
                                       if e.role == "ordinal" and e.bound),
        half_of_scale=settings["half_of_scale"],
        clock_half=settings["clock_half"],
        fraction_words_kept=settings["fraction_words_kept"],
        clock_colon_after=tuple(words["clock_colon_after"]),
        half_hour=tuple(words["half_hour"]),
        script=script,
        inverted_tens=Joiner(settings["inverted_tens"]) if settings["inverted_tens"] else None,
        compound_parts_by_role=settings["compound_parts_by_role"],
        bare_noun_counts_one=settings["bare_noun_counts_one"],
        decimal_fractions=settings["decimal_fractions"],
        joiner_after_decimal_marker=Joiner(settings["joiner_after_decimal_marker"]),
        decimal_marker_glued=settings["decimal_marker_glued"],
        word_apostrophes=frozenset(words["word_apostrophe"]),
        joiner_before_half=Joiner(settings["joiner_before_half"]),
        part_after_joiner_needs_article=settings["part_after_joiner_needs_article"],
        ordinal_form_part_takes_no_digits=settings["ordinal_form_part_takes_no_digits"],
        joiner_thousand_one_only=settings["joiner_thousand_one_only"],
        joiner_thousand_hundreds=settings["joiner_thousand_hundreds"],
        joiner_after_hundred_one=settings["joiner_after_hundred_one"],
        joiner_glued_one=settings["joiner_glued_one"],
        half_unit_hyphen=settings["half_unit_hyphen"],
        percent_phrase_is_no_number=settings["percent_phrase_is_no_number"],
        phrases=frozenset(tuple(w.split("-")) for w in readings if "-" in w),
        count_of=frozenset(words["count_of"]),
        one_after_noun=frozenset(words["one_after_noun"]),
        vague_quantifiers=vague_quantifiers,
        vague_not_after=vague_not_after,
        vague_silent=frozenset(vague_silent),
        vague_of=frozenset(fold(w) for w in words["vague_of"]),
        vague_clitics=frozenset(fold(w) for w in words["vague_clitic"]),
        vague_hundred_counters=frozenset(fold(w) for w in words["vague_hundred_counter"]),
        partitive_cues=frozenset(fold(w) for w in words["partitive_cue"]),
        ordinal_articles=frozenset(words["ordinal_article"]),
        article_after_noun=settings["article_after_noun"],
        fraction_after_scale=settings["fraction_after_scale"],
        part_glued_to_whole=settings["part_glued_to_whole"],
        fraction_of_scale=settings["fraction_of_scale"],
        compounds=frozenset(w for w in readings if COMPOUND_MARK.search(w)),
        joiner_marks_gap=settings["joiner_marks_gap"],
        last_place_abbreviated=settings["last_place_abbreviated"],
        word_spaces=settings["word_spaces"],
        unspaced_words=frozenset(fold(w) for w in words["unspaced_word"] + words["unspaced_cued_word"]),
        unspaced_cues=word_cues("unspaced_cued_word") | word_cues("cued_number"),
        homograph_cues=word_cues("homograph_number"),
        homograph_endings=word_cues("homograph_ending"),
        digit_scale_words=frozenset(words["digit_scale_word"]),
        digit_scale_exceptions=frozenset(words["digit_scale_exception"]),
        cued_numbers=frozenset(fold(w) for w in words["cued_number"]),
        roman_series_nouns=frozenset(words["roman_series_noun"]),
        roman_titles=frozenset(words["roman_title"]),
        roman_words=frozenset(words["roman_word"]),
        roman_lower_words=frozenset(words["roman_lower_word"]),
        roman_pronoun_letters=settings["roman_pronoun_letters"],
        roman_title_case_cue=settings["roman_title_case_cue"],
        roman_ordinal_suffix=settings["roman_ordinal_suffix"],
        group_mark_forms=settings["group_mark_forms"],
        digit_grouping=settings["digit_grouping"],
        cardinal_count_top=settings["cardinal_count_top"],
    )


def _script(settings: dict, words: dict) -> Script:
    """The script settings of a lexicon; a language that sets none reads as pt and en do."""
    native = settings["native_digits"]
    digits: list[tuple[str, str]] = []
    if native:
        for run in native["digits"]:
            digits += [(char, str(n)) for n, char in enumerate(run)]
        digits += [(native["decimal_mark"], settings["decimal_mark"]), (native["group_mark"], settings["group_mark"])]
    script = Script(fold_marks=settings["fold_marks"],
                    kept_marks=settings["kept_marks"],
                    letter_folds=tuple(settings["letter_folds"].items()),
                    word_chars=settings["word_chars"],
                    bidi_controls=settings["bidi_controls"],
                    native_digits=tuple(digits),
                    clitic_min_rest=settings["clitic_min_rest"])
    return replace(script, joiner_prefixes=tuple(script.fold(p) for p in words["joiner_prefix"]),
                   clitic_prefixes=tuple(script.fold(p) for p in words["clitic_prefix"]))
