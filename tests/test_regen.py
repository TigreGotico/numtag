"""scripts/regen.py has a step for every generated file, and a clean tree passes its check."""
import gzip
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import regen  # noqa: E402

GENERATED = [
    "tests/golden/readings.jsonl.gz",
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
    assert {"tests/golden.py", "scripts/language_table.py", "scripts/allow_list.py"} <= commands


@pytest.mark.parametrize("step", ["revisions", "figures", "known-defects"])
def test_check_passes_on_a_clean_tree(step):
    run = subprocess.run([sys.executable, str(ROOT / "scripts/regen.py"), "--check", "--only", step],
                         cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


@pytest.mark.parametrize("extra, stale", [(b"", []), (b"{}\n", ["tests/golden/readings.jsonl.gz"])])
def test_a_gz_file_is_stale_only_when_its_rows_differ(tmp_path, extra, stale):
    golden = "tests/golden/readings.jsonl.gz"
    (tmp_path / "rows").write_bytes(gzip.decompress((ROOT / golden).read_bytes()) + extra)
    code = (f"import gzip; rows = open({str(tmp_path / 'rows')!r}, 'rb').read(); "
            f"open({golden!r}, 'wb').write(gzip.compress(rows, 1, mtime=0))")
    assert regen.stale_files(("golden-readings", [[sys.executable, "-c", code]], None, [golden])) == stale
