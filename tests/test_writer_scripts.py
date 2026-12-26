"""The writer blocks and the allow-list entries are what their scripts write."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import golden_writers

ROOT = Path(__file__).parent.parent
LEXICONS = ROOT / "numtag" / "lexicon"
WRITERS = sorted(path.stem for path in LEXICONS.glob("*.json")
                 if json.loads(path.read_text(encoding="utf-8")).get("writer"))
sys.path.insert(0, str(ROOT / "scripts"))
import writer_rbnf  # noqa: E402
from writer_ar_lects import LECTS  # noqa: E402
from writer_rbnf import SCRIPTS as RBNF_SCRIPTS, TABLE  # noqa: E402

# scripts/writer_<lang>.py writes the lexicon <lang> or each variety <lang>-*; scripts/writer_ar_lects.py writes each
# Arabic lect of its table, and scripts/writer_rbnf.py each language of its table.
SCRIPTS = [(path.name, name) for path in sorted((ROOT / "scripts").glob("writer_*.py"))
           for name in WRITERS if name.split("-")[0] == path.stem.removeprefix("writer_")] + [
    ("writer_ar_lects.py", lect) for lect in sorted(LECTS)] + [("writer_rbnf.py", lang) for lang in sorted([*TABLE, *RBNF_SCRIPTS])]


def check(script: str, lang: str) -> None:
    run = subprocess.run([sys.executable, f"scripts/{script}", lang, "--check"], cwd=ROOT,
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stderr


def test_every_writer_script_writes_a_lexicon():
    scripts = sorted(path.name for path in (ROOT / "scripts").glob("writer_*.py"))
    assert sorted({script for script, _ in SCRIPTS}) == scripts


@pytest.mark.parametrize(("script", "lang"), SCRIPTS)
def test_the_writer_block_is_what_the_script_writes(script, lang):
    check(script, lang)


@pytest.mark.parametrize(("changes", "message"), [
    ({"ruleset": {}}, "sw: unknown key ruleset in TABLE"),
    ({"rules": {}}, "sw: unknown key rules in TABLE"),
    ({"replaces": {}, "maximun": {}}, "sw: unknown key maximun, replaces in TABLE"),
    ({"rulesets": {"thousand": ("a source", [("1", "moja;")])}}, "sw: no rule reads the rule set thousand of TABLE"),
    ({"round": {("cardinal", "10"): ("kumi;", "a source")}}, "sw: no rule reads the rule set cardinal of TABLE"),
    ({"rulesets": {"spellout-cardinal": (None, [("10", "kumi;")])}}, "sw: no source for the rule spellout-cardinal 10 of TABLE"),
])
def test_a_typing_error_in_the_table_of_the_rbnf_writers_stops_the_script(changes, message, monkeypatch):
    monkeypatch.setitem(writer_rbnf.TABLE, "sw", {**writer_rbnf.TABLE["sw"], **changes})
    with pytest.raises(SystemExit) as stop:
        writer_rbnf.block("sw")
    assert stop.value.code == message


def test_the_allow_list_entries_are_what_the_script_writes(subtests):
    langs = sorted({row["lang"] for row in golden_writers.stored() if golden_writers.has_writer(row["lang"])})
    assert {"id", "ms", "pt-PT", "es", "nb"} <= set(langs)
    for lang in langs:
        with subtests.test(lang=lang):
            check("allow_list.py", lang)
