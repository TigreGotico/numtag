"""Write tests/gold/vi.jsonl.

usage: python scripts/gold_vi.py tests/gold

The spellings come from the CLDR 47 rbnf rules (scripts/cldr/vi.xml), coded here
by hand: %spellout-cardinal with its private rule sets, and %spellout-ordinal.
Each frame is an example of a dictionary entry with its number taken out: the
entries «năm», «nghìn», «sáu», «tám» and «thứ» of Soha Tra Từ, and the entries
«hai», «tám», «trăm» and «thứ» of vtudien.com (numtag/lexicon/vi.json names the files).
This script imports nothing from numtag, so the gold stays independent of the engine.
"""
import json
import random
import sys

UNITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def below_hundred(n: int) -> str:
    """After mười 5 is lăm; after mươi 1 is mốt, 4 is tư and 5 is lăm (%%teen, %%x-ty)."""
    if n < 10:
        return UNITS[n]
    tens, unit = divmod(n, 10)
    if tens == 1:
        return "mười" + (" " + ("lăm" if unit == 5 else UNITS[unit]) if unit else "")
    return UNITS[tens] + " mươi" + (" " + {1: "mốt", 4: "tư", 5: "lăm"}.get(unit, UNITS[unit]) if unit else "")


def after_hundred(n: int) -> str:
    """%%after-hundred: "0: lẻ =%spellout-cardinal=;", "10: =%spellout-cardinal=;"."""
    return ("lẻ " if n < 10 else "") + cardinal(n)


def cardinal(n: int) -> str:
    if n < 100:
        return below_hundred(n)
    if n < 1000:
        return UNITS[n // 100] + " trăm" + (" " + after_hundred(n % 100) if n % 100 else "")
    if n < 10**6:
        rest = n % 1000  # %%after-thousand-or-more: "0: không trăm =%%after-hundred=;", "100: =%spellout-cardinal=;"
        return cardinal(n // 1000) + " nghìn" + (" " + ("không trăm " + after_hundred(rest) if rest < 100 else cardinal(rest))
                                                 if rest else "")
    scale, word = (10**9, "tỷ") if n >= 10**9 else (10**6, "triệu")
    return cardinal(n // scale) + " " + word + (" " + after_hundred(n % scale) if n % scale else "")


def ordinal(n: int) -> str:
    """%spellout-ordinal: "1: thứ nhất;", "2: thứ nhì;", "4: thứ tư;", else thứ and the cardinal."""
    return "thứ " + {1: "nhất", 2: "nhì", 4: "tư"}.get(n, cardinal(n))


CARDINAL = ["nhà có {} người", "in {} bản", "{} đồng", "toà nhà có {} tầng", "ngày làm việc {} tiếng", "{} quyển sách",
            "{} tuổi"]
ORDINAL = ["vua Hùng Vương đời {}", "ngồi ghế hàng {}", "đại hội lần {}"]
SOURCES = {
    "cardinal": "arithmetic; spelling per CLDR 47 rbnf spellout-cardinal (vi.xml); frame per a dictionary example",
    "ordinal": "arithmetic; spelling per CLDR 47 rbnf spellout-ordinal (vi.xml); frame per a dictionary example",
}


def rows(seed: int):
    rnd = random.Random(seed)
    numbers = (list(range(1, 21)) + rnd.sample(range(21, 100), 40) + rnd.sample(range(100, 1000), 30)
               + [rnd.choice(r) for r in [range(1000, 10**4)] * 30 + [range(10**4, 10**6)] * 20 + [range(10**6, 10**9)] * 15
                  + [range(10**9, 10**12)] * 7])
    for i, n in enumerate(numbers):
        if n == 5:  # the reader misses "năm" alone (#983), and tests/test_grammar_vi.py holds it
            continue
        kind = "ordinal" if i % 5 == 4 and n < 1000 else "cardinal"
        templates = ORDINAL if kind == "ordinal" else CARDINAL
        template = "{} đồng" if n >= 10**4 else templates[i % len(templates)]
        yield n, kind, template


if __name__ == "__main__":
    with open(f"{sys.argv[1]}/vi.jsonl", "w", encoding="utf-8") as f:
        for n, kind, template in rows(17):
            words = (ordinal if kind == "ordinal" else cardinal)(n)
            start = len(template.split("{}")[0])
            mention = {"start": start, "end": start + len(words), "value": str(n), "kind": kind}
            f.write(json.dumps({"text": template.format(words), "mentions": [mention], "source": SOURCES[kind]},
                               ensure_ascii=False) + "\n")
