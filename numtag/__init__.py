"""numtag: find every number in a text, with exact values and character spans."""
from numtag.convert import numbers_to_digits
from numtag.lexicon import UnsupportedLanguageError
from numtag.mention import (DigitRun, Form, Kind, MixedMeasure, NumberMention, Part, Reason, Role, Scale, VagueKind,
                            VagueQuantity, is_canonical_value)
from numtag.tagger import languages, revision, tag_digit_runs, tag_mixed_measures, tag_numbers, writer_languages
from numtag.vague import tag_vague_quantities
from numtag.writer import (InvalidNumberError, NoWriterError, OutOfRangeError, Spelling, SpellingReason, SpokenForm,
                           UnsupportedFormError, capabilities, spell)

__all__ = ["DigitRun", "Form", "InvalidNumberError", "Kind", "MixedMeasure", "NoWriterError",
           "NumberMention", "OutOfRangeError", "Part", "Reason", "Role", "Scale", "Spelling",
           "SpellingReason", "SpokenForm", "UnsupportedFormError", "UnsupportedLanguageError", "VagueKind",
           "VagueQuantity", "capabilities", "is_canonical_value", "languages", "numbers_to_digits", "revision", "spell",
           "tag_digit_runs", "tag_mixed_measures", "tag_numbers", "tag_vague_quantities",
           "writer_languages"]
