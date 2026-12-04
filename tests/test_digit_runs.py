"""Spoken digit runs: synthetic rows, dictated text. Expected values are typed by hand."""
import pytest

from numtag import DigitRun, tag_digit_runs, tag_numbers

ROWS = [
    # text, lang, [(run text, digits)]
    ("zero sei zero sette duemilaventisei", "it", [("zero sei zero sette", "0607")]),
    ("del dieci zero due duemilaventisei", "it", [("zero due", "02")]),
    ("zero uno zero sei duemilaventisei", "it", [("zero uno zero sei", "0106")]),
    ("cinque tre duemilaventisei", "it", [("cinque tre", "53")]),
    ("ventitré punto zero sei punto duemilaventisei", "it", [("zero sei", "06")]),
    ("venti tre duemilaventi", "it", []),
    ("ho due gatti e tre cani", "it", []),
    ("zero virgola zero sei", "it", []),
    ("tre, quattro", "it", []),
    ("sei uno cane", "it", []),       # «uno» before a noun is an article, so it is no digit
    ("ho sei uno cane", "it", []),
    ("zero\nsei", "it", []),          # a line break ends a run
    ("zero\tsei", "it", []),
    ("zero  sei", "it", [("zero  sei", "06")]),
    ("meno cinque sei", "it", []),
    ("zero 6", "it", []),              # a digit character is no spoken digit
    ("nine six three", "en", [("nine six three", "963")]),
    ("zero nine one", "en", [("zero nine one", "091")]),
    ("one two", "en", [("one two", "12")]),
    ("three people and four dogs", "en", []),
    ("dois três quatro", "pt-PT", [("dois três quatro", "234")]),
]


@pytest.mark.parametrize("text, lang, expected", ROWS)
def test_a_run_of_spoken_digits_keeps_each_digit(text, lang, expected):
    runs = tag_digit_runs(text, lang)
    assert [(run.text, run.digits) for run in runs] == expected
    for run in runs:
        start, end = run.char_span
        assert text[start:end] == run.text


def test_a_run_holds_the_mentions_it_joins():
    text = "zero sei zero sette duemilaventisei"
    (run,) = tag_digit_runs(text, "it")
    assert isinstance(run, DigitRun)
    assert run.char_span == (0, 19)
    assert [(m.text, m.value) for m in run.mentions] == [("zero", "0"), ("sei", "6"), ("zero", "0"), ("sette", "7")]
    assert run.mentions == tuple(tag_numbers(text, "it")[:4])


@pytest.mark.parametrize("text, lang, _", ROWS)
def test_the_reader_keeps_its_mentions(text, lang, _):
    """tag_numbers does not change: a run is a second view of the same mentions."""
    spans = [m.char_span for m in tag_numbers(text, lang)]
    for run in tag_digit_runs(text, lang):
        assert all(m.char_span in spans for m in run.mentions)


def test_an_article_is_no_digit():
    """One digit alone is no run, and an article is no digit."""
    assert [run.digits for run in tag_digit_runs("un due tre", "it")] == ["123"]
    assert tag_digit_runs("ho un cane", "it") == []
    assert tag_digit_runs("ho un cane e due gatti", "it") == []
