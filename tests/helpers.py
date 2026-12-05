from numtag import tag_numbers
from numtag.lexicon import (V3_ENTRY_KEYS, V3_SETTINGS, V3_VERSION, V4_VERSION, V5_SETTINGS, V5_VERSION, V6_VERSION, V7_VERSION,
                            V8_SETTINGS, V8_VERSION, V8_WORDS, V9_SETTINGS, V9_VERSION, V10_VERSION, V10_WORDS, V11_VERSION, V11_WORDS,
                            V12_VERSION, V12_WORDS, V13_SCALE_KEYS, V13_VERSION, V14_VERSION, V15_VERSION, V16_VERSION, V17_VERSION, V17_WORDS, V18_VERSION, V19_VERSION, V20_VERSION, V21_SETTINGS, V21_VERSION, V21_WORDS, V22_SETTINGS, V22_VERSION, V23_VERSION, V23_WORDS, SCALE_ROLES,
                            WRITER_VERSION, _v16_keys, _v18_keys, _v4_keys, _variants)


def read(text: str, lang: str, **options) -> list[tuple[str, str, str]]:
    """(words, value, kind) of each mention, after checking each span."""
    mentions = tag_numbers(text, lang, **options)
    for mention in mentions:
        start, end = mention.char_span
        assert text[start:end] == mention.text
    return [(m.text, m.value, m.kind.value) for m in mentions]


def sure(text: str, lang: str) -> list[tuple[str, str, float]]:
    """(words, value, confidence) of each mention."""
    return [(m.text, m.value, round(m.confidence, 1)) for m in tag_numbers(text, lang)]


def holds_v3_keys(data: dict) -> bool:
    """The file holds a key that only version 3 reads."""
    return bool(set(data.get("settings", {})) & V3_SETTINGS) or any(
        set(spec) & V3_ENTRY_KEYS.get(spec["role"], set()) for spec in data.get("entries", ()))


def expected_version(data: dict) -> int:
    """The lowest version that reads the file: 5 for a setting of version 5, 4 for a writer key of version 4, 3 for
    a key of version 3, 2 for a writer block, else 1; 6 for a context cue or a cue word list; 7 for a decimal
    variant_word; 8 for a key of version 8; 9 for a setting of version 9; 10 for a word list of version 10; 11 for a cue key of version 11;
    12 for a word list of version 12; 13 for a scale entry key of version 13; 14 for a fraction variant_words; 15 for a fraction scale_words; 16 for a decimal category key; 17 for a decimal_unit_word list; 18 for a plural entry with equals or an empty zero whole word; 19 for a `variants` key in a case of a form; 20 for a `names` key in a variant of a form; 21 for a setting or a word list of version 21; 22 for a setting of version 22; 23 for a word list of version 23."""
    if set(data.get("words", {})) & V23_WORDS:
        return V23_VERSION
    if set(data.get("settings", {})) & V22_SETTINGS:
        return V22_VERSION
    if set(data.get("settings", {})) & V21_SETTINGS or set(data.get("words", {})) & V21_WORDS:
        return V21_VERSION
    if data.get("writer") and any("names" in variant for variant in _variants(data["writer"])):
        return V20_VERSION
    if data.get("writer") and _v18_keys(data["writer"]):
        return V18_VERSION
    if any("variants" in by for form in ((data.get("writer") or {}).get("forms") or {}).values()
           for by in form.get("case", {}).values() if isinstance(by, dict)):
        return V19_VERSION
    if set(data.get("words", {})) & V17_WORDS:
        return V17_VERSION
    if data.get("writer") and _v16_keys(data["writer"]["decimal"]):
        return V16_VERSION
    if "scale_words" in ((data.get("writer") or {}).get("fraction") or {}):
        return V15_VERSION
    if "variant_words" in ((data.get("writer") or {}).get("fraction") or {}):
        return V14_VERSION
    if any(e["role"] in SCALE_ROLES and set(e) & V13_SCALE_KEYS for e in data.get("entries", ())):
        return V13_VERSION
    if set(data.get("words", {})) & V12_WORDS:
        return V12_VERSION
    if any(set(c) & V11_WORDS for c in data.get("words", {}).get("unspaced_cued_word", {}).get("context", ())):
        return V11_VERSION
    if set(data.get("words", {})) & V10_WORDS:
        return V10_VERSION
    if set(data.get("settings", {})) & V9_SETTINGS:
        return V9_VERSION
    if set(data.get("settings", {})) & V8_SETTINGS or set(data.get("words", {})) & V8_WORDS:
        return V8_VERSION
    if data.get("writer") and "variant_word" in data["writer"]["decimal"]:
        return V7_VERSION
    if any("context" in e for e in data.get("entries", ())) or any(k.startswith("cue_") for k in data.get("words", {})):
        return V6_VERSION
    if set(data.get("settings", {})) & V5_SETTINGS:
        return V5_VERSION
    if data.get("writer") and _v4_keys(data["writer"]):
        return V4_VERSION
    return V3_VERSION if holds_v3_keys(data) else WRITER_VERSION if "writer" in data else 1
