"""The pytest plugin of consumers.yml, .github/failed_tests.py: the lines that it writes for a run."""
import os
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).parent.parent / ".github"

SUITE = '''
import unittest, pytest

def test_passes(): pass

@pytest.mark.parametrize("text", ["5 - x", "z"])
def test_fails(text): assert text == "z"

@pytest.mark.xfail(strict=True, reason="issue")
def test_repaired(): pass

@pytest.mark.xfail(strict=True, reason="issue")
def test_expected(): assert 0

def test_prints_the_mark(): raise ValueError("[XPASS(strict)] issue")

@pytest.mark.xfail(strict=True, reason="issue")
def test_repaired_in_part(subtests):
    for i in (0, 1):
        with subtests.test("row", i=i): assert i

class T(unittest.TestCase):
    def test_langs(self):
        for lang in ("en", "pt", "sv"):
            with self.subTest(lang=lang): self.assertEqual(lang, "pt")

    @unittest.expectedFailure
    def test_unittest_repaired(self): pass
'''


def lines(folder: Path, files: dict[str, str], *args: str) -> list[str]:
    """The lines of the plugin for a run of these test files."""
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")
    log = folder / "failed.log"
    env = {**os.environ, "FAILED_TESTS": str(log), "PYTHONPATH": str(PLUGIN)}
    env.pop("PYTEST_XDIST_WORKER", None)
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "failed_tests", "--rootdir", str(folder), *args, "."],
                   cwd=folder, env=env, capture_output=True, check=False)
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def test_a_line_names_the_test_and_the_subtest(tmp_path):
    assert sorted(lines(tmp_path, {"test_s.py": SUITE})) == [
        "finished",
        "repaired test_s.py::T::test_unittest_repaired",
        "repaired test_s.py::test_repaired",
        "repaired test_s.py::test_repaired_in_part (in part: a subtest still fails)",
        "repaired test_s.py::test_repaired_in_part [row] {'i': '1'}",
        "test_s.py::T::test_langs [None] {'lang': \"'en'\"}",
        "test_s.py::T::test_langs [None] {'lang': \"'sv'\"}",
        "test_s.py::test_fails[5 - x]",
        "test_s.py::test_prints_the_mark",
    ]


def test_a_green_run_is_finished(tmp_path):
    assert lines(tmp_path, {"test_g.py": "def test_g(): pass\n"}) == ["finished"]


def test_a_run_that_leaves_tests_out_is_not_finished(tmp_path):
    fails = "def test_f(): assert 0\n"
    ends = "import os\ndef test_g(): os._exit(1)\n"  # as pytest-timeout does with its thread method
    broken = "import nothing_here\n"
    cases = [({"test_f.py": fails, "test_g.py": fails}, ["--maxfail=1"], ["test_f.py::test_f"]),
             ({"test_f.py": fails, "test_g.py": ends}, [], ["test_f.py::test_f"]),
             ({"test_f.py": fails, "test_g.py": broken}, [], []),
             ({"test_f.py": fails, "test_g.py": broken}, ["--continue-on-collection-errors"], ["test_f.py::test_f"])]
    for number, (files, args, expected) in enumerate(cases):
        folder = tmp_path / str(number)
        folder.mkdir()
        assert lines(folder, files, *args) == expected, number
