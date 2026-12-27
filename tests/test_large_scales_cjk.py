"""The words for 10^12 and 10^16 of Chinese and Japanese before the name of a currency."""
import pytest

from numtag import tag_numbers

NAMES = ("新台幣", "台幣", "新臺幣", "臺幣", "新台币", "歐元", "韓元", "日圓", "日圆", "圓", "英鎊", "港幣", "人民幣", "英镑", "港币", "人民币", "美元")


def values(text, lang):
    return [str(m.value) for m in tag_numbers(text, lang) if m.confidence == 1.0]


@pytest.mark.parametrize("name", NAMES)
def test_a_trillion_of_a_currency(name):
    assert values(f"10兆{name}", "zh") == ["10000000000000"]
    assert values(f"3京{name}", "zh") == ["30000000000000000"]


@pytest.mark.parametrize("text, lang, found", [
    ("5兆元大銀行", "zh", ["5000000000000"]), ("3兆元大證券", "zh", ["3000000000000"]), ("元大證券", "zh", []), ("100兆瓦", "zh", ["100"]),
    ("10兆しかない", "ja", ["10000000000000"]), ("三兆しかない", "ja", ["3000000000000"]), ("回復の兆しがある", "ja", []),
    ("1京2,000兆円", "ja", ["12000000000000000"]), ("1京2000兆円", "ja", ["12000000000000000"]), ("東京2,000円", "ja", ["2000"]), ("東京日圓匯率", "zh", []),
])
def test_the_word_after_a_large_scale(text, lang, found):
    assert values(text, lang) == found
