"""Zero over a number ("0 over 5 equals 0") is one number, 0, also before other words."""
import pytest

from helpers import read


@pytest.mark.parametrize("lang, over, zero", [
    ("he", "אפס חלקי חמש", "אפס"),
    ("he", "אפס חלקי עשרים ושתיים", "אפס"),
    ("he", "0 חלקי 5", "0"),
    ("ar", "صفر جزء من عشرة", "صفر"),
    ("ar", "صفر أجزاء من عشرة", "صفر"),
    ("eu", "zero zati bost", "zero"),
    ("hi", "शून्य बटा पाँच", "शून्य"),
    ("hi", "0 बटा 5", "0"),
    ("mwr", "सुन्न बटा पांच", "सुन्न"),
])
def test_zero_over_a_number_in_a_sentence(lang, over, zero):
    equals = {"he": "שווה", "ar": "يساوي", "eu": "berdin", "hi": "बराबर", "mwr": "बराबर"}[lang]
    assert read(f"{over} {equals} {zero}", lang) == [(over, "0", "cardinal"), (zero, "0", "cardinal")]
