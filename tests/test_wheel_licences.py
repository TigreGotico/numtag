"""The License-Expression of the built wheel lists every licence that a licence file of the wheel names.

The test builds the wheel from a copy of the source tree. LICENSE is the Apache-2.0 text of the code. LICENSE-CLDR is
the Unicode License v3 of the CLDR rule-based number format rules in the `writer` blocks of the lexicons.
"""
import re
import shutil
import subprocess
import sys
import zipfile
from email.parser import Parser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# The text by which a licence file names a licence, and the SPDX identifier of that licence. The CC BY pattern
# refuses a following "-SA", "-NC" or "-ND".
LICENCE_NAMES = {
    r"Apache License,? (Version )?2\.0|\bApache-2\.0\b": "Apache-2.0",
    r"\bMIT License\b": "MIT",
    r"UNICODE LICENSE V3|\bUnicode-3\.0\b": "Unicode-3.0",
    r"\bCC BY-SA 4\.0\b|\bCC-BY-SA-4\.0\b|Attribution-ShareAlike 4\.0": "CC-BY-SA-4.0",
    r"\bCC[ -]BY(?![ -](SA|NC|ND))[ -]4\.0\b|Attribution 4\.0 International": "CC-BY-4.0",
    r"GNU (Lesser |Affero |Library )?General Public License|\b[AL]?GPL\b": "LicenseRef-GPL-family",
}


def licences_named(text):
    return {spdx for pattern, spdx in LICENCE_NAMES.items() if re.search(pattern, text, re.IGNORECASE)}


@pytest.fixture(scope="module")
def wheel(tmp_path_factory):
    source = tmp_path_factory.mktemp("source")
    for name in ("pyproject.toml", "README.md", "LICENSE", "LICENSE-CLDR"):
        shutil.copy(ROOT / name, source / name)
    shutil.copytree(ROOT / "numtag", source / "numtag", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    out = tmp_path_factory.mktemp("wheel")
    build = subprocess.run(
        [sys.executable, "-c",
         "import sys; from setuptools import build_meta; print(build_meta.build_wheel(sys.argv[1]))", str(out)],
        cwd=source, capture_output=True, text=True)
    assert build.returncode == 0, build.stderr
    return zipfile.ZipFile(out / build.stdout.strip().splitlines()[-1])


def test_the_expression_lists_each_licence_that_a_licence_file_names(wheel):
    dist_info = next(n.split("/")[0] for n in wheel.namelist() if n.endswith(".dist-info/METADATA"))
    metadata = Parser().parsestr(wheel.read(f"{dist_info}/METADATA").decode())
    expression = metadata["License-Expression"]
    assert expression, "the wheel has no License-Expression"
    listed = set(re.findall(r"[A-Za-z0-9.+-]+", expression)) - {"AND", "OR", "WITH"}
    license_files = metadata.get_all("License-File") or []
    assert {"LICENSE", "LICENSE-CLDR"} <= set(license_files)
    named = {name: licences_named(wheel.read(f"{dist_info}/licenses/{name}").decode("utf-8", "ignore"))
             for name in license_files}
    assert all(named.values()), named
    assert {name: sorted(n - listed) for name, n in named.items() if n - listed} == {}
    assert not [c for c in metadata.get_all("Classifier") or [] if c.startswith("License ::")]
