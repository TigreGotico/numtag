"""numtag: find every number in a text, with exact values and character spans."""
from numtag.lexicon import UnsupportedLanguageError
from numtag.mention import (DigitRun, Form, Kind, MixedMeasure, NumberMention, Part, Reason, Role, Scale, VagueKind,
                            VagueQuantity, is_canonical_value)
from numtag.tagger import (ARTICLE_CONFIDENCE, languages, revision, tag_digit_runs, tag_mixed_measures, tag_numbers,
                           writer_languages)
from numtag.vague import tag_vague_quantities

__all__ = ["ARTICLE_CONFIDENCE", "DigitRun", "Form", "InvalidNumberError", "Kind", "MixedMeasure", "NoWriterError",
           "NumberMention", "OutOfRangeError", "Part", "Reason", "Role", "Scale", "Spelling",
           "SpellingReason", "SpokenForm", "UnsupportedFormError", "UnsupportedLanguageError", "VagueKind",
           "VagueQuantity", "capabilities", "is_canonical_value", "languages", "revision", "spell",
           "tag_digit_runs", "tag_mixed_measures", "tag_numbers", "tag_vague_quantities",
           "writer_languages"]

_WRITER = frozenset(("InvalidNumberError", "NoWriterError", "OutOfRangeError", "Spelling", "SpellingReason",
                     "SpokenForm", "UnsupportedFormError", "capabilities", "spell"))


def __getattr__(name: str):
    """The writer loads on its first use, so a program that only reads pays nothing for it."""
    if name in _WRITER:
        from numtag import writer
        return getattr(writer, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
