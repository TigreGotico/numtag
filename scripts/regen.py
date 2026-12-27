"""Rebuild every generated file, or check that each one is current.

usage: python scripts/regen.py [--check] [--only STEP] [--allow-fewer LANG ...]

Steps run in dependency order. A step lists the commands that write its files.
``--check`` changes nothing in the tree: a step with a read-only check command
runs that command; any other step runs in a temporary copy of the tree and its
files are compared with the real ones. Exit code 1 names each stale file.
Floors (tests/gold_floor.json, tests/hf_benchmark_floor.json) are never generated.
A step that counts rows fails when a language has fewer rows than its count file, unless ``--allow-fewer`` names it.
"""
import argparse
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
COPIED = ("numtag", "scripts", "tests", "docs", "benchmarks", "pyproject.toml", "README.md")
FIGURES = sorted(p.name for p in (ROOT / "docs" / "img").glob("plot_*.py") if p.name != "plot_style.py")


def has_matplotlib() -> bool:
    return subprocess.run([PY, "-c", "import matplotlib"], capture_output=True).returncode == 0


def writer_commands(check: bool = False) -> list[list[str]]:
    """One command for each lexicon with a writer block, run by the script writer_<tag prefix>.py or, for an Arabic
    lect, by scripts/writer_ar_lects.py after the block of ar, and one command of scripts/writer_rbnf.py, which writes
    every language of its table and makes the writer-only lexicons."""
    names = [p.stem for p in sorted((ROOT / "numtag" / "lexicon").glob("*.json"))
             if json.loads(p.read_text(encoding="utf-8")).get("writer")]
    scripts = sorted(p.stem.removeprefix("writer_") for p in (ROOT / "scripts").glob("writer_*.py"))
    flag = ["--check"] if check else []
    sys.path.insert(0, str(ROOT / "scripts"))
    from writer_ar_lects import LECTS
    return [[PY, f"scripts/writer_{prefix}.py", name, *flag]
            for prefix in scripts for name in names if name.split("-")[0] == prefix] + [
        [PY, "scripts/writer_ar_lects.py", lect, *flag] for lect in LECTS] + [[PY, "scripts/writer_rbnf.py", *flag]]


def allow_commands(check: bool = False) -> list[list[str]]:
    langs = sorted(p.stem for p in (ROOT / "tests/golden/onp-writers-allow").glob("*.json"))
    return [[PY, "scripts/allow_list.py", lang, *(["--check"] if check else [])] for lang in langs]


def figure_commands(check: bool = False) -> list[list[str]]:
    return [[PY, f"docs/img/{name}", *(["--check"] if check else [])] for name in FIGURES]


def revision_files() -> list[str]:
    return [f"tests/golden/revisions/{p.stem}.txt" for p in sorted((ROOT / "numtag/lexicon").glob("*.json"))
            if not json.loads(p.read_text(encoding="utf-8")).get("writer")]


def write_revisions() -> None:
    """Store the revision of each lexicon that has no writer block."""
    sys.path.insert(0, str(ROOT))
    import numtag
    (ROOT / "tests/golden/revisions").mkdir(exist_ok=True)  # git keeps no empty folder
    for path in revision_files():
        (ROOT / path).write_text(numtag.revision(Path(path).stem) + "\n", encoding="utf-8")


# (name, write commands, check commands or None, output files)
STEPS = [
    ("writer-blocks", writer_commands(), writer_commands(True), ["numtag/lexicon/*.json"]),
    ("allow-lists", allow_commands(), allow_commands(True), ["tests/golden/onp-writers-allow/*.json"]),
    ("writers-summary", [[PY, "scripts/writers_summary.py"]], [[PY, "scripts/writers_summary.py", "--check"]],
     ["benchmarks/writers_summary.json"]),
    ("golden-readings", [[PY, "tests/golden.py"]], None, ["tests/golden/readings/*.jsonl.gz"]),
    ("language-table", [[PY, "scripts/language_table.py", "--measure"]], None,
     ["benchmarks/results.json", "docs/languages/index.md"]),
    ("roundtrip", [[PY, "scripts/roundtrip.py"]], [[PY, "scripts/roundtrip.py", "--check"]],
     ["benchmarks/roundtrip.json", "docs/round-trip.md"]),
    ("figures", figure_commands(), figure_commands(True),
     ["docs/img/*.json", "docs/img/*.png", "docs/index.md", "docs/round-trip.md", "docs/benchmarks.md",
      "docs/limits.md", "docs/languages/index.md"]),
    ("rulings", [[PY, "scripts/rulings.py"]], [[PY, "scripts/rulings.py", "--check"]], ["docs/rulings.md"]),
    ("revisions", [[PY, "scripts/regen.py", "--revisions"]], None, ["tests/golden/revisions/*.txt"]),
    ("known-defects", [[PY, "scripts/known_defects.py"]], [[PY, "scripts/known_defects.py", "--check"]],
     ["docs/known-defects.md"]),
]


