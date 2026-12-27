"""scripts/regen.py has a step for every generated file, and a clean tree passes its check."""
import gzip
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import numtag

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import language_table  # noqa: E402
import regen  # noqa: E402
import writers_summary  # noqa: E402

GENERATED = [
    *(str(p.relative_to(ROOT)) for p in (ROOT / "tests/golden/readings").glob("*.jsonl.gz")),
    "benchmarks/results.json",
    "docs/languages/index.md",
    *(f"numtag/lexicon/{p.stem}.json" for p in (ROOT / "numtag/lexicon").glob("*.json")
      if json.loads(p.read_text(encoding="utf-8")).get("writer")),
    *(str(p.relative_to(ROOT)) for p in (ROOT / "tests/golden/onp-writers-allow").glob("*.json")),
    *(str(p.relative_to(ROOT)) for p in (ROOT / "docs/img").glob("*.json")),
    *(str(p.relative_to(ROOT)) for p in (ROOT / "docs/img").glob("*.png")),
    *(str(p.relative_to(ROOT)) for p in (ROOT / "tests/golden/revisions").glob("*.txt")),
    "benchmarks/writers_summary.json",
    "docs/known-defects.md",
]
FLOORS = ["tests/gold_floor.json", "tests/hf_benchmark_floor.json"]


def covered(path: str) -> bool:
    return any(Path(path).match(pattern) for _, _, _, patterns in regen.STEPS for pattern in patterns)


@pytest.mark.parametrize("path", GENERATED)
def test_a_step_writes_each_generated_file(path):
    assert covered(path), f"no step of scripts/regen.py writes {path}"


def test_no_step_writes_a_floor():
    assert not [path for path in FLOORS if covered(path)]


def test_every_maker_script_has_a_command():
    commands = {c[1] for _, write, _, _ in regen.STEPS for c in write}
    makers = {str(p.relative_to(ROOT)) for pattern in ("scripts/writer_*.py", "docs/img/plot_*.py")
              for p in ROOT.glob(pattern) if p.name != "plot_style.py"}
    assert makers <= commands, sorted(makers - commands)
    assert {"tests/golden.py", "scripts/language_table.py", "scripts/allow_list.py", "scripts/rulings.py"} <= commands


def test_the_guide_lists_each_step_in_its_order():
    rows = (ROOT / "docs" / "adding-a-language.md").read_text(encoding="utf-8").split("| Step | Writes |")[1].split("\n\n")[0]
    assert re.findall(r"^\| `([^`]+)`", rows, re.M) == [step[0] for step in regen.STEPS]


