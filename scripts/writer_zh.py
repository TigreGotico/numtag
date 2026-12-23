"""Write the writer block of zh from CLDR 47 RBNF; scripts/writer_ja.py calls it for ja.

usage: python scripts/writer_zh.py zh [--check]

scripts/cldr/<lang>.xml is common/rbnf/<lang>.xml of the CLDR release-47 tag. The
rule sets are copied rule by rule, without the decimal rules and the digit
fallback. The ja forms stop below 10^20 and the zh forms below 兆 (10^12), which
zh reads only beside a currency word or a lower group.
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
           "spellout-cardinal-alternate2", "cardinal-alternate2-2", "cardinal-alternate2-3", "cardinal-alternate2-4",
           "cardinal-alternate2-5", "cardinal-alternate2-8", "cardinal-alternate2-13", "spellout-ordinal"],
    "ja": ["spellout-numbering", "spellout-cardinal", "spellout-ordinal"],
}
FRACTION = {
    "zh": ("{cardinal}分之{numerator}",
           "GB/T 15835—2011 (Papers/Languages/Chinese/gbt15835-2011_chubanwu_shuzi_yongfa.pdf), section 4.3: "
           "\"1/3 （三分之一）\". The same pattern for other fractions is SILVER: no saved source shows another."),
    "ja": ("{cardinal}分の{numerator}",
           "MEXT 2017, Shogakko gakushu shido yoryo kaisetsu sansu-hen (Papers/Languages/Japonic/Japanese/"
           "mext2017_shogakko_gakushu_shido_yoryo_kaisetsu_sansu.pdf), printed page 106: \"は「二分の一」と読む\". "
           "The same pattern for other fractions is SILVER: no saved source shows another."),
}
# zh reads 兆 only beside a currency word or a lower group, so its forms stop below it
MAXIMUM = {"ja": "9" * 20, "zh": "9" * 12}
# "第" is no cue for 京, so a ja ordinal stops below it
ORDINAL_MAXIMUM = {"ja": "9" * 16, "zh": "9" * 12}
WIKI = "English Wikipedia, Chinese numerals, revision 1382475013"


def form(name: str, maximum: str) -> dict:
    return {"variants": [{"ruleset": name, "reason": "standard"}], "maximum": maximum}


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

    forms = {"cardinal": form("spellout-cardinal", MAXIMUM[lang]), "ordinal": form("spellout-ordinal", ORDINAL_MAXIMUM[lang])}
    if lang == "zh":
        rulesets["spellout-ordinal-zero"] = {
            "source": f"{WIKI}, line 37: \"Usually 零 is preferred, but in some areas, 〇 may be a more common informal "
                      "way to represent zero.\" Line 924: \"205 || [2] [100] [0] [5] || 二百零五\". The ordinal "
                      "prefix 第 follows " + cldr + " %spellout-ordinal, with %spellout-cardinal for the number.",
            "rules": [{"value": "0", "text": "第=%spellout-cardinal="}]}
        forms["cardinal"]["variants"].append({
            "ruleset": "spellout-cardinal-alternate2", "reason": "variant_spelling",
            "source": f"{cldr} %spellout-cardinal-alternate2: \"2: 两;\""})
        forms["ordinal"]["variants"] = [
            {"ruleset": "spellout-ordinal-zero", "reason": "standard", "source": f"{WIKI}, lines 37 and 924"},
            {"ruleset": "spellout-ordinal", "reason": "variant_spelling",
             "source": f"{cldr} %spellout-ordinal \"0: 第=%spellout-numbering=;\", %number2 (line 68): "
                       "\"1: 〇=%spellout-numbering=;\""}]
    forms["ordinal"]["minimum"] = "0"
    block = {"source": cldr + ". The forms stop below " + ("10^20" if lang == "ja" else "10^12") + ".",
             "rulesets": rulesets, "forms": forms,
             "decimal": {"word": None, "places": 3,
                         "source": f"{cldr}, x.x: \"←←点→→→\" (zh) and \"←←・→→→\" (ja). The lexicon reads no decimal "
                                   "marker, because 点 is also the hour word, so a number with decimals has no reading."},
             "fraction": {"limit": 2, "mixed": False, "ordinal": False, "named": {}, "single": "",
                          "denominator": FRACTION[lang][0], "source": FRACTION[lang][1]}}
    splice(Path(f"numtag/lexicon/{lang}.json"), block, check=check)


if __name__ == "__main__":
    write(sys.argv[1], "--check" in sys.argv)
