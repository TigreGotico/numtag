"""The words for 10^12 and 10^16 of Chinese and Japanese, and a count of zero before a scale word."""
import pytest

from numtag import tag_numbers

NAMES = ("新台幣", "台幣", "歐元", "韓元", "日圓", "圓", "英鎊", "港幣", "人民幣", "英镑", "人民币", "美元")


def values(text, lang):
    return [str(m.value) for m in tag_numbers(text, lang) if m.confidence == 1.0]


@pytest.mark.parametrize("name", NAMES)
def test_a_trillion_of_a_currency(name):
    assert values(f"10兆{name}", "zh") == ["10000000000000"]
    assert values(f"3京{name}", "zh") == ["30000000000000000"]


@pytest.mark.parametrize("text, lang, found", [
    ("5兆元大銀行", "zh", ["5000000000000"]), ("3兆元大證券", "zh", ["3000000000000"]), ("元大證券", "zh", []), ("100兆瓦", "zh", ["100"]),
    ("10兆しかない", "ja", ["10000000000000"]), ("三兆しかない", "ja", ["3000000000000"]), ("回復の兆しがある", "ja", []),
    ("1京2,000兆円", "ja", ["12000000000000000"]), ("1京2000兆円", "ja", ["12000000000000000"]), ("東京2,000円", "ja", ["2000"]),
])
def test_the_word_after_a_large_scale(text, lang, found):
    assert values(text, lang) == found


@pytest.mark.parametrize("text, lang, found", [
    ("0兆円", "ja", ["0"]), ("0億円", "ja", ["0"]), ("0兆元", "zh", ["0"]), ("0 million people", "en", ["0"]), ("zero million people", "en", ["0"]),
    ("$0m", "en", ["0"]), ("0 Mio. Euro", "de", ["0"]), ("0 millones de euros", "es", ["0"]), ("0억원", "ko", ["0"]), ("0만원", "ko", ["0"]),
    ("0.5兆円", "ja", ["500000000000"]), ("0.5 million", "en", ["500000"]),
])
def test_a_count_of_zero(text, lang, found):
    assert values(text, lang) == found
