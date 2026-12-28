"""Write the writer block of bs (Bosnian): the rule sets of hr with the Bosnian scale words.

usage: python scripts/writer_bs.py [bs] [--check]

Bosnian and Croatian build a number in the same way, so this script reads the writer block of ``hr.json`` and changes only
the words that differ: hiljadu, milion, bilion and their forms, hiljaditi, milioniti and hiljaditina. It leaves out the
variants with "šesto", because § 326 of the Bosnian norm has only "šeststo" for 600. The other keys of the block come from hr
through ``extends``. Run scripts/writer_hr.py first.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from splice_writer import splice

LEXICONS = Path(__file__).parents[1] / "numtag/lexicon"
PAPERS = "Papers/Languages/Slavic/Serbo-Croatian/"
PRAVOPIS = "Halilović, Pravopis bosanskoga jezika (" + PAPERS + "halilovic_pravopis_bosanskoga_jezika_skolski.txt)"
WIKT = "Wiktionary (en), \"{0}\" (knowledge/wiki/audits/numtag/lexicons/sr/pages/wikt-{0}.txt)"
CLDR = "CLDR RBNF bs (common/rbnf/bs.xml; scripts/cldr/bs.xml)"
OMNIGLOT = "Omniglot, \"Numbers in Bosnian\" (" + PAPERS + "omniglot_bosnian_numbers.html)"

# A longer stem stands before the shorter one that it starts with.
WORDS = {"tisuć": "hiljad", "milijunt": "milionit", "milijun": "milion", "bilijunt": "bilionit", "bilijun": "bilion"}
SOURCE = (
    "The rule sets of numtag/lexicon/hr.json with the Bosnian scale words. " + PRAVOPIS + ", § 334: \"hiljadu devet\", "
    "\"stotina osamdeset peta ( 1 985.)\", \"dvadeset\", \"jedan (2 1 ), šezdeset dva (62), sto dvadeset osam ( 1 28)\"; § 326: "
    "\"dvadeset, trideset, šezdeset,\", \"dvjesta l dvjesto, četiristo, petsto, šeststo, devetsto\"; § 333 permits both words, "
    "\"hiljada l tisuća, milion l milijun, milijarda\", and the writer takes the first of each pair, as " + CLDR
    + " does: \"←%spellout-cardinal-feminine← hiljada[ →→];\", \"←%spellout-cardinal-masculine← milion[ →→];\". "
    "The forms are those of " + WIKT.format("hiljada") + ", \"Declension of hȉljada (Bosnian, Croatian)\", and "
    + WIKT.format("milion") + ", \"Declension of milion\"; CLDR 47 (Unicode, common/main/bs.xml) counts with them in its long "
    "compact decimals: \"0 hiljada\", \"0 hiljade\", \"0 milion\", \"0 miliona\", \"0 milijarde\", \"0 bilion\". "
    + OMNIGLOT + ": \"dva (m) dvije (f)\", \"hiljaditi\", \"milioniti\". SILVER: «bilioniti» follows «milioniti»")
PART = (". The part of 1000 is «hiljaditina»: " + WIKT.format("hiljada") + ", \"Fractional: hiljaditina, tisućitina\". No source "
        "gives a noun for a millionth, so that denominator raises UnsupportedFormError")


def bosnian(text: str) -> str:
    for croatian, word in WORDS.items():
        text = text.replace(croatian, word)
    return text


def rule(name: str, croatian: dict) -> dict:
    text = croatian["text"]
    if name.startswith("part"):
        text = text.replace("tisućin", "hiljaditin")
        if croatian["value"] == "1000000":
            text = "=%no-part=;"
    return {"value": croatian["value"], "text": bosnian(text)}


def without_sesto(variants: list) -> list:
    return [variant for variant in variants if "sesto" not in variant.get("names", ())]


base = json.loads((LEXICONS / "hr.json").read_text(encoding="utf-8"))["writer"]
block = {"source": SOURCE, "rulesets": {
    name: {"source": SOURCE + (PART if name.startswith("part") else ""), "rules": [rule(name, r) for r in rules["rules"]]}
    for name, rules in base["rulesets"].items() if rules["rules"] and not name.endswith("-sesto")}}
cardinal = base["forms"]["cardinal"]
block["forms"] = {**base["forms"], "cardinal": {
    **cardinal,
    "variants": without_sesto(cardinal["variants"]),
    "gender": {gender: without_sesto(variants) for gender, variants in cardinal["gender"].items()}}}
splice(LEXICONS / "bs.json", block, check="--check" in sys.argv)