# The steps that store the number of rows of each language.
COUNTING = ("writers-summary", "language-table")


def content(path: Path) -> bytes:
    """The bytes to compare. A .gz file gives its unpacked bytes: the packed ones depend on the Python version.
    A damaged one gives its packed bytes, which no fresh build equals."""
    packed = path.read_bytes()
    if path.suffix != ".gz":
        return packed
    try:
        return gzip.decompress(packed)
    except (OSError, EOFError, zlib.error):
        return packed


def files(root: Path, patterns: list[str]) -> dict[str, bytes]:
    return {str(p.relative_to(root)): content(p) for pattern in patterns for p in sorted(root.glob(pattern))}


def run(commands: list[list[str]], cwd: Path, env: dict) -> int:
    """Run each command; print its output when it fails. Return the number of failures."""
    failed = 0
    for command in commands:
        done = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True)
        if done.returncode:
            failed += 1
            print(f"  FAILED {' '.join(command[1:])}\n{done.stdout}{done.stderr}", file=sys.stderr)
    return failed


def environment(root: Path) -> dict:
    env = {**os.environ, "PYTHONPATH": str(root)}
    if not has_matplotlib():
        env["DOCS_FIGURES_DATA_ONLY"] = "1"
    return env


def outputs_of(name: str, patterns: list[str]) -> list[str]:
    """Output patterns of a step; the figures step has no PNG output without matplotlib."""
    return [p for p in patterns if not (name == "figures" and p.endswith(".png") and not has_matplotlib())]


def stale_files(step) -> list[str]:
    """Files of a step that differ from a fresh build. Writes nothing."""
    name, _, check_commands, patterns = step
    patterns = outputs_of(name, patterns)
    if check_commands:
        stale = []
        for command in check_commands:
            done = subprocess.run(command, cwd=ROOT, env=environment(ROOT), capture_output=True, text=True)
            if done.returncode:
                stale.append((done.stdout + done.stderr).strip().splitlines()[0:1] or [" ".join(command[1:])])
        return [line for lines in stale for line in lines]
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch)
        for item in COPIED:
            source = ROOT / item
            shutil.copytree(source, copy / item, ignore=shutil.ignore_patterns("__pycache__")) if source.is_dir() \
                else shutil.copy(source, copy / item)
        failed = run(step[1], copy, environment(copy))
        real, fresh = files(ROOT, patterns), files(copy, patterns)
    stale = sorted(path for path in real.keys() | fresh.keys() if real.get(path) != fresh.get(path))
    return stale + [f"{failed} command(s) of step {name} failed"] * bool(failed)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="change nothing; exit 1 and name each stale file")
    parser.add_argument("--only", choices=[s[0] for s in STEPS], help="run one step")
    parser.add_argument("--allow-fewer", nargs="+", metavar="LANG", help="languages that may lose rows")
    parser.add_argument("--revisions", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.revisions:
        write_revisions()
        return 0
    if not has_matplotlib():
        print("matplotlib is missing: the figures step handles the JSON data only, not the PNG files")
    steps = [s for s in STEPS if args.only in (None, s[0])]
    bad, start = 0, time.time()
    for step in steps:
        began = time.time()
        if args.check:
            stale = stale_files(step)
            bad += len(stale)
            print(f"{step[0]:16} {len(stale)} stale {time.time() - began:6.1f}s")
            for path in stale:
                print(f"  STALE {path}")
        else:
            patterns = outputs_of(step[0], step[3])
            before = files(ROOT, patterns)
            flags = ["--allow-fewer", *args.allow_fewer] if args.allow_fewer and step[0] in COUNTING else []
            failed = run([[*command, *flags] for command in step[1]], ROOT, environment(ROOT))
            after = files(ROOT, patterns)
            changed = sum(before.get(path) != after.get(path) for path in before.keys() | after.keys())
            bad += failed
            print(f"{step[0]:16} {changed} changed {time.time() - began:6.1f}s" + (f"  {failed} FAILED" if failed else ""))
    print(f"{'total':16} {time.time() - start:.1f}s")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
