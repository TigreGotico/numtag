"""The lexicon format: version, schema, read-or-refuse and revision."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from dataclasses import fields, replace
from pathlib import Path
from typing import get_origin
from unittest import mock

import jsonschema
import pytest

import numtag
from numtag import lexicon as lexicon_module
from numtag.lexicon import (DEFAULT_SETTINGS, DEFAULT_WORDS, ENTRY_KEYS, FORMAT_VERSION, INFLECTION_KEYS,
                            REQUIRED_SETTINGS, REQUIRED_WORDS, SCALE_OF_KEYS, SCALE_OF_ROLES, SETTINGS, TOP_KEYS, WORD_FIELDS, WORDS,
                            WRITER_ONLY_SETTINGS, Lexicon, UnsupportedLanguageError, load)
from numtag import tagger as tagger_module
from numtag.tagger import lexicon_name

PACKAGE = Path(numtag.__file__).parent
ROOT = Path(__file__).parent.parent
LEXICONS = PACKAGE / "lexicon"
SCHEMA = json.loads((PACKAGE / "lexicon.schema.json").read_text(encoding="utf-8"))
NAMES = sorted(path.stem for path in LEXICONS.glob("*.json"))


def _file(name: str) -> dict:
    return json.loads((LEXICONS / f"{name}.json").read_text(encoding="utf-8"))


class Variants:
    """Lexicons written to a directory that the loader reads in place of the shipped one."""

    def __init__(self, test: unittest.TestCase):
        self._dir = tempfile.TemporaryDirectory()
        test.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name)
        for name in NAMES:
            (self.path / f"{name}.json").symlink_to(LEXICONS / f"{name}.json")
        patch = mock.patch.object(lexicon_module, "_HERE", self.path)
        patch.start()
        test.addCleanup(patch.stop)
        self._names = mock.patch.object(tagger_module, "LEXICONS", tuple(NAMES))
        self._names.start()
        test.addCleanup(self._names.stop)
        test.addCleanup(tagger_module.lexicon_name.cache_clear)

    def write(self, name: str, data: dict) -> None:
        target = self.path / f"{name}.json"
        target.unlink(missing_ok=True)
        target.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tagger_module.LEXICONS = tuple(sorted({*tagger_module.LEXICONS, name}))
        tagger_module.lexicon_name.cache_clear()

    def load(self, name: str, data: dict, base: str):
        """The lexicon that ``data`` makes, named as ``base`` is, so that it compares with it."""
        self.write(name, data)
        return replace(load.__wrapped__(name), lang=base)


class TestSchema(unittest.TestCase):
    def test_the_schema_is_a_schema(self):
        jsonschema.Draft202012Validator.check_schema(SCHEMA)

    def test_every_lexicon_validates_against_the_schema(self):
        validator = jsonschema.Draft202012Validator(SCHEMA)
        for name in NAMES:
            with self.subTest(lexicon=name):
                self.assertEqual([e.message for e in validator.iter_errors(_file(name))], [])

    def test_the_schema_names_the_keys_that_the_loader_reads(self):
        top = SCHEMA["properties"]
        self.assertEqual(set(top), TOP_KEYS)
        self.assertEqual(set(top["settings"]["properties"]), SETTINGS)
        self.assertEqual(set(top["words"]["properties"]), WORDS)
        self.assertEqual(set(top["inflection"]["additionalProperties"]["properties"]), INFLECTION_KEYS)
        self.assertEqual(set(SCHEMA["else"]["then"]["properties"]["settings"]["required"]), REQUIRED_SETTINGS)
        self.assertEqual(set(SCHEMA["else"]["then"]["properties"]["words"]["required"]), REQUIRED_WORDS)
        writer_only = SCHEMA["else"]["else"]["properties"]["settings"]
        self.assertEqual(set(writer_only["required"]), WRITER_ONLY_SETTINGS)
        self.assertEqual(set(writer_only["propertyNames"]["enum"]), WRITER_ONLY_SETTINGS)
        self.assertEqual(top["format_version"], {"const": FORMAT_VERSION})

    def test_a_new_key_raises_the_version(self):
        keys = []
        json.loads(json.dumps(SCHEMA), object_hook=lambda part: keys.extend(part.get("properties", ())) or part)
        found = f"{FORMAT_VERSION} {hashlib.sha256(' '.join(sorted(keys)).encode()).hexdigest()}"
        self.assertEqual(found, "65 2841e5eaf7a3d47c8f4f20424867002b54dd06f6b384e5de6f5484e5f4f6b717",
                         "The keys of the schema or the version changed. Raise FORMAT_VERSION above the one on dev, "
                         "move every lexicon to it, and put the first value here.")

    def test_the_schema_gives_the_default_that_the_loader_uses(self):
        for section, defaults in (("settings", DEFAULT_SETTINGS), ("words", DEFAULT_WORDS)):
            properties = SCHEMA["properties"][section]["properties"]
            for key, default in defaults.items():
                with self.subTest(key=key):
                    self.assertEqual(properties[key]["properties"]["value"]["default"], default)
            for key in set(properties) - set(defaults):
                with self.subTest(required=key):
                    self.assertNotIn("default", properties[key]["properties"]["value"])

    def test_the_converter_of_a_field_gives_the_type_of_the_field(self):
        english = _file("en")
        for f in fields(Lexicon):
            if f.metadata:
                section, key = ("words", f.metadata["list"]) if "list" in f.metadata else ("settings", f.name)
                value = f.metadata["default"] if "default" in f.metadata else english[section][key]["value"]
                with self.subTest(field=f.name):  # the JSON value of an Enum is a str
                    self.assertIsInstance(f.metadata["convert"](json.loads(json.dumps(value))), get_origin(f.type) or f.type)

    def test_the_converter_of_a_word_list_splits_phrases_and_folds_apostrophes(self):
        folded = {"after_short_form", "and_a_half", "and_a_quarter", "article_prefix", "cued_number", "decimal_unit_word",
                  "less_a_quarter", "name_after_number", "name_after_unit", "noun_after_number", "number_name",
                  "ordinal_before_stop",
                  "partitive_cue", "percent_phrase", "vague_clitic", "vague_hundred_counter", "vague_of"}
        for key, f in WORD_FIELDS.items():
            words = ("d'un" if key in folded else "d’un", "mil")
            expected = {tuple[tuple[str, ...], ...]: (words,), tuple[str, ...]: (" ".join(words),),
                        frozenset[str]: {" ".join(words)}}
            with self.subTest(words=key):
                self.assertEqual(f.metadata["convert"](["d’un mil"]), expected[f.type])

    def test_the_schema_names_the_entry_keys_of_each_role(self):
        entry = SCHEMA["properties"]["entries"]["items"]
        self.assertEqual(set(entry["properties"]), set().union(*ENTRY_KEYS.values(), SCALE_OF_KEYS))
        by_role = {}
        for rule in entry["allOf"]:
            if "else" not in rule:
                for role in rule["if"]["properties"]["role"]["enum"]:
                    by_role[role] = set(rule["then"]["propertyNames"]["enum"])
            else:
                scale_of, plain = rule["then"], rule["else"]["then"]
                for role in SCALE_OF_ROLES:
                    by_role[role] = set(plain["propertyNames"]["enum"])
                self.assertEqual(rule["if"]["properties"]["role"]["enum"], list(SCALE_OF_ROLES))
                self.assertEqual(set(scale_of["propertyNames"]["enum"]), SCALE_OF_KEYS)
        self.assertEqual(by_role, {role: set(keys) for role, keys in ENTRY_KEYS.items()})
        self.assertEqual(set(entry["properties"]["role"]["enum"]), set(ENTRY_KEYS))

    def test_the_schema_refuses_what_the_loader_refuses(self):
        validator = jsonschema.Draft202012Validator(SCHEMA)
        bad = _file("fi")
        bad["entries"] = [{"word": "x", "role": "unit", "value": "1", "rank": 3, "source": "s"}]
        self.assertTrue(list(validator.iter_errors(bad)))
        for version in (25, 28):
            bad = _file("fi")
            bad["format_version"] = version
            self.assertTrue(list(validator.iter_errors(bad)))
        bad = _file("ru")
        del bad["writer"]["decimal"]["by_case"]
        self.assertTrue(list(validator.iter_errors(bad)))
        bad = _file("fi")
        del bad["settings"]["scale"]
        self.assertTrue(list(validator.iter_errors(bad)))

    def test_the_schema_reads_a_writer_only_lexicon_and_refuses_more(self):
        validator = jsonschema.Draft202012Validator(SCHEMA)
        good = {"format_version": FORMAT_VERSION, "settings": {key: _file("id")["settings"][key] for key in WRITER_ONLY_SETTINGS},
                "writer": _file("id")["writer"]}
        self.assertEqual([e.message for e in validator.iter_errors(good)], [])
        for bad in ({**good, "entries": []}, {**good, "settings": {**good["settings"], "space_groups": _file("id")["settings"]["space_groups"]}},
                    {key: value for key, value in good.items() if key != "writer"},
                    {**good, "settings": {key: value for key, value in good["settings"].items() if key != "scale"}}):
            with self.subTest(keys=sorted(bad), settings=sorted(bad["settings"])):
                self.assertTrue(list(validator.iter_errors(bad)))


class TestSpecPage(unittest.TestCase):
    def test_the_spec_page_names_every_key_and_every_role(self):
        page = (ROOT / "docs" / "lexicon-format.md").read_text(encoding="utf-8")
        entry = SCHEMA["properties"]["entries"]["items"]["properties"]
        for key in sorted(TOP_KEYS | SETTINGS | WORDS | INFLECTION_KEYS | set(entry) | set(ENTRY_KEYS)):
            with self.subTest(key=key):
                self.assertIn(f"`{key}`", page)

    def test_the_spec_page_gives_each_setting_its_default(self):
        page = (ROOT / "docs" / "lexicon-format.md").read_text(encoding="utf-8")
        table = page.partition("\n## Settings\n")[2].partition("\n## ")[0]
        shown = dict(re.findall(r"^\| `(\w+)` \| [^|]+ \| ([^|]+) \|", table, re.MULTILINE))
        self.assertEqual(set(shown), SETTINGS)
        for key, default in shown.items():
            value = DEFAULT_SETTINGS.get(key)
            with self.subTest(key=key):
                self.assertEqual(default, "required" if key in REQUIRED_SETTINGS else
                                 "none" if value is None else f"`{json.dumps(value)}`")

    def test_the_spec_page_names_each_word_list_and_says_whether_it_is_required(self):
        page = (ROOT / "docs" / "lexicon-format.md").read_text(encoding="utf-8")
        table = page.partition("\n## Word lists\n")[2].partition("\n## ")[0]
        shown = dict(re.findall(r"^\| `(\w+)` \| (yes|no) \|", table, re.MULTILINE))
        self.assertEqual(shown, {key: "yes" if key in REQUIRED_WORDS else "no" for key in WORDS})


class TestVersion(unittest.TestCase):
    def test_every_lexicon_names_the_version(self):
        for name in NAMES:
            with self.subTest(lexicon=name):
                self.assertEqual(_file(name)["format_version"], FORMAT_VERSION)

    def test_the_one_version_loads(self):
        variants = Variants(self)
        variants.write("variant", _file("en"))
        self.assertEqual(load.__wrapped__("variant").ordinal_suffixes, load.__wrapped__("en").ordinal_suffixes)

    def test_a_lexicon_with_another_version_is_refused_by_name(self):
        variants = Variants(self)
        for version in (25, 64, 0, "65", None):
            data = _file("en")
            data["format_version"] = version
            variants.write("variant", data)
            with self.subTest(version=version), self.assertRaisesRegex(
                    ValueError, rf"variant: format_version {version!r} is unknown; this loader reads version 65"):
                load.__wrapped__("variant")

    def test_a_lexicon_with_no_required_key_is_refused_by_name(self):
        variants = Variants(self)
        for section, key in (("settings", "joiner_after_hundred"), ("words", "range_cue")):
            data = _file("en")
            del data[section][key]
            variants.write("variant", data)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, f"variant: the {section} have no '{key}'"):
                load.__wrapped__("variant")

    def test_a_value_of_the_wrong_type_is_refused_by_name(self):
        variants = Variants(self)
        for section, key, value in (("words", "vague_of", [5]), ("words", "cue_determiner", "um"), ("words", "joiner", None),
                                    ("settings", "clock_half", "yes"), ("settings", "joiner_unit_ten", "sometimes"),
                                    ("settings", "cardinal_count_top", "3")):
            data = _file("pt-PT")
            data[section][key] = {"value": value, "source": "test"}
            variants.write("variant", data)
            with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, f"variant: the .*{key}'"):
                load.__wrapped__("variant")

    def test_the_order_of_the_readings_does_not_depend_on_the_hash_seed(self):
        code = "from numtag.lexicon import load; print(list(load('el').readings))"
        runs = {subprocess.run([sys.executable, "-c", code], env={**os.environ, "PYTHONHASHSEED": seed}, capture_output=True,
                               text=True, encoding="utf-8", check=True).stdout for seed in "0123"}
        self.assertEqual(len(runs), 1)

    def test_a_lexicon_with_no_version_is_refused_by_name(self):
        variants = Variants(self)
        data = _file("en")
        del data["format_version"]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: format_version None is unknown"):
            load.__wrapped__("variant")

    def test_a_base_lexicon_with_an_unknown_version_is_refused_by_name(self):
        variants = Variants(self)
        base = _file("pt-PT")
        base["format_version"] = 28
        variants.write("base", base)
        variants.write("variant", {**_file("pt-BR"), "extends": "base"})
        with self.assertRaisesRegex(ValueError, "base: format_version 28 is unknown"):
            load.__wrapped__("variant")

    def test_a_cue_of_unspaced_cued_word_needs_a_verdict_that_it_reads(self):
        variants = Variants(self)
        data = _file("zh")
        data["words"]["unspaced_cued_word"]["context"] = [{"next": ["次"], "then": "homograph", "source": "test"}]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: a cue of 'unspaced_cued_word' needs"):
            load.__wrapped__("variant")
        self.assertTrue(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))

    def test_a_class_then_word_cue_needs_its_class(self):
        variants = Variants(self)
        data = _file("zh")
        data["words"]["unspaced_cued_word"]["context"] = [{"next": ["@missing+次"], "then": "number", "source": "test"}]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: the cue class '@missing' has no word list 'cue_missing'"):
            load.__wrapped__("variant")

    def test_a_class_then_word_cue_needs_one_word(self):
        for item in ("@zh_numeral+", "@zh_numeral+次+日"):
            with self.subTest(item=item):
                variants = Variants(self)
                data = _file("zh")
                data["words"]["unspaced_cued_word"]["context"] = [{"next": [item], "then": "number", "source": "test"}]
                variants.write("variant", data)
                with self.assertRaisesRegex(ValueError, "variant: the cue .* needs one word after"):
                    load.__wrapped__("variant")
                self.assertTrue(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))

    def test_schema_refuses_a_cue_with_no_class_name(self):
        def errors(item):
            data = _file("zh")
            data["words"]["unspaced_cued_word"]["context"] = [{"next": [item], "then": "number", "source": "test"}]
            return list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data))
        self.assertTrue(errors("@+次"))
        for item in ("C++", "a+b", "@zh_numeral+次"):
            with self.subTest(item=item):
                self.assertFalse(errors(item))

    def test_a_cue_with_words_applies_only_to_those_words(self):
        variants = Variants(self)
        data = _file("zh")
        data["words"]["unspaced_cued_word"]["context"] = [{"words": ["周一"], "next": ["次"], "then": "number", "source": "test"}]
        self.assertFalse(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))
        variants.write("variant", data)
        cues = load.__wrapped__("variant").unspaced_cues
        self.assertEqual((len(cues["周一"]), len(cues["周二"])), (1, 0))
        data["words"]["unspaced_cued_word"]["context"][0]["words"] = ["周八"]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: the cue words '周八' are not in 'unspaced_cued_word'"):
            load.__wrapped__("variant")

    def test_fraction_alone_before_keeps_a_count_out_of_the_fraction(self):
        text = "in groep acht twee derde van de leerlingen"
        self.assertEqual([m.value for m in numtag.tag_numbers(text, "nl")], ["8", "2/3"])
        data = _file("nl")
        data["words"]["fraction_alone_before"]["value"] = []
        Variants(self).write("nl-BE", data)
        self.assertEqual([m.value for m in numtag.tag_numbers(text, "nl-BE")], ["26/3"])

    def test_whole_fraction_before_keeps_the_whole_fraction(self):
        self.assertEqual([m.value for m in numtag.tag_numbers("drie derde plus twee", "nl")], ["1", "2"])
        data = _file("nl")
        data["words"]["whole_fraction_before"]["value"] = ["van"]
        Variants(self).write("nl-SR", data)
        self.assertEqual([m.value for m in numtag.tag_numbers("drie derde plus twee", "nl-SR")], ["3", "3", "2"])

    def test_a_variant_name_is_a_list_of_lower_case_words(self):
        for bad in ([], ["Joined"], "joined", ["two words"]):
            variants = Variants(self)
            data = _file("ar")
            data["writer"]["forms"]["cardinal"]["variants"][1]["names"] = bad
            variants.write("variant", data)
            with self.assertRaisesRegex(ValueError, "'names' is a non-empty list of lower-case words"):
                load.__wrapped__("variant")

    def test_whole_only_is_true_on_a_variant_after_the_first(self):
        for place, value in ((0, True), (1, False), (1, "yes")):
            variants = Variants(self)
            data = _file("mt")
            data["writer"]["forms"]["cardinal"]["variants"][place]["whole_only"] = value
            variants.write("variant", data)
            with self.assertRaisesRegex(ValueError, "variant: form 'cardinal': 'whole_only' is true, on a variant after the first"):
                load.__wrapped__("variant")

    def test_a_decimal_whole_key_that_is_no_plural_category_is_refused_by_name(self):
        variants = Variants(self)
        data = _file("cs")
        data["writer"]["decimal"]["by_case"]["nominative"]["whole"]["many"] = "celých"
        self.assertTrue(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)) == [])
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: unknown key 'many' in the whole word of decimal case 'nominative'"):
            load.__wrapped__("variant")

    def test_place_words_need_the_number_read_and_a_word_for_each_place(self):
        for change, message in (({"read": "digits"}, "need the decimal read 'number' and no other"),
                                ({"variant_read": ["digits"]}, "need the decimal read 'number' and no other"),
                                ({"place_words": ["оннан", "жүзден"]}, "are fewer than 'places'")):
            data = _file("kk")
            data["writer"]["decimal"].update(change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, f"variant: the decimal 'place_words' {message}"):
                lexicon_module._check("variant", data)

    def test_a_cue_of_cued_number_needs_a_verdict_that_it_reads(self):
        variants = Variants(self)
        data = _file("zh")
        data["words"]["cued_number"]["context"] = [{"next": ["余"], "then": "homograph", "source": "test"}]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: a cue of 'cued_number' needs"):
            load.__wrapped__("variant")
        self.assertTrue(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))

    def test_before_decimals_is_a_key_of_a_value_entry(self):
        variants = Variants(self)
        data = _file("vi")
        zero = next(e for e in data["entries"] if e["word"] == "không" and e["role"] == "unit")
        self.assertTrue(zero["before_decimals"] and zero["bound"])
        zero["role"] = "ordinal_ending"
        del zero["value"], zero["bound"]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "before_decimals"):
            load.__wrapped__("variant")
        self.assertTrue(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))

    def test_cued_and_next_place_are_keys_of_a_value_entry(self):
        for key in ("cued", "next_place"):
            variants = Variants(self)
            data = _file("vi")
            four = next(e for e in data["entries"] if e["word"] == "tư")
            self.assertTrue(four[key] and four["bound"])
            half = next(e for e in data["entries"] if e["role"] == "half")
            half[key] = True
            variants.write("variant", data)
            with self.assertRaisesRegex(ValueError, key):
                load.__wrapped__("variant")
            self.assertTrue(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))

    def test_a_cue_of_homograph_number_may_match_every_neighbour(self):
        variants = Variants(self)
        data = _file("ko")
        data["words"]["homograph_number"] = {"value": ["구조"], "source": "test", "context": [{"then": "word", "source": "test"}]}
        self.assertFalse(list(jsonschema.Draft202012Validator(SCHEMA).iter_errors(data)))
        variants.write("variant", data)
        self.assertEqual([c.then for c in load.__wrapped__("variant").homograph_cues["구조"]], ["word"])

    def test_the_decimal_ruleset_is_a_rule_set_of_the_writer(self):
        variants = Variants(self)
        data = _file("ko")
        data["writer"]["decimal"]["ruleset"] = "bogus"
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: the decimal ruleset 'bogus' is not in the rule sets"):
            load.__wrapped__("variant")

    def test_only_unspaced_cued_word_holds_a_context(self):
        variants = Variants(self)
        data = _file("zh")
        data["words"]["unspaced_word"]["context"] = data["words"]["unspaced_cued_word"]["context"]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "variant: unknown key 'context' in words 'unspaced_word'"):
            load.__wrapped__("variant")

class TestUnknownKeys(unittest.TestCase):
    def refused(self, variants: Variants, data: dict, where: str) -> None:
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, rf"variant: unknown key 'bogus' in {where}"):
            load.__wrapped__("variant")

    def test_an_unknown_key_is_refused_by_name_at_every_level(self):
        variants = Variants(self)

        def edit(name, change):
            data = _file(name)
            change(data)
            return data

        self.refused(variants, edit("en", lambda d: d.update(bogus=1)), "the lexicon")
        self.refused(variants, edit("en", lambda d: d["settings"].update(bogus={"value": 1, "source": "s"})),
                     "settings")
        self.refused(variants, edit("en", lambda d: d["words"].update(bogus={"value": [], "source": "s"})), "words")
        self.refused(variants, edit("en", lambda d: d["settings"]["scale"].update(bogus=1)), "settings 'scale'")
        self.refused(variants, edit("en", lambda d: d["words"]["joiner"].update(bogus=1)), "words 'joiner'")
        self.refused(variants, edit("fi", lambda d: next(iter(d["inflection"].values())).update(bogus=1)),
                     "inflection")
        self.refused(variants, edit("ar", lambda d: d["settings"]["native_digits"]["value"].update(bogus=1)),
                     "setting 'native_digits'")
        self.refused(variants, edit("pt-BR", lambda d: d["settings"].update(bogus={"value": 1, "source": "s"})),
                     "settings")

    def test_an_unknown_entry_key_is_refused_for_every_role(self):
        variants = Variants(self)
        entries = {}
        for name in NAMES:
            for entry in _file(name).get("entries", ()):
                if "scale_of" not in entry:
                    entries.setdefault(entry["role"], (name, entry))
        self.assertEqual(set(entries), set(ENTRY_KEYS))
        for role, (name, entry) in entries.items():
            data = _file(name)
            data["entries"] = [{**entry, "bogus": 1}]
            with self.subTest(role=role):
                variants.write("variant", data)
                with self.assertRaisesRegex(ValueError, rf"unknown key 'bogus' in entry {entry['word']!r} of role"):
                    load.__wrapped__("variant")

    def test_a_key_of_another_role_is_refused(self):
        variants = Variants(self)
        for role, key in (("unit", "rank"), ("half", "value"), ("ordinal_suffix", "plural"),
                          ("vague_quantifier", "gender"), ("ten", "scale_of")):
            entry = next(e for e in _file("en")["entries"] if e["role"] == role) if role != "vague_quantifier" \
                else next(e for e in _file("hr")["entries"] if e["role"] == role)
            data = _file("en" if role != "vague_quantifier" else "hr")
            data["entries"] = [{**entry, key: "1"}]
            with self.subTest(role=role, key=key):
                variants.write("variant", data)
                with self.assertRaisesRegex(ValueError, rf"unknown key {key!r} in entry"):
                    load.__wrapped__("variant")

    def test_a_denominator_that_names_a_scale_word_reads_no_value(self):
        variants = Variants(self)
        data = _file("en")
        entry = next(e for e in data["entries"] if "scale_of" in e)
        data["entries"] = [{**entry, "value": "5"}]
        variants.write("variant", data)
        with self.assertRaisesRegex(ValueError, "unknown key 'value' in entry"):
            load.__wrapped__("variant")


# A key that no reading depends on: it cites the source of its value.
NO_EFFECT = {"source": "the source of a rule is read by people and by tests/test_lexicon.py",
             "default_case": "the writer reads it, and tests/test_ar_lects.py checks it"}

# Lexicons that give each key a place to act, in the order tried.
CANDIDATES = ("en", "fi", "ar", "tr", "hu", "fr-FR", "ro", "de", "pt-PT", "fa", "el", "sr", "lt", "hr", "ko")


def _different(spec: dict, current):
    """A value of the same shape as ``current`` that ``spec`` allows and that differs from it."""
    if "enum" in spec:
        return next(item for item in spec["enum"] if item != current)
    kind = spec["type"]
    if isinstance(kind, list):
        return None if current else {"digits": ["٠١٢٣٤٥٦٧٨٩"], "decimal_mark": "٫", "group_mark": "٬"}
    if kind == "boolean":
        return not current
    if kind == "integer":
        return (current or 0) + 1
    if kind == "string":
        return (current or "") + "x"
    if kind == "array":
        return [] if current else ["zz"]
    if kind == "object":
        return {k: v for k, v in current.items() if k != next(iter(current))} if current else {"q": "w"}
    raise AssertionError(kind)


def _value_spec(section: str, key: str) -> dict:
    return SCHEMA["properties"][section]["properties"][key]["properties"]["value"]


class TestReadOrRefuse(unittest.TestCase):
    """Each key set away from its default in a copy of a lexicon changes the loaded Lexicon."""

    def changes(self, variants: Variants, edits) -> bool:
        """True when some candidate lexicon, edited by ``edits(data)``, loads as another Lexicon."""
        for name in CANDIDATES:
            data = _file(name)
            if edits(data) is False:
                continue
            if variants.load("variant", data, name) != replace(load.__wrapped__(name), lang=name):
                return True
        return False

    def test_every_setting_changes_the_lexicon(self):
        variants = Variants(self)
        for key in sorted(SETTINGS):
            if key in NO_EFFECT:
                continue

            def edit(data, key=key):
                item = data["settings"].setdefault(key, {"source": "test"})
                item["value"] = _different(_value_spec("settings", key), item.get("value", DEFAULT_SETTINGS.get(key)))

            with self.subTest(setting=key):
                self.assertTrue(self.changes(variants, edit))

    def test_every_word_list_changes_the_lexicon(self):
        variants = Variants(self)
        for key in sorted(WORDS):
            def edit(data, key=key):
                item = data["words"].setdefault(key, {"source": "test"})
                item["value"] = _different(_value_spec("words", key), item.get("value", []))

            with self.subTest(words=key):
                self.assertTrue(self.changes(variants, edit))

    def test_every_inflection_key_changes_the_lexicon(self):
        variants = Variants(self)
        properties = SCHEMA["properties"]["inflection"]["additionalProperties"]["properties"]
        for key in sorted(INFLECTION_KEYS - {"source"}):
            def edit(data, key=key):
                if "inflection" not in data:
                    return False
                for item in data["inflection"].values():
                    item[key] = _different(properties[key], item.get(key, False))

            with self.subTest(inflection=key):
                self.assertTrue(self.changes(variants, edit))

    def test_every_entry_key_changes_the_lexicon(self):
        variants = Variants(self)
        properties = SCHEMA["properties"]["entries"]["items"]["properties"]
        for key in sorted(set(properties) - set(NO_EFFECT)):
            roles = [role for role, keys in ENTRY_KEYS.items() if key in keys]
            if key == "scale_of":
                roles = ["denominator"]
            elif key == "role":
                roles = ["unit", "ten"]

            def edit(data, key=key, roles=roles):
                # Entries that hold the key come first, so that its value moves away from the data's.
                held = [e for e in data["entries"] if e["role"] in roles and key in e]
                free = [e for e in data["entries"] if e["role"] in roles and key not in e
                        and ("scale_of" in e) == (key == "scale_of")]
                if not held and not free or key == "stems" and "inflection" not in data:
                    return False
                for entry in (held or free)[:1]:
                    spec = properties[key]
                    if key == "stems":
                        entry[key] = {"zz": [next(iter(data["inflection"]))]}
                    elif key == "scale_of":
                        entry[key] = "trillion" if entry.get(key) == "billion" else "billion"
                    elif key == "role":
                        entry[key] = "ten" if entry["role"] == "unit" else "unit"
                    elif key == "gender":
                        entry[key] = next(g for g in spec["enum"] if g != entry.get(key))
                    elif key in ("value", "rank") and isinstance(entry.get(key), int):
                        entry[key] = entry[key] + 1
                    elif key == "value":
                        entry[key] += "1"
                    elif key == "context":
                        # a lone word that starts or ends a run is no number
                        entry[key] = [] if entry.get(key) else [{"prev": ["@end"], "then": "word", "source": "s"},
                                                                {"next": ["@end"], "then": "word", "source": "s"}]
                    elif key in ("ambiguous_forms", "excluded_forms", "weak_forms") and key not in entry:
                        entry[key] = [entry["word"]]
                    else:
                        entry[key] = _different(spec, entry.get(key))

            with self.subTest(entry=key):
                self.assertTrue(self.changes(variants, edit))

    def test_every_key_that_has_no_effect_says_so(self):
        every = set(SETTINGS) | set(WORDS) | INFLECTION_KEYS | set(SCHEMA["properties"]["entries"]["items"]["properties"])
        self.assertLessEqual(set(NO_EFFECT), every)


class TestRevision(unittest.TestCase):
    @staticmethod
    def sha256(data: dict) -> str:
        canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def test_a_revision_is_the_sha256_of_the_canonical_bytes_of_the_file(self):
        for name in NAMES:
            data = _file(name)
            if "extends" not in data:
                with self.subTest(lexicon=name):
                    self.assertEqual(numtag.revision(name), self.sha256(data))

    def test_the_revision_of_a_lexicon_with_a_base_covers_the_base(self):
        base, derived = _file("pt-PT"), _file("pt-BR")
        merged = {"format_version": base["format_version"],
                  "settings": {**base["settings"], **derived["settings"]},
                  "words": {**base["words"], **derived.get("words", {})},
                  "inflection": {},
                  "entries": base["entries"] + derived["entries"],
                  "writer": derived["writer"]}
        self.assertEqual(numtag.revision("pt-BR"), self.sha256(merged))

    def test_every_lexicon_has_its_own_revision(self):
        revisions = {numtag.revision(name) for name in NAMES}
        self.assertEqual(len(revisions), len(NAMES))
        self.assertTrue(all(len(r) == 64 and set(r) <= set("0123456789abcdef") for r in revisions))

    def test_a_language_tag_reads_the_revision_of_its_lexicon(self):
        self.assertEqual(numtag.revision("pt"), numtag.revision("pt-PT"))
        self.assertEqual(numtag.revision("pt_br"), numtag.revision("pt-BR"))
        self.assertEqual(numtag.revision("no"), numtag.revision("nb"))
        self.assertEqual(numtag.revision("de-AT"), numtag.revision("de"))

    def test_a_changed_setting_or_word_changes_the_revision(self):
        variants = Variants(self)
        data = _file("en")
        variants.write("variant", data)
        before = lexicon_module.revision.__wrapped__("variant")
        data["settings"]["decimal_mark"]["value"] = "x"
        variants.write("variant", data)
        self.assertNotEqual(lexicon_module.revision.__wrapped__("variant"), before)

    def test_a_changed_base_changes_the_revision_of_the_lexicon_that_extends_it(self):
        variants = Variants(self)
        variants.write("base", _file("pt-PT"))
        variants.write("variant", {**_file("pt-BR"), "extends": "base"})
        before = lexicon_module.revision.__wrapped__("variant")
        base = _file("pt-PT")
        base["settings"]["decimal_mark"]["value"] = "x"
        variants.write("base", base)
        self.assertNotEqual(lexicon_module.revision.__wrapped__("variant"), before)

    def test_an_unknown_language_has_no_revision(self):
        with self.assertRaises(UnsupportedLanguageError):
            numtag.revision("xx")


class TestLanguageTags(unittest.TestCase):
    def test_a_bare_tag_reads_the_default_region_of_its_language(self):
        for tag, name in [("pt", "pt-PT"), ("fr", "fr-FR"), ("no", "nb")]:
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), name)

    def test_every_lexicon_is_read_by_its_name_in_every_spelling(self):
        for name in NAMES:
            for spelling in (name, name.upper(), name.replace("-", "_"), name.lower().replace("-", "_")):
                with self.subTest(spelling=spelling):
                    self.assertEqual(lexicon_name(spelling), name)

    def test_a_code_that_names_a_language_another_way_reads_its_lexicon(self):
        for tag, name in [("deu", "de"), ("eng", "en"), ("fra", "fr-FR"), ("por", "pt-PT"), ("spa", "es"),
                          ("iw", "he"), ("in", "id"), ("nob", "nb"), ("nno", "nn"), ("nor", "nb"), ("zlm", "ms"),
                          ("pt-Latn-BR", "pt-BR")]:
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), name)
                self.assertEqual(numtag.revision(tag), numtag.revision(name))

    def test_a_language_that_linguatag_places_near_a_lexicon_reads_it(self):
        for tag, name in [("gsw", "de-CH"), ("hbs", "sr-Latn"), ("sh", "sr-Latn"), ("arz", "arz"), ("ars", "ars"),
                          ("arb", "ar"), ("ajp", "apc"), ("azj", "az"), ("ekk", "et"), ("pes", "fa")]:
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), name)

    def test_an_unknown_region_and_a_trailing_separator_read_the_language(self):
        for tag in ("pt-ZZ", "PT_zz", "pt-BR-", "pt_BR_", "pt-BR--"):
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), "pt-PT")

    def test_a_script_before_the_region_reads_the_region(self):
        for tag in ("pt-Latn-BR", "pt_Latn_BR", "pt-Latn_BR"):
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), "pt-BR")

    def test_a_region_without_a_lexicon_reads_the_language(self):
        for tag, name in [("de-AT", "de"), ("fr-CA", "fr-FR"), ("pt-AO", "pt-PT"), ("en-AU", "en"), ("ar-EG", "ar"),
                          ("sr-Latn-BA", "sr-Latn"), ("sr-Latn-ME", "sr-Latn"), ("sr-Latn-XK", "sr-Latn"),
                          ("sr-BA", "sr"), ("sr-ME", "sr-Latn"), ("sr-Cyrl-BA", "sr"), ("zh-Hant-TW", "zh"), ("az-Arab-IR", "az")]:
            with self.subTest(tag=tag):
                self.assertEqual(lexicon_name(tag), name)

    def test_a_padded_bare_tag_reads_the_default_region(self):
        self.assertEqual(lexicon_name(" pt "), "pt-PT")

    def test_a_padded_region_tag_reads_its_region(self):
        for tag in (" pt-BR", "pt-BR "):
            self.assertEqual(lexicon_name(tag), "pt-BR")

    def test_bosnian_reads_a_thousand_of_hiljada(self):
        self.assertEqual([(m.text, m.value) for m in numtag.tag_numbers("dvije hiljade i petsto", "bs")],
                         [("dvije hiljade i petsto", "2500")])

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="https://github.com/TigreGotico/numtag/issues/291")
    def test_swiss_german_reads_its_twenty(self):
        self.assertEqual([(m.text, m.value) for m in numtag.tag_numbers("zwänzg", "gsw")], [("zwänzg", "20")])

    def test_egyptian_arabic_reads_its_twenty_two(self):
        self.assertEqual([(m.text, m.value) for m in numtag.tag_numbers("اتنين وعشرين", "arz")],
                         [("اتنين وعشرين", "22")])

    def test_a_language_without_a_lexicon_is_refused_in_every_spelling(self):
        for tag in ("xx", "XX_US", "", " "):
            with self.subTest(tag=tag), self.assertRaises(UnsupportedLanguageError):
                numtag.tag_numbers("21", tag)
