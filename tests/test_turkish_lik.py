"""The Turkish adjective in -lik of a count and a scale word: TDK, "milyonluk", "Niceliği milyonla ölçülen"."""
import pytest

from numtag import tag_numbers


@pytest.mark.parametrize("text, found, value", [
    # TDK Güncel Türkçe Sözlük, "milyonluk" and "milyarlık"
    ("Çanakkale'de hemen hemen bir milyonluk düşman ordusu eritildi.", "bir milyonluk", "1000000"),
    ("Beş yüz milyarlık bütçe.", "Beş yüz milyarlık", "500000000000"),
    # WikiMatrix, TED2020 and OpenSubtitles of OPUS
    ("Albüm 2 milyonluk bir satış yakalamıştır.", "2 milyonluk", "2000000"),
    ("4,2 milyonluk Yeni Zelanda nüfusu", "4,2 milyonluk", "4200000"),
    ("4.6 milyarlık bir tarihi", "4.6 milyarlık", "4600000000"),
    ("500 binlik satış adedini aşarak", "500 binlik", "500000"),
    ("Şöyle, bir 5binlik kadar", "5binlik", "5000"),
    ("dokuz milyarlık gezegende", "dokuz milyarlık", "9000000000"),
    ("36 trilyonluk borç", "36 trilyonluk", "36000000000000"),
    ("iki buçuk milyonluk nüfus", "iki buçuk milyonluk", "2500000"),
])
def test_the_adjective_takes_its_count(text, found, value):
    assert [(m.text, m.value) for m in tag_numbers(text, "tr") if m.text != "bir"] == [(found, value)]


def test_the_adjective_alone_has_a_low_score():
    mention, = tag_numbers("Milyarlık sporcular.", "tr")
    assert mention.value == "1000000000" and mention.confidence < 1


@pytest.mark.parametrize("text, found", [("cibinlik altında uyumak", []), ("5 milyon kişi", ["5000000"]), ("5 milyoncu", ["5"])])
def test_other_words_stay_as_they_were(text, found):
    assert [m.value for m in tag_numbers(text, "tr")] == found
