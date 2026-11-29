"""The fraction step runs only where a fraction word can follow."""
import pytest

from numtag import tag_numbers
from numtag.grammar import Grammar


@pytest.fixture
def over_calls(monkeypatch):
    """The start positions that reach the fraction body, by language."""
    calls = []
    body = Grammar._over_fractions

    def spy(self, i):
        calls.append(i)
        return body(self, i)

    monkeypatch.setattr(Grammar, "_over_fractions", spy)
    return calls


@pytest.mark.parametrize("text, lang, values", [
    ("I bought twenty five apples and 3 pears", "en", ["25", "3"]),
    ("मैंने पच्चीस सेब और तीन नाशपाती खरीदीं", "hi", ["25", "3"]),
])
def test_no_fraction_word_skips_the_fraction_step(over_calls, text, lang, values):
    assert [m.value for m in tag_numbers(text, lang)] == values
    assert over_calls == []


@pytest.mark.parametrize("text, lang, values", [
    ("I ate two thirds of the cake", "en", ["2/3"]),
    ("तीन बटा चार केक", "hi", ["0.75"]),
])
def test_fraction_word_still_reads_the_fraction(over_calls, text, lang, values):
    assert [m.value for m in tag_numbers(text, lang)] == values
    assert over_calls != []
