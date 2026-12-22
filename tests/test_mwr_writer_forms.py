"""mwr: spellings the saved Marwari texts print that the writer offers after its first one."""
import pytest

from numtag import spell, tag_numbers


@pytest.mark.parametrize("value, text", [
    ("424", "च्यार सौ चौबीस"), ("15", "पंदरै"), ("339", "तीन सौ उणचाळीस"), ("288", "दो सौ अठ्यासी"),
    ("3/2", "डोड"),  # Bahal 1964, multiplication tables: "डोड सौ"
    ("9/2", "साढौ च्यार"), ("9/2", "साढा च्यार"),  # Bahal p. 60: "साढौ च्यार~साढा च्यार 4½"
])
def test_the_writer_offers_the_spelling(value, text):
    assert text in [s.text for s in spell(value, "mwr")]


def test_dod_reads_one_and_a_half():
    assert [m.value for m in tag_numbers("डोड", "mwr")] == ["1.5"]
