"""Floors only go up: the write-mode guard and the gold floor check against origin/dev."""
import json
import subprocess
from pathlib import Path

import pytest

from test_hf_benchmark import ratchet

HERE = Path(__file__).parent
ROOT = HERE.parent


def test_lower_with_same_rows_is_refused():
    floors, refused = ratchet({"a": 0.9, "b": 1.0}, {"a": 10, "b": 5}, {"a": 0.8, "b": 1.0}, {"a": 10, "b": 5})
    assert refused == ["a"]
    assert floors == {"a": 0.9, "b": 1.0}


def test_lower_with_changed_rows_is_rebased():
    floors, refused = ratchet({"a": 0.9}, {"a": 10}, {"a": 0.8}, {"a": 12})
    assert refused == []
    assert floors == {"a": 0.8}


def test_lower_is_allowed_when_listed():
    floors, refused = ratchet({"a": 0.9, "b": 0.9}, {"a": 10, "b": 10}, {"a": 0.8, "b": 0.8},
                              {"a": 10, "b": 10}, allowed=["a"])
    assert refused == ["b"]
    assert floors == {"a": 0.8, "b": 0.9}


def test_higher_and_new_groups_are_written():
    floors, refused = ratchet({"a": 0.9}, {"a": 10}, {"a": 0.95678, "n": 0.5}, {"a": 10, "n": 4})
    assert refused == []
    assert floors == {"a": 0.956, "n": 0.5}


def test_a_score_equal_to_the_floor_keeps_it():
    assert ratchet({"a": 0.968}, {"a": 10}, {"a": 0.968}, {"a": 10})[0] == {"a": 0.968}


def git_show(path: str) -> str:
    try:
        return subprocess.run(["git", "show", f"origin/dev:{path}"], cwd=ROOT, check=True,
                              capture_output=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        pytest.skip(f"origin/dev is not available (shallow or no git checkout): {error}")


def rows(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip())


def test_gold_floors_are_not_lower_than_on_origin_dev():
    base = json.loads(git_show("tests/gold_floor.json"))
    current = json.loads((HERE / "gold_floor.json").read_text(encoding="utf-8"))
    lowered = [lang for lang, floor in current.items()
               if floor < base.get(lang, 0)
               and rows((HERE / "gold" / f"{lang}.jsonl").read_text(encoding="utf-8"))
               == rows(git_show(f"tests/gold/{lang}.jsonl"))]
    assert not lowered, f"gold floor lowered with the same row count: {lowered}"