@pytest.mark.parametrize("step", ["writers-summary", "revisions", "figures", "rulings", "known-defects"])
def test_check_passes_on_a_clean_tree(step):
    run = subprocess.run([sys.executable, str(ROOT / "scripts/regen.py"), "--check", "--only", step],
                         cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


def test_the_revisions_step_makes_its_folder(tmp_path, monkeypatch):
    (tmp_path / "numtag/lexicon").mkdir(parents=True)
    (tmp_path / "numtag/lexicon/en.json").write_text("{}", encoding="utf-8")  # a lexicon with no writer
    (tmp_path / "tests/golden").mkdir(parents=True)
    monkeypatch.setattr(regen, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "path", list(sys.path))
    regen.write_revisions()
    assert (tmp_path / "tests/golden/revisions/en.txt").read_text(encoding="utf-8") == numtag.revision("en") + "\n"


@pytest.mark.parametrize("lang, left, message", [("am", {"af": 2602}, "am has 0 rows, and 2602 are stored"),
                                                 ("af", {"af": 2302, "am": 2602}, "af has 2302 rows, and 2602 are stored")])
def test_the_writers_summary_never_loses_rows_by_itself(lang, left, message, tmp_path, monkeypatch):
    stored, fresh = (json.dumps({"rows": [{"lang": name, "n": n} for name, n in counts.items()]})
                     for counts in ({"af": 2602, "am": 2602}, left))
    monkeypatch.setattr(writers_summary, "ROOT", tmp_path)
    monkeypatch.setattr(writers_summary, "OUT", tmp_path / "summary.json")
    monkeypatch.setattr(writers_summary, "document", lambda: fresh)
    _loses_rows_only_when_told(writers_summary, [], lang, message, writers_summary.OUT, stored, fresh, monkeypatch)


@pytest.mark.parametrize("left, message", [({"ko": 300, "lb": 189}, "lb has 189 rows, and 209 are stored"),
                                           ({"ko": 300}, "lb has 0 rows, and 209 are stored")])
def test_the_gold_counts_never_lose_rows_by_themselves(left, message, tmp_path, monkeypatch):
    stored, fresh = (json.dumps({lang: {"rows": n, "rows_right": n} for lang, n in counts.items()}, indent=1) + "\n"
                     for counts in ({"ko": 300, "lb": 209}, left))
    monkeypatch.setattr(language_table, "RESULTS", tmp_path / "results.json")
    monkeypatch.setattr(language_table, "PAGE", tmp_path / "index.md")
    monkeypatch.setattr(language_table, "measure", lambda: json.loads(fresh))
    monkeypatch.setattr(language_table, "render", lambda results: "")
    _loses_rows_only_when_told(language_table, ["--measure"], "lb", message, language_table.RESULTS, stored, fresh, monkeypatch)


def _loses_rows_only_when_told(script, flags, lang, message, path, stored, fresh, monkeypatch):
    path.write_text(stored, encoding="utf-8")
    for allowed in ([], ["--allow-fewer", "xx"]):
        monkeypatch.setattr(sys, "argv", ["script", *flags, *allowed])
        with pytest.raises(SystemExit, match=message):
            script.main()
        assert path.read_text(encoding="utf-8") == stored
    monkeypatch.setattr(sys, "argv", ["script", *flags, "--allow-fewer", lang])
    assert script.main() == 0
    assert path.read_text(encoding="utf-8") == fresh


def test_regen_gives_the_languages_that_may_lose_rows_to_the_counting_steps(monkeypatch):
    commands = []
    monkeypatch.setattr(regen, "run", lambda step, *_: commands.extend(step) or 0)
    monkeypatch.setattr(regen, "STEPS", [step for step in regen.STEPS if step[0] in (*regen.COUNTING, "golden-readings")])
    monkeypatch.setattr(sys, "argv", ["regen.py", "--allow-fewer", "am", "lb"])
    assert regen.main() == 0
    assert {command[1]: command[2:] for command in commands} == {
        "scripts/writers_summary.py": ["--allow-fewer", "am", "lb"], "tests/golden.py": [],
        "scripts/language_table.py": ["--measure", "--allow-fewer", "am", "lb"]}


@pytest.mark.parametrize("extra, stale", [(b"", []), (b"{}\n", ["tests/golden/readings/en.jsonl.gz"])])
def test_a_gz_file_is_stale_only_when_its_rows_differ(tmp_path, extra, stale):
    golden = "tests/golden/readings/en.jsonl.gz"
    (tmp_path / "rows").write_bytes(gzip.decompress((ROOT / golden).read_bytes()) + extra)
    code = (f"import gzip; rows = open({str(tmp_path / 'rows')!r}, 'rb').read(); "
            f"open({golden!r}, 'wb').write(gzip.compress(rows, 1, mtime=0))")
    assert regen.stale_files(("golden-readings", [[sys.executable, "-c", code]], None, [golden])) == stale


@pytest.mark.parametrize("damage", [lambda packed: packed[:len(packed) // 2], lambda packed: b"hello",
                                    lambda packed: packed[:-8] + bytes(8),
                                    lambda packed: packed[:10] + b"\xff" * 8 + packed[18:]],
                         ids=["truncated", "not gzip", "zero CRC", "bad deflate block"])
def test_a_damaged_gz_file_is_stale_and_the_step_rebuilds_it(damage, tmp_path, monkeypatch):
    (tmp_path / "src").mkdir()
    good = gzip.compress(b"rows", mtime=0)
    (tmp_path / "rows.gz").write_bytes(damage(good))
    step = ("rows", [[sys.executable, "-c", f"open('rows.gz', 'wb').write({good!r})"]], None, ["rows.gz"])
    monkeypatch.setattr(regen, "ROOT", tmp_path)
    monkeypatch.setattr(regen, "COPIED", ["src"])
    monkeypatch.setattr(regen, "STEPS", [step])
    assert regen.stale_files(step) == ["rows.gz"]
    monkeypatch.setattr(sys, "argv", ["regen.py"])
    assert regen.main() == 0
    assert (tmp_path / "rows.gz").read_bytes() == good
