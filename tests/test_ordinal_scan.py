"""The ordinal step runs only at or before the last word with an ordinal role."""
import pytest

from numtag import tag_numbers
from numtag.grammar import Grammar


@pytest.fixture
def affix_calls(monkeypatch):
    """The start positions that reach the ordinal body, by language."""
    calls = []
    body = Grammar._ordinal_affixes

    def spy(self, i):
        calls.append(i)
        return body(self, i)

    monkeypatch.setattr(Grammar, "_ordinal_affixes", spy)
    return calls


@pytest.mark.parametrize("text, lang, values", [
    ("I bought twenty five apples and 3 pears", "en", ["25", "3"]),
    ("मैंने पच्चीस सेब और तीन नाशपाती खरीदीं", "hi", ["25", "3"]),
])
def test_no_ordinal_word_skips_the_ordinal_step(affix_calls, text, lang, values):
    assert [m.value for m in tag_numbers(text, lang)] == values
    assert affix_calls == []


@pytest.mark.parametrize("text, lang, values, starts", [
    # "first" (2) is an ordinal word too: the fraction step probes it after the count "twenty"
    ("the twenty-first guest and then two more", "en", ["21", "2"], [2, 1]),
    ("der einundzwanzigste Gast und dann zwei", "de", ["21", "2"], [1]),
])
def test_ordinal_step_stops_at_the_last_ordinal_word(affix_calls, text, lang, values, starts):
    # position 0 ("the", "der") is no article of the lexicon and cannot start a number, so it is not probed
    assert [m.value for m in tag_numbers(text, lang)] == values
    assert affix_calls == starts
