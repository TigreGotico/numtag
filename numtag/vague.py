"""Vague quantities: words that state an amount but no exact number.

"millions" and "dezenas" are a MAGNITUDE: a plural scale word with no count,
whose lower bound is two of the scale. "several" and "muitos" are an AMOUNT:
no value, no scale and no bound. The words are the ``vague_quantifier``
entries of each lexicon, each with its source; the same list stops a scale
word right after one of them from reading a number (grammar ``_after_vague``).
A plural scale word and the scale word it counts make one magnitude, joined by a
``vague_of`` word ("milhares de milhões"). Only a ``vague_before_count`` word joins
a ``vague_count`` word with no word and no mark between (hr "stotine tisuća"):
"millions, thousands" is two quantities.
"""
from bisect import bisect_left

from numtag import digits
from numtag.lexicon import AMOUNT_ROLES, Entry, Lexicon, load
from numtag.mention import Reason, VagueKind, VagueQuantity
from numtag.tagger import CONFIDENCE, _runs, lexicon_name, tag_numbers
from numtag.tokenize import Token, tokenize


def tag_vague_quantities(text: str, lang: str) -> list[VagueQuantity]:
    """Every non-overlapping vague quantity in text, in reading order."""
    lexicon = load(lexicon_name(lang))
    if not lexicon.vague_quantifiers:
        return []
    # "três milhões": a count before the plural makes an ordinary number
    numbers = [m.char_span for m in tag_numbers(text, lang)]
    starts = [start for start, _ in numbers]

    def free(token: Token) -> bool:
        # the mentions are sorted and do not overlap: test the last one that starts before the token ends
        k = bisect_left(starts, token.end) - 1
        return k < 0 or numbers[k][1] <= token.start

    longest = max(map(len, lexicon.vague_quantifiers))
    found = []
    for run in _runs(tokenize(text, lexicon), lexicon):
        i = 0
        while i < len(run):
            phrase = _phrase(lexicon, run, i, longest)
            end = i + len(phrase)
            if not phrase or phrase in lexicon.vague_silent or not all(free(t) for t in run[i:end]):
                i += 1
                continue
            if i and not run[i - 1].is_digits and run[i - 1].norm in lexicon.vague_not_after.get(phrase, ()):
                i += 1
                continue
            ambiguous = lexicon.vague_quantifiers[phrase]
            head = _scale(lexicon, run[i]) if len(phrase) == 1 else None
            if head is not None and head.plural:
                scales = [head]
                ambiguous = ambiguous or head.ambiguous
            else:
                # "several million", "muitos mil milhões": the vague word stands where
                # the count would, and the scale words make the quantity reading clear
                scales = []
                while end < len(run) and free(run[end]) and (entry := _scale(lexicon, run[end])):
                    scales.append(entry)
                    end += 1
                ambiguous = any(e.ambiguous for e in scales) if scales else ambiguous
            # "milhares de milhões": a plural scale word and the scale word it counts
            # make one magnitude, the product of both
            direct = len(scales)
            counted = bool(scales) and scales[-1].plural
            while counted and end < len(run) and free(run[end]):
                at = end + (not run[end].is_digits and run[end].norm in lexicon.vague_of)
                # hr "stotine tisuća": a genitive needs no word between
                if at == end and not (run[end - 1].norm in lexicon.vague_before_count
                                      and run[end].norm in lexicon.vague_count
                                      and text[run[end - 1].end:run[end].start].isspace()):
                    break
                if at == len(run) or not free(run[at]) or not (entry := _scale(lexicon, run[at])):
                    break
                scales.append(entry)
                ambiguous = ambiguous or entry.ambiguous
                end = at + 1
                counted = entry.plural
            reason = Reason.HOMOGRAPH if ambiguous else None
            span = (run[i].start, run[end - 1].end)
            if scales:
                kind, value = VagueKind.MAGNITUDE, "1"
                for entry in scales:
                    value = digits.multiply(value, entry.value if entry.role == "collective"
                                            else digits.shift("1", entry.exponent))
                # the plural means more than one: "millions" is at least two million, and
                # "milhares de milhões" at least two thousand millions
                bound = digits.multiply("2", value) if direct == 1 and scales[0].plural else None
            else:
                kind, value, bound = VagueKind.AMOUNT, None, None
            found.append(VagueQuantity(span, text[span[0]:span[1]], kind, value, bound, CONFIDENCE[reason],
                                       reasons=frozenset() if reason is None else frozenset({reason})))
            i = end
    return found


def _phrase(lexicon: Lexicon, run: list[Token], i: int, longest: int) -> tuple[str, ...]:
    """The longest vague phrase of at most ``longest`` words that starts at ``i``, or an empty tuple."""
    words = tuple(None if t.is_digits else t.norm for t in run[i:i + longest])
    return next((words[:n] for n in range(len(words), 0, -1) if words[:n] in lexicon.vague_quantifiers), ())


def _scale(lexicon: Lexicon, token: Token) -> Entry | None:
    """The scale-word or collective reading of ``token``, if it has one."""
    if token.is_digits:
        return None
    return next((e for e in lexicon.readings.get(token.norm, ())
                 if e.role in AMOUNT_ROLES), None)
