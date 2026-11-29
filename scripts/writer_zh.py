"""Write the writer block of zh from CLDR 47 RBNF; scripts/writer_ja.py calls it for ja.

usage: python scripts/writer_zh.py zh [--check]

scripts/cldr/<lang>.xml is common/rbnf/<lang>.xml of the CLDR release-47 tag. The
rule sets are copied rule by rule, without the decimal rules and the digit
fallback. The lexicon reads no word above 億/亿 (10^8), so the forms stop
below 兆 (10^12).
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

RULESETS = {
    "zh": ["spellout-numbering", "number2", "number3", "number4", "number5", "number8", "number13",
           "spellout-cardinal", "cardinal2", "cardinal3", "cardinal4", "cardinal5", "cardinal8", "cardinal13",
           "spellout-ordinal"],
    "ja": ["spellout-numbering", "spellout-cardinal", "spellout-ordinal"],
}
MAXIMUM = "9" * 12


def form(name: str) -> dict:
    return {"variants": [{"ruleset": name, "reason": "standard"}], "maximum": MAXIMUM}


def write(lang: str, check: bool) -> None:
    cldr = f"Unicode CLDR 47 (release-47), common/rbnf/{lang}.xml"
    xml = Path(__file__).parent / "cldr" / f"{lang}.xml"
    found = {rs.get("type"): rs for rs in ET.parse(xml).getroot().iter("ruleset")}
    rulesets = {}
    for name in RULESETS[lang]:
        rules = []
        for rule in found[name].iter("rbnfrule"):
            value, text = rule.get("value"), rule.text
            if value in ("x.x", "x,x", "Inf", "NaN", "0.x", "x.0") or "#" in text:
                continue
            rules.append({"value": value, "text": re.sub(r"%%?([\w-]+)", r"%\1", text)})
        rulesets[name] = {"source": f"{cldr} %{name}, without the decimal rules and the digit fallback", "rules": rules}

    forms = {"cardinal": form("spellout-cardinal"), "ordinal": form("spellout-ordinal")}
    forms["ordinal"]["minimum"] = "0"
    block = {"source": cldr + ". The forms stop below 10^12: the lexicon reads no 兆 or 京.",
             "rulesets": rulesets, "forms": forms,
             "decimal": {"word": None, "places": 3,
                         "source": f"{cldr}, x.x: \"←←点→→→\" (zh) and \"←←・→→→\" (ja). The lexicon reads no decimal "
                                   "marker, because 点 is also the hour word, so a number with decimals has no reading."}}
    splice(Path(f"numtag/lexicon/{lang}.json"), block, check=check)


if __name__ == "__main__":
    write(sys.argv[1], "--check" in sys.argv)
